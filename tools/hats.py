#!/usr/bin/env python3
"""Ritaglia il copricapo dai rendering laterali (side/<id>.png): maschera per colore nella zona della testa.
Uso: python3 tools/hats.py <cartella side> -> side/<id>-hatmask.png (L, 0-255)"""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
D = sys.argv[1].rstrip('/') + '/'
# regole: (colore, limite verticale rispetto all'occhio in unità di hw (negativo = sopra))
def rules(pid, H, S, V, yy, xx, eye, hw, hx):
    """candidato per colore + zona (y verso il basso, eye = altezza occhi, hw = mezza larghezza testa)"""
    white = (S < 60) & (V > 175)
    up = lambda k: yy < eye + k * hw
    if pid == 'skenderbeu': return (H >= 22) & (H <= 42) & (S > 70) & (V > 40) & up(.55)
    if pid == 'genti': return (H >= 20) & (H <= 42) & (S > 90) & (V > 95) & up(.5)
    if pid == 'alipasha': return (white & up(-.35)) | (((H < 12) | (H > 235)) & (S > 110) & (V > 60) & up(.9) & (xx < hx + .6 * hw))
    if pid == 'kostandini': return (S < 70) & (V > 140) & (up(-.42) | (up(-.15) & (xx < hx - .7 * hw)))
    if pid == 'qemali': return (V < 70) & (up(-.2) | (up(.15) & (xx < hx - .5 * hw)))
    if pid == 'boletini': return ((V > 150) & (S < 110) & (H >= 15) & (H <= 50) & up(-.1)) | ((S < 75) & (V > 110) & up(.4) & (xx < hx - .4 * hw))
    if pid == 'drangue': return white & up(-.25)
    return None
CLOSE = {'genti': 10}
HULL = {'kostandini', 'qemali', 'boletini'}   # copricapi semplici: si prende l'involucro convesso (prende anche i bordi in ombra)
GROW = {'skenderbeu': 4, 'genti': 3, 'qemali': 3, 'kostandini': 3, 'boletini': 3}
for pid in (sys.argv[2].split(',') if len(sys.argv) > 2 else 'skenderbeu genti alipasha kostandini qemali boletini drangue'.split()):
    im = Image.open(D + pid + '.png'); m = json.load(open(D + pid + '.json'))
    a = np.asarray(im)[..., 3].astype(float) / 255
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(int)
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    hx, hy, hr = m['hd']; hw = m['hw']; eye = m['eye']; top = m['top']
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    cand = rules(pid, H, S, V, yy, xx, eye, hw, hx)
    reg = (xx > hx - 2.4 * hw) & (xx < hx + 1.6 * hw) & (yy > top - 40)
    mk = cand & reg & (a > .5)
    mk = nd.binary_opening(mk, iterations=2)
    lab, n = nd.label(mk)
    if n == 0: print(pid, 'niente'); continue
    sizes = nd.sum(mk, lab, range(1, n + 1)); big = np.argmax(sizes) + 1
    mk = lab == big
    mk = nd.binary_closing(mk, iterations=CLOSE.get(pid, 6)); mk = nd.binary_fill_holes(mk); mk = nd.binary_dilation(mk, iterations=GROW.get(pid, 2))
    if pid in HULL:
        from scipy.spatial import ConvexHull
        from matplotlib.path import Path
        ys, xs = np.nonzero(mk); pts = np.c_[xs, ys]; hull = pts[ConvexHull(pts).vertices]
        x0, y0, x1, y1 = xs.min() - 3, ys.min() - 3, xs.max() + 4, ys.max() + 4
        gy, gx = np.mgrid[y0:y1, x0:x1]; inside = Path(hull).contains_points(np.c_[gx.ravel(), gy.ravel()], radius=2.5).reshape(gx.shape)
        mk[y0:y1, x0:x1] |= inside & (a[y0:y1, x0:x1] > .05)
    # pezzetti della carrozzeria rimasti staccati vicino alla testa: vanno col cappello
    body = (a > .08) & ~mk
    lab, n = nd.label(body); sizes = nd.sum(body, lab, range(1, n + 1)); main = np.argmax(sizes) + 1
    for j in range(1, n + 1):
        if j != main and sizes[j - 1] < 4000:
            ys, xs = np.nonzero(lab == j)
            if ys.mean() < eye and abs(xs.mean() - hx) < 3 * hw: mk |= lab == j
    soft = nd.gaussian_filter(mk.astype(float), 1.2)
    Image.fromarray((np.clip(soft, 0, 1) * 255).astype(np.uint8), 'L').save(D + pid + '-hatmask.png')
    ys, xs = np.nonzero(mk); print(pid, 'cappello', xs.min(), ys.min(), xs.max(), ys.max(), 'px', int(mk.sum()))
