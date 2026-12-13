#!/usr/bin/env python3
"""Equilibrio dei piloti: il pilota automatico corre la gara 3 di alcune città e si misurano tempo e ribaltamenti.
Uso: python3 tests/bal.py <file.html> <piloti,separati> <mondi,separati> [paralleli]"""
import os, asyncio, sys, json, time
from playwright.async_api import async_playwright
html, pids, worlds = sys.argv[1], sys.argv[2].split(','), [int(x) for x in sys.argv[3].split(',')]
PAR = int(sys.argv[4]) if len(sys.argv) > 4 else 4
async def run(b, sem, pid, w, out):
    async with sem:
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        await pg.goto(f'file://{html}?go=race&w={w}&r=2&pilot={pid}&bot&warp=6')
        t0 = time.time(); res = None
        while time.time() - t0 < 150:
            await pg.wait_for_timeout(1000)
            r = await pg.evaluate('__game.race&&{t:__game.race.t,c:__game.race.crashes,d:__game.race.done,x:__game.dist}')
            if r and r['d']: res = r; break
        if not res: res = r; res['timeout'] = 1
        out[(pid, w)] = res; await pg.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/opt/pw-browsers/chromium'} if os.path.exists('/opt/pw-browsers/chromium') else {}), args=['--allow-file-access-from-files'])
        sem = asyncio.Semaphore(PAR); out = {}
        await asyncio.gather(*[run(b, sem, pid, w, out) for pid in pids for w in worlds])
        await b.close()
    for pid in pids:
        row = [out[(pid, w)] for w in worlds]
        print(f"{pid:11s}", '  '.join(f"{r['t']:6.1f}s {r['c']}x{' TO' if r.get('timeout') else ''}" for r in row),
              f"| media {sum(r['t'] for r in row)/len(row):6.1f}s ribaltamenti {sum(r['c'] for r in row)}")
asyncio.run(main())
