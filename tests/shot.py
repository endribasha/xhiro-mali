#!/usr/bin/env python3
"""Screenshot di Xhiro Mali con Playwright.
Uso: python3 tests/shot.py nome "query" attesa_s [larghezza altezza] [js da eseguire prima dello scatto]
Esempio: python3 tests/shot.py gara "go=race&w=0&r=0&pilot=genti" 6"""
import asyncio, sys, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name, q, wait = sys.argv[1], sys.argv[2], float(sys.argv[3])
W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (844, 390)
js = sys.argv[6] if len(sys.argv) > 6 else None
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/opt/pw-browsers/chromium'} if os.path.exists('/opt/pw-browsers/chromium') else {}), args=['--autoplay-policy=no-user-gesture-required', '--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.on('console', lambda m: m.type in ('error', 'warning') and errs.append(m.type + ' ' + m.text))
        await pg.goto('file://' + ROOT + '/dist/index.html?' + q)
        await pg.wait_for_function('window.__game && window.__game.state!=="load"', timeout=60000)
        await pg.wait_for_timeout(int(wait * 1000))
        if js: print('js:', await pg.evaluate(js)); await pg.wait_for_timeout(400)
        await pg.screenshot(path=f'{ROOT}/tests/out/{name}.png')
        print(name, 'stato', await pg.evaluate('JSON.stringify({s:__game.state,m:__game.mode,d:__game.dist,c:__game.crashed})'))
        for e in errs: print(' ', e[:300])
        await b.close()
asyncio.run(main())
