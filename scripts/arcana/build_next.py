import json, re, html, glob, sys
from collections import OrderedDict
sys.path.insert(0, '/home/claude/ecclesias/scripts/arcana')
exec(open('build_arc.py').read().split('groups = OrderedDict()')[0].replace("H = json.load(open('hang.json'))", "H = json.load(open('hang.json'))"))
from gloss import gloss
from fixes import fix, FIX
for x in H:
    x['head']=fix(x['head']); x['lines']=[fix(l) for l in x['lines']]
COUNT = int(sys.argv[1]) if len(sys.argv) > 1 else 15
DATE = '2026-12-23'
P = '/home/claude/ecclesias/content/posts/'
covered = set()
for f in glob.glob(P + 'arcana-v[123]-*.md'):
    t = open(f, encoding='utf-8').read()
    m = re.search(r'제\d권 ([\dA-Z()]+)(?:~([\dA-Z()]+))?항입니다', t)
    key = lambda s: s
    covered.add(m.group(1))
    a = int(re.match(r'\d+', m.group(1)).group()); b = int(re.match(r'\d+', m.group(2)).group()) if m.group(2) else a
    for k in range(a, b + 1): covered.add(str(k))
INLREF = re.compile(r'^(.*?\S)\s*((?:[가-힣]{1,4})\s?\d+[:：]\d+(?:[,\-~]\s?\d+)*(?:\.\s*(?:[가-힣]{1,4})\s?\d+[:：]\d+(?:[,\-~]\s?\d+)*)*)\s*$')
_render0 = render
def render(lines):
    L = []
    for l in lines:
        m = INLREF.match(l.strip())
        if m and len(l.strip()) < 110 and not re.search(r'(니다|습니다)[.]?\s*$', m.group(1)):
            L += [m.group(1), '(' + m.group(2) + ')']
        else: L.append(l)
    out = _render0(L)
    # 앞뒤 빈 줄 때문에 따로 떨어진 짧은 인용 줄들을 인용 상자로 합침
    def merge(mo):
        return mo.group(0)
    out = re.sub(r'((?:<p>[^<]{1,69}</p>\n)+)<p>\(((?:[가-힣]+\s*)?\d+[:：][^<]*)\)</p>',
                 lambda m: '<blockquote>' + '<br>'.join(re.findall(r'<p>([^<]*)</p>', m.group(1))) + f'<cite>{m.group(2)}</cite></blockquote>', out)
    return out
def lab(x): return f"{x['n']}{x['sub']}"
def isbrief(x):
    first = (x['head'].strip() if x['head'].strip().startswith('이 말씀이') else next((l.strip() for l in x['lines'] if l.strip()), ''))
    return first.startswith('이 말씀이') and len(x['head']) < 90
groups = OrderedDict()
for x in H:
    if not x['vr'] or not re.fullmatch(r'\d+(-\d+)?', x['vr']) or max(int(v) for v in x['vr'].split('-')) > 60: continue
    groups.setdefault((x['vol'], x['chap'], x['vr']), []).append(x)
posts = []
for (vol, chap, vr), xs in groups.items():
    for i, x in enumerate(xs):
        if len(posts) >= COUNT: break
        if not isbrief(x) or lab(x) in covered or str(x['n']) in covered and not x['sub']: continue
        head = degreek(x['head'].strip())
        phrase = head.strip('“”" ')
        lead = f'<blockquote>{html.escape(head)}<cite>마태복음 {chap}:{vr}</cite></blockquote>'
        if len(phrase) > 38: phrase = phrase[:36].rstrip() + '…'
        body = render(x['lines']); n = lab(x); nend = None; covered.add(lab(x))
        for y in xs[i+1:]:
            cur = len(re.sub('<[^>]+>', '', body))
            if cur >= 900 or (isbrief(y) and cur >= 500): break
            body += f'\n<h3>{lab(y)}항</h3>\n' + (f'<p>{html.escape(degreek(y["head"].strip()))}</p>\n' if y['head'].strip() else '') + render(y['lines'])
            nend = lab(y); covered.add(lab(y))
        if nend: n = f'{n}~{nend}'
        foot = (f'<hr><p class="mute">이 글은 『교회비의』 제{vol}권 {n}항입니다. 이 단락(마태복음 {chap}장 {vr}절)의 상세한 해설과 성경 예문은 책에서 이어집니다. '
                f'<a href="/books/vol-{vol}/">『교회비의』 제{vol}권 보기 →</a></p>')
        slug = f"arcana-v{vol}-{x['n']}" + (x['sub'].strip('()').lower() if x['sub'] else '')
        posts.append(dict(slug=slug, title=f'“{phrase}” (마태복음 {chap}:{vr})', vol=vol, chap=chap, vr=vr, n=n,
                          body=gloss(lead + '\n' + body + '\n' + foot), size=len(re.sub('<[^>]+>', '', body))))
json.dump(posts, open('next_posts.json', 'w'), ensure_ascii=False, indent=1)
for p in posts: print(p['slug'], p['n'], p['size'], p['title'])
