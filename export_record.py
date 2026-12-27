"""Export the full execution record (all sessions of the 饭咪四页作品集 task) to
record/index.html, record/transcript.md and record/transcript.jsonl."""
import sqlite3, json, os, html, datetime

DB = '/root/.hermes/profiles/yiwen/state.db'
OUT = '/root/hermes-hd/record'
SIDS = [
    '20261227_043301_fc7514e6',
    '20261227_054258_6b6d97',
    '20261227_054258_bfac36',
    '20261227_065525_7d1a68',
    '20261227_084952_c8a45e',
    '20261227_085855_7f6ffe',
    '20261227_090415_0aa427',
]
MODEL_LABEL = {'claude-opus-5-6': 'Claude Opus 5.6', 'deepseek-v4.1-flash': 'DeepSeek V4.1 Flash'}
SESS_NOTE = {'20261227_054258_6b6d97': '　·　子任务：用视觉模型逐张描述素材',
             '20261227_090415_0aa427': '　·　收尾：重导 PDF、部署、交付'}
SESS_HEAD = {'20261227_054258_6b6d97': '（子任务：素材描述）'}

os.makedirs(OUT, exist_ok=True)
c = sqlite3.connect(DB)


def fmt(ts):
    return datetime.datetime.fromtimestamp(ts).strftime('%m-%d %H:%M:%S') if ts else ''


def pretty_args(s):
    try:
        o = json.loads(s)
        return json.dumps(o, ensure_ascii=False, indent=1)
    except Exception:
        return s


def pretty_tool_out(s):
    try:
        o = json.loads(s)
        if isinstance(o, dict) and set(o) <= {'output', 'exit_code', 'error'}:
            head = f"exit_code={o.get('exit_code')}" + (f"  error={o.get('error')}" if o.get('error') else '')
            return head + '\n' + str(o.get('output') or '')
        return json.dumps(o, ensure_ascii=False, indent=1)
    except Exception:
        return s or ''


events = []  # (ts, session, seq, role, ...)
for si, sid in enumerate(SIDS):
    sess = c.execute('select model,title,started_at,ended_at from sessions where id=?', (sid,)).fetchone()
    model = sess[0] if sess else ''
    rows = c.execute(
        'select id,role,content,tool_calls,tool_name,timestamp,finish_reason from messages '
        'where session_id=? order by id', (sid,)).fetchall()
    for (mid, role, content, tcs, tname, ts, fin) in rows:
        events.append(dict(session=sid, si=si, model=model, mid=mid, role=role,
                           content=content or '', tool_calls=tcs, tool_name=tname, ts=ts))

events.sort(key=lambda e: (e['ts'] or 0, e['mid']))
sess_meta = {sid: c.execute('select model,title,started_at,ended_at,message_count,tool_call_count from sessions where id=?', (sid,)).fetchone() for sid in SIDS}

# ---------- transcript.md / jsonl ----------
md = []
jl = []
n_tools = 0
for e in events:
    if e['role'] == 'session_meta':
        continue
    who = {'user': '用户 Evenna', 'assistant': '助手 ' + MODEL_LABEL.get(e['model'], e['model']), 'tool': '工具输出'}[e['role']]
    ts = fmt(e['ts'])
    if e['role'] == 'tool':
        n_tools += 1
        md.append(f"#### [{ts}] 工具输出 · {e['tool_name']}\n\n```\n{pretty_tool_out(e['content'])}\n```\n")
    else:
        md.append(f"#### [{ts}] {who}\n\n{e['content']}\n")
        if e['tool_calls']:
            for tc in json.loads(e['tool_calls']):
                fn = tc.get('function', {})
                md.append(f"**调用 `{fn.get('name')}`**\n\n```json\n{pretty_args(fn.get('arguments',''))}\n```\n")
    jl.append({k: e[k] for k in ('ts', 'session', 'model', 'role', 'content', 'tool_name')})

open(f'{OUT}/transcript.md', 'w', encoding='utf-8').write(
    '# 饭咪 MealMate｜四页作品集 · 完整执行记录\n\n' +
    f'导出时间：{datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}　会话 {len(SIDS)} 段　消息 {len(events)} 条　工具调用 {n_tools} 次\n\n---\n\n' +
    '\n'.join(md))
with open(f'{OUT}/transcript.jsonl', 'w', encoding='utf-8') as f:
    for r in jl:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')

# ---------- index.html ----------
E = html.escape
parts = []
seen_sess = set()
n_user = sum(1 for e in events if e['role'] == 'user')
n_tool = sum(1 for e in events if e['role'] == 'tool')
n_asst = sum(1 for e in events if e['role'] == 'assistant')
for e in events:
    if e['role'] == 'session_meta':
        continue
    if e['session'] not in seen_sess:
        seen_sess.add(e['session'])
        m, t, s0, s1, mc, tc = sess_meta[e['session']]
        parts.append(
            f'<div class="sess"><span class="sbadge">{E(MODEL_LABEL.get(m, m or ""))}</span>'
            f'<b>会话 {len(seen_sess)}{SESS_HEAD.get(e["session"], "")}</b> <code>{E(e["session"])}</code>'
            f'<span class="sdim">开始 {fmt(s0)}　消息 {mc}　工具 {tc}{SESS_NOTE.get(e["session"], "")}</span></div>')
    ts = fmt(e['ts'])
    if e['role'] == 'user':
        parts.append(
            f'<div class="msg user" data-role="user"><div class="mh"><span class="rb">用户</span>'
            f'<span class="ts">{ts}</span></div><div class="mc">{E(e["content"])}</div></div>')
    elif e['role'] == 'assistant':
        body = f'<div class="mc">{E(e["content"])}</div>' if e['content'].strip() else ''
        calls = ''
        if e['tool_calls']:
            for tc in json.loads(e['tool_calls']):
                fn = tc.get('function', {})
                calls += (f'<details class="tool"><summary><span class="rb t">调用</span> '
                          f'<code>{E(fn.get("name",""))}</code></summary>'
                          f'<pre>{E(pretty_args(fn.get("arguments","")))}</pre></details>')
        parts.append(
            f'<div class="msg assistant" data-role="assistant"><div class="mh"><span class="rb a">助手</span>'
            f'<span class="ts">{ts}</span><span class="mdl">{E(MODEL_LABEL.get(e["model"], e["model"]))}</span></div>'
            f'{body}{calls}</div>')
    else:  # tool
        parts.append(
            f'<details class="msg tool" data-role="tool"><summary><span class="mh"><span class="rb o">输出</span>'
            f'<code>{E(e["tool_name"] or "")}</code><span class="ts">{ts}</span></span></summary>'
            f'<pre>{E(pretty_tool_out(e["content"]))}</pre></details>')

page = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>饭咪 MealMate｜完整执行记录</title>
<style>
:root{{--paper:#FBF7F0;--card:#FFFDF8;--ink:#2B2520;--ink2:#5E544A;--ink3:#8E8377;--gold:#FFD54F;--line:rgba(43,37,32,.14)}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif;font-size:15px;line-height:1.6}}
header{{padding:28px 32px 20px;border-bottom:2px solid var(--ink)}}
h1{{font-size:26px;margin:0 0 8px}}
.meta{{font-size:13px;color:var(--ink3)}}
.meta b{{color:var(--ink2)}}
.bar{{position:sticky;top:0;z-index:5;display:flex;gap:10px;align-items:center;flex-wrap:wrap;
  padding:10px 32px;background:rgba(251,247,240,.94);backdrop-filter:blur(6px);border-bottom:1px solid var(--line);font-size:13px}}
.bar button{{font:inherit;font-size:13px;padding:5px 12px;border-radius:999px;border:1px solid var(--line);background:var(--card);cursor:pointer}}
.bar button:hover{{border-color:var(--ink2)}}
.bar input{{font:inherit;font-size:13px;padding:5px 10px;border-radius:8px;border:1px solid var(--line);background:var(--card);min-width:200px}}
.bar a{{color:var(--ink2)}}
main{{padding:22px 32px 80px;max-width:1240px}}
.sess{{margin:34px 0 12px;padding:10px 16px;background:var(--ink);color:var(--paper);border-radius:10px;
  display:flex;gap:12px;align-items:center;flex-wrap:wrap;font-size:14px}}
.sess code{{color:var(--gold)}}
.sbadge{{background:var(--gold);color:var(--ink);font-weight:700;padding:2px 9px;border-radius:999px;font-size:12px}}
.sdim{{color:rgba(251,247,240,.62)}}
.msg{{border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:10px 0;background:var(--card)}}
.msg.user{{background:rgba(255,213,79,.22);border-color:rgba(217,164,0,.4)}}
.mh{{display:flex;gap:10px;align-items:center;font-size:12px;color:var(--ink3);margin-bottom:4px}}
.rb{{font-weight:700;font-size:12px;padding:1px 8px;border-radius:999px;background:#EFE8DB;color:var(--ink2)}}
.rb.a{{background:var(--ink);color:var(--paper)}}
.rb.t{{background:rgba(255,213,79,.55);color:var(--ink)}}
.rb.o{{background:#EAE3D6;color:var(--ink2)}}
.mdl{{margin-left:auto}}
.mc{{white-space:pre-wrap;word-break:break-word}}
details{{margin:8px 0}}
details>summary{{cursor:pointer;list-style:none;font-size:12px;color:var(--ink2);display:flex;gap:8px;align-items:center}}
details>summary::-webkit-details-marker{{display:none}}
details>summary code{{font-size:12px;background:#F1EADC;padding:1px 7px;border-radius:6px}}
pre{{margin:8px 0 0;padding:12px;background:#201B17;color:#F1E9DC;border-radius:9px;overflow:auto;
  font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;line-height:1.5;max-height:520px}}
details.msg.tool{{padding:10px 16px;background:#F6F1E6}}
.hidden{{display:none}}
footer{{padding:0 32px 60px;color:var(--ink3);font-size:13px}}
</style></head>
<body>
<header>
  <h1>饭咪 MealMate｜四页作品集 · 完整执行记录</h1>
  <div class="meta">导出 {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}　·　会话 <b>{len(SIDS)}</b> 段　·　消息 <b>{n_user+n_asst+n_tool}</b> 条（用户 {n_user}／助手 {n_asst}／工具输出 {n_tool}）　·　工具调用 <b>{n_tools}</b> 次　·　模型 <b>Claude Opus 5.6</b>（主体）+ <b>DeepSeek V4.1 Flash</b>（收尾）<br>
  原始文本：<a href="transcript.md">transcript.md</a>　·　<a href="transcript.jsonl">transcript.jsonl</a></div>
</header>
<div class="bar">
  <button onclick="document.querySelectorAll('details').forEach(d=>d.open=true)">全部展开</button>
  <button onclick="document.querySelectorAll('details').forEach(d=>d.open=false)">全部折叠</button>
  <button data-f="user">只看用户发言</button>
  <button data-f="assistant">只看助手回复</button>
  <button data-f="all">显示全部</button>
  <input id="q" placeholder="搜索关键词…">
  <span id="cnt"></span>
</div>
<main>
{''.join(parts)}
</main>
<footer>记录来自 Hermes 会话数据库，按时间顺序拼接本次任务的全部 7 段会话（含压缩分段），未删改内容。</footer>
<script>
let mode='all';
function apply(){{
  const q=document.getElementById('q').value.trim().toLowerCase();
  let n=0;
  document.querySelectorAll('.msg').forEach(el=>{{
    const role=el.dataset.role;
    let ok = (mode==='all'||mode===role);
    if(ok && q) ok = el.textContent.toLowerCase().includes(q);
    el.classList.toggle('hidden', !ok);
    if(ok) n++;
  }});
  document.querySelectorAll('.sess').forEach(h=>h.classList.remove('hidden'));
  document.getElementById('cnt').textContent = '显示 '+n+' 条';
}}
document.querySelectorAll('.bar button[data-f]').forEach(b=>b.onclick=()=>{{mode=b.dataset.f===('all')?'all':b.dataset.f; if(b.dataset.f==='all')mode='all'; apply();}});
document.getElementById('q').addEventListener('input', apply);
apply();
</script>
</body></html>'''
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(page)
print('events', len(events), 'html KB', round(len(page.encode())/1024), 'md KB', round(os.path.getsize(f'{OUT}/transcript.md')/1024))
