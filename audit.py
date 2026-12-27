import asyncio, json, os, pathlib, sys
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/root/.cache/ms-playwright')
from playwright.async_api import async_playwright
JS = r"""() => {
  const res={overflow:[],overlap:[],orphan:[],pad:[],tiny:[]};
  const secs=[...document.querySelectorAll('section.page')];
  for(const sec of secs){
    const sr=sec.getBoundingClientRect();
    // 1) 容器内容溢出
    sec.querySelectorAll('*').forEach(e=>{
      const dy=e.scrollHeight-e.clientHeight, dx=e.scrollWidth-e.clientWidth;
      if(e.clientHeight>0 && dy>2) res.overflow.push({p:sec.id,cls:String(e.className).slice(0,30),t:e.textContent.trim().slice(0,20),dy,ch:e.clientHeight});
      if(e.clientWidth>0 && dx>2) res.overflow.push({p:sec.id,cls:String(e.className).slice(0,30),t:e.textContent.trim().slice(0,20),dx,cw:e.clientWidth});
    });
    // 2) 文本叶子
    const leaves=[];
    sec.querySelectorAll('*').forEach(e=>{
      if(e.children.length) return;
      const t=(e.textContent||'').trim(); if(!t) return;
      const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) return;
      if(r.bottom<sr.top||r.top>sr.bottom) return;
      const fs=parseFloat(getComputedStyle(e).fontSize);
      leaves.push({e,r,t:t.slice(0,22),cls:String(e.className).slice(0,24),fs});
      if(fs<16) res.tiny.push({p:sec.id,cls:String(e.className).slice(0,24),t:t.slice(0,20),fs});
      // 3) 孤行：按行取 rect
      try{
        const rg=document.createRange(); rg.selectNodeContents(e);
        const rects=[...rg.getClientRects()].filter(x=>x.width>1&&x.height>1);
        if(rects.length>1){
          const lines=[];
          rects.forEach(x=>{
            const L=lines.find(l=>Math.abs(l.top-x.top)<4);
            if(L){L.left=Math.min(L.left,x.left);L.right=Math.max(L.right,x.right);} else lines.push({top:x.top,left:x.left,right:x.right});
          });
          lines.sort((a,b)=>a.top-b.top);
          const last=lines[lines.length-1], prev=lines[lines.length-2];
          const lw=last.right-last.left, pw=prev.right-prev.left;
          if(lw<fs*2.6 && pw>fs*5) res.orphan.push({p:sec.id,cls:String(e.className).slice(0,24),t:t.slice(0,26),lastW:Math.round(lw),fs,lines:lines.length});
        }
      }catch(err){}
      // 4) 内边距：叶子右/下缘越过父内容框
      const par=e.parentElement; if(par){
        const cs=getComputedStyle(par);
        const pr=par.getBoundingClientRect();
        const cr=pr.right-parseFloat(cs.paddingRight)-parseFloat(cs.borderRightWidth);
        const cb=pr.bottom-parseFloat(cs.paddingBottom)-parseFloat(cs.borderBottomWidth);
        const overR=r.right-cr, overB=r.bottom-cb;
        if(overR>2.5) res.pad.push({p:sec.id,side:'R',cls:String(e.className).slice(0,24),par:String(par.className).slice(0,20),t:t.slice(0,20),over:Math.round(overR)});
        if(overB>2.5) res.pad.push({p:sec.id,side:'B',cls:String(e.className).slice(0,24),par:String(par.className).slice(0,20),t:t.slice(0,20),over:Math.round(overB)});
      }
    });
    for(let i=0;i<leaves.length;i++)for(let j=i+1;j<leaves.length;j++){
      const a=leaves[i].r,b=leaves[j].r;
      if(a.left>=b.right-1||b.left>=a.right-1||a.top>=b.bottom-1||b.top>=a.bottom-1) continue;
      const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left);
      const oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
      if(ox>3&&oy>3) res.overlap.push({p:sec.id,a:leaves[i].t,ac:leaves[i].cls,b:leaves[j].t,bc:leaves[j].cls,ox:Math.round(ox),oy:Math.round(oy)});
    }
  }
  return res;
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
        pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file://'+str(pathlib.Path('index.html').resolve()))
        await pg.wait_for_timeout(900)
        r=await pg.evaluate(JS)
        for k in ['overflow','overlap','orphan','pad','tiny']:
            print(f'── {k} ({len(r[k])})')
            for x in r[k]: print('  ', json.dumps(x,ensure_ascii=False))
        await b.close()
asyncio.run(main())
