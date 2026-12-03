import re, json
HDR = re.compile(r'^\s*마태복음\s*(\d+)장')
NUM = re.compile(r'(\d{1,4})(\([A-Z]\))?\.\s*')
def seg(fn, vol, start):
    L = open(fn).read().split('\n')
    items = []; cur = None; chap = None; vr = None; last = start - 1
    for l in L:
        s = l.rstrip()
        rest = s.strip()
        mh = HDR.match(s)
        if mh:
            chap = int(mh.group(1))
            rest = s[mh.end():]
            mv = re.match(r'\s*(\d+(?:-\d+)?)\s*절?', rest)
            if mv and not rest.strip().startswith('('): vr = mv.group(1)
            hit = None
            for m in NUM.finditer(rest):
                if m.start() > 14: break
                pre = rest[:m.start()]
                if not re.fullmatch(r'[\d\-~절() ]*', pre): continue
                n = int(m.group(1))
                if 0 <= n - last <= 15 and (n > last or m.group(2)):
                    hit = m; break
            if not hit: continue
            rest = rest[hit.start():]
        m = re.match(r'^(\d{1,4})(\([A-Z]\))?\.\s*(.*)$', rest.strip())
        if m and 0 <= int(m.group(1)) - last <= 15 and (int(m.group(1)) > last or m.group(2)):
            last = int(m.group(1))
            cur = dict(vol=vol, chap=chap, vr=vr, n=last, sub=m.group(2) or '', head=m.group(3), lines=[])
            items.append(cur); continue
        if cur is not None: cur['lines'].append(s)
    return items
out = []
for fn, v, st in [('v1.txt', 1, 1), ('v2.txt', 2, 590), ('v3.txt', 3, 1101)]:
    out += seg(fn, v, st)
json.dump(out, open('hang.json', 'w'), ensure_ascii=False)
from collections import Counter
for v, e in ((1, 589), (2, 1100), (3, 1676)):
    ns = sorted({x['n'] for x in out if x['vol'] == v}); miss = [n for n in range(ns[0], e + 1) if n not in set(ns)]
    print(v, ns[0], ns[-1], len(ns), 'missing', len(miss), miss[:15])
print(Counter((x['vol'], x['chap']) for x in out))
