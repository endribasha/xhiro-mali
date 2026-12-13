#!/usr/bin/env python3
"""Divide l'HTML originale di Xhiro Mali in sorgente + immagini.
Uso: python3 tools/split.py <Xhiro_Mali.html>
Scrive src/index.html (con segnaposto) e assets/ (fonts, sfondi, oggetti, piloti)."""
import base64, json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(sys.argv[1], encoding='utf-8').read()
lines = html.split('\n')
out = []
fonts = {"'Luckiest Guy';font-weight:400": 'luckiest-400', "'Fredoka';font-weight:500": 'fredoka-500', "'Fredoka';font-weight:700": 'fredoka-700'}
def b64(s): return base64.b64decode(s)
for ln in lines:
    if ln.startswith('@font-face'):
        for k, name in fonts.items():
            if k in ln:
                m = re.search(r'url\(data:font/woff2;base64,([^)]+)\)', ln)
                open(f'{ROOT}/assets/fonts/{name}.woff2', 'wb').write(b64(m.group(1)))
                ln = ln[:m.start()] + f'url(@FONT:{name}@)' + ln[m.end():]
        out.append(ln); continue
    if ln.startswith('const SPR='):
        spr = json.loads(ln[len('const SPR='):].rstrip(';'))
        meta = {}
        for pid, s in spr.items():
            for key in ('img', 'por'):
                d = s.pop(key)
                open(f'{ROOT}/assets/piloti/{pid}{"" if key=="img" else "-por"}.webp', 'wb').write(b64(d.split(',', 1)[1]))
            meta[pid] = s
        json.dump(meta, open(f'{ROOT}/assets/piloti-orig.json', 'w'), indent=1)
        out.append('/*@SPR@*/'); continue
    if ln.startswith('const BGPAINT='):
        bg = json.loads(ln[len('const BGPAINT='):].rstrip(';'))
        for k, d in bg.items():
            open(f'{ROOT}/assets/sfondi/{k}.webp', 'wb').write(b64(d.split(',', 1)[1]))
        out.append('/*@BGPAINT@*/'); continue
    if ln.startswith('const ASSETS='):
        a = json.loads(ln[len('const ASSETS='):].rstrip(';'))
        for k, d in a.items():
            open(f'{ROOT}/assets/oggetti/{k}.webp', 'wb').write(b64(d.split(',', 1)[1]))
        out.append('/*@ASSETS@*/'); continue
    out.append(ln)
open(f'{ROOT}/src/index.html', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len(out), 'righe')
