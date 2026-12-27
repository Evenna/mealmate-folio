import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = r"""() => {
  const R=e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom),Math.round(r.width)];};
  const o={};
  const s3=document.getElementById('p3');
  const fd=s3.querySelectorAll('.fstep .fd')[0];
  o.fd={r:R(fd),txt:fd.textContent,fs:getComputedStyle(fd).fontSize,ls:getComputedStyle(fd).lineHeight,ff:getComputedStyle(fd).fontFamily};
  o.fdKids=[...fd.childNodes].map(n=>({type:n.nodeType,t:(n.textContent||'').slice(0,20),r:n.nodeType===1?R(n):null}));
  const b=fd.querySelector('b');
  o.b={r:R(b),txt:b.textContent};
  const rg=document.createRange(); rg.selectNodeContents(fd);
  o.fdLines=[...rg.getClientRects()].map(r=>[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]);
  o.tx=R(s3.querySelector('.fstep .tx'));
  o.fstep=R(s3.querySelector('.fstep'));
  o.fstepCols=getComputedStyle(s3.querySelector('.fstep')).gridTemplateColumns;
  o.flowrow=R(s3.querySelector('.flowrow'));
  o.flowrowCols=getComputedStyle(s3.querySelector('.flowrow')).gridTemplateColumns;
  // P4 note
  const s4=document.getElementById('p4');
  const note=s4.querySelector('.dimrow .note');
  o.note={txt:note.textContent,html:note.innerHTML,r:R(note),fs:getComputedStyle(note).fontSize,ta:getComputedStyle(note).textAlign};
  o.noteB=[...note.querySelectorAll('b')].map(e=>({t:e.textContent,r:R(e)}));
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
