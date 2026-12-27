"""Render /root/hermes-hd/index.html, check overflow + collapse, export PDF + page PNGs.

Usage: python3 render_check.py [--pdf]
"""
import sys, json, os
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/root/.cache/ms-playwright')
from playwright.sync_api import sync_playwright

URL = 'file:///root/hermes-hd/index.html'
OUT = '/root/hermes-hd/_render'
os.makedirs(OUT, exist_ok=True)

CHECK_JS = """
() => {
  const out = [];
  document.querySelectorAll('section.page').forEach((p, i) => {
    const pr = p.getBoundingClientRect();
    let low = 0, right = 0, over = [], tiny = [];
    p.querySelectorAll('*').forEach(e => {
      const r = e.getBoundingClientRect();
      if (r.height < 2 && r.width < 2) return;
      const cs = getComputedStyle(e);
      if (cs.position === 'absolute' && e.tagName === 'FIGCAPTION') return;
      if (e.tagName === 'svg' || e.closest('svg')) return;
      if (r.bottom > pr.top + 2) low = Math.max(low, r.bottom - pr.top);
      if (r.right > pr.left + 2) right = Math.max(right, r.right - pr.left);
      if (r.bottom > pr.bottom + 1 || r.right > pr.right + 1) {
        over.push(e.tagName + '.' + (e.className.baseVal ?? e.className) + ' b=' + Math.round(r.bottom - pr.bottom) + ' r=' + Math.round(r.right - pr.right));
      }
      // 文本最小字号检查
      if (e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) {
        const fs = parseFloat(cs.fontSize);
        if (fs < 15.5) tiny.push(e.tagName + '.' + (e.className.baseVal ?? e.className) + ' ' + fs + 'px: ' + e.textContent.trim().slice(0, 22));
      }
    });
    // 溢出容器内被裁掉的文字
    const clipped = [];
    p.querySelectorAll('.node,.route,.card,.panel,.ro,.zone,.fstep,.rv,.sync,.sysleft,.p4side,.chartbox,.readout').forEach(e => {
      if (e.scrollHeight > e.clientHeight + 2) clipped.push(e.className + ' +' + (e.scrollHeight - e.clientHeight) + 'px');
      if (e.scrollWidth > e.clientWidth + 2) clipped.push(e.className + ' W+' + (e.scrollWidth - e.clientWidth) + 'px');
    });
    out.push({page: i + 1, h: Math.round(pr.height), w: Math.round(pr.width),
              lowPct: Math.round(low / pr.height * 100), rightPx: Math.round(right),
              overflow: over.slice(0, 8), tiny: [...new Set(tiny)].slice(0, 8), clipped: clipped.slice(0, 10)});
  });
  return out;
}
"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    errs = []
    pg.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    # 图片是否全部加载成功
    imgs = pg.evaluate("() => [...document.images].map(i => [i.getAttribute('src'), i.naturalWidth, i.naturalHeight])")
    bad = [i for i in imgs if i[1] == 0]
    print('images:', len(imgs), 'broken:', bad)
    rep = pg.evaluate(CHECK_JS)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    print('console:', errs[:10])

    for i in range(4):
        el = pg.query_selector_all('section.page')[i]
        el.screenshot(path=f'{OUT}/p{i+1}.png')
    if '--pdf' in sys.argv:
        pg.pdf(path='/root/hermes-hd/饭咪MealMate-四页作品集.pdf', width='1920px', height='1080px',
               print_background=True, margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'},
               prefer_css_page_size=True)
    b.close()
print('done')
