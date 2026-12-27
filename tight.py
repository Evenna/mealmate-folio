import asyncio, json, os, pathlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = """() => {
  const out=[];
  document.querySelectorAll('section.page').forEach(sec=>{
    const sels=['.card','.panel','.zones','.sync','.flow','.p4side .cap','.route','.node','.ro','.chartbox','.need','.sysleft .cap'];
    sels.forEach(sel=>sec.querySelectorAll(sel).forEach(c=>{
      const cr=c.getBoundingClientRect();
      const cs=getComputedStyle(c);
      const pb=parseFloat(cs.paddingBottom);
      let last=null;
      [...c.children].forEach(ch=>{const r=ch.getBoundingClientRect(); if(r.height>0&&(!last||r.bottom>last.bottom)) last=r;});
      if(!last) return;
      const gap=cr.bottom-pb-last.bottom;
      if(gap<10) out.push({p:sec.id,sel:sel,txt:(c.textContent||'').trim().slice(0,26),gap:Math.round(gap*10)/10,pb:pb});
    }));
  });
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
        pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file://'+str(pathlib.Path('index.html').resolve()))
        await pg.wait_for_timeout(800)
        d=await pg.evaluate(JS)
        for x in d: print(json.dumps(x,ensure_ascii=False))
        print('total',len(d))
        await b.close()
asyncio.run(main())
