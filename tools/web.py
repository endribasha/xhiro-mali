#!/usr/bin/env python3
"""File che accompagnano il gioco sul sito (web/): icone, manifest per installarlo sul telefono e
anteprima per i link condivisi (og.jpg, 1200x630). Disegnati con il logo del gioco, un dipinto delle
città e una schermata vera di gara.
Uso: python3 tools/build.py && python3 tools/web.py   (poi di nuovo tools/build.py, che copia web/ in dist/)"""
import asyncio, base64, json, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, 'web'); os.makedirs(WEB, exist_ok=True)
A = lambda *p: os.path.join(ROOT, 'assets', *p)
def uri(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()
FONTS = (f"@font-face{{font-family:LG;src:url({uri(A('fonts', 'luckiest-400.woff2'), 'font/woff2')})}}"
         f"@font-face{{font-family:FR;font-weight:700;src:url({uri(A('fonts', 'fredoka-700.woff2'), 'font/woff2')})}}")
INK, SUN, RED = '#1A1A1A', '#FFC93C', '#E41E20'

def logo_css(u):
    """il logo del titolo (vedi .logo in src/index.html), con u = unità in px"""
    return (f".logo{{display:flex;flex-direction:column;align-items:center;transform:rotate(-4deg);font-family:LG;line-height:.82}}"
            f".l1{{font-size:{u*21}px;color:{SUN};-webkit-text-stroke:{u*2.2}px {INK};paint-order:stroke fill;text-shadow:0 {u*2}px 0 {RED},0 {u*3.4}px 0 {INK}}}"
            f".l2{{font-size:{u*16.5}px;color:{RED};-webkit-text-stroke:{u*2}px {INK};paint-order:stroke fill;text-shadow:0 {u*2.4}px 0 {INK};margin-left:{u*16}px}}")

def icon_html(S, safe=1.0):
    """icona quadrata: i monti di Theth, il logo e il kart di Skënderbeu che sale"""
    u = S / 100 * safe
    return f"""<html><head><style>{FONTS}{logo_css(u)}
    body{{margin:0;width:{S}px;height:{S}px;overflow:hidden;background:#3a6fb0;position:relative}}
    .bg{{position:absolute;inset:0;background:url({uri(A('sfondi', 'theth.webp'), 'image/webp')}) 38% 0/auto 128% no-repeat}}
    .sh{{position:absolute;inset:0;background:linear-gradient(rgba(10,16,40,0) 45%,rgba(10,16,40,.45))}}
    .hill{{position:absolute;left:-10%;right:-10%;bottom:-{S*.32}px;height:{S*.62}px;border-radius:50% 50% 0 0;background:#86c94e;border-top:{u*2.6}px solid {INK};transform:rotate(-8deg)}}
    .logo{{position:absolute;left:0;right:0;top:{S*(.5-.36*safe)}px}}
    .kart{{position:absolute;width:{S*.42*safe}px;left:{S*(.5+.02*safe)}px;top:{S*(.5+.12*safe)}px;transform:rotate(-12deg)}}
    </style></head><body><div class="bg"></div><div class="sh"></div><div class="hill"></div>
    <div class="logo"><span class="l1">XHIRO</span><span class="l2">MALI</span></div>
    <img class="kart" src="{uri(A('piloti', 'skenderbeu.webp'), 'image/webp')}"></body></html>"""

def og_html(shot):
    """anteprima dei link: schermata di gara, logo e indirizzo"""
    u = 6.2
    return f"""<html><head><style>{FONTS}{logo_css(u)}
    body{{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;background:{INK}}}
    .bg{{position:absolute;inset:0;background:url({shot}) center/cover}}
    .fade{{position:absolute;inset:0;background:linear-gradient(270deg,rgba(14,24,52,.55),rgba(14,24,52,.1) 50%,rgba(14,24,52,0))}}
    .logo{{position:absolute;right:52px;top:30px}}
    .tag{{position:absolute;right:56px;top:300px;font-family:FR;font-weight:700;font-size:37px;line-height:1.14;color:#fff;-webkit-text-stroke:7px {INK};paint-order:stroke fill;width:560px;text-align:right}}
    .url{{position:absolute;right:56px;bottom:38px;font-family:LG;font-size:29px;color:{INK};background:{SUN};border:5px solid {INK};border-radius:40px;padding:10px 26px 4px;box-shadow:0 6px 0 {INK}}}
    </style></head><body><div class="bg"></div><div class="fade"></div>
    <div class="logo"><span class="l1">XHIRO</span><span class="l2">MALI</span></div>
    <div class="tag">Eroi d'Albania,<br>a tutto gas su per i monti.<br>Gratis, nel browser.</div>
    <div class="url">endribasha.com/giochi/xhiromali</div></body></html>"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/opt/pw-browsers/chromium'} if os.path.exists('/opt/pw-browsers/chromium') else {}), args=['--allow-file-access-from-files'])
        # schermata di gara per l'anteprima: Berat, quattro piloti appena partiti (rivali non trasparenti), senza pulsanti
        pg = await b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
        await pg.goto('file://' + os.path.join(ROOT, 'dist', 'index.html') + '?go=race&w=1&r=0&pilot=skenderbeu&bot&seed=7')
        await pg.wait_for_function('window.__game && __game.state==="play"', timeout=60000)
        await pg.evaluate('(()=>{const d=drawCar;drawCar=function(c){if(c!==car)ctx.globalAlpha=1;d(c)};tagOf=function(){}})()')
        await pg.wait_for_timeout(1500)
        await pg.add_style_tag(content='*{visibility:hidden!important}#c{visibility:visible!important}')
        await pg.wait_for_timeout(100)
        shot = os.path.join(WEB, '_gara.png'); await pg.screenshot(path=shot); await pg.close()
        jobs = [('icon-192.png', 192, 1.0), ('icon-512.png', 512, 1.0), ('icon-maskable-512.png', 512, .78), ('apple-touch-icon.png', 180, 1.0)]
        for name, S, safe in jobs:
            pg = await b.new_page(viewport={'width': S, 'height': S}, device_scale_factor=1)
            await pg.set_content(icon_html(S, safe)); await pg.wait_for_timeout(400)
            await pg.screenshot(path=os.path.join(WEB, name)); await pg.close()
        pg = await b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
        await pg.set_content(og_html(uri(shot, 'image/png'))); await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(WEB, 'og.jpg'), type='jpeg', quality=86); await pg.close()
        os.remove(shot)
        await b.close()
    man = {"name": "Xhiro Mali", "short_name": "Xhiro Mali",
           "description": "Guida in salita con gli eroi e i mostri albanesi di Xhiro Kart: avventura senza fine e coppe a quattro piloti nelle città dell'Albania e del Kosovo.",
           "id": "./", "start_url": "./", "scope": "./", "lang": "it", "display": "fullscreen", "display_override": ["fullscreen", "standalone"],
           "orientation": "landscape", "background_color": "#1A1A1A", "theme_color": "#1A1A1A",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                     {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                     {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
    json.dump(man, open(os.path.join(WEB, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
    print('web/:', ', '.join(sorted(os.listdir(WEB))))
if __name__ == '__main__':
    asyncio.run(main())
