import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = """() => {
  const R=e=>{const r=e.getBoundingClientRect();return {l:Math.round(r.left),r:Math.round(r.right),t:Math.round(r.top),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)};};
  const o={};
  const s3=document.getElementById('p3');
  const sy=s3.querySelector('.sync');
  o.sync=R(sy); o.syncPad=getComputedStyle(sy).padding;
  o.sides=[...sy.querySelectorAll('.side')].map(R);
  o.note=R(sy.querySelector('.note'));
  o.zones=R(s3.querySelector('.zones'));
  o.zcols=[...s3.querySelectorAll('.zcol')].map(z=>({box:R(z),ztxt:R(z.querySelector('.ztxt')),zf:R(z.querySelector('.zf'))}));
  const s4=document.getElementById('p4');
  o.g16=R(s4.querySelector('.grid16'));
  o.g16cells=[...s4.querySelectorAll('.grid16 > *')].map(e=>({c:e.className,t:e.textContent.trim().slice(0,14),r:R(e)}));
  o.dims=[...s4.querySelectorAll('.dimrow')].map(R);
  const all=[...document.querySelectorAll('.ch,.rh,.cd,.no')].slice(0,10).map(e=>({c:e.className,t:e.textContent.trim().slice(0,12),r:R(e)}));
  o.sample=all;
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
