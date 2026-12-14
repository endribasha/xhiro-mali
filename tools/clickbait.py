#!/usr/bin/env python3
"""Video brevi della campagna social (promo/clickbait/, ignorata da git), ripresi dal gioco vero.
1080x1920, 30 fps, senza audio (la musica si sceglie nell'app). Gancio in alto (albanese grande, italiano sotto),
gioco al centro, logo e «link në bio» in basso, fuori dalle fasce coperte dall'interfaccia di Instagram e TikTok.
Uso: python3 tools/build.py && python3 tools/clickbait.py [1 2 3 4 5]   (senza numeri: tutti)
  1 qyteti   La tua città è nel gioco? (12 città in 9 secondi)
  2 rrezohen 3 su 4 si ribaltano qui (la stessa salita, 4 piloti)
  3 dueli    Skënderbeu vs Teuta: chi arriva prima? (arrivo a Berat, fermo immagine prima del traguardo)
  4 gazi     Non premere il gas. Sul serio. (gas tenuto in aria: giro completo e testa a terra)
  5 heronjte Ho fatto un gioco con i nostri eroi (piloti, città, salti)"""
import asyncio, os, subprocess, shutil, sys
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from web import FONTS, uri, A, INK, SUN, RED, ROOT
from promo import VCLOCK, FPS, PIL
OUT = os.path.join(ROOT, 'promo', 'clickbait'); TMP = os.path.join(OUT, '_tmp'); os.makedirs(TMP, exist_ok=True)
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
BADGE = os.path.join(ROOT, 'promo', 'logo', 'xhiro-mali-logo.svg')
GREEN = '#5DD39E'
CSS = FONTS + f"""body{{margin:0;overflow:hidden;position:relative;font-family:FR;font-weight:700}}.ab{{position:absolute}}
.H{{font-family:LG;color:{SUN};-webkit-text-stroke:14px {INK};paint-order:stroke fill;text-shadow:0 10px 0 {INK};line-height:.95;text-align:center}}
.I{{color:#fff;-webkit-text-stroke:9px {INK};paint-order:stroke fill;line-height:1.1;text-align:center}}
.pill{{position:absolute;font-family:LG;background:{SUN};border:6px solid {INK};border-radius:60px;box-shadow:0 8px 0 {INK};padding:16px 36px 8px;color:{INK};white-space:nowrap}}
.tag{{position:absolute;font-family:LG;border:6px solid {INK};border-radius:22px;box-shadow:0 7px 0 {INK};padding:12px 26px 4px;white-space:nowrap}}"""

async def png(b, body, w, h, name, bg='transparent'):
    pg = await b.new_page(viewport={'width': w, 'height': h})
    await pg.set_content(f'<html><head><style>{CSS}body{{width:{w}px;height:{h}px;background:{bg}}}</style></head><body>{body}</body></html>')
    await pg.wait_for_timeout(300); p = os.path.join(TMP, name + '.png'); await pg.screenshot(path=p, omit_background=bg == 'transparent'); await pg.close(); return p

def hook(sq, it, size=118, top=250):
    """gancio: albanese grande, italiano sotto (fascia alta 0-600)"""
    return (f'<div class="ab H" style="left:30px;right:30px;top:{top}px;font-size:{size}px">{sq}</div>'
            f'<div class="ab I" style="left:40px;right:40px;bottom:34px;font-size:50px">{it}</div>')

async def bottom(b):
    """fascia bassa 1520-1920: invito e bollino"""
    return await png(b, f'''<div class="pill" style="left:50%;transform:translateX(-50%);top:34px;font-size:46px">LUAJ FALAS · LINK NË BIO</div>
      <img src="{uri(BADGE, 'image/svg+xml')}" style="position:absolute;left:50%;top:140px;width:170px;height:170px;transform:translateX(-50%) rotate(-6deg)">''', 1080, 400, 'basso')

async def record(b, q, secs, name, skip=0.0, js=None, show='#c', tags=False, probe='[__game.dist,__game.crashed,__game.state]'):
    """fotogrammi di gioco 1080x920 a 30 al secondo con l'orologio virtuale (vedi promo.py); js = codice eseguito a gioco avviato"""
    d = os.path.join(TMP, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    pg = await b.new_page(viewport={'width': 1080, 'height': 920}); await pg.add_init_script(VCLOCK)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(f'{GAME}?{q}&q=1')  # q=1: piena risoluzione (con l'orologio virtuale il gioco crederebbe di andare lento)
    for _ in range(600):
        if await pg.evaluate('!!(window.__game && (__game.state==="play"||__game.state==="count"))'): break
        await pg.wait_for_timeout(100)
    else: raise RuntimeError('il gioco non parte: ' + q)
    await pg.evaluate('(()=>{const d=drawCar;drawCar=function(c){if(c!==car)ctx.globalAlpha=1;d(c)}})()')
    if not tags: await pg.evaluate('tagOf=function(){}')
    if js: await pg.evaluate(js)
    await pg.add_style_tag(content=f'*{{visibility:hidden!important}}{show},{show} *{{visibility:visible!important}}')
    for _ in range(round(skip * FPS)): await pg.evaluate(f'__adv({1000 / FPS})')
    st = []
    for i in range(round(secs * FPS)):
        await pg.evaluate(f'__adv({1000 / FPS})')
        await pg.screenshot(path=os.path.join(d, f'{i:05d}.jpg'), type='jpeg', quality=94)
        st.append(await pg.evaluate(probe))
    await pg.close()
    if errs: print('  errori JS:', errs)
    return d, st

def clip(v, ss, dur, top, bot, out, still=None):
    """un pezzo 1080x1920: fascia alta (0-600), gioco 1080x920 (600-1520), fascia bassa (1520-1920);
    still = immagine 1080x1920 intera al posto del gioco (cartelli)"""
    o = os.path.join(TMP, out + '.mp4'); n = str(round(dur * FPS))
    if still:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(FPS), '-i', still, '-frames:v', n]
    else:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-start_number', str(round(ss * FPS)), '-i', os.path.join(v, '%05d.jpg'), '-i', top, '-i', bot,
               '-filter_complex', '[0:v]setsar=1,fps=30[g];color=c=0x1A1A1A:s=1080x1920:r=30[bg];[bg][g]overlay=0:600:shortest=1[a];[a][1:v]overlay=0:0[b];[b][2:v]overlay=0:1520',
               '-frames:v', n]
    subprocess.run(cmd + ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-r', str(FPS), '-an', o], check=True)
    return o

def join(parts, out):
    lst = os.path.join(TMP, out + '.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', os.path.join(OUT, out)], check=True)
    print('  ->', out, flush=True)

async def card(b, body, name, bg):
    return await png(b, body, 1080, 1920, name, bg)

async def main():
    want = set(sys.argv[1:]) or {'1', '2', '3', '4', '5'}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--allow-file-access-from-files'])
        bot = await bottom(b)
        badge = uri(BADGE, 'image/svg+xml')

        if '1' in want:  # La tua città è nel gioco?
            print('1 qyteti', flush=True)
            cities = [(0, 'THETH', 'genti'), (1, 'BERAT', 'teuta'), (2, 'KSAMIL', 'kulshedra'), (3, 'SHKODËR', 'bukura'), (4, 'DURRËS', 'teuta'), (5, 'TIRANA', 'ollga'),
                      (6, 'GJIROKASTËR', 'alipasha'), (7, 'KRUJË', 'skenderbeu'), (8, 'VLORË', 'qemali'), (9, 'POGRADEC', 'drangue'), (10, 'PRIZREN', 'shote'), (11, 'GUMENICË', 'zana')]
            parts = []
            for k, (w, nm, pid) in enumerate(cities):
                v, _ = await record(b, f'go=adv&w={w}&pilot={pid}&bot&seed=4', .75, f'q{w}', skip=1.6)
                top = await png(b, hook('Qyteti yt është<br>në lojë?', 'La tua città è nel gioco?', 104, 120)
                                + f'<div class="tag" style="left:50%;transform:translateX(-50%) rotate(-3deg);top:345px;font-size:76px;background:#fff;color:{INK}">{nm}</div>'
                                + f'<div class="ab I" style="right:40px;top:40px;font-size:40px">{k + 1}/12</div>', 1080, 600, f'tq{w}')
                parts.append(clip(v, 0, .75, top, bot, f'q{w}'))
            end = await card(b, f'''<div class="ab H" style="left:40px;right:40px;top:380px;font-size:150px">NUK E<br>GJETE?</div>
                <div class="ab I" style="left:40px;right:40px;top:740px;font-size:64px">Non l'hai trovata?</div>
                <div class="ab H" style="left:40px;right:40px;top:930px;font-size:120px;color:#fff">SHKRUAJE<br>👇</div>
                <div class="ab I" style="left:40px;right:40px;top:1240px;font-size:54px">Scrivila nei commenti</div>
                <img src="{badge}" style="position:absolute;left:50%;top:1420px;width:240px;transform:translateX(-50%) rotate(-6deg)">''', 'end1', SUN)
            parts.append(clip(None, 0, 2.2, None, None, 'q-end', still=end))
            join(parts, '1-qyteti-yt.mp4')

        if '2' in want:  # 3 su 4 si ribaltano qui: la stessa salita di Theth, a gas sempre premuto (tre) e con calma (il quarto)
            print('2 rrezohen', flush=True)
            tries = [('drangue', 'Drangue', 1), ('shote', 'Shote Galica', 1), ('zana', 'Zana', 1), ('alipasha', 'Ali Pashë', 0)]
            parts = []
            for k, (pid, nm, gasonly) in enumerate(tries):
                q = f'go=adv&w=0&pilot={pid}&seed=11&sx={SX}&bot' + ('&gasonly' if gasonly else '')
                v, st = await record(b, q, DUR2, f'r{k}', show='#c,#stamp')
                ok = not any(s[1] for s in st)
                print(f'  {nm}: {"in cima" if ok else "ribaltato"} {st[-1]}', flush=True)
                mark = (f'<div class="tag" style="right:40px;top:40px;font-size:64px;background:{GREEN};color:{INK}">✓</div>' if ok else
                        f'<div class="tag" style="right:40px;top:40px;font-size:64px;background:{RED};color:#fff">✗</div>')
                top = await png(b, hook('3 NGA 4<br>RRËZOHEN KËTU', '3 su 4 si ribaltano qui', 112, 150)
                                + f'<div class="tag" style="left:40px;top:40px;font-size:52px;background:#fff;color:{INK}">{k + 1}. {nm}</div>', 1080, 600, f'tr{k}')
                top_done = await png(b, hook('3 NGA 4<br>RRËZOHEN KËTU', '3 su 4 si ribaltano qui', 112, 150)
                                + f'<div class="tag" style="left:40px;top:40px;font-size:52px;background:#fff;color:{INK}">{k + 1}. {nm}</div>' + mark, 1080, 600, f'trd{k}')
                cut = next((i for i, s in enumerate(st) if s[1]), None)
                if ok:  # dal momento in cui arriva ai piedi della salita (52 m) a 4 secondi dopo
                    a = next((i for i, s in enumerate(st) if s[0] >= 52), 0); a = max(0, a - round(.6 * FPS)); endf = min(len(st), a + round(4 * FPS)); markf = endf - round(1 * FPS)
                else:   # gli ultimi 2,4 secondi prima del ribaltamento e 1,6 dopo
                    a = max(0, cut - round(2.4 * FPS)); endf = min(len(st), cut + round(1.6 * FPS)); markf = cut
                parts.append(clip(v, a / FPS, (markf - a) / FPS, top, bot, f'r{k}a'))
                parts.append(clip(v, markf / FPS, (endf - markf) / FPS, top_done, bot, f'r{k}b'))
            end = await card(b, f'''<div class="ab H" style="left:40px;right:40px;top:420px;font-size:190px">TI?</div>
                <div class="ab I" style="left:40px;right:40px;top:690px;font-size:60px">E tu?</div>
                <div class="ab I" style="left:60px;right:60px;top:860px;font-size:56px">Mbaje gazin në tokë,<br>lëshoje në ajër</div>
                <div class="ab I" style="left:60px;right:60px;top:1030px;font-size:44px;-webkit-text-stroke:7px {INK}">gas a terra, mollalo in aria</div>
                <div class="pill" style="left:50%;transform:translateX(-50%);top:1230px;font-size:46px">LUAJ FALAS · LINK NË BIO</div>
                <img src="{badge}" style="position:absolute;left:50%;top:1380px;width:240px;transform:translateX(-50%) rotate(-6deg)">''', 'end2', '#CFEFFF')
            parts.append(clip(None, 0, 2.0, None, None, 'r-end', still=end))
            join(parts, '2-3-nga-4-rrezohen.mp4')

        if '3' in want:  # Skënderbeu vs Teuta: gara 1 di Berat dall'85%, solo loro due; fermo immagine prima del traguardo, poi l'arrivo
            print('3 dueli', flush=True)
            js = "rivalsNext['1-0']=['teuta','genti','zana'];startRace(1,0);cpus=cpus.slice(0,1);__game.tp(.85,0);__game.tp(.85,1)"
            v, st = await record(b, 'go=race&w=1&r=0&pilot=skenderbeu&bot&seed=3', 15.0, 'd', js=js, show='#c,#count', tags=True,
                                 probe='[__game.dists(),raceInfo.fin.map(c=>c.pid),T.len/PXM-7.5]')
            fin = st[-1][1]; print('  arrivo:', fin, flush=True)
            L = st[0][2]
            freeze = next(i for i, s in enumerate(st) if max(s[0]) >= L - 14)  # il primo a 14 m dal traguardo
            done = next(i for i, s in enumerate(st) if len(s[1]) >= 2)
            a = round(2.0 * FPS)  # dal «2» del conto alla rovescia
            win = {'teuta': 'TEUTA', 'skenderbeu': 'SKËNDERBEU'}[fin[0]]
            por = lambda pid: uri(A('piloti', pid + '-por.webp'), 'image/webp')
            vs = lambda sz, y: (f'<img src="{por("skenderbeu")}" style="position:absolute;left:70px;top:{y}px;width:{sz}px;height:{sz}px;border-radius:50%;border:9px solid {INK};background:#fff;transform:rotate(-5deg)">'
                                f'<img src="{por("teuta")}" style="position:absolute;right:70px;top:{y}px;width:{sz}px;height:{sz}px;border-radius:50%;border:9px solid {INK};background:#fff;transform:rotate(5deg)">')
            t0 = await png(b, vs(250, 60) + f'<div class="ab H" style="left:0;right:0;top:120px;font-size:120px">VS</div>'
                           + '<div class="ab H" style="left:20px;right:20px;top:345px;font-size:84px">SKËNDERBEU · TEUTA</div>'
                           + '<div class="ab I" style="left:40px;right:40px;bottom:30px;font-size:50px">Chi arriva prima?</div>', 1080, 600, 'td0')
            tq = await png(b, hook('KUSH FITON?', 'Chi vince? Scrivilo prima di guardare 👇', 150, 200), 1080, 600, 'tdq')
            tw = await png(b, hook(f'FITOI {win}!', f'Ha vinto {win.title()}. Avevi indovinato?', 124, 230), 1080, 600, 'tdw')
            # fermo immagine: lo stesso fotogramma ripetuto 1,6 s con la scritta grande sopra il gioco
            fr = os.path.join(v, f'{freeze:05d}.jpg'); fz = os.path.join(TMP, 'freeze'); os.makedirs(fz, exist_ok=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', fr, '-vf', 'eq=brightness=-0.12:saturation=0.7', os.path.join(fz, 'f.jpg')], check=True)
            for i in range(round(1.6 * FPS)): shutil.copy(os.path.join(fz, 'f.jpg'), os.path.join(fz, f'{i:05d}.jpg'))
            first = next(i for i, s in enumerate(st) if len(s[1]) >= 1)  # dall'arrivo del primo: la scritta del vincitore
            parts = [clip(v, a / FPS, (freeze - a) / FPS, t0, bot, 'd1'), clip(fz, 0, 1.6, tq, bot, 'd2'),
                     clip(v, freeze / FPS, (first - freeze) / FPS, tq, bot, 'd3')]
            parts.append(clip(v, first / FPS, (min(len(st), done + round(1.8 * FPS)) - first) / FPS, tw, bot, 'd4'))
            end = await card(b, vs(330, 330) + f'''<div class="ab H" style="left:0;right:0;top:430px;font-size:150px">VS</div>
                <div class="ab H" style="left:40px;right:40px;top:760px;font-size:96px">KUSH ËSHTË<br>MË I FORTË?</div>
                <div class="ab I" style="left:40px;right:40px;top:1010px;font-size:54px">Chi è più forte? Scrivi il tuo eroe 👇</div>
                <div class="pill" style="left:50%;transform:translateX(-50%);top:1180px;font-size:46px">LUAJ FALAS · LINK NË BIO</div>
                <img src="{badge}" style="position:absolute;left:50%;top:1330px;width:240px;transform:translateX(-50%) rotate(-6deg)">''', 'end3', '#FFE9A8')
            parts.append(clip(None, 0, 2.2, None, None, 'd-end', still=end))
            join(parts, '3-skenderbeu-vs-teuta.mp4')

        if '4' in want:  # Non premere il gas. Sul serio.
            print('4 gazi', flush=True)
            v, st = await record(b, Q4, DUR4, 'g', show='#c,#stamp')
            cut = next((i for i, s in enumerate(st) if s[1]), None); print('  ribaltamento al fotogramma', cut, flush=True)
            t1 = await png(b, hook('MOS E SHTYP<br>GAZIN.', 'Non premere il gas.', 124, 170), 1080, 600, 'tg1')
            t2 = await png(b, hook('SERIOZISHT.', 'Sul serio.', 150, 260), 1080, 600, 'tg2')
            a = max(1, cut - round(1.2 * FPS)) if cut else round(DUR4 * FPS / 2)
            parts = [clip(v, 0, a / FPS, t1, bot, 'g1'), clip(v, a / FPS, (len(st) - a) / FPS, t2, bot, 'g2')]
            end = await card(b, f'''<div class="ab H" style="left:40px;right:40px;top:430px;font-size:120px">SA HERË<br>TË KA<br>NDODHUR?</div>
                <div class="ab I" style="left:40px;right:40px;top:860px;font-size:58px">Quante volte ti è successo?</div>
                <div class="ab H" style="left:40px;right:40px;top:1000px;font-size:110px;color:#fff">👇</div>
                <div class="pill" style="left:50%;transform:translateX(-50%);top:1180px;font-size:46px">LUAJ FALAS · LINK NË BIO</div>
                <img src="{badge}" style="position:absolute;left:50%;top:1330px;width:240px;transform:translateX(-50%) rotate(-6deg)">''', 'end4', SUN)
            parts.append(clip(None, 0, 2.0, None, None, 'g-end', still=end))
            join(parts, '4-mos-e-shtyp-gazin.mp4')

        if '5' in want:  # Ho fatto un gioco con i nostri eroi
            print('5 heronjte', flush=True)
            parts = []
            # 1) i 18 piloti, uno ogni 0,13 s
            for k, (pid, nm) in enumerate(PIL):
                c = await card(b, f'''<div class="ab H" style="left:30px;right:30px;top:230px;font-size:104px">BËRA NJË LOJË<br>ME HERONJTË TANË</div>
                    <div class="ab I" style="left:40px;right:40px;top:500px;font-size:50px">Ho fatto un gioco con i nostri eroi</div>
                    <img src="{uri(A('piloti', pid + '-por.webp'), 'image/webp')}" style="position:absolute;left:50%;top:680px;width:560px;height:560px;transform:translateX(-50%) rotate({(-4, 3, -2, 4)[k % 4]}deg);border-radius:50%;border:12px solid {INK};box-shadow:0 14px 0 {INK};background:#fff">
                    <div class="tag" style="left:50%;transform:translateX(-50%) rotate(-3deg);top:1250px;font-size:72px;background:{SUN};color:{INK}">{nm}</div>
                    <div class="ab I" style="right:40px;top:60px;font-size:40px">{k + 1}/18</div>''', f'p{k}', '#FFE9A8')
                parts.append(clip(None, 0, .2 if k else .7, None, None, f'p{k}', still=c))
            # 2) gioco: città, salti, gara
            tH = await png(b, hook('BËRA NJË LOJË<br>ME HERONJTË TANË', 'Ho fatto un gioco con i nostri eroi', 104, 130), 1080, 600, 'th')
            for k, (q, sk, du, cap_sq, cap_it) in enumerate([
                    ('go=adv&w=0&pilot=skenderbeu&bot&seed=4', 1.6, 1.8, '12 QYTETE', '12 città'),
                    ('go=adv&w=2&pilot=kulshedra&bot&seed=4', 1.6, 1.6, 'NGA MALET NË DET', 'dai monti al mare'),
                    ('go=race&w=3&r=1&pilot=teuta&bot&seed=2', 4.2, 2.4, 'GARA ME 4', 'gare a 4 piloti')]):
                v, _ = await record(b, q, du, f'h{k}', skip=sk, show='#c,#count')
                top = await png(b, hook(cap_sq, cap_it, 128, 230), 1080, 600, f'th{k}')
                parts.append(clip(v, 0, du, top, bot, f'h{k}'))
            end = await card(b, f'''<img src="{badge}" style="position:absolute;left:50%;top:330px;width:620px;transform:translateX(-50%) rotate(-6deg)">
                <div class="ab H" style="left:40px;right:40px;top:1020px;font-size:112px">FALAS.<br>PA APLIKACION.</div>
                <div class="ab I" style="left:40px;right:40px;top:1290px;font-size:54px">Gratis. Senza app.</div>
                <div class="pill" style="left:50%;transform:translateX(-50%);top:1420px;font-size:46px">LINK NË BIO</div>''', 'end5', SUN)
            parts.append(clip(None, 0, 2.4, None, None, 'h-end', still=end))
            join(parts, '5-bera-nje-loje.mp4')
        await b.close()
    shutil.rmtree(TMP)
    print('promo/clickbait/:', ', '.join(sorted(os.listdir(OUT))))

# scelte fatte provando il gioco (vedi la cronologia in fondo a CLAUDE.md se cambiano fisica o piste)
SX, DUR2 = 30, 9.0           # video 2: partenza a 30 m su Theth (seed 11): a gas pieno Drangue, Shote e Zana si ribaltano tra 56 e 67 m
Q4, DUR4 = 'go=adv&w=10&pilot=drangue&seed=4&bot&gasonly', 7.5   # video 4: Drangue a Prizren, gas sempre premuto: si ribalta intorno ai 45 m (5 s)
if __name__ == '__main__':
    asyncio.run(main())
