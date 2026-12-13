#!/usr/bin/env python3
"""Percorso completo di una coppa: tre gare vinte di fila (col teletrasporto di prova), poi la schermata delle coppe.
Controlla che a ogni gara si passi alla successiva, che la coppa risulti vinta e che non ci siano errori JS.
Uso: python3 tests/coppa.py [mondo]"""
import asyncio, sys, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/opt/pw-browsers/chromium'} if os.path.exists('/opt/pw-browsers/chromium') else {}), args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        await pg.goto(f'file://{ROOT}/dist/index.html?go=race&w={W}&r=0&pilot=shote&bot')
        await pg.wait_for_function('window.__game && window.__game.state==="play"', timeout=60000)
        ok = True
        for r in range(3):
            await pg.wait_for_function('__game.state==="play"', timeout=30000)
            await pg.evaluate('__game.tp(.995,0)')
            await pg.wait_for_function('__game.state==="over"', timeout=30000)
            info = await pg.evaluate('({ri:__game.race.ri,cup:__game.SV().cup[%d],t:document.getElementById("rrTitle").textContent,'
                                     'next:document.getElementById("rrNext").textContent,'
                                     'coppa:!document.getElementById("rrNew").classList.contains("off")})' % W)
            print('gara', r + 1, info)
            atteso = {'ri': r, 'cup': r + 1, 't': 'FITORE!', 'next': 'PROSSIMA' if r < 2 else 'COPPE', 'coppa': r == 2}
            if info != atteso: ok = False; print('  ATTESO', atteso)
            await pg.screenshot(path=f'{ROOT}/tests/out/coppa-gara{r + 1}.png')
            await pg.click('#rrNext')
            await pg.wait_for_timeout(500)
        vis = await pg.evaluate('[...document.querySelectorAll(".screen:not(.off)")].map(e=>e.id)')
        print('dopo la coppa:', vis)
        await pg.screenshot(path=f'{ROOT}/tests/out/coppa-fine.png')
        for e in errs: print(' ', e[:300])
        print('OK' if ok and not errs else 'PROBLEMI')
        await b.close()
asyncio.run(main())
