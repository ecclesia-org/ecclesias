"""교회비의 hwpx 교정 도구 (원고 글자만 바꾸고 모양은 그대로 둠)

  python3 hwpx_tool.py plan  <a.hwpx> [글자수=55000]        # 항 경계로 묶음 나누기 (JSON 출력)
  python3 hwpx_tool.py dump  <a.hwpx> <시작문단> <끝문단>     # [문단번호] 글 ... (끝문단 미포함)
  python3 hwpx_tool.py apply <a.hwpx> <fixes.json> <out.hwpx> # 고치기

fixes.json: [{"p": 문단번호, "old": "틀린 글", "new": "고친 글", "why": "띄어쓰기|조사|오자|따옴표|…", "judge": false}]
- old 는 그 문단 안에서 한 번만 나오도록 앞뒤 글자를 넉넉히 넣는다.
- 한 글자 묶음(<hp:t>) 안에 있는 글만 고칠 수 있다. 여러 묶음에 걸치면 '실패'로 남는다(헬라어 글꼴 경계 등).
"""
import re, sys, json, html, zipfile
T = re.compile(r'<hp:t>(.*?)</hp:t>', re.S)
CTRL = re.compile(r'<hp:ctrl>.*?</hp:ctrl>', re.S)
TAG = re.compile(r'<hp:p[ >]|</hp:p>')
def spans(s):
    # 맨 바깥 문단(<hp:p>)만 찾는다. 머리말·꼬리말 안의 문단은 그 문단에 속한다.
    out = []; depth = 0; start = None
    for m in TAG.finditer(s):
        if m.group(0).startswith('</'):
            depth -= 1
            if depth == 0: out.append((start, m.end()))
        else:
            if depth == 0: start = m.start()
            depth += 1
    return out
class _P:
    def findall(self, s): return [s[a:b] for a, b in spans(s)]
    def sub(self, fn, s):
        out = []; last = 0
        for a, b in spans(s):
            out.append(s[last:a]); out.append(fn(type('M', (), {'group': lambda self, k=0, _t=s[a:b]: _t})())); last = b
        out.append(s[last:]); return ''.join(out)
PARA = _P()
def body(p):
    # 머리말·꼬리말 같은 조판 부호 안의 글은 빼고 본문만
    return CTRL.sub('', p)
def read(f):
    z = zipfile.ZipFile(f); return z, z.read('Contents/section0.xml').decode('utf-8')
def texts(s):
    out = []
    for p in PARA.findall(s):
        out.append(html.unescape(re.sub(r'<[^>]+>', '', ''.join(T.findall(body(p))))))
    return out
def plan(f, size=55000):
    _, s = read(f); P = texts(s); chunks = []; start = 0; acc = 0
    for i, t in enumerate(P):
        if acc >= size and re.match(r'\s*\d{1,4}(\([A-Z]\))?\.\s', t):
            chunks.append({'start': start, 'end': i, 'chars': acc}); start = i; acc = 0
        acc += len(t)
    chunks.append({'start': start, 'end': len(P), 'chars': acc})
    return chunks
def dump(f, a, b):
    _, s = read(f); P = texts(s)
    for i in range(a, min(b, len(P))):
        if P[i].strip(): print(f'[{i}] {P[i]}')
def apply(f, fx, out):
    z, s = read(f); fixes = json.load(open(fx, encoding='utf-8'))
    by = {}
    for k, x in enumerate(fixes): by.setdefault(int(x['p']), []).append((k, x))
    res = {}
    idx = [-1]
    def sub_p(m):
        idx[0] += 1; p = m.group(0)
        for k, x in by.get(idx[0], []):
            done = [False]
            def sub_t(tm):
                inner = tm.group(1)
                if done[0]: return tm.group(0)
                segs = re.split(r'(<[^>]+>)', inner)   # 줄바꿈·탭 같은 부호 사이의 글 조각
                for j, sg in enumerate(segs):
                    if sg.startswith('<'): continue
                    t = html.unescape(sg)
                    if t.count(x['old']) == 1:
                        done[0] = True
                        segs[j] = html.escape(t.replace(x['old'], x['new']), quote=False)
                        return '<hp:t>' + ''.join(segs) + '</hp:t>'
                return tm.group(0)
            parts = re.split(r'(<hp:ctrl>.*?</hp:ctrl>)', p, flags=re.S)
            p = ''.join(x if x.startswith('<hp:ctrl>') else T.sub(sub_t, x) for x in parts)
            res[k] = done[0]
        return p
    s2 = PARA.sub(sub_p, s)
    zo = zipfile.ZipFile(out, 'w')
    for it in z.infolist():
        data = s2.encode('utf-8') if it.filename == 'Contents/section0.xml' else z.read(it.filename)
        zo.writestr(it, data, compress_type=zipfile.ZIP_STORED if it.filename == 'mimetype' else zipfile.ZIP_DEFLATED)
    zo.close()
    import xml.etree.ElementTree as ET; ET.fromstring(s2.encode('utf-8'))
    ok = [fixes[k] for k in res if res[k]]; bad = [fixes[k] for k in range(len(fixes)) if not res.get(k)]
    print(json.dumps({'applied': len(ok), 'failed': bad}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'plan': print(json.dumps(plan(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 55000)))
    elif c == 'dump': dump(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    elif c == 'apply': apply(sys.argv[2], sys.argv[3], sys.argv[4])
