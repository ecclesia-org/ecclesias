"""한글 무료 소책자 만들기: python3 scripts/booklet/make_booklet_ko.py → static/assets/free/bible-words-ko.pdf"""
import json,html,os,re
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
W=json.load(open(R+'content/data/words_en.json')); K=json.load(open(R+'content/data/words_easy_ko.json'))['words']; Q=json.load(open(R+'content/data/questions_ko.json'))['items']
by={w['slug']:w for w in W['words'] if w['slug'] in K}; e=html.escape; S='https://www.ecclesias.org'
B={'1 Kings':'열왕기상','2 Kings':'열왕기하','2 Samuel':'사무엘하','Deuteronomy':'신명기','Exodus':'출애굽기','Ezekiel':'에스겔','Genesis':'창세기','Hosea':'호세아','Isaiah':'이사야','Jeremiah':'예레미야','Joel':'요엘','John':'요한복음','Jonah':'요나','Leviticus':'레위기','Luke':'누가복음','Malachi':'말라기','Mark':'마가복음','Matthew':'마태복음','Psalm':'시편','Revelation':'요한계시록','Zechariah':'스가랴'}
ref=lambda r:B[r.rsplit(' ',1)[0]]+' '+r.rsplit(' ',1)[1]
G={"Food and Drink":"먹고 마시는 것","Light and Sky":"빛과 하늘","Land and Sea":"땅과 바다","Trees and Fruit":"나무와 열매","Animals":"동물","People and the Body":"사람과 몸","Home and Everyday Things":"집과 살림","Places":"땅 이름","Rites and Numbers":"예식과 수"}
N={"HH":"천국과 지옥","DP":"신령섭리","AC":"천계비의","TCR":"참된 기독교","NJHD":"새 예루살렘과 그 천계교리","NJFD Lord":"사대교리(주님)"}
name=lambda w:{'gold':'금과 은','olive-tree':'감람나무','sword':'검'}.get(w['slug'],w['ko'])
root=lambda r:re.sub(r'\s*\([^)]*\)','',r).replace('Greek','헬라어').replace('Hebrew','히브리어')
n=len(by); o=[]
o.append(f'<section class="cover"><div class="rule"></div><p class="k">교회비의 · ARCANA ECCLESIA</p><h1>성경 낱말에<br>담긴 뜻</h1><p class="sub">낱말 {n}개와 삶의 질문 {len(Q)}가지</p><div class="rule"></div><p class="au">라정채<br><span>새 예루살렘 선교회</span></p></section>')
o.append(f'''<section class="pg"><h2>읽는 분께</h2>
<p>성경을 펴면 거기 무언가 있는 것 같은데 손에 잡히지 않는다고 느끼는 분이 많습니다. 이 작은 책은 그런 분을 위한 것입니다.</p>
<p>하나님의 말씀은 물과 빵과 빛과 돌을 이야기합니다. 땅의 것이면서 하늘의 것을 담고 있습니다. 스베덴보리(1688–1772)는 얼굴이 그 안의 마음을 나타내듯이, 성경의 자연적인 것 하나하나가 영적인 것에 대응한다는 것을 밝혔습니다. 속뜻이 열리면 성경은 주님에 대하여, 그리고 당신에 대하여 말합니다.</p>
<p>아무 데서나 시작하셔도 됩니다. 마음에 품고 있던 질문이나, 늘 궁금했던 낱말부터 펴 보십시오.</p>
<p>낱말 풀이는 사복음서 영적 해설서 『교회비의』를, 질문의 답은 스베덴보리의 저작을 바탕으로 쉽게 풀어 썼습니다. 글을 쓰는 데 Claude(AI)의 도움을 받았습니다.</p>
<p class="share">이 책은 무료입니다. 내용을 바꾸지 않고 돈을 받지 않는다면, 누구나 그대로 복사하여 나눌 수 있습니다.</p>
<p class="small">© 2026 라정채, 새 예루살렘 선교회<br><a href="{S}/">www.ecclesias.org</a></p></section>''')
o.append('<section class="pg toc"><h2>차례</h2><h3>삶의 질문</h3><ol>'+''.join(f'<li><a href="#q-{q["slug"]}">{e(q["q"])}</a></li>' for q in Q)+'</ol><h3>성경의 낱말</h3>'+''.join(f'<p class="g"><b>{G.get(g["name"],g["name"])}</b><br>'+' · '.join(f'<a href="#w-{s}">{e(name(by[s]))}</a>' for s in g['slugs'] if s in by)+'</p>' for g in W['groups'])+'</section>')
o.append('<section class="part"><p>첫째 묶음</p><h1>삶의 질문</h1></section>')
for q in Q:
    g={}
    for s in q['src']: b,m=s.rsplit(' ',1); g.setdefault(b,[]).append(m)
    o.append(f'<section class="pg" id="q-{q["slug"]}"><h2>{e(q["q"])}</h2><p class="a">{e(q["a"])}</p>'+''.join(f'<p>{e(p)}</p>' for p in q['body'])+'<div class="box">'+''.join(f'<p><b>{e(r)}</b> {e(t)}</p>' for r,t in q['ex'])+'</div><p class="small">스베덴보리 '+' · '.join(f'「{N[b]}」 {", ".join(m)}항' for b,m in g.items())+'</p></section>')
o.append('<section class="part"><p>둘째 묶음</p><h1>성경의 낱말</h1></section>')
for g in W['groups']:
    for s in g['slugs']:
        if s not in by: continue
        w=by[s]; k=K[s]; L=''.join(f'<p class="l"><b>{t}</b> {e(k[f])}</p>' for f,t in (('high','최고의 뜻'),('inner','속뜻'),('opp','반대의 뜻')) if k[f])
        src=f'『교회비의』 {", ".join(map(str,w["nos"]))}항'+(f' · 「천계비의」 {", ".join(a.split()[1] for a in w["ac"])}항' if w['ac'] else '')
        o.append(f'<section class="pg" id="w-{s}"><p class="k2">{G.get(g["name"],g["name"])}</p><h2>{e(name(w))}</h2><p class="q">{e(k["q"])}</p><p class="a">{e(k["a"])}</p>{L}<div class="box">'+''.join(f'<p><b>{ref(r)}</b> {e(t)}</p>' for (r,_),t in zip(w['ex'],k['ex']))+f'</div><p>{e(k["life"])}</p><p class="small">{e(root(w["root"]))}<br>{src}</p></section>')
o.append(f'''<section class="pg"><h2>더 읽고 싶으시면</h2>
<p>홈페이지에는 표징어 사전과 영해설교, 말씀 자료가 있습니다.<br><a href="{S}/">www.ecclesias.org</a></p>
<p>유튜브에서 「교회비의」와 「새 예루살렘 선교회 TV」를 찾으시면 짧은 말씀과 영해설교를 보실 수 있습니다.</p>
<p>한 절 한 절의 자세한 풀이는 사복음서 영적 해설서 『교회비의』에 있습니다. 1~3권(마태복음 1~10장)이 나와 있습니다.</p>
<p>문의: 새 예루살렘 선교회<br>010-3362-5673</p>
<p class="share">“목마른 자도 올 것이요, 또 원하는 자는 값없이 생명수를 받으라.”<br>요한계시록 22:17</p></section>''')
css='''@page{size:100mm 178mm;margin:10mm 9mm 12mm;@bottom-center{content:counter(page);font:8.5pt "Noto Serif CJK KR";color:#8a8170}}
@page full{margin:0;background:#1C2538;@bottom-center{content:none}}
*{box-sizing:border-box}body{margin:0;font:11.8pt/1.68 "Noto Serif CJK KR",serif;color:#1E2433;word-break:keep-all;overflow-wrap:break-word;-webkit-print-color-adjust:exact}
a{color:#7A5B28;text-decoration:none}p{margin:0 0 2.8mm;orphans:2;widows:2}
.cover,.part{page:full;height:178mm;background:#1C2538;color:#F4EFE4;text-align:center;display:flex;flex-direction:column;justify-content:center;align-items:center;break-after:page;padding:0 9mm}
.cover h1{font-size:27pt;line-height:1.35;margin:4mm 0 5mm;font-weight:700}.k{letter-spacing:.08em;font-size:9pt;color:#D4B26A;margin:7mm 0 0}.sub{font-size:12.5pt;margin-bottom:7mm}.rule{width:34mm;border-top:.4mm solid #D4B26A}.au{margin-top:18mm;font-size:13pt}.au span{font-size:10pt;color:#C9C3B6}
.part p{font-size:10pt;color:#D4B26A}.part h1{font-size:25pt;margin:0}
.pg{break-after:page}.pg:last-child{break-after:auto}h2{font-size:17.5pt;line-height:1.35;margin:0 0 3.5mm;color:#1C2538;break-after:avoid}h3{break-after:avoid;font-size:12.5pt;color:#7A5B28;margin:4mm 0 2mm}
.k2{font-size:9.5pt;color:#7A5B28;margin:0 0 .5mm}.q{color:#3D4252;margin-bottom:3mm}.a{font-weight:700;line-height:1.62;margin-bottom:3.5mm}
.l{margin-bottom:2mm}.l b{color:#7A5B28}.box{break-inside:avoid;background:#F3EEE2;padding:3mm 3.5mm 1mm;margin:3.5mm 0}.box p{margin-bottom:2mm;font-size:11.2pt;line-height:1.6;break-inside:avoid}
.small{break-before:avoid;font-size:9pt;line-height:1.55;color:#5C6170;margin-top:3mm}.share{break-inside:avoid;border:.3mm solid #D4B26A;padding:3mm;margin:4mm 0}
.toc ol{padding-left:6mm;margin:0}.toc li{margin-bottom:1.4mm;line-height:1.5}.toc .g{break-inside:avoid;line-height:1.6}'''
doc=f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>성경 낱말에 담긴 뜻 — 낱말 {n}개와 삶의 질문 {len(Q)}가지</title><style>{css}</style></head><body>{"".join(o)}</body></html>'
open('/tmp/bko.html','w').write(doc)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(); g.goto('file:///tmp/bko.html'); g.wait_for_timeout(500); g.pdf(path=R+'static/assets/free/bible-words-ko.pdf',prefer_css_page_size=True,print_background=True,outline=True,tagged=True); b.close()
