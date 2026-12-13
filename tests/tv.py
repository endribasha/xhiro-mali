#!/usr/bin/env python3
"""Prova la modalità TV di Xhiro Mali: una TV e due telefoni (app Xhiro Pad di Xhiro Kart) con un server PeerJS locale.
Le due cartelle dist/ sono servite come sul sito: /giochi/xhiromali/ e /giochi/xhirokart/ (il QR della TV punta a ../xhirokart/pad/).
Controlla: collegamento, canale veloce, scelta del pilota, VIA, pedali GAS e FRENO che arrivano al kart giusto,
telefono scollegato (guida il computer), fine gara con classifica, rivincita.
Uso: python3 tests/tv.py --peerjs PERCORSO/peerjs [--kart ../xhiro-kart]
  il server PeerJS si installa una volta: cd /tmp/peer && npm i peer  (poi --peerjs /tmp/peer/node_modules/.bin/peerjs)
Screenshot in tests/out/tv-*.png.
"""
import asyncio, argparse, os, subprocess, threading, functools, http.server, time, tempfile
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out')
PHONE = {'viewport': {'width': 844, 'height': 390}, 'device_scale_factor': 2, 'is_mobile': True, 'has_touch': True,
         'user_agent': 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36'}

def serve(port, kart):
    d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, 'giochi'))
    os.symlink(os.path.join(ROOT, 'dist'), os.path.join(d, 'giochi', 'xhiromali'))
    os.symlink(os.path.join(kart, 'dist'), os.path.join(d, 'giochi', 'xhirokart'))
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=d)
    s = http.server.ThreadingHTTPServer(('127.0.0.1', port), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s

async def wait(pg, js, t=60000): await pg.wait_for_function(js, timeout=t)

async def main(a):
    os.makedirs(OUT, exist_ok=True)
    serve(a.port, os.path.abspath(a.kart))
    srv = subprocess.Popen([a.peerjs, '--port', str(a.peerport), '--host', '127.0.0.1', '--path', '/'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    base = f'http://127.0.0.1:{a.port}/giochi'; ph = f'peerhost=127.0.0.1:{a.peerport}'
    ok = []; bad = []
    def check(c, msg): (ok if c else bad).append(msg); print(('OK   ' if c else 'NO   ') + msg)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--disable-features=WebRtcHideLocalIpsWithMdns', '--autoplay-policy=no-user-gesture-required'])
            tvc = await b.new_context(viewport={'width': 1280, 'height': 720}); tv = await tvc.new_page(); errs = []
            tv.on('pageerror', lambda e: errs.append('TV: ' + str(e)[:300]))
            await tv.goto(f'{base}/xhiromali/index.html?{ph}')
            await wait(tv, "window.__game && window.__game.state==='demo'", 60000)
            await tv.wait_for_timeout(800); await tv.screenshot(path=os.path.join(OUT, 'tv-titolo.png'))
            await tv.click('#bTV')
            await wait(tv, "/Pronto/.test(document.querySelector('#tvLobby .tst').textContent)", 30000)
            code = await tv.evaluate("__game.tv.code()"); print('codice TV', code)
            href = await tv.evaluate("document.querySelector('#tvLobby .url').textContent")
            check('xhirokart/pad/?pad=' + code in href, f'QR verso l\'app Xhiro Pad: {href}')
            phones = []
            for i in range(2):
                c = await b.new_context(**PHONE); pg = await c.new_page()
                pg.on('pageerror', lambda e, i=i: errs.append(f'telefono {i}: ' + str(e)[:300]))
                t0 = time.time(); await pg.goto(f'{base}/xhirokart/pad/?pad={code}&{ph}')
                await wait(pg, "window.__xkPad && window.__xkPad.state().linked && document.querySelector('#pad .lobby.xon')")
                check(True, f'telefono {i + 1} collegato in {time.time() - t0:.1f} s')
                phones.append(pg)
            pg, pg2 = phones
            await wait(pg, "window.__xkPad.state().fast && window.__xkPad.state().rtt>0", 15000)
            check(await pg.evaluate("document.getElementById('pad').classList.contains('g-mali')"), 'il telefono sa che è Xhiro Mali (pedali)')
            for i, q in enumerate(phones): await q.click(f'#pad .lobby .ch[data-i="{i + 1}"]')
            await wait(tv, "__game.tv.pads().filter(p=>p&&p.ch!=null).length===2", 10000)
            await tv.click('#tvLobby .cnext')  # città: Berat
            await tv.wait_for_timeout(1500)
            await pg.screenshot(path=os.path.join(OUT, 'tv-telefono-lobby.png'))
            await tv.screenshot(path=os.path.join(OUT, 'tv-lobby.png'))
            await pg.click('#pad .lobby .go')
            for q in phones: await wait(q, "window.__xkPad.state().ctl", 20000)
            check(True, 'VIA: i telefoni mostrano i pedali')
            await wait(tv, "__game.state==='play'", 20000)
            # gas sul telefono 1: il kart del giocatore 1 avanza; il telefono 2 tiene il FRENO
            box = await pg.locator('#pad .k.mgas').bounding_box()
            await pg.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2); await pg.mouse.down()
            b2 = await pg2.locator('#pad .k.mbrk').bounding_box()
            await pg2.mouse.move(b2['x'] + b2['width'] / 2, b2['y'] + b2['height'] / 2); await pg2.mouse.down()
            await wait(tv, "__game.tv.pads()[0].g && __game.tv.pads()[1].b", 5000)
            await tv.wait_for_timeout(3000)
            d = await tv.evaluate("__game.dists()")
            check(d[0] > 15 and d[1] < 5, f'GAS sul telefono 1 e FRENO sul telefono 2: G1 {d[0]} m, G2 {d[1]} m')
            await pg.screenshot(path=os.path.join(OUT, 'tv-telefono-pedali.png'))
            await tv.screenshot(path=os.path.join(OUT, 'tv-gara-2.png'))
            await pg2.mouse.up()
            # telefono 2 chiuso: dopo 1,5 s guida il computer
            await pg2.context.close()
            await tv.wait_for_timeout(4000)
            d2 = await tv.evaluate("__game.dists()")
            check(d2[1] > d[1] + 10, f'telefono 2 chiuso: il kart del G2 lo porta avanti il computer ({d[1]} → {d2[1]} m)')
            await tv.screenshot(path=os.path.join(OUT, 'tv-gara-scollegato.png'))
            await pg.mouse.up()
            # arrivo: teletrasporto vicino al traguardo, il computer finisce la gara
            await tv.evaluate("__game.tp(.97,0);__game.tp(.97,1)")
            await pg.mouse.down()
            await wait(tv, "!document.getElementById('tvRes').classList.contains('off')", 60000)
            await pg.mouse.up()
            check(True, 'fine gara: classifica sulla TV')
            await wait(pg, "document.querySelector('#pad .mres.xon')", 5000)
            check(True, 'fine gara: il telefono mostra il risultato e la rivincita')
            await tv.screenshot(path=os.path.join(OUT, 'tv-risultati.png'))
            await pg.screenshot(path=os.path.join(OUT, 'tv-telefono-risultato.png'))
            await pg.click('#pad .again')
            await wait(tv, "__game.state==='count'||__game.state==='play'", 20000)
            await wait(pg, "window.__xkPad.state().ctl", 5000)
            check(True, 'rivincita dal telefono del capo')
            await tv.wait_for_timeout(4500)
            await tv.screenshot(path=os.path.join(OUT, 'tv-gara-1.png'))
            check(not errs, 'nessun errore JavaScript' + ('' if not errs else ': ' + ' | '.join(errs[:4])))
            await b.close()
    finally:
        srv.terminate()
    print(f'\n{len(ok)} riusciti, {len(bad)} non riusciti')

ap = argparse.ArgumentParser()
ap.add_argument('--peerjs', required=True); ap.add_argument('--kart', default=os.path.join(ROOT, '..', 'xhiro-kart'))
ap.add_argument('--chrome', default='/opt/pw-browsers/chromium'); ap.add_argument('--port', type=int, default=8771); ap.add_argument('--peerport', type=int, default=9011)
asyncio.run(main(ap.parse_args()))
