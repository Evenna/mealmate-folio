import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = """() => {
  const R=e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)];};
  const o={};
  const s4=document.getElementById('p4');
  o.p4top=R(s4.querySelector('.p4top'));
  o.panels=[...s4.querySelectorAll('.p4top > *')].map(e=>({cls:e.className,pt:e.querySelector('.pt')?e.querySelector('.pt').textContent.trim().slice(0,12):'',r:R(e),sh:e.scrollHeight,ch:e.clientHeight}));
  const dim=s4.querySelectorAll('.p4top > *')[1];
  o.dimrow=R(dim.querySelector('.dimrow'));
  o.dimnote=R(dim.querySelector('.dimrow .note'));
  o.dims=R(dim.querySelector('.dims'));
  o.dimlast=R([...dim.querySelectorAll('.dim')].pop());
  const g=s4.querySelector('.grid16');
  o.grid16=R(g);
  o.cell11=R(s4.querySelector('.cell.hi'));
  o.g16note=R(g.parentElement.querySelector('.note'));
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
