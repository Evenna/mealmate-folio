import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
        pg = await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file://'+str(pathlib.Path('index.html').resolve()))
        r = await pg.evaluate("""() => {
          const map={};
          document.querySelectorAll('section.page *').forEach(e=>{
            if(!e.textContent.trim()) return;
            if(e.children.length && [...e.children].some(c=>c.textContent.trim())) return;
            const cs=getComputedStyle(e); const fs=Math.round(parseFloat(cs.fontSize));
            const key=fs+'|'+(e.className||e.tagName)+'|'+e.closest('section').id;
            map[key]=(map[key]||0)+1;
          });
          return Object.entries(map).sort((a,b)=>parseFloat(a[0])-parseFloat(b[0])).map(([k,v])=>k+' x'+v);
        }""")
        for l in r: print(l)
        await b.close()
asyncio.run(main())
