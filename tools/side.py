"""Fotografa di fianco (camera ortogonale) i kart di Xhiro Kart e ricava i dati per Xhiro Mali.
Uso: python3 tools/side.py [id,id,...]   -> side/<id>.png (RGBA), side/<id>-kpor.png (ritratto del menu di Kart), side/<id>.json
Variabili: SIDE = cartella di uscita (predefinita: side/ nel repository, ignorata da git),
           XK = cartella di Xhiro Kart (predefinita: ../xhiro-kart, con dist/index.html costruito)
"""
import asyncio, base64, io, sys, json, re, os
import numpy as np
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# cartella di uscita (non va nel repository) e copia locale di Xhiro Kart, con dist/ già costruito
OUT = os.environ.get('SIDE', os.path.join(ROOT, 'side')).rstrip('/') + '/'
os.makedirs(OUT, exist_ok=True)
KART = os.environ.get('XK', os.path.join(os.path.dirname(ROOT), 'xhiro-kart'))
GAME = os.path.join(KART, 'dist', 'index.html')
src = open(os.path.join(KART, 'src', 'scripts', '04-game.js'), encoding='utf-8').read()
pm = re.search(r'const portraitMarks=\{(.*?)\};', src, re.S).group(1)
PM = {k: [float(x) for x in v.split(',')] for k, v in re.findall(r'(\w+):\[([^\]]*)\]', pm)}
W = 2080; HS = 2.6; PW = 320
JS = r"""
async ([ids, W, HS, PW, PM]) => {
  const D = window.__xkDebug, C = window.__xkCore, A = C.A, R = A.R, sc = A.scene;
  window.__xkPause = true; await new Promise(r => setTimeout(r, 300));
  const all = D.karts, out = {};
  const keep = all.map(k => k.root.visible); const fog = sc.fog, bg = sc.background;
  sc.fog = null; sc.background = null; R.setPixelRatio(1);
  const V3 = A.cam.position.constructor, M4 = A.cam.matrixWorld.constructor;
  const shot = (cam, w, h) => { R.setSize(w, h, false); const r = []; for (const c of [0x000000, 0xffffff]) { R.setClearColor(c, 1); R.render(sc, cam); r.push(R.domElement.toDataURL('image/png')); } return r; };
  for (const id of ids) {
    const i = C.ZB.findIndex(d => d.id === id); if (i < 0) { out[id] = { err: 'no id' }; continue; }
    all.forEach(k => k.root.visible = false);
    const k = all[i]; k.root.visible = true;
    k.root.position.set(0, 300, 0); k.root.rotation.set(0, 0, 0);
    k.anim && k.anim(1, { speed: 0, steer: 0, wheelRot: 0.3 });
    k.root.updateMatrixWorld(true);
    const chain = new Set(); let o = k.root; while (o) { chain.add(o); o = o.parent; }
    const hid = [];
    sc.traverse(o => { if (o === sc || chain.has(o) || o.isLight) return; let p = o.parent, inK = false; while (p) { if (p === k.root) { inK = true; break; } p = p.parent; } if (!inK && o.visible && !(o.children.some(c => c.isLight))) { o.visible = false; hid.push(o); } });
    const CY = 301.75; const cam = A.cam.clone(); cam.position.set(-10, CY, 0); cam.lookAt(0, CY, 0); cam.updateMatrixWorld(true);
    k.lod && k.lod(cam.position);
    k.root.updateMatrixWorld(true);
    // gomme (InstancedMesh visibili)
    const tyres = [], m = new M4(), v = new V3();
    k.root.traverse(o => { if (!o.isInstancedMesh || !o.visible) return; let vis = true, p = o; while (p) { if (!p.visible) vis = false; p = p.parent; } if (!vis) return;
      o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox, rl = Math.max(bb.max.y - bb.min.y, bb.max.z - bb.min.z) / 2;
      for (let j = 0; j < o.count; j++) { o.getMatrixAt(j, m); m.premultiply(o.matrixWorld); v.setFromMatrixPosition(m); const s = new V3().setFromMatrixColumn(m, 1).length();
        if (!tyres.some(t => Math.hypot(t.x - v.x, t.y - v.y, t.z - v.z) < .05)) tyres.push({ x: v.x, y: v.y, z: v.z, r: rl * s }); } });
    // vertici della carrozzeria in coordinate mondo
    const P = []; let minY = 1e9, maxY = -1e9, minZ = 1e9, maxZ = -1e9;
    k.root.traverse(o => { if (!o.isMesh || o.isInstancedMesh) return; let vis = true, p = o; while (p) { if (!p.visible) vis = false; p = p.parent; } if (!vis) return;
      const pos = o.geometry.attributes.position; for (let j = 0; j < pos.count; j++) { v.fromBufferAttribute(pos, j).applyMatrix4(o.matrixWorld); P.push(v.x, v.y, v.z); if (v.y < minY) minY = v.y; if (v.y > maxY) maxY = v.y; if (v.z < minZ) minZ = v.z; if (v.z > maxZ) maxZ = v.z; } });
    const ground = tyres.length ? Math.min(...tyres.map(t => t.y - t.r)) : minY;
    const Hm = k.glb && k.glb.size ? k.glb.size.h : (maxY - ground), mk = PM[id] || [0, .8, .14, .56];
    const fc = k.glb && k.glb.face; const hv = new V3();
    if (fc) hv.set(fc.x, fc.y, fc.z).applyMatrix4(k.glb.obj.matrixWorld); else hv.set(0, ground + mk[1] * Hm, 0);
    const eyeY = hv.y, hw = mk[2] * Hm, cx = hv.x, zc = hv.z;
    let top = eyeY; for (let j = 0; j < P.length; j += 3) { const x = P[j], y = P[j + 1], z = P[j + 2]; if (y > top && Math.abs(x - cx) < hw && Math.abs(z - zc) < 1.1 * hw) top = y; }
    // vista di fianco ortogonale, stessa scala per tutti
    const cy = CY, cz = 0;
    cam.projectionMatrix.makeOrthographic(-HS, HS, HS, -HS, .1, 100); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const side = shot(cam, W, W);
    // ritratto: 3/4 davanti, inquadra testa e spalle
    const cards = Array.from(document.querySelectorAll('#cards .card img')); const por = cards[i] ? cards[i].src : null;
    hid.forEach(o => o.visible = true);
    out[id] = { side, por, tyres, ground, Hm, eyeY, hw, cx, zc, top, minZ, maxZ, maxY, cy, cz, size: k.glb && k.glb.size };
  }
  sc.fog = fog; sc.background = bg; all.forEach((k, j) => k.root.visible = keep[j]);
  return out;
}"""
def matte(k, w):
    K = np.asarray(Image.open(io.BytesIO(base64.b64decode(k.split(',')[1]))).convert('RGB')).astype(float)
    Wt = np.asarray(Image.open(io.BytesIO(base64.b64decode(w.split(',')[1]))).convert('RGB')).astype(float)
    a = np.clip(1 - (Wt - K).mean(axis=2) / 255, 0, 1)
    col = np.where(a[..., None] > .01, K / np.maximum(a[..., None], .01), 0)
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), 'RGBA')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/opt/pw-browsers/chromium'} if os.path.exists('/opt/pw-browsers/chromium') else {}), args=['--no-sandbox', '--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 900, 'height': 600})
        pg.on('pageerror', lambda e: print('ERR', str(e)[:200]))
        await pg.goto('file://' + GAME + '?unlock&q=alta')
        await pg.wait_for_function('window.__xkDebug && window.__xkCore && window.__xkDebug.karts && window.__xkDebug.karts.length', timeout=400000)
        ids = sys.argv[1].split(',') if len(sys.argv) > 1 else await pg.evaluate('window.__xkCore.ZB.map(d=>d.id)')
        res = await pg.evaluate(JS, [ids, W, HS, PW, PM])
        await b.close()
    ppu = W / (2 * HS)
    def px(z, y, cz, cy): return ((z - cz) * ppu + W / 2, -(y - cy) * ppu + W / 2)
    for id, r in res.items():
        if 'err' in r: print(id, r['err']); continue
        im = matte(*r['side']); im.save(OUT + id + '.png')
        if r['por']: Image.open(io.BytesIO(base64.b64decode(r['por'].split(',')[1]))).save(OUT + id + '-kpor.png')
        cz, cy = r['cz'], r['cy']
        near = [t for t in r['tyres'] if t['x'] < 0]
        wh = sorted([[*px(t['z'], t['y'], cz, cy), t['r'] * ppu] for t in near])
        hx, hy = px(r['zc'], r['eyeY'] + .15 * r['hw'], cz, cy)
        meta = dict(id=id, ppu=ppu, wh=wh, hd=[hx, hy, 1.1 * r['hw'] * ppu], eye=px(r['zc'], r['eyeY'], cz, cy)[1], top=px(r['zc'], r['top'], cz, cy)[1],
                    hw=r['hw'] * ppu, ground=px(0, r['ground'], cz, cy)[1], Hm=r['Hm'], ntyres=len(r['tyres']), size=r['size'])
        json.dump(meta, open(OUT + id + '.json', 'w'))
        print(id, 'tyres', len(r['tyres']), 'near', len(near), 'H', round(r['Hm'], 3), 'head', [round(x) for x in meta['hd']], 'bbox', im.getbbox())
asyncio.run(main())
