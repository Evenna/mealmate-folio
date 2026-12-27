"""为每个场景图 figure 计算取景并烘焙进 index.html。

规则：主体包围盒必须完整落在框内（不裁主体），在此前提下尽量放大；
框的底色取该图暗部边缘色，使图小于框时接缝不可见。
无脚本交付，所以结果以 inline style 写死。

用法：python3 fit.py   （改完布局后重跑）
"""
import os, re
import numpy as np
from PIL import Image

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/root/.cache/ms-playwright')
from playwright.sync_api import sync_playwright

HTML = '/root/hermes-hd/index.html'
URL = 'file://' + HTML
PAD = 6           # 主体四周最小留白 px
MAXZOOM = 2.2     # 相对 cover 的最大放大倍数
IW, IH = 1536, 1024

# 主体包围盒（相对比例 x0,x1,y0,y1），实看素材后人工核定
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

# 每张图的暗部底色（取四角 40px 均值），用作 figure 背景，接缝不可见
BG = {}
for n in BBOX:
    a = np.array(Image.open(f'/root/hermes-hd/assets/{n}.png').convert('RGB')).astype(float)
    h, w, _ = a.shape
    c = np.concatenate([a[:40, :40].reshape(-1, 3), a[:40, -40:].reshape(-1, 3),
                        a[-40:, :40].reshape(-1, 3), a[-40:, -40:].reshape(-1, 3)])
    BG[n] = '#%02X%02X%02X' % tuple(int(v) for v in np.median(c, axis=0))

MEASURE = """
() => {
  const out = {};
  document.querySelectorAll('figure.scene[data-k]').forEach(f => {
    const r = f.getBoundingClientRect();
    out[f.dataset.k] = [Math.round(r.width), Math.round(r.height)];
  });
  return out;
}
"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome')
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(900)
    BOX = pg.evaluate(MEASURE)
    b.close()

RULES = {}
for key, (cw, ch) in sorted(BOX.items()):
    name = key.split('@')[0]
    x0, x1, y0, y1 = BBOX[name]
    bw, bh = max(x1 - x0, .02) * IW, max(y1 - y0, .02) * IH
    s_cover = max(cw / IW, ch / IH)
    s_fit = min((cw - 2 * PAD) / bw, (ch - 2 * PAD) / bh)   # 主体完整可见所需缩放
    s = max(min(s_fit, s_cover * MAXZOOM), 0.02)
    W, H = IW * s, IH * s
    cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H
    left = cw / 2 - cx          # 主体居中；允许 left>0（图小于框，露同色底）
    top = ch / 2 - cy
    RULES[key] = dict(W=W, H=H, left=left, top=top, bg=BG[name], box=(cw, ch),
                      zoom=s / s_cover, bars=(round(max(0, cw - W)), round(max(0, ch - H))))
    print(f'{key:8s} box={cw}x{ch} zoom={s/s_cover:.2f} img={W:.0f}x{H:.0f} '
          f'bars={RULES[key]["bars"]} bg={BG[name]}')

s = open(HTML, encoding='utf-8').read()
for key, r in RULES.items():
    style = (f'position:absolute;left:{r["left"]:.1f}px;top:{r["top"]:.1f}px;'
             f'width:{r["W"]:.1f}px;height:{r["H"]:.1f}px;object-fit:fill')
    fpat = re.compile(r'(<figure class="scene" data-k="' + re.escape(key) + r'"[^>]*>)(<img src="assets/\w+\.png"[^>]*?)(/?>)')
    def rep(m, style=style, bg=r['bg']):
        tag = re.sub(r'\s*style="[^"]*"', '', m.group(2))
        # 场景图是透明底素材，合成在统一的浅底上；不逐图烘焙底色
        return f'<figure class="scene" data-k="{key}">' + tag + f' style="{style}"' + m.group(3)
    s, n = fpat.subn(rep, s, count=1)
    assert n == 1, key
open(HTML, 'w', encoding='utf-8').write(s)
print('baked', len(RULES))
