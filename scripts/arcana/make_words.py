import json, re, difflib
W = json.load(open('words_all.json'))
def ok(w):
    s = w['word']
    return re.fullmatch(r'[가-힣]+( [가-힣]+)?', s) and len(s.replace(' ', '')) <= 6
SAMPLE = ['아버지','어머니','땅','하늘','물','빵','포도주','불','피','빛','어두움','광야','산','바다','예루살렘','이스라엘','양','목자','반석','구름','별','해','나무','열매','씨','문','길','옷','금','소금','갈릴리','요단','비둘기','뱀','머리','손','발','눈','귀','입']
sel = [w for w in W if ok(w) and (len(w['items']) >= 3 or w['word'] in SAMPLE)]
def key(m):
    m = re.sub(r'\([^)]*\)', '', m)
    m = re.sub(r'(이같이|또는|즉|곧|그리고|이것은|그러므로|여기서|이렇게|모두|단순히)', '', m)
    return re.sub(r'[^가-힣]', '', m)
NEG = re.compile(r'거짓|악한|악에|악과|지옥|모독|더럽|위화|가증|음녀|정욕|탐욕|멸망|소멸|파멸|교만|위선')
out = []
merged_total = 0
for w in sel:
    items = []
    for it in w['items']:
        k = key(it['mean'])
        dup = None
        for j in items:
            if j['kind'] != it['kind']: continue
            kj = key(j['mean'])
            if k == kj or (len(k) > 4 and (k in kj or kj in k)) or difflib.SequenceMatcher(None, k, kj).ratio() >= 0.82:
                dup = j; break
        if dup:
            dup['hang'] = sorted(set(dup['hang'] + it['hang']))
            refs = [r for r in (dup['ref'] + '; ' + it['ref']).split('; ') if r]
            dup['ref'] = '; '.join(dict.fromkeys(refs))
            if len(it['mean']) < len(dup['mean']) and len(it['mean']) >= 4: pass
            merged_total += 1
        else:
            items.append(dict(it))
    items.sort(key=lambda i: (['최고의 뜻','속뜻','일반','반대의 뜻'].index(i['kind']), min(i['hang']) if i['hang'] else 9999))
    pos = [i for i in items if i['kind'] != '반대의 뜻' and not NEG.search(i['mean'])]
    summ = (pos or items)[0]['mean']
    out.append(dict(word=w['word'], summary=summ, items=items))
json.dump({"source": "『교회비의』 제1~3권 (마태복음 1~10장)", "words": out}, open('/home/claude/ecclesias/content/data/words.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), 'merged', merged_total, 'items', sum(len(w['items']) for w in out))
for w in out:
    if w['word'] in ('목자','광야','땅','아버지'): print(w['word'], len(w['items']), '|', w['summary'])
