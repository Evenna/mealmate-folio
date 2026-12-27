"""Describe each candidate asset image with the profile's vision model.

Usage: python3 describe_assets.py
Writes /root/hermes-hd/asset_notes.md (one section per image).
"""
import base64, io, glob, os, yaml, requests
from PIL import Image

c = yaml.safe_load(open('/root/.hermes/profiles/yiwen/config.yaml'))['model']
BASE, KEY, MODEL = c['base_url'].rstrip('/'), c['api_key'], c.get('default') or c.get('model')

PROMPT = (
    "这是一张设计作品集候选素材图（项目：饭咪 MealMate，一个毛绒餐桌陪伴设备 + 手机 App，"
    "面向独自吃饭的年轻人）。请客观描述这张图，用中文，按下面几点：\n"
    "1. 画面主体是什么（设备/人物/场景/手机界面/图表），有几台设备、几个人；\n"
    "2. 场景在哪里（家里餐桌/厨房/超市/户外/餐厅/办公室），环境细节；\n"
    "3. 构图：主体在画面哪个位置，背景是否大面积留白或纯色，背景颜色；\n"
    "4. 如果是手机 App 截图：有没有手机外框，屏幕显示的是哪个页面（首页/社区/社交/个人中心/"
    "饮食日记/报告/拍照喂食预览/通话/偶遇匹配等），界面上能看到哪些文字、标题、数字、图表；\n"
    "5. 画面里出现的任何文字请尽量原样抄写；\n"
    "6. 图片是否有透明背景（主体抠出来悬浮在透明底上）。\n"
    "不要评价好坏，只描述事实。200 字以内。"
)


def enc(p):
    im = Image.open(p)
    has_alpha = im.mode in ('RGBA', 'LA') and im.getchannel('A').getextrema()[0] < 250
    im = im.convert('RGB')
    im.thumbnail((1400, 1400))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=88)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode(), has_alpha


out = ['# assets 素材实看记录\n']
for p in sorted(glob.glob('/root/hermes-hd/assets/*.png')):
    name = os.path.basename(p)
    url, has_alpha = enc(p)
    r = requests.post(f'{BASE}/chat/completions', headers={'Authorization': f'Bearer {KEY}'},
                      json={'model': MODEL, 'max_tokens': 1200,
                            'messages': [{'role': 'user', 'content': [
                                {'type': 'text', 'text': PROMPT},
                                {'type': 'image_url', 'image_url': {'url': url}}]}]}, timeout=300)
    try:
        t = r.json()['choices'][0]['message']['content']
        t = t if isinstance(t, str) else ''.join(x.get('text', '') for x in t)
    except Exception as e:
        t = f'[FAILED] {r.status_code} {r.text[:300]} {e}'
    sz = Image.open(p).size
    print('===', name, sz, 'alpha' if has_alpha else 'opaque', flush=True)
    print(t, flush=True)
    out.append(f'\n## {name}  ({sz[0]}×{sz[1]}, {"含透明通道" if has_alpha else "不透明"})\n\n{t}\n')

open('/root/hermes-hd/asset_notes.md', 'w').write('\n'.join(out))
print('\nWROTE /root/hermes-hd/asset_notes.md')
