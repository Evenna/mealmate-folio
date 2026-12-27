import base64, io, yaml, requests, sys
from PIL import Image
c = yaml.safe_load(open('/root/.hermes/profiles/yiwen/config.yaml'))['model']
BASE, KEY, MODEL = c['base_url'].rstrip('/'), c['api_key'], c.get('default') or c.get('model')
PROMPT = ("这是设计作品集（项目：饭咪 MealMate）的一页成稿渲染图，1920×1080。请只报事实问题，不要夸奖：\n"
 "1. 有没有文字/图片被裁切、重叠、压住、溢出容器边框；\n"
 "2. 有没有孤字孤词（某一行只剩一两个字）、标题换行难看；\n"
 "3. 有没有大片不自然的空白或某个卡片明显空着；\n"
 "4. 页面贴边太近（内容距页面边缘 <20px）的地方；\n"
 "5. 字号过小（渲染后视觉上明显难读）的文字；\n"
 "6. 排版是否对齐整齐。\n"
 "逐条列出，注明大致位置（哪个区域）。没有问题就写「无」。")
for p in sys.argv[1:]:
    im = Image.open(p).convert('RGB'); im.thumbnail((1920,1920))
    b = io.BytesIO(); im.save(b,'JPEG',quality=90)
    r = requests.post(f'{BASE}/chat/completions', headers={'Authorization':f'Bearer {KEY}'},
        json={'model':MODEL,'max_tokens':1500,'messages':[{'role':'user','content':[
            {'type':'text','text':PROMPT},
            {'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()}}]}]}, timeout=300)
    print('='*20, p, '='*20)
    print(r.json()['choices'][0]['message']['content'])
