import re, json, html as H, sys
sys.path.insert(0, '/home/claude/arc')
from bwgreek import is_greek, conv
F = "/mnt/user-data/uploads/Desktop/교회비의 최종 교정 완료 문서(클로드)/20.교회비의 제1-3권 표징어 해설(낱말별 묶음).html"
t = open(F, encoding='utf-8').read()
KIND = {'g0': '최고의 뜻', 'g1': '속뜻', 'g2': '일반', 'g3': '반대의 뜻'}
ENC = re.compile(r'(?<=\()([^\s()가-힣]*[A-Za-z][^\s()가-힣]*)(\s+)(?=[가-힣])')
def fixg(s):
    def r(m):
        tk = m.group(1)
        if is_greek(tk): return conv(tk) + ' '
        if re.fullmatch(r'[A-Z][a-z]+,?', tk): return m.group(0)
        return ''
    return ENC.sub(r, s)
words = []
for sec in re.findall(r'<section>(.*?)</section>', t, re.S):
    hw = re.search(r'<h3>(.*?)\s*<small>', sec, re.S).group(1).strip()
    items = []
    for li in re.findall(r'<li>(.*?)</li>', sec, re.S):
        k = re.search(r'class="g (g\d)"', li).group(1)
        mean = H.unescape(re.sub('<[^>]+>', '', re.search(r'<b>(.*?)</b>', li, re.S).group(1)))
        hang = re.search(r'<span class=h>\((.*?) 항\)</span>', li)
        ref = re.search(r'<span class=r> · (.*?)</span>', li)
        sent = re.search(r'<div class=s>(.*?)</div>', li, re.S)
        items.append(dict(kind=KIND[k], mean=fixg(mean), hang=[int(x) for x in re.findall(r'\d+', hang.group(1))] if hang else [],
                          ref=ref.group(1) if ref else '', sent=fixg(H.unescape(re.sub('<[^>]+>', '', sent.group(1)))) if sent else ''))
    words.append(dict(word=H.unescape(hw), items=items))
json.dump(words, open('words_all.json', 'w'), ensure_ascii=False)
print(len(words), sum(len(w['items']) for w in words))
# 후보: 한글 표제어, 짧은 낱말, 풀이 2개 이상
def ok(w):
    s = w['word']
    return re.fullmatch(r'[가-힣]+( [가-힣]+)?', s) and len(s.replace(' ', '')) <= 6
cand = [w for w in words if ok(w)]
cand.sort(key=lambda w: (-len(w['items']), -len({h for i in w['items'] for h in i['hang']})))
print(len(cand))
print([ (w['word'], len(w['items'])) for w in cand[:120]])
print(sum(1 for w in cand if len(w['items'])>=3), sum(1 for w in cand if len(w['items'])>=4), sum(1 for w in cand if len(w['items'])>=5))
