import json, re, html
from collections import OrderedDict
H = json.load(open('hang.json'))
VOLDATE = {1: '2026-05-28', 2: '2026-07-20', 3: '2026-10-28'}
import sys; sys.path.insert(0, '/home/claude/arc')
from bwgreek import is_greek, conv
ENC = re.compile(r'(?<=\()([^\s()가-힣]*[A-Za-z][^\s()가-힣]*)(\s+)(?=[가-힣])')
def _r(m):
    t = m.group(1)
    if is_greek(t): return conv(t) + ' '
    if re.fullmatch(r'[A-Z][a-z]+,?', t): return m.group(0)   # 영어 낱말은 그대로
    return ''                                                  # 히브리어 옛 글꼴: 음역만 남김
SOLO = re.compile(r'(?<=\()\s*([^\s()가-힣]*[A-Za-z][^\s()가-힣]*)\s*(?=\))')
ENGLISH = {'evil', 'love', 'divine', 'divinity', 'revelation', 'revelatory', 'heavenly', 'vision', 'eyesalve'}
def _s(m):
    t = m.group(1)
    if t.lower() in ENGLISH or not is_greek(t): return m.group(0)
    if re.search(r'[vjJ\'"\[{]', t) or t[0] in '!@' or t in ('eidon', 'eipon', 'gh'): return conv(t)
    return m.group(0)
def degreek(s): return SOLO.sub(_s, ENC.sub(_r, s))
REF = re.compile(r'^\s*\((?:[가-힣]+\s*)?\d+[:：]\d+.*\)\s*$|^\s*\([가-힣]+\s*\d+[:：][\d,\-~ ]+\)\s*$')
def render(lines):
    out, buf = [], []
    def flush():
        for b in buf: out.append(f'<p>{html.escape(b)}</p>')
        buf.clear()
    for raw in lines:
        l = degreek(raw.strip())
        if not l: flush(); continue
        if REF.match(l):
            if buf:
                q = '<br>'.join(html.escape(x) for x in buf); buf.clear()
                out.append(f'<blockquote>{q}<cite>{html.escape(l.strip("() "))}</cite></blockquote>')
            else: out.append(f'<p>{html.escape(l)}</p>')
            continue
        if len(l) < 70 and not re.search(r'(니다|습니다|입니다)[.\s]*$', l):
            buf.append(l)
        else:
            flush(); out.append(f'<p>{html.escape(l)}</p>')
    flush()
    return '\n'.join(out)
groups = OrderedDict()
for x in H:
    if not x['vr'] or not re.fullmatch(r'\d+(-\d+)?', x['vr']) or max(int(v) for v in x['vr'].split('-')) > 60: continue
    groups.setdefault((x['vol'], x['chap'], x['vr']), []).append(x)
posts = []
for (vol, chap, vr), xs in groups.items():
    br = [x for x in xs if '이 말씀이' in (x['head'] + ' '.join(x['lines'][:3]))]
    if not br: continue
    x = br[0]
    head = degreek(x['head'].strip())
    m = re.match(r'^[\d\-]+절\s*[:：]\s*(.*)$', head)
    if m:
        verse = m.group(1); phrase = re.split(r'(?<=[.,])\s', verse)[0].strip(' .,')
        lead = f'<blockquote>{html.escape(verse)}<cite>마태복음 {chap}:{vr}</cite></blockquote>'
    else:
        phrase = head.strip('“”" ')
        lead = f'<blockquote>{html.escape(head)}<cite>마태복음 {chap}:{vr}</cite></blockquote>'
    if len(phrase) > 38: phrase = phrase[:36].rstrip() + '…'
    body = render(x['lines'])
    n = f"{x['n']}{x['sub']}"
    nend = None
    idx = xs.index(x)
    for y in xs[idx+1:]:
        if len(re.sub('<[^>]+>', '', body)) >= 900: break
        body += f'\n<h3>{y["n"]}{y["sub"]}항</h3>\n' + (f'<p>{html.escape(degreek(y["head"].strip()))}</p>\n' if y['head'].strip() else '') + render(y['lines'])
        nend = f"{y['n']}{y['sub']}"
    if nend: n = f"{n}~{nend}"
    foot = (f'<hr><p class="mute">이 글은 『교회비의』 제{vol}권 {n}항입니다. 이 단락(마태복음 {chap}장 {vr}절)의 상세한 해설과 성경 예문은 책에서 이어집니다. '
            f'<a href="/books/vol-{vol}/">『교회비의』 제{vol}권 보기 →</a></p>')
    posts.append(dict(slug=f'arcana-v{vol}-{x["n"]}', title=f'“{phrase}” (마태복음 {chap}:{vr})', vol=vol, chap=chap, vr=vr, n=n,
                      date=VOLDATE[vol], body=lead + '\n' + body + '\n' + foot, size=len(body)))
json.dump(posts, open('arc_posts.json', 'w'), ensure_ascii=False, indent=1)
print(len(posts))
for p in posts: print(p['n'], p['size'], p['title'])
