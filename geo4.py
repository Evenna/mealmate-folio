import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = r"""() => {
  const R=e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)];};
  const o={};
  // ── P3 sync 内部结构 ──
  const s3=document.getElementById('p3');
  const sy=s3.querySelector('.sync');
  o.syncKids=[...sy.children].map(e=>({cls:e.className,t:e.textContent.trim().slice(0,16),r:R(e)}));
  o.syncrow=R(sy.querySelector('.syncrow'));
  o.sideLi=[...sy.querySelectorAll('.side li')].map(e=>({t:e.textContent.trim().slice(0,12),r:R(e)}));
  o.noteTxt=[...sy.querySelectorAll('.note, .note b')].map(e=>({t:e.textContent.trim().slice(0,20),r:R(e)}));
  // ── P3 flow 第四列右缘 ──
  o.fstepTx=[...s3.querySelectorAll('.fstep .tx > *')].map(e=>({cls:e.className,t:e.textContent.trim().slice(0,16),r:R(e)}));
  o.flow=R(s3.querySelector('.flow'));
  // ── P4 dims 标签 ──
  const s4=document.getElementById('p4');
  o.dims=[...s4.querySelectorAll('.dim')].map(d=>({dn:d.querySelector('.dn').textContent.trim(),dnR:R(d.querySelector('.dn')),spans:[...d.querySelectorAll('.dl span')].map(e=>({t:e.textContent.trim(),r:R(e)})),tk:R(d.querySelector('.tk'))}));
  o.ex=[...s4.querySelectorAll('*')].filter(e=>e.children.length===0&&e.textContent.trim()==='示例').map(e=>({cls:String(e.className),r:R(e),par:e.parentElement.className}));
  // ── P1 datas 溢出 ──
  const s1=document.getElementById('p1');
  o.datas=R(s1.querySelector('.datas'));
  o.dcards=[...s1.querySelectorAll('.datas > *')].map(e=>({cls:e.className,r:R(e)}));
  o.body1=R(s1.querySelector('.body'));
  o.foot1=R(s1.querySelector('.foot'));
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
