#!/usr/bin/env python3
"""Materiale per Instagram fatto con il gioco vero (promo/, ignorata da git):
  profilo.png 1080x1080, post-1..6 1080x1350, storia.png 1080x1920, reel-1-via.mp4 e reel-2-citta.mp4 1080x1920.
Le schermate e i video sono ripresi da dist/index.html con Playwright; i testi usano i caratteri e i colori del gioco.
Uso: python3 tools/build.py && python3 tools/promo.py   (serve ffmpeg per i reel)"""
import asyncio, os, subprocess, shutil, sys, time
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from web import FONTS, logo_css, icon_html, uri, A, INK, SUN, RED, ROOT
OUT = os.path.join(ROOT, 'promo'); TMP = os.path.join(OUT, '_tmp'); os.makedirs(TMP, exist_ok=True)
GAME = 'file://' + os.path.join(ROOT, 'dist', 'index.html')
URL = 'endribasha.com/giochi/xhiromali'
PIL = [('skenderbeu', 'Skënderbeu'), ('teuta', 'Teuta'), ('genti', 'Genti'), ('alipasha', 'Ali Pashë'), ('kulshedra', 'Kuçedra'), ('zana', 'Zana'),
       ('babatomor', 'Baba Tomor'), ('drangue', 'Drangue'), ('tereza', 'Nënë Tereza'), ('kostandini', 'Kostandini'), ('qemali', 'Ismail Qemali'), ('boletini', 'Isa Boletini'),
       ('shote', 'Shote Galica'), ('nora', 'Nora e Kelmendit'), ('mamica', 'Mamica'), ('jovanbregu', 'Jovan Bregu'), ('ollga', 'Teto Ollga'), ('bukura', 'E Bukura e Dheut')]
CSS = FONTS + logo_css(7) + f"""body{{margin:0;overflow:hidden;position:relative;background:#F6F1E7;font-family:FR;font-weight:700}}
.T{{font-family:LG;color:{SUN};-webkit-text-stroke:13px {INK};paint-order:stroke fill;text-shadow:0 9px 0 {RED},0 16px 0 {INK};line-height:.9}}
.S{{color:#fff;-webkit-text-stroke:8px {INK};paint-order:stroke fill;line-height:1.15}}
.pill{{position:absolute;font-family:LG;background:{SUN};border:6px solid {INK};border-radius:60px;box-shadow:0 8px 0 {INK};padding:16px 36px 8px;color:{INK};white-space:nowrap}}
.ab{{position:absolute}} .img{{position:absolute;background-size:cover;background-position:center;border:7px solid {INK};border-radius:28px;box-shadow:0 10px 0 {INK}}}"""
def html(body, w, h, bg='#F6F1E7'):
    return f'<html><head><style>{CSS}body{{width:{w}px;height:{h}px;background:{bg}}}</style></head><body>{body}</body></html>'
def logo(x, y, scale=1):
    return f'<div class="logo ab" style="left:{x}px;top:{y}px;transform:rotate(-4deg) scale({scale});transform-origin:left top"><span class="l1">XHIRO</span><span class="l2">MALI</span></div>'

async def shot(b, q, wait, name, w=1600, h=900, js=None, ui=False):
    """schermata di gioco senza pulsanti (rivali non trasparenti)"""
    pg = await b.new_page(viewport={'width': w, 'height': h})
    await pg.goto(f'{GAME}?{q}'); await pg.wait_for_function('window.__game && __game.state==="play"', timeout=60000)
    await pg.evaluate('(()=>{const d=drawCar;drawCar=function(c){if(c!==car)ctx.globalAlpha=1;d(c)};tagOf=function(){}})()')
    if js: await pg.evaluate(js)
    await pg.wait_for_timeout(int(wait * 1000))
    if not ui: await pg.add_style_tag(content='*{visibility:hidden!important}#c{visibility:visible!important}'); await pg.wait_for_timeout(80)
    p = os.path.join(TMP, name + '.png'); await pg.screenshot(path=p); await pg.close(); return uri(p, 'image/png')

async def render(b, body, w, h, out, bg='#F6F1E7'):
    pg = await b.new_page(viewport={'width': w, 'height': h}); await pg.set_content(html(body, w, h, bg)); await pg.wait_for_timeout(500)
    await pg.screenshot(path=os.path.join(OUT, out)); await pg.close()

async def record(b, q, start_js, secs, name, keys=()):
    """video di gioco 1280x720 (senza audio): parte da quando il gioco è pronto, dura secs"""
    ctx = await b.new_context(viewport={'width': 1280, 'height': 720}, record_video_dir=TMP, record_video_size={'width': 1280, 'height': 720})
    pg = await ctx.new_page(); t0 = time.time()
    await pg.goto(f'{GAME}?{q}'); await pg.wait_for_function('window.__game && (__game.state==="play"||__game.state==="count")', timeout=60000)
    await pg.evaluate('(()=>{const d=drawCar;drawCar=function(c){if(c!==car)ctx.globalAlpha=1;d(c)}})()')
    if start_js: await pg.evaluate(start_js)
    for k in keys: await pg.keyboard.down(k)
    off = time.time() - t0; await pg.wait_for_timeout(int(secs * 1000))
    v = await pg.video.path(); await ctx.close()
    out = os.path.join(TMP, name + '.webm'); shutil.move(v, out); return out, off

def reel(clips, top, bottom, out):
    """clips = [(webm, inizio_s, durata_s, png_titolo)]: gioco al centro (1080x608), titoli sopra, logo e indirizzo sotto"""
    parts = []
    for i, (v, ss, d, tpng) in enumerate(clips):
        o = os.path.join(TMP, f'{out}-{i}.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{ss:.2f}', '-t', f'{d:.2f}', '-i', v, '-i', tpng or top, '-i', bottom,
            '-filter_complex', '[0:v]scale=1080:608:flags=lanczos,setsar=1,fps=30[g];color=c=0x1A1A1A:s=1080x1920:r=30[bg];[bg][g]overlay=0:656:shortest=1[a];[a][1:v]overlay=0:0[b];[b][2:v]overlay=0:1264',
            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-an', o], check=True)
        parts.append(o)
    lst = os.path.join(TMP, out + '.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', os.path.join(OUT, out)], check=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--allow-file-access-from-files'])
        # foto profilo: l'icona del gioco, con il contenuto dentro il cerchio di Instagram
        pg = await b.new_page(viewport={'width': 1080, 'height': 1080}); await pg.set_content(icon_html(1080, .86)); await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(OUT, 'profilo.png')); await pg.close()
        race = await shot(b, 'go=race&w=1&r=0&pilot=skenderbeu&bot&seed=7', 1.5, 'gara')
        snow = await shot(b, 'go=adv&w=3&pilot=bukura&bot&seed=3', 4.5, 'neve')
        air = await shot(b, 'go=adv&w=0&pilot=genti&seed=5', .9, 'aria', js='setTimeout(()=>__game.kick(-640,-1.6),500)')
        # 1 lancio
        await render(b, f"""<div class="img" style="left:0;top:0;width:1080px;height:1350px;border:0;border-radius:0;box-shadow:none;background-image:url({race});background-size:auto 1350px;background-position:28% 0"></div>
          <div class="ab" style="inset:0;background:linear-gradient(rgba(14,24,52,.35),rgba(14,24,52,0) 35%,rgba(14,24,52,0) 60%,rgba(14,24,52,.6))"></div>
          {logo(250, 70)}<div class="ab S" style="left:60px;right:60px;top:470px;text-align:center;font-size:52px">Eroi d'Albania, a tutto gas<br>su per i monti</div>
          <div class="ab S" style="left:60px;right:60px;bottom:200px;text-align:center;font-size:46px">Gratis, nel browser · Luaj falas</div>
          <div class="pill" style="left:50%;transform:translateX(-50%);bottom:70px;font-size:40px">{URL}</div>""", 1080, 1350, 'post-1-lancio.png')
        # 2 piloti
        cells = ''.join(f'<div style="width:300px;text-align:center"><img src="{uri(A("piloti", pid + "-por.webp"), "image/webp")}" style="width:168px;height:168px;border-radius:50%;border:7px solid {INK};box-shadow:0 7px 0 {INK};background:#fff"><div style="font-size:27px;color:{INK};margin-top:10px;line-height:1.05">{nm}</div></div>' for pid, nm in PIL)
        await render(b, f"""<div class="ab T" style="left:0;right:0;top:44px;text-align:center;font-size:120px">18 PILOTI</div>
          <div class="ab" style="left:0;right:0;top:190px;text-align:center;font-size:40px;color:{INK}">eroi e mostri d'Albania, gli stessi di Xhiro Kart</div>
          <div class="ab" style="left:45px;right:45px;top:262px;display:flex;flex-wrap:wrap;row-gap:26px;justify-content:center">{cells}</div>
          <div class="pill" style="left:50%;transform:translateX(-50%);bottom:44px;font-size:42px">Kë zgjedh ti? · Chi scegli?</div>""", 1080, 1350, 'post-2-piloti.png', '#FFE9A8')
        # 3 città
        cities = [('theth', 'Theth'), ('berat', 'Berat'), ('ksamil', 'Ksamil'), ('shkoder', 'Shkodër'), ('gjirokaster', 'Gjirokastër'), ('prizren', 'Prizren')]
        tiles = ''.join(f'<div class="img" style="position:relative;width:470px;height:300px;background-image:url({uri(A("sfondi", c + ".webp"), "image/webp")});background-size:auto 360px;background-position:center 0"><div class="S" style="position:absolute;left:18px;bottom:8px;font-size:44px;font-family:LG">{n}</div></div>' for c, n in cities)
        await render(b, f"""<div class="ab T" style="left:0;right:0;top:44px;text-align:center;font-size:120px">14 CITTÀ</div>
          <div class="ab" style="left:0;right:0;top:190px;text-align:center;font-size:40px;color:{INK}">dall'Albania al Kosovo, dipinte a mano</div>
          <div class="ab" style="left:55px;right:55px;top:270px;display:grid;grid-template-columns:470px 470px;gap:30px 30px">{tiles}</div>
          <div class="ab" style="left:0;right:0;bottom:52px;text-align:center;font-size:40px;color:{INK}">e altre 8, con notte, pioggia, nebbia e tempesta</div>""", 1080, 1350, 'post-3-citta.png')
        # 4 come si gioca
        await render(b, f"""<div class="ab T" style="left:0;right:0;top:44px;text-align:center;font-size:112px">COME SI GIOCA</div>
          <div class="img" style="left:50px;top:200px;width:966px;height:544px;background-image:url({air})"></div>
          <div class="pill" style="left:60px;top:800px;font-size:54px;background:#5DD39E">GAS</div><div class="ab" style="left:300px;top:806px;font-size:40px;color:{INK};line-height:1.2">avanti, e in aria<br>il muso si alza</div>
          <div class="pill" style="left:60px;top:960px;font-size:54px;background:{RED};color:#fff">FRENO</div><div class="ab" style="left:350px;top:966px;font-size:40px;color:{INK};line-height:1.2">frena, e in aria<br>il muso si abbassa</div>
          <div class="ab" style="left:60px;right:60px;top:1130px;font-size:44px;color:{INK};text-align:center;line-height:1.2">Atterra sulle ruote, non sulla testa!<br>Telefono in orizzontale o tastiera.</div>""", 1080, 1350, 'post-4-come-si-gioca.png', '#CFEFFF')
        # 5 coppe a 4 piloti
        await render(b, f"""<div class="img" style="left:0;top:0;width:1080px;height:1350px;border:0;border-radius:0;box-shadow:none;background-image:url({race});background-size:auto 1350px;background-position:30% 0"></div>
          <div class="ab" style="inset:0;background:linear-gradient(rgba(14,24,52,.5),rgba(14,24,52,0) 40%,rgba(14,24,52,0) 62%,rgba(14,24,52,.65))"></div>
          <div class="ab T" style="left:0;right:0;top:60px;text-align:center;font-size:118px">COPPE<br>A 4 PILOTI</div>
          <div class="ab S" style="left:60px;right:60px;bottom:150px;text-align:center;font-size:50px">Arriva primo in tutte e 3 le gare<br>e la coppa della città è tua</div>
          <div class="ab S" style="left:60px;right:60px;bottom:60px;text-align:center;font-size:40px">Niente poteri: solo gas, freno ed equilibrio</div>""", 1080, 1350, 'post-5-coppe.png')
        # 6 piste sfida
        bn, ps = uri(A('sfondi', 'beratnata.webp'), 'image/webp'), uri(A('sfondi', 'pogradecstuhi.webp'), 'image/webp')
        await render(b, f"""<div class="ab" style="left:0;top:0;width:1080px;height:675px;background:url({bn}) 30% 0/auto 800px"></div>
          <div class="ab" style="left:0;top:675px;width:1080px;height:675px;background:url({ps}) 55% 0/auto 800px"></div>
          <div class="ab" style="left:0;right:0;top:663px;height:24px;background:{INK}"></div>
          <div class="ab T" style="left:0;right:0;top:250px;text-align:center;font-size:112px">PISTE SFIDA</div>
          <div class="ab S" style="left:50px;top:560px;font-size:48px">Berat a mezzanotte</div>
          <div class="ab S" style="right:50px;bottom:60px;font-size:48px">Pogradec nella burrasca</div>""", 1080, 1350, 'post-6-piste-sfida.png')
        # storia
        await render(b, f"""<div class="ab" style="inset:0;background:linear-gradient({SUN},#ffb347)"></div>
          <div class="ab T" style="left:0;right:0;top:150px;text-align:center;font-size:120px">NUOVO<br>GIOCO!</div>
          {logo(250, 470)}
          <div class="img" style="left:40px;top:860px;width:986px;height:555px;background-image:url({race})"></div>
          <div class="ab" style="left:60px;right:60px;top:1480px;text-align:center;font-size:52px;color:{INK}">Gratis, nel browser<br>Tocca il link qui sotto</div>
          <div class="pill" style="left:50%;transform:translateX(-50%);top:1680px;font-size:40px;background:#fff">{URL}</div>""", 1080, 1920, 'storia.png')
        # titoli dei reel (fasce sopra e sotto il gioco)
        async def band(name, body, h):
            pg = await b.new_page(viewport={'width': 1080, 'height': h})
            await pg.set_content(f'<html><head><style>{CSS}body{{width:1080px;height:{h}px;background:transparent}}</style></head><body>{body}</body></html>')
            await pg.wait_for_timeout(300); pth = os.path.join(TMP, name + '.png'); await pg.screenshot(path=pth, omit_background=True); await pg.close(); return pth
        def top(t1, t2): return f'<div class="ab T" style="left:0;right:0;top:250px;text-align:center;font-size:104px">{t1}</div><div class="ab S" style="left:0;right:0;top:400px;text-align:center;font-size:50px">{t2}</div>'
        bottom = await band('basso', f'{logo(290, 70, .82)}<div class="pill" style="left:50%;transform:translateX(-50%);top:420px;font-size:38px">{URL}</div>', 656)
        # reel 1: al via, gas premuto durante il conto alla rovescia (sgommata), poi la partenza
        v, off = await record(b, 'go=race&w=1&r=0&pilot=skenderbeu&bot&seed=7', None, 9.5, 'via')
        t1 = await band('t-via', top('3… 2… 1…', 'tieni premuto il gas al via'), 656)
        t2 = await band('t-nisu', top('NISU!', '4 piloti, una sola coppa'), 656)
        reel([(v, off + .3, 3.6, t1), (v, off + 3.9, 5.2, t2)], None, bottom, 'reel-1-via.mp4')
        # reel 2: le città (pilota automatico)
        clips = []
        for w, nm, sub, pid in [(0, 'THETH', 'le Alpi albanesi', 'genti'), (3, 'SHKODËR', 'neve e lago ghiacciato', 'bukura'), (2, 'KSAMIL', 'sabbia e mare', 'kulshedra'),
                                (12, 'BERAT', 'a mezzanotte', 'teuta'), (13, 'POGRADEC', 'nella burrasca', 'drangue')]:
            v, off = await record(b, f'go=adv&w={w}&pilot={pid}&bot&seed=4', None, 5.2, f'c{w}')
            clips.append((v, off + 1.6, 2.8, await band(f't{w}', top(nm, sub), 656)))
        reel(clips, None, bottom, 'reel-2-citta.mp4')
        await b.close()
    shutil.rmtree(TMP)
    print('promo/:', ', '.join(sorted(os.listdir(OUT))))
asyncio.run(main())
