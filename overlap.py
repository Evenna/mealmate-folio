import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = """() => {
  const out=[];
  document.querySelectorAll('section.page').forEach(sec=>{
    const leaves=[];
    sec.querySelectorAll('*').forEach(e=>{
      if(e.children.length) return;
      const t=e.textContent; if(!t||!t.trim()) return;
      const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) return;
      if(r.bottom<sec.getBoundingClientRect().top||r.top>sec.getBoundingClientRect().bottom) return;
      leaves.push({e,r,t:t.trim().slice(0,18),cls:e.className&&e.className.baseVal===undefined?String(e.className):(e.className.baseVal||'')});
    });
    for(let i=0;i<leaves.length;i++)for(let j=i+1;j<leaves.length;j++){
      const a=leaves[i].r,b=leaves[j].r;
      if(a.left>=b.right-1||b.left>=a.right-1||a.top>=b.bottom-1||b.top>=a.bottom-1) continue;
      const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left);
      const oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
      if(ox>3&&oy>3) out.push({p:sec.id,a:leaves[i].t,ac:leaves[i].cls,b:leaves[j].t,bc:leaves[j].cls,ox:Math.round(ox),oy:Math.round(oy)});
    }
  });
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
        pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file://'+str(pathlib.Path('index.html').resolve()))
        await pg.wait_for_timeout(800)
        for x in await pg.evaluate(JS): print(json.dumps(x,ensure_ascii=False))
        await b.close()
asyncio.run(main())
