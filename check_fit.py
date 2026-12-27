"""检查每个场景图 figure：主体包围盒是否完整落在可见框内（不裁主体），以及是否露底边。

用法：python3 check_fit.py
"""
import os, re, json
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/root/.cache/ms-playwright')
from playwright.sync_api import sync_playwright
IW, IH = 1536, 1024
BBOX = {
    'M01': (0.05, 1.00, 0.15, 0.91),
    'M02': (0.14, 0.78, 0.02, 0.95),
    'M03': (0.23, 0.82, 0.09, 0.91),
    'M04': (0.25, 0.72, 0.13, 0.87),
    'M05': (0.18, 0.76, 0.04, 0.98),
    'M06': (0.02, 0.98, 0.09, 0.98),
    'M07': (0.02, 0.98, 0.13, 0.96),
    'M08': (0.04, 0.94, 0.13, 0.98),
    'M09': (0.02, 0.98, 0.06, 0.96),
}

JS = """
() => {
  const out = {};
  document.querySelectorAll('figure.scene[data-k]').forEach(f => {
    const fr = f.getBoundingClientRect();
    const im = f.querySelector('img');
    const ir = im.getBoundingClientRect();
    out[f.dataset.k] = {
      box: [Math.round(fr.width), Math.round(fr.height)],
      img: [Math.round(ir.width), Math.round(ir.height)],
      off: [Math.round(ir.left - fr.left), Math.round(ir.top - fr.top)],
      bg: getComputedStyle(f).backgroundColor,
    };
  });
  return out;
}
"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto('file:///root/hermes-hd/index.html', wait_until='load')
    pg.wait_for_timeout(900)
    D = pg.evaluate(JS)
    b.close()

bad = 0
for k in sorted(D):
    d = D[k]
    cw, ch = d['box']
    W, H = d['img']
    ox, oy = d['off']                       # img 左上在 figure 坐标中的位置
    x0, x1, y0, y1 = BBOX[k.split('@')[0]]
    # 主体包围盒在 figure 坐标系中的范围
    fx0, fx1 = ox + x0 * W, ox + x1 * W
    fy0, fy1 = oy + y0 * H, oy + y1 * H
    cut = dict(left=round(max(0, 0 - fx0), 1), right=round(max(0, fx1 - cw), 1),
               top=round(max(0, 0 - fy0), 1), bottom=round(max(0, fy1 - ch), 1))
    bars = (round(max(0, cw - W)), round(max(0, ch - H)))
    flag = 'CUT' if any(v > 0.5 for v in cut.values()) else 'ok'
    if flag == 'CUT':
        bad += 1
    print(f'{k:8s} box={cw}x{ch} img={W}x{H} off=({ox},{oy}) {flag:4s} cut={cut} bars={bars} bg={d["bg"]}')
print('figures with subject cut:', bad)
