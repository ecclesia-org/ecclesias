import re, sys, html, zipfile, json, collections
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules
from fixes import FIX
EXTRA = [('중생 한자', '중생한 자'), ('설명 한바와', '설명한 바와'), ('되기 까지', '되기까지'), ('한바와 같이', '한 바와 같이')] + [(a, b) for a, b in FIX if not a.startswith('a{') and a not in ('있습니다.  여기서', '67 항 참조')]
def apply_all(t, first=True, last=True):
    log = []
    for a, b in EXTRA:
        if a in t:
            log += [('문맥 교정(맛보기에서 확인)', a, b)] * t.count(a); t = t.replace(a, b)
    t, l2 = rules.apply(t, first, last)
    return t, log + l2
def run(src, dst, label):
    zin = zipfile.ZipFile(src); zout = zipfile.ZipFile(dst, 'w')
    report = []
    for item in zin.infolist():
        data = zin.read(item.filename)
        if re.match(r'Contents/section\d+\.xml', item.filename):
            s = data.decode('utf-8')
            # 항 번호 추적용
            cur = ['?']
            def sub_t(m, first=True, last=True):
                inner = m.group(1)
                if '<' in inner: return m.group(0)
                t = html.unescape(inner)
                mm = re.match(r'\s*(\d{1,4}(?:\([A-Z]\))?)\.\s', t)
                if mm: cur[0] = mm.group(1)
                n, log = apply_all(t, first, last)
                for name, a, b in log: report.append((cur[0], name, a, b, t[max(0, t.find(a) - 18): t.find(a) + len(a) + 18]))
                if n == t: return m.group(0)
                return '<hp:t>' + html.escape(n, quote=False) + '</hp:t>'
            def sub_p(pm):
                p = pm.group(0)
                tot = len(re.findall(r'<hp:t>', p)); k = [0]
                def st(m):
                    k[0] += 1
                    return sub_t(m, k[0] == 1, k[0] == tot)
                return re.sub(r'<hp:t>(.*?)</hp:t>', st, p, flags=re.S)
            s = re.sub(r'<hp:p [^>]*>.*?</hp:p>', sub_p, s, flags=re.S)
            data = s.encode('utf-8')
        zout.writestr(item, data, compress_type=zipfile.ZIP_STORED if item.filename == 'mimetype' else zipfile.ZIP_DEFLATED)
    zout.close()
    json.dump(report, open(dst + '.log.json', 'w'), ensure_ascii=False)
    c = collections.Counter(r[1] for r in report); print(label, sum(c.values()), dict(c))
    return report
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], sys.argv[3])
