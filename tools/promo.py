#!/usr/bin/env python3
"""Materiale per Instagram fatto con il gioco vero (promo/, ignorata da git):
  profilo.png 1080x1080, post-1..6 1080x1350, storia.png 1080x1920, reel-1-via.mp4 e reel-2-citta.mp4 1080x1920.
Le schermate e i video sono ripresi da dist/index.html con Playwright; i testi usano i caratteri e i colori del gioco.
Uso: python3 tools/build.py && python3 tools/promo.py [post|reel]   (serve ffmpeg per i reel; i video sono ripresi fotogramma per fotogramma, senza la registrazione di Playwright)"""
import asyncio, os, subprocess, shutil, sys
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

# orologio virtuale: requestAnimationFrame, performance.now, setTimeout e animazioni CSS avanzano solo con __adv(ms)
VCLOCK = """(()=>{let VT=0,tid=1;const RQ=[],TQ=[];performance.now=()=>VT;
window.requestAnimationFrame=f=>{RQ.push(f);return RQ.length};window.cancelAnimationFrame=()=>{};
window.setTimeout=(f,d,...a)=>{const id=tid++;TQ.push({id,t:VT+(+d||0),f,a});return id};
window.clearTimeout=id=>{const i=TQ.findIndex(x=>x.id===id);if(i>=0)TQ.splice(i,1)};
window.__adv=ms=>{const end=VT+ms;for(;;){TQ.sort((x,y)=>x.t-y.t);const n=TQ[0];if(!n||n.t>end)break;TQ.shift();VT=Math.max(VT,n.t);if(typeof n.f==='function')n.f(...n.a)}
 VT=end;for(const f of RQ.splice(0))f(VT);
 for(const a of document.getAnimations()){if(a.__v===undefined){a.__v=0;a.pause();a.currentTime=0}else{a.__v+=ms;a.currentTime=a.__v}}}})()"""
FPS = 30

async def record(b, q, secs, name, skip=0.0):
    """fotogrammi di gioco 1280x720 a 30 al secondo, con il tempo del gioco fermo tra uno e l'altro (niente scatti):
    salta skip secondi dall'inizio (gara: dal conto alla rovescia) e ne riprende secs; ritorna la cartella dei JPEG"""
    d = os.path.join(TMP, name); os.makedirs(d, exist_ok=True)
    pg = await b.new_page(viewport={'width': 1280, 'height': 720}); await pg.add_init_script(VCLOCK)
    await pg.goto(f'{GAME}?{q}')
    for _ in range(600):
        if await pg.evaluate('!!(window.__game && (__game.state==="play"||__game.state==="count"))'): break
        await pg.wait_for_timeout(100)
    else: raise RuntimeError('il gioco non parte: ' + q)
    await pg.evaluate('(()=>{const d=drawCar;drawCar=function(c){if(c!==car)ctx.globalAlpha=1;d(c)}})()')
    await pg.add_style_tag(content='*{visibility:hidden!important}#c,#count,#count *{visibility:visible!important}')
    for _ in range(round(skip * FPS)): await pg.evaluate(f'__adv({1000 / FPS})')
    for i in range(round(secs * FPS)):
        await pg.evaluate(f'__adv({1000 / FPS})')
        await pg.screenshot(path=os.path.join(d, f'{i:05d}.jpg'), type='jpeg', quality=94)
    await pg.close(); return d

def reel(clips, top, bottom, out):
    """clips = [(cartella_fotogrammi, inizio_s, durata_s, png_titolo)]: gioco al centro (1080x720, ritagliato dai 1280x720 senza
    ridimensionare), titoli sopra, indirizzo e logo sotto, fuori dalle fasce coperte dall'interfaccia di Instagram"""
    parts = []
    for i, (v, ss, d, tpng) in enumerate(clips):
        o = os.path.join(TMP, f'{out}-{i}.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-start_number', str(round(ss * FPS)), '-i', os.path.join(v, '%05d.jpg'), '-i', tpng or top, '-i', bottom,
            '-filter_complex', '[0:v]crop=1080:720:70:0,setsar=1,fps=30[g];color=c=0x1A1A1A:s=1080x1920:r=30[bg];[bg][g]overlay=0:600:shortest=1[a];[a][1:v]overlay=0:0[b];[b][2:v]overlay=0:1320',
            '-frames:v', str(round(d * FPS)), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-an', o], check=True)
        parts.append(o)
    lst = os.path.join(TMP, out + '.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', os.path.join(OUT, out)], check=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/opt/pw-browsers/chromium'} if os.path.exists('/opt/pw-browsers/chromium') else {}), args=['--allow-file-access-from-files'])
        solo = set(sys.argv[1:])  # 'post' o 'reel' per rifare solo una parte
        if not solo or 'post' in solo:
            # foto profilo: l'icona del gioco, con logo e kart dentro il cerchio di Instagram (.74)
            pg = await b.new_page(viewport={'width': 1080, 'height': 1080}); await pg.set_content(icon_html(1080, .74)); await pg.wait_for_timeout(500)
            await pg.screenshot(path=os.path.join(OUT, 'profilo.png')); await pg.close()
            race = await shot(b, 'go=race&w=1&r=0&pilot=skenderbeu&bot&seed=7', 1.5, 'gara')
            race2 = await shot(b, 'go=race&w=3&r=1&pilot=teuta&bot&seed=2', 1.2, 'gara2')
            snow = await shot(b, 'go=adv&w=3&pilot=bukura&bot&seed=3', 4.5, 'neve')
            air = await shot(b, 'go=adv&w=0&pilot=genti&seed=5', .9, 'aria', js='setTimeout(()=>__game.kick(-640,-1.6),500)')
            # 1 lancio
            await render(b, f"""<div class="img" style="left:0;top:0;width:1080px;height:1350px;border:0;border-radius:0;box-shadow:none;background-image:url({race});background-size:auto 1350px;background-position:8% 0"></div>
              <div class="ab" style="inset:0;background:linear-gradient(rgba(14,24,52,.35),rgba(14,24,52,0) 35%,rgba(14,24,52,0) 60%,rgba(14,24,52,.6))"></div>
              {logo(250, 70)}<div class="ab S" style="left:60px;right:60px;top:470px;text-align:center;font-size:52px">Eroi d'Albania, a tutto gas<br>su per i monti</div>
              <div class="ab S" style="left:60px;right:60px;bottom:200px;text-align:center;font-size:46px">Gratis, nel browser · Luaj falas</div>
              <div class="pill" style="left:50%;transform:translateX(-50%);bottom:70px;font-size:40px">{URL}</div>""", 1080, 1350, 'post-1-lancio.png')
            # 2 piloti
            cells = ''.join(f'<div style="width:170px;text-align:center"><img src="{uri(A("piloti", pid + "-por.webp"), "image/webp")}" style="width:146px;height:146px;border-radius:50%;border:6px solid {INK};box-shadow:0 6px 0 {INK};background:#fff"><div style="font-size:23px;color:{INK};margin-top:10px;line-height:1.05">{nm}</div></div>' for pid, nm in PIL)
            await render(b, f"""<div class="ab T" style="left:0;right:0;top:44px;text-align:center;font-size:120px">18 PILOTI</div>
              <div class="ab" style="left:0;right:0;top:190px;text-align:center;font-size:40px;color:{INK}">eroi e mostri d'Albania, gli stessi di Xhiro Kart</div>
              <div class="ab" style="left:30px;right:30px;top:320px;display:flex;flex-wrap:wrap;row-gap:48px;justify-content:center">{cells}</div>
              <div class="pill" style="left:50%;transform:translateX(-50%);bottom:44px;font-size:42px">Kë zgjedh ti? · Chi scegli?</div>""", 1080, 1350, 'post-2-piloti.png', '#FFE9A8')
            # 3 città
            cities = [('theth', 'Theth'), ('berat', 'Berat'), ('ksamil', 'Ksamil'), ('shkoder', 'Shkodër'), ('gjirokaster', 'Gjirokastër'), ('prizren', 'Prizren')]
            tiles = ''.join(f'<div class="img" style="position:relative;width:470px;height:280px;background-image:url({uri(A("sfondi", c + ".webp"), "image/webp")});background-size:auto 360px;background-position:center 0"><div class="S" style="position:absolute;left:18px;bottom:8px;font-size:44px;font-family:LG">{n}</div></div>' for c, n in cities)
            await render(b, f"""<div class="ab T" style="left:0;right:0;top:44px;text-align:center;font-size:120px">12 CITTÀ</div>
              <div class="ab" style="left:0;right:0;top:190px;text-align:center;font-size:40px;color:{INK}">dalle Alpi albanesi al mare, ognuna è un dipinto</div>
              <div class="ab" style="left:55px;right:55px;top:270px;display:grid;grid-template-columns:470px 470px;gap:30px 30px">{tiles}</div>
              <div class="ab" style="left:0;right:0;bottom:52px;text-align:center;font-size:40px;color:{INK}">e altre 6 con tramonto, notte, nebbia, vento e scirocco</div>""", 1080, 1350, 'post-3-citta.png')
            # 4 come si gioca
            await render(b, f"""<div class="ab T" style="left:0;right:0;top:44px;text-align:center;font-size:112px">COME SI GIOCA</div>
              <div class="img" style="left:50px;top:200px;width:966px;height:544px;background-image:url({air})"></div>
              <div class="pill" style="left:60px;top:800px;font-size:54px;background:#5DD39E">GAS</div><div class="ab" style="left:300px;top:806px;font-size:40px;color:{INK};line-height:1.2">avanti, e in aria<br>il muso si alza</div>
              <div class="pill" style="left:60px;top:960px;font-size:54px;background:{RED};color:#fff">FRENO</div><div class="ab" style="left:350px;top:966px;font-size:40px;color:{INK};line-height:1.2">frena, e in aria<br>il muso si abbassa</div>
              <div class="ab" style="left:60px;right:60px;top:1130px;font-size:44px;color:{INK};text-align:center;line-height:1.2">Atterra sulle ruote, non sulla testa!<br>Telefono in orizzontale o tastiera.</div>""", 1080, 1350, 'post-4-come-si-gioca.png', '#CFEFFF')
            # 5 coppe a 4 piloti
            await render(b, f"""<div class="img" style="left:0;top:0;width:1080px;height:1350px;border:0;border-radius:0;box-shadow:none;background-image:url({race2});background-size:auto 1350px;background-position:30% 0"></div>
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
        if not solo or 'reel' in solo:
            # titoli dei reel (fasce sopra e sotto il gioco)
            async def band(name, body, h):
                pg = await b.new_page(viewport={'width': 1080, 'height': h})
                await pg.set_content(f'<html><head><style>{CSS}body{{width:1080px;height:{h}px;background:transparent}}</style></head><body>{body}</body></html>')
                await pg.wait_for_timeout(300); pth = os.path.join(TMP, name + '.png'); await pg.screenshot(path=pth, omit_background=True); await pg.close(); return pth
            def top(t1, t2): return f'<div class="ab T" style="left:0;right:0;top:300px;text-align:center;font-size:104px">{t1}</div><div class="ab S" style="left:0;right:0;top:445px;text-align:center;font-size:50px">{t2}</div>'
            bottom = await band('basso', f'<div class="pill" style="left:50%;transform:translateX(-50%);top:38px;font-size:40px">{URL}</div>{logo(290, 160, .82)}', 600)
            # reel 1: al via, gas premuto durante il conto alla rovescia (sgommata), poi la partenza
            v = await record(b, 'go=race&w=1&r=0&pilot=skenderbeu&bot&seed=7', 9.0, 'via')
            t1 = await band('t-via', top('3… 2… 1…', 'tieni premuto il gas al via'), 600)
            t2 = await band('t-nisu', top('NISU!', '4 piloti, una sola coppa'), 600)
            reel([(v, .2, 3.05, t1), (v, 3.25, 5.6, t2)], None, bottom, 'reel-1-via.mp4')  # il via è a 3,2 s
            # reel 2: le città (pilota automatico)
            clips = []
            for w, nm, sub, pid in [(0, 'THETH', 'le Alpi albanesi', 'genti'), (3, 'SHKODËR', 'neve e lago ghiacciato', 'bukura'), (2, 'KSAMIL', 'sabbia e mare', 'kulshedra'),
                                    (12, 'BERAT', 'a mezzanotte', 'teuta'), (13, 'POGRADEC', 'nella burrasca', 'drangue')]:
                v = await record(b, f'go=adv&w={w}&pilot={pid}&bot&seed=4', 2.8, f'c{w}', skip=1.6)
                clips.append((v, 0, 2.8, await band(f't{w}', top(nm, sub), 600)))
            reel(clips, None, bottom, 'reel-2-citta.mp4')
        await b.close()
    shutil.rmtree(TMP)
    print('promo/:', ', '.join(sorted(os.listdir(OUT))))
if __name__ == '__main__':
    asyncio.run(main())
