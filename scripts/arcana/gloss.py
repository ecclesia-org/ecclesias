import re
# 매우 중요한 교리 용어만, 한자와 영문을 함께 (본서 표기 " . " 구분 방식)
G = [('신령인성', '神靈人性 . Divine Human'), ('신령존재', '神靈存在 . Divine Esse'), ('신령선', '神靈善 . Divine Good'),
     ('신령진리', '神靈眞理 . Divine Truth'), ('신령사랑', '神靈愛 . Divine Love'), ('신령지혜', '神靈智慧 . Divine Wisdom'),
     ('중생', '重生 . Regeneration'), ('영화', '榮化 . Glorification'), ('표징', '表徵 . Representation'),
     ('표의', '表意 . Signification'), ('대응', '對應 . Correspondence'), ('입류', '入流 . Influx'),
     ('기억지', '記憶知 . Memory-knowledge'), ('인애', '隣愛 . Charity'), ('고유속성', '固有屬性 . Proprium'),
     ('전유', '專有 . Appropriation'), ('천적', '天的 . Celestial'), ('성언', '聖言 . the Word'),
     ('자기사랑', '自己愛 . Love of Self'), ('세상사랑', '世上愛 . Love of the World')]
MAX = 5
def gloss(html):
    parts = re.split(r'(<p>.*?</p>)', html, flags=re.S)
    done = set(); count = 0
    # 이미 병기된 용어는 건너뜀
    for term, _ in G:
        if re.search(re.escape(term) + r'\s*\(', html): done.add(term)
    for i, seg in enumerate(parts):
        if not seg.startswith('<p>') or 'class="mute"' in seg: continue
        pc = 0
        for term, g in G:
            if count >= MAX or pc >= 2: break
            if term in done: continue
            # 앞 글자가 한글이면 다른 낱말의 일부 (예: '고유속성'의 일부가 아닌지)
            m = re.search(r'(?<![가-힣])' + re.escape(term) + r'(?!\s*\()', seg)
            if term in ('영화', '표의', '전유', '천적', '대응', '성언', '인애', '중생'):
                m = re.search(r'(?<![가-힣])' + re.escape(term) + r'(?=[되된되하한인을의에과은이와적,\s.])', seg)
            if not m: continue
            seg = seg[:m.end()] + f'({g})' + seg[m.end():]
            done.add(term); count += 1; pc += 1
        parts[i] = seg
    return ''.join(parts)
