import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = """() => {
  const R=e=>{const r=e.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),Math.round(r.top)];};
  const o={};
  const sec=document.getElementById('p3');
  o.flow=sec.querySelector('.flow').getBoundingClientRect().height;
  o.flowrow=R(sec.querySelector('.flowrow'));
  o.fsteps=[...sec.querySelectorAll('.fstep')].map(f=>({box:R(f),ph:R(f.querySelector('.ph')),tx:R(f.querySelector('.tx'))}));
  o.zones=R(sec.querySelector('.zones'));
  o.zcols=[...sec.querySelectorAll('.zcol')].map(z=>({box:R(z),thumb:R(z.querySelector('.thumb')),ztxt:R(z.querySelector('.ztxt'))}));
  o.sync=R(sec.querySelector('.sync'));
  o.sides=[...sec.querySelectorAll('.side')].map(s=>({box:R(s),ul:R(s.querySelector('ul'))}));
  return o;
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
        pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file://'+str(pathlib.Path('index.html').resolve()))
        await pg.wait_for_timeout(700)
        print(json.dumps(await pg.evaluate(JS),ensure_ascii=False,indent=1))
        await b.close()
asyncio.run(main())
