import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = """() => {
  const R=e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)];};
  const o={};
  const s=document.getElementById('p1');
  o.body=R(s.querySelector('.body'));
  o.needs=R(s.querySelector('.needs'));
  o.need=[...s.querySelectorAll('.need')].map(e=>({r:R(e),d:R(e.querySelector('.d')),src:R(e.querySelector('.src'))}));
  o.p1imgs=R(s.querySelector('.p1imgs'));
  o.p1caps=[...s.querySelectorAll('.p1cap')].map(e=>({r:R(e),fig:R(e.querySelector('figure')),img:R(e.querySelector('img'))}));
  o.datas=R(s.querySelector('.datas'));
  o.dcards=[...s.querySelectorAll('.datas > *')].map(e=>({cls:e.className,r:R(e),sh:e.scrollHeight,ch:e.clientHeight}));
  o.datatxt=[...s.querySelectorAll('.datas .p,.datas .note')].map(e=>({t:e.textContent.trim().slice(0,14),r:R(e)}));
  return o;
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
        pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file://'+str(pathlib.Path('index.html').resolve()))
        await pg.wait_for_timeout(800)
        print(json.dumps(await pg.evaluate(JS),ensure_ascii=False,indent=1))
        await b.close()
asyncio.run(main())
