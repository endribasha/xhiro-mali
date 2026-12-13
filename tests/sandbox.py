#!/usr/bin/env python3
"""Il gioco dentro un iframe con sandbox (come nelle pagine di claude.ai): niente localStorage, niente schermo intero.
Apre il menu, entra in una gara e controlla che non ci siano errori JS.
Uso: python3 tests/sandbox.py"""
import asyncio, os, threading, http.server, functools
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out')
open(os.path.join(ROOT, 'dist', 'sandbox.html'), 'w').write(
    '<!DOCTYPE html><html><body style="margin:0"><iframe id="f" sandbox="allow-scripts" src="index.html" '
    'style="border:0;width:100vw;height:100vh"></iframe></body></html>')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
H = functools.partial(Q, directory=os.path.join(ROOT, 'dist'))
# messaggi attesi dentro la sandbox: non sono errori del gioco
ATTESI = ('Permissions policy violation', 'status of 404')
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/opt/pw-browsers/chromium'} if os.path.exists('/opt/pw-browsers/chromium') else {}))
        pg = await b.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/sandbox.html')
        fr = None
        for _ in range(120):
            await pg.wait_for_timeout(500)
            fr = next((f for f in pg.frames if f.url.endswith('index.html')), None)
            if fr and await fr.evaluate('!!(window.__game&&window.__game.state!=="load")'): break
        print('menu:', await fr.evaluate('__game.state'))
        await fr.click('#bFs'); await pg.wait_for_timeout(600)
        await fr.click('#bCup'); await pg.wait_for_timeout(600)
        await fr.click('#wList .wcard >> nth=1'); await pg.wait_for_timeout(600)
        await fr.click('#cList .race >> nth=0'); await pg.wait_for_timeout(5000)
        print('gara:', await fr.evaluate('JSON.stringify({s:__game.state,m:__game.mode,d:__game.dist})'))
        await pg.screenshot(path=os.path.join(OUT, 'sandbox.png'))
        for e in errs: print(' ', e[:300])
        veri = [e for e in errs if not any(a in e for a in ATTESI)]
        print('OK (i messaggi sopra sono quelli attesi della sandbox)' if not veri else 'ERRORI')
        await b.close()
asyncio.run(main())
os.remove(os.path.join(ROOT, 'dist', 'sandbox.html'))
