import asyncio, json
from playwright.async_api import async_playwright
import pathlib, os
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
        pg = await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file://'+str(pathlib.Path('index.html').resolve()))
        r = await pg.evaluate("""() => {
          const q = s => document.querySelector(s);
          const box = e => e ? {w:Math.round(e.getBoundingClientRect().width),h:Math.round(e.getBoundingClientRect().height),sh:e.scrollHeight,ch:e.clientHeight,sw:e.scrollWidth,cw:e.clientWidth} : null;
          const out = {zones:box(q('#p3 .zones')), zcols:box(q('#p3 .zcols'))};
          out.cols = [...document.querySelectorAll('#p3 .zcol')].map(e=>{
            const kids=[...e.children].map(k=>({c:k.className,w:Math.round(k.getBoundingClientRect().width),h:Math.round(k.getBoundingClientRect().height),y:Math.round(k.getBoundingClientRect().top-e.getBoundingClientRect().top)}));
            return {box:box(e), kids};
          });
          out.flow = box(q('#p3 .flow'));
          out.fsteps = [...document.querySelectorAll('#p3 .fstep')].map(e=>box(e));
          out.overflowing = [...document.querySelectorAll('#p3 *')].filter(e=>e.scrollHeight-e.clientHeight>1||e.scrollWidth-e.clientWidth>1).map(e=>({c:e.className||e.tagName,sh:e.scrollHeight,ch:e.clientHeight,sw:e.scrollWidth,cw:e.clientWidth})).slice(0,20);
          // 全站溢出
          out.allOverflow = [...document.querySelectorAll('section.page *')].filter(e=>e.scrollHeight-e.clientHeight>1||e.scrollWidth-e.clientWidth>1).map(e=>({p:e.closest('section').id,c:e.className||e.tagName,d:e.scrollHeight-e.clientHeight,w:e.scrollWidth-e.clientWidth})).slice(0,25);
          // 页脚位置
          const B=e=>{const r=e.getBoundingClientRect();return {h:Math.round(r.height),top:Math.round(r.top)};};
          out.layout = {body:B(q('#p3 .body')), sys:B(q('#p3 .sys')), flow:B(q('#p3 .flow')),
            flowhead:B(q('#p3 .flowhead')), flowrow:B(q('#p3 .flowrow')), spec:B(q('#p3 .spec')),
            head:B(q('#p3 .head')), page:B(q('#p3')),
            tx:[...document.querySelectorAll('#p3 .fstep .tx')].map(B),
            flowheadD:q('#p3 .flowhead .d')?B(q('#p3 .flowhead .d')):null,
            specKids:[...document.querySelectorAll('#p3 .spec > *')].map(e=>({c:e.className||e.tagName,w:Math.round(e.getBoundingClientRect().width)}))};
          out.foots = [...document.querySelectorAll('.foot')].map(e=>{const r=e.getBoundingClientRect();return {p:e.closest('section').id,bottom:Math.round(r.bottom),top:Math.round(r.top)};});
          return out;
        }""")
        print(json.dumps(r, ensure_ascii=False, indent=1))
        await b.close()
asyncio.run(main())
