#!/usr/bin/env python3
"""Sprite dei piloti per Xhiro Mali dai rendering laterali di Xhiro Kart (tools/side.py).
Uso: python3 tools/sprites.py <cartella side>
Scrive assets/piloti/<id>.webp (kart intero), <id>-por.webp (ritratto del menu di Kart),
<id>-hat.webp (copricapo, se c'è) e assets/piloti.json con le misure in pixel dello sprite:
  w,h   dimensioni dello sprite
  k     pixel del mondo per pixel dello sprite (uguale per tutti: le gomme hanno la stessa misura, come in Kart;
        il gioco però ingrandisce i kart con il passo sotto WBMIN, vedi src/index.html)
  wh    ruote vicine [[x,y,r],[x,y,r]] (dietro, davanti)
  hd    testa [x,y,r] (se tocca terra il pilota si ribalta)
  hull  sagoma convessa della carrozzeria (urti col terreno)
  bot   fondo dello sprite (appoggio a terra)
  hat   [x,y,w,h] del copricapo che vola via quando ci si ribalta
"""
import sys, os, json, numpy as np
from PIL import Image
from scipy.spatial import ConvexHull
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = sys.argv[1].rstrip('/') + '/'
OUT = os.path.join(ROOT, 'assets', 'piloti') + '/'
IDS = 'skenderbeu teuta genti alipasha kulshedra zana babatomor drangue tereza kostandini qemali boletini shote nora mamica jovanbregu ollga bukura'.split()
SPU = 110          # pixel dello sprite per unità di Kart (rendering a 400)
WPU = 32           # pixel del mondo di Mali per unità di Kart: gomma r .456 -> 14.6 px
HEAD = {'kulshedra': [1300, 830, 190]}   # le due teste del drago: cerchio fissato a mano (px del rendering)
MAXR = .55         # raggio massimo della testa in unità

def nose_head(a, m):
    """centro della testa = punta del naso all'altezza degli occhi meno mezza testa"""
    hx, hy, hr = m['hd']; hw = m['hw']; eye = m['eye']; rights = []
    for y in range(int(eye - .25 * hw), int(eye + .25 * hw)):
        row = a[y]; x = int(hx)
        if not row[x]:
            xs = np.nonzero(row[int(hx - hw):int(hx + hw)])[0]
            if not len(xs): continue
            x = int(hx - hw) + xs[np.argmin(abs(xs - hw))]
        while x + 1 < row.size and row[x + 1]: x += 1
        rights.append(x)
    return float(np.percentile(rights, 90)) - hw, hy, hr

def simplify(P, n):
    """toglie i vertici che contano meno (area del triangolo più piccola) finché ne restano n"""
    P = [tuple(p) for p in P]
    while len(P) > n:
        best, bi = 1e18, 0
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            ar = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))
            if ar < best: best, bi = ar, i
        P.pop(bi)
    return P

def scale(im, f):
    w, h = round(im.width * f), round(im.height * f)
    return im.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA')

meta = {}
for pid in IDS:
    im = Image.open(D + pid + '.png'); m = json.load(open(D + pid + '.json'))
    A = np.asarray(im)[..., 3]
    x0, y0, x1, y1 = im.getbbox(); x0 -= 6; y0 -= 6; x1 += 6; y1 += 6
    f = SPU / m['ppu']
    spr = scale(im.crop((x0, y0, x1, y1)), f)
    T = lambda x, y: [round((x - x0) * f, 1), round((y - y0) * f, 1)]
    # ruote
    if m['wh']:
        wh = [T(x, y) + [round(r * f, 1)] for x, y, r in sorted(m['wh'])][:2]
        if len(m['wh']) > 2: wh = [wh[0], T(*sorted(m['wh'])[-1][:2]) + [round(sorted(m['wh'])[-1][2] * f, 1)]]
    else:   # slitta: due appoggi sul pattino, al 12% e all'88% (più al centro la slitta si impenna troppo)
        ys = np.nonzero(A.any(axis=1))[0]; gy = ys.max(); xs = np.nonzero(A[gy - 30:gy + 1].any(axis=0))[0]
        L = xs.max() - xs.min(); r = 38 / f
        wh = [T(xs.min() + .12 * L, gy - r) + [round(r * f, 1)], T(xs.max() - .12 * L, gy - r) + [round(r * f, 1)]]
    # testa
    hx, hy, hr = HEAD.get(pid) or nose_head(A > 128, m)
    hr = min(hr, MAXR * m['ppu'])
    hd = T(hx, hy) + [round(hr * f, 1)]
    # sagoma convessa
    a = np.asarray(spr)[..., 3] > 128
    ys, xs = np.nonzero(a); pts = np.c_[xs, ys]
    hull = pts[ConvexHull(pts).vertices]
    hull = [[round(float(x), 1), round(float(y), 1)] for x, y in simplify(hull, 10)]
    bot = round(float(ys.max()), 1)
    spr.save(OUT + pid + '.webp', quality=90, method=6)
    Image.open(D + pid + '-kpor.png').convert('RGB').save(OUT + pid + '-por.webp', quality=88, method=6)
    rec = dict(w=spr.width, h=spr.height, k=round(WPU / SPU, 5), wh=wh, hd=hd, hull=hull, bot=bot)
    # copricapo
    if os.path.exists(D + pid + '-hatmask.png'):
        mk = Image.open(D + pid + '-hatmask.png').crop((x0, y0, x1, y1)).resize(spr.size, Image.BILINEAR)
        sa = np.asarray(spr).copy(); ma = np.asarray(mk).astype(float) / 255
        sa[..., 3] = (sa[..., 3] * ma).astype(np.uint8)
        hat = Image.fromarray(sa, 'RGBA'); bb = hat.getbbox()
        hat.crop(bb).save(OUT + pid + '-hat.webp', quality=90, method=6)
        rec['hat'] = [bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]]
    meta[pid] = rec
    print(pid, rec['w'], 'x', rec['h'], 'ruote', wh, 'testa', hd, 'cappello', rec.get('hat'))
json.dump(meta, open(os.path.join(ROOT, 'assets', 'piloti.json'), 'w'), indent=1)
