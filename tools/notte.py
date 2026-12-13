#!/usr/bin/env python3
"""Sfondi delle due piste sfida di Xhiro Kart.

Gli sfondi oggi nel gioco sono DIPINTI CON HIGGSFIELD (Seedream 5.5, 21:9, 2k, 1,5 crediti l'uno), partendo dal
dipinto della città come immagine di riferimento, poi ritagliati a 2016x864 e salvati in webp (quality 86):
  beratnata     <- berat.webp: "Repaint this exact illustration as the same scene at midnight. Keep the composition and
                  every element in place, in the same hand-painted cartoon style with ink outlines: the hilltop castle,
                  the white Ottoman houses with many windows, the cypress trees, the snowy mountain, the stone bridge and
                  the river. Deep navy night sky with small stars and a large full moon above the mountain on the left,
                  cool moonlight on the castle walls and rooftops, warm yellow light glowing in many windows, soft
                  reflections on the river, light mist over the water. The plain area at the bottom stays plain, in a
                  dark blue-violet tone. No text, no people."
  pogradecstuhi <- pogradec.webp: "Repaint this exact illustration as the same lakeside scene in a violent storm. Keep
                  the composition and every element in place, in the same hand-painted cartoon style with ink outlines:
                  the poplars bent by the wind, the small town and church on the right shore, the hills, the rowing boats
                  and the beach. Low dark slate-grey storm clouds filling the sky, a cold gloomy light, the lake dark
                  teal-grey with whitecaps and big waves breaking on the shore, soft curtains of rain over the distant
                  hills. No lightning and no rain streaks in the foreground. The plain area at the bottom stays plain, in
                  a muted dark green. No text, no people."

Questo script e' il vecchio metodo, a filtri, senza crediti: ricava le due versioni dai dipinti gia' nel gioco
(cielo stellato, luna piena e finestre accese; cielo di temporale e lago scuro). Sovrascrive i dipinti di Higgsfield,
quindi parte solo con --sovrascrivi.
Uso: python3 tools/notte.py --sovrascrivi   (scrive assets/sfondi/beratnata.webp e pogradecstuhi.webp)"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, 'assets', 'sfondi')
R = np.random.default_rng(7)

def hsv(im):
    return np.asarray(im.convert('HSV')).astype(float)

def sky_mask(im, rgb):
    """cielo = zona azzurra o nuvole bianche collegata al bordo alto"""
    h = hsv(im); H, Sa, V = h[..., 0], h[..., 1], h[..., 2]
    blue = (H > 125) & (H < 175) & (V > 120)
    cloud = (Sa < 45) & (V > 200)
    cand = blue | cloud | ((V > 170) & (Sa < 90))
    lab, n = nd.label(cand)
    top = set(lab[0][lab[0] > 0].tolist())
    m = np.isin(lab, list(top))
    m = nd.binary_closing(m, iterations=3)
    m = nd.binary_fill_holes(m)
    # il cielo sta sopra: scarto le parti basse (lago, mura chiare)
    rows = np.arange(m.shape[0])[:, None]
    m &= rows < m.shape[0] * .62
    return nd.gaussian_filter(m.astype(float), 2.2)

def mezzanotte():
    im = Image.open(os.path.join(S, 'berat.webp')).convert('RGB')
    rgb = np.asarray(im).astype(float) / 255; Hh, Ww = rgb.shape[:2]
    sky = sky_mask(im, rgb)[..., None]
    # cielo notturno: gradiente + nuvole come veli scuri
    y = np.linspace(0, 1, Hh)[:, None, None]
    top, bot = np.array([10, 16, 44]) / 255, np.array([44, 52, 104]) / 255
    grad = top + (bot - top) * np.clip(y / .62, 0, 1)
    lum = rgb.mean(axis=2, keepdims=True)
    night_sky = grad + (lum - .75).clip(0) * np.array([.35, .4, .6])
    # paesaggio: luce della luna, fredda e bassa
    land = rgb ** 1.25 * np.array([.30, .36, .62]) + np.array([.015, .02, .05])
    out = night_sky * sky + land * (1 - sky)
    # le mille finestre: zone scure piccole (vetro + cornice) circondate da muro chiaro
    h = hsv(im); H, Sa, V = h[..., 0], h[..., 1], h[..., 2]
    wall = (Sa < 70) & (V > 170)
    near_wall = nd.uniform_filter(wall.astype(float), 13) > .3
    dark = (V < 155) & near_wall & (sky[..., 0] < .1) & ~((H > 40) & (H < 110) & (Sa > 60))   # niente verde (alberi)
    win = nd.binary_closing(dark, iterations=1); win = nd.binary_fill_holes(win)
    lab, n = nd.label(win)
    sizes = nd.sum(win, lab, range(1, n + 1))
    sl = nd.find_objects(lab)
    keep = np.zeros(n + 1, bool)
    for i, sz in enumerate(sizes, 1):
        ys, xs = sl[i - 1]; hh, ww = ys.stop - ys.start, xs.stop - xs.start
        # finestra = macchia piccola, più alta che larga o quasi quadrata, piena per buona parte del suo riquadro
        if 8 <= sz <= 220 and hh <= 26 and ww <= 22 and sz > .35 * hh * ww and R.random() < .8: keep[i] = True
    lit = keep[lab]
    # vetro (scuro) acceso forte, cornici (marroni) più scure: si vedono ancora i telai
    bright = np.clip(1 - (V - 40) / 160, .45, 1)[..., None]
    warm = np.array([1.0, .80, .42]) * (.88 + .12 * R.random((Hh, Ww, 1)))
    glow = nd.gaussian_filter(lit.astype(float), 4)[..., None]
    out = out * (1 - lit[..., None]) + lit[..., None] * warm * bright
    out = out + glow * np.array([.6, .4, .16]) * .8
    img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    # stelle e luna piena
    d = ImageDraw.Draw(img)
    skym = sky[..., 0]
    for _ in range(420):
        x, yy = int(R.random() * Ww), int(R.random() * Hh * .55)
        if skym[yy, x] > .9:
            r = R.choice([.6, .8, 1.1, 1.5], p=[.45, .3, .17, .08]); c = int(190 + 65 * R.random())
            d.ellipse([x - r, yy - r, x + r, yy + r], fill=(c, c, min(255, c + 20)))
    mx, my, mr = 560, 120, 52
    halo = Image.new('L', img.size, 0); ImageDraw.Draw(halo).ellipse([mx - mr * 2.6, my - mr * 2.6, mx + mr * 2.6, my + mr * 2.6], fill=120)
    halo = halo.filter(ImageFilter.GaussianBlur(40))
    img = Image.composite(Image.new('RGB', img.size, (190, 205, 255)), img, halo)
    d = ImageDraw.Draw(img)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(250, 246, 226))
    for cx, cy, cr in [(-14, -10, 12), (16, 8, 9), (-4, 20, 7), (20, -18, 6)]:
        d.ellipse([mx + cx - cr, my + cy - cr, mx + cx + cr, my + cy + cr], fill=(226, 222, 200))
    img.save(os.path.join(S, 'beratnata.webp'), quality=86, method=6)
    print('beratnata', int(lit.sum()), 'pixel di finestre accese')

def burrasca():
    im = Image.open(os.path.join(S, 'pogradec.webp')).convert('RGB')
    rgb = np.asarray(im).astype(float) / 255; Hh, Ww = rgb.shape[:2]
    sky = sky_mask(im, rgb)[..., None]
    lum = rgb.mean(axis=2, keepdims=True)
    y = np.linspace(0, 1, Hh)[:, None, None]
    top, bot = np.array([30, 36, 50]) / 255, np.array([86, 96, 112]) / 255
    grad = top + (bot - top) * np.clip(y / .55, 0, 1)
    # nuvole di temporale: la trama delle nuvole dipinte diventa grigio piombo
    storm = grad * (.75 + .5 * lum) + (lum - .8).clip(0) * .35
    gray = rgb.mean(axis=2, keepdims=True)
    land = (rgb * .55 + gray * .45) ** 1.12 * np.array([.56, .62, .66])
    out = storm * sky + land * (1 - sky)
    img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    img.save(os.path.join(S, 'pogradecstuhi.webp'), quality=86, method=6)
    print('pogradecstuhi ok')

if __name__ == '__main__':
    import sys
    if '--sovrascrivi' not in sys.argv:
        sys.exit('Gli sfondi nel gioco sono i dipinti di Higgsfield (vedi in cima al file): per rifarli a filtri, perdendoli, usa --sovrascrivi')
    mezzanotte(); burrasca()
