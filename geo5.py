import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = r"""() => {
  const R=e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom),Math.round(r.width),Math.round(r.height)];};
  const o={};
  const s4=document.getElementById('p4');
  o.p4bot=R(s4.querySelector('.p4bot'));
  o.chartwrap=R(s4.querySelector('.chartwrap'));
  o.chartbox=R(s4.querySelector('.chartbox'));
  o.formula=R(s4.querySelector('.formula'));
  o.svg=R(s4.querySelector('.chartbox svg'));
  o.readout=R(s4.querySelector('.readout'));
  o.ros=[...s4.querySelectorAll('.ro')].map(R);
  o.p4side=R(s4.querySelector('.p4side'));
  o.sub4=R(s4.querySelector('.sub'));
  o.evbox=[...s4.querySelectorAll('.evbox')].map(e=>({t:e.textContent.trim().slice(0,20),r:R(e)}));
  o.panel1=R(s4.querySelectorAll('.p4top > *')[0]);
  o.ev=R(s4.querySelector('.ev'));
  const s2=document.getElementById('p2');
  o.routes=[...s2.querySelectorAll('.route')].map(e=>({r:R(e),figs:R(e.querySelector('.figs')),res:R(e.querySelector('.res'))}));
  o.step=R(s2.querySelector('.step'));
  o.nodes=[...s2.querySelectorAll('.node')].map(R);
  o.review=R(s2.querySelector('.review'));
  o.rvs=[...s2.querySelectorAll('.rv')].map(R);
  o.body2=R(s2.querySelector('.body'));
  return o;
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
        pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file://'+str(pathlib.Path('index.html').resolve()))
        await pg.wait_for_timeout(800)
        print(json.dumps(await pg.evaluate(JS),ensure_ascii=False))
        await b.close()
asyncio.run(main())
