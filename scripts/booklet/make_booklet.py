import json,html,subprocess,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
W=json.load(open(R+'content/data/words_en.json')); Q=json.load(open(R+'content/data/questions_en.json'))
by={w['slug']:w for w in W['words']}; e=html.escape
S='https://www.ecclesias.org'
o=[]
o.append('''<section class="cover"><div class="rule"></div><p class="k">ARCANA ECCLESIA</p><h1>What the Bible’s<br>Words Mean</h1><p class="sub">Fifty words and ten questions,<br>opened by the inner sense</p><div class="rule"></div><p class="au">Jeong-chae Ra<br><span>New Jerusalem Mission · Ansan, Korea</span></p></section>''')
o.append(f'''<section class="pg"><h2>To the reader</h2>
<p>Many people open the Bible and feel that something is there which they cannot quite reach. This small book is for them.</p>
<p>The Word of God speaks of water, bread, light and stone. These are things of the earth, and they carry the things of heaven. Emanuel Swedenborg (1688–1772) showed how each natural thing in Scripture answers to something spiritual, much as a face answers to the feeling behind it. When the inner meaning opens, the Bible speaks of the Lord, and of you.</p>
<p>Start anywhere: with a question that is your own, or a word you have always wondered about.</p>
<p>The word articles follow <i>Arcana Ecclesia</i>, a commentary on the four Gospels by Jeong-chae Ra. The answers to the questions are drawn from Swedenborg’s writings. The English was prepared with the help of AI, and the Korean commentary remains the authoritative text.</p>
<p class="share">This book is free. It may be copied and passed on whole, without change and without charge.</p>
<p class="small">© 2026 Jeong-chae Ra, New Jerusalem Mission<br><a href="{S}/en/">www.ecclesias.org/en</a></p></section>''')
o.append('<section class="pg toc"><h2>Contents</h2><h3>Ten questions</h3><ol>'+''.join(f'<li><a href="#q-{q["slug"]}">{e(q["q"])}</a></li>' for q in Q['items'])+'</ol><h3>Fifty words</h3>'+''.join(f'<p class="g"><b>{e(g["name"])}</b><br>'+' · '.join(f'<a href="#w-{s}">{e(by[s]["word"])}</a>' for s in g['slugs'])+'</p>' for g in W['groups'])+'</section>')
o.append('<section class="part"><p>PART ONE</p><h1>Ten Questions</h1></section>')
for q in Q['items']:
    o.append(f'<section class="pg" id="q-{q["slug"]}"><h2>{e(q["q"])}</h2><p class="a">{e(q["a"])}</p>'+''.join(f'<p>{e(p)}</p>' for p in q['body'])+'<div class="box">'+''.join(f'<p><b>{e(r)}</b> {e(t)}</p>' for r,t in q['ex'])+'</div><p class="small">@@SRC@@</p></section>')
    N={"HH":"Heaven and Hell","DP":"Divine Providence","AC":"Arcana Coelestia","TCR":"True Christian Religion","NJHD":"The New Jerusalem and Its Heavenly Doctrine","NJFD Lord":"Doctrine of the Lord"}
    g={}
    for s in q['src']: b,n=s.rsplit(' ',1); g.setdefault(b,[]).append(n)
    o[-1]=o[-1].replace('@@SRC@@','From Swedenborg, '+'; '.join(f'<i>{N[b]}</i> {", ".join(n)}' for b,n in g.items()))
o.append('<section class="part"><p>PART TWO</p><h1>Fifty Words</h1></section>')
for g in W['groups']:
    for s in g['slugs']:
        w=by[s]; L=''
        for k,t in (('high','Of the Lord'),('inner','Of the church and each person'),('opp','In the opposite sense')):
            if w[k]: L+=f'<p class="l"><b>{t}.</b> {e(w[k])}</p>'
        src=f'Arcana Ecclesia {", ".join(map(str,w["nos"]))}'+(f'; Arcana Coelestia {", ".join(a.split()[1] for a in w["ac"])}' if w['ac'] else '')
        o.append(f'<section class="pg" id="w-{s}"><p class="k2">{e(g["name"])}</p><h2>{e(w["word"])}</h2><p class="q">{e(w["q"])}</p><p class="a">{e(w["a"])}</p>{L}<div class="box">'+''.join(f'<p><b>{e(r)}</b> {e(t)}</p>' for r,t in w['ex'])+f'</div><p>{e(w["life"])}</p><p class="small">{e(w["root"])}<br>{src}</p></section>')
o.append(f'''<section class="pg end"><h2>Going further</h2>
<p>New words and questions are added to the website.<br><a href="{S}/en/">www.ecclesias.org/en</a></p>
<p>Short videos in English, one passage at a time, are on YouTube at the <a href="https://www.youtube.com/@ArcanaEcclesia-y8j">Arcana Ecclesia</a> channel.</p>
<p>The full verse-by-verse commentary, <i>Arcana Ecclesia</i>, is appearing chapter by chapter on Amazon Kindle, beginning with Matthew 1.</p>
<p>Questions and letters are welcome:<br>nebaero@naver.com</p>
<p class="share">“Whoever thirsts, let him come. And whoever wills, let him take the water of life freely.”<br>Revelation 22:17</p></section>''')
css='''@page{size:100mm 178mm;margin:10mm 9mm 12mm;@bottom-center{content:counter(page);font:8.5pt "Liberation Serif";color:#8a8170}}
@page full{margin:0;background:#1C2538;@bottom-center{content:none}}
*{box-sizing:border-box}body{margin:0;font:11.6pt/1.5 "Liberation Serif",serif;color:#1E2433;-webkit-print-color-adjust:exact}
a{color:#7A5B28;text-decoration:none}p{margin:0 0 2.6mm;orphans:2;widows:2}
.cover,.part{page:full;height:178mm;background:#1C2538;color:#F4EFE4;text-align:center;display:flex;flex-direction:column;justify-content:center;align-items:center;break-after:page;padding:0 9mm}
.cover h1{font-size:25pt;line-height:1.2;margin:4mm 0 5mm;font-weight:700}.k{letter-spacing:.2em;font-size:9pt;color:#D4B26A;margin:7mm 0 0}
.sub{font-size:12.5pt;font-style:italic;margin-bottom:7mm}.rule{width:34mm;border-top:.4mm solid #D4B26A}.au{margin-top:18mm;font-size:12pt}.au span{font-size:9.5pt;color:#C9C3B6}
.part p{letter-spacing:.2em;font-size:9pt;color:#D4B26A}.part h1{font-size:24pt;margin:0}
.pg{break-after:page}.pg:last-child{break-after:auto}h2{font-size:18pt;line-height:1.2;margin:0 0 3.5mm;color:#1C2538;break-after:avoid}h3{font-size:12pt;color:#7A5B28;margin:4mm 0 2mm}
.k2{font-size:9pt;color:#7A5B28;margin:0 0 1mm}.q{font-style:italic;color:#3D4252;margin-bottom:3mm}.a{font-weight:700;line-height:1.45;margin-bottom:3.5mm}
.l{margin-bottom:2mm}.box{break-inside:avoid;background:#F3EEE2;padding:3mm 3.5mm 1mm;margin:3.5mm 0}.box p{margin-bottom:2mm;font-size:11pt;line-height:1.42;break-inside:avoid}
.small{break-before:avoid;font-size:9pt;line-height:1.45;color:#5C6170;margin-top:3mm}.share{break-inside:avoid;border:.3mm solid #D4B26A;padding:3mm;margin:4mm 0}
.toc ol{padding-left:6mm;margin:0}.toc li{margin-bottom:1.6mm}.toc .g{break-inside:avoid;line-height:1.55}'''
open('/tmp/booklet.html','w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>What the Bible’s Words Mean: Fifty Words and Ten Questions</title><style>{css}</style></head><body>{"".join(o)}</body></html>')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(); g.goto('file:///tmp/booklet.html'); g.pdf(path='/tmp/booklet.pdf',prefer_css_page_size=True,print_background=True,outline=True,tagged=True); b.close()
