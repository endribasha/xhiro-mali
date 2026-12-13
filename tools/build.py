#!/usr/bin/env python3
"""Costruisce dist/index.html (un solo file, tutto incluso) da src/index.html + assets/, e copia in dist/ i file di web/.
Uso: python3 tools/build.py"""
import base64, json, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda *p: os.path.join(ROOT, 'assets', *p)
def uri(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()
src = open(os.path.join(ROOT, 'src', 'index.html'), encoding='utf-8').read()
for f in glob.glob(A('fonts', '*.woff2')):
    name = os.path.basename(f)[:-6]
    src = src.replace(f'@FONT:{name}@', uri(f, 'font/woff2'))
meta = json.load(open(A('piloti.json') if os.path.exists(A('piloti.json')) else A('piloti-orig.json')))
spr = {}
for pid in sorted(meta):
    spr[pid] = {'img': uri(A('piloti', pid + '.webp'), 'image/webp'), 'por': uri(A('piloti', pid + '-por.webp'), 'image/webp')}
    spr[pid].update(meta[pid])
    if os.path.exists(A('piloti', pid + '-hat.webp')): spr[pid]['hatimg'] = uri(A('piloti', pid + '-hat.webp'), 'image/webp')
src = src.replace('/*@SPR@*/', 'const SPR=' + json.dumps(spr, separators=(',', ':'), ensure_ascii=False) + ';')
bg = {os.path.basename(f)[:-5]: uri(f, 'image/webp') for f in sorted(glob.glob(A('sfondi', '*.webp')))}
src = src.replace('/*@BGPAINT@*/', 'const BGPAINT=' + json.dumps(bg) + ';')
obj = {os.path.basename(f)[:-5]: uri(f, 'image/webp') for f in sorted(glob.glob(A('oggetti', '*.webp')))}
src = src.replace('/*@ASSETS@*/', 'const ASSETS=' + json.dumps(obj) + ';')
# librerie del collegamento TV-telefono (PeerJS 1.5.4 e qrcode-generator 1.4.4, MIT: le stesse di Xhiro Kart)
# moduli in file a parte (src/<nome>.js), es. le lingue: segnaposto /*@SRC:nome@*/
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', '*.js')):
    src = src.replace(f'/*@SRC:{os.path.basename(f)[:-3]}@*/', open(f, encoding='utf-8').read())
for f in glob.glob(A('vendor', '*.js')):
    name = os.path.basename(f)[:-3]
    src = src.replace(f'/*@VENDOR:{name}@*/', open(f, encoding='utf-8').read())
assert '@FONT:' not in src and '/*@' not in src
os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
open(os.path.join(ROOT, 'dist', 'index.html'), 'w', encoding='utf-8').write(src)
# file che accompagnano il gioco sul sito: icone, manifest, anteprima dei link (vedi tools/web.py)
import shutil
for f in glob.glob(os.path.join(ROOT, 'web', '*')):
    if not os.path.basename(f).startswith('_'): shutil.copy(f, os.path.join(ROOT, 'dist', os.path.basename(f)))
print('dist/index.html', round(len(src.encode()) / 1048576, 2), 'MiB')
