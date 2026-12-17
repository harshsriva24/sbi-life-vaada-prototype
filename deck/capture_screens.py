# Captures phone-frame screenshots of the live prototype for the deck (transparent corners, 2x).
# Run:  python3 -m http.server 8766 --bind 127.0.0.1 --directory ../prototype   (in another terminal), then  python3 capture_screens.py
import asyncio, pathlib
from playwright.async_api import async_playwright
URL = "http://127.0.0.1:8766/index.html"
OUT = pathlib.Path(__file__).parent / "assets"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        pg = await b.new_page(viewport={"width":1300,"height":1000}, device_scale_factor=2)
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.add_style_tag(content="html,body{background:transparent!important} #screen{scroll-behavior:auto!important} .hw{display:none!important} #toast{display:none!important}")
        async def shot(name, js=None, wait=500, scroll=None):
            if js: await pg.evaluate(js)
            await pg.wait_for_timeout(wait)
            if scroll is not None:
                await pg.evaluate(f"document.getElementById('screen').scrollTop={scroll}"); await pg.wait_for_timeout(250)
            await pg.locator("#phone").screenshot(path=str(OUT/f"{name}.png"), omit_background=True)
            print(name)
        await shot("login_today", "document.querySelector('.vcard').style.display='none'")
        await shot("login_vaada", "document.querySelector('.vcard').style.display=''")
        await pg.evaluate("S.logged=true; go('promises',true)")
        await shot("map_top", None, 400)
        await shot("map_sum", None, 100, 760)
        await pg.evaluate("S.mapSeen=true; go('start',true)"); await shot("start", None, 400)
        await pg.evaluate("go('check',true)"); await shot("check", None, 400, 300)
        await pg.evaluate("ensurePolicy(); go('grows',true)"); await shot("grows", None, 400)
        await pg.evaluate("ACT.ff()"); await pg.wait_for_timeout(500); await pg.evaluate("ACT.ffgo()"); await shot("stepup", None, 600)
        await pg.evaluate("ACT.stepconfirm()"); await pg.wait_for_timeout(300); await pg.evaluate("closeSheet()")
        await pg.evaluate("go('family',true)"); await shot("family", None, 500, 330)
        await pg.evaluate("ACT.nomview()"); await shot("maaview", None, 600); await pg.evaluate("closeSheet()")
        await pg.evaluate("go('privacy',true)"); await shot("privacy", None, 400)
        await pg.evaluate("S.lang='hi'; go('home',true)"); await shot("home_hi", None, 500)
        await pg.evaluate("S.lang='en'; go('home',true)"); await shot("home_en", None, 500)
        await b.close()
asyncio.run(main())
