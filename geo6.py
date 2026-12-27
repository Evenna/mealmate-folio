import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = r"""() => {
  const R=e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)];};
  const o={};
  const s4=document.getElementById('p4');
  const note=s4.querySelector('.dimrow .note');
  o.noteR=R(note);
  o.noteKids=[...note.children].map(e=>({tag:e.tagName,t:e.textContent.trim().slice(0,14),r:R(e)}));
  // 每行 rect
  const rg=document.createRange(); rg.selectNodeContents(note);
  o.noteLines=[...rg.getClientRects()].map(r=>[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]);
  o.dimrow=R(s4.querySelector('.dimrow'));
  o.thumb=R(s4.querySelector('.dimrow .thumb'));
  // dn 溢出
  o.dns=[...s4.querySelectorAll('.dim .dn')].map(e=>({t:e.textContent.trim(),r:R(e),sw:e.scrollWidth,cw:e.clientWidth}));
  o.dimCols=getComputedStyle(s4.querySelector('.dim')).gridTemplateColumns;
  // P3 sync
  const s3=document.getElementById('p3');
  const sy=s3.querySelector('.sync');
  o.sync=R(sy); o.syncPad=getComputedStyle(sy).padding; o.syncGap=getComputedStyle(sy).gap;
  o.k=R(sy.querySelector('.k'));
  o.syncrow=R(sy.querySelector('.syncrow'));
  o.syncrowSH=sy.querySelector('.syncrow').scrollHeight;
  o.sides=[...sy.querySelectorAll('.side')].map(e=>({r:R(e),sh:e.scrollHeight,ch:e.clientHeight}));
  o.mid=R(sy.querySelector('.syncrow > div:nth-child(2)'));
  o.syncNote=R(sy.querySelector('.note'));
  o.zone=[...s3.querySelectorAll('.zcol')].map(z=>({t:z.querySelector('.zn').textContent.trim().slice(0,8),box:R(z),sh:z.scrollHeight,ch:z.clientHeight,thumb:R(z.querySelector('.thumb')),zn:R(z.querySelector('.zn')),ztxt:R(z.querySelector('.ztxt'))}));
  o.zcols=R(s3.querySelector('.zcols'));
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
