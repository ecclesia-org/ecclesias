import re, unicodedata
L = dict(zip('abgdezhqiklmnxoprstufcyw', 'αβγδεζηθικλμνξοπρστυφχψω'))
U = dict(zip('ABGDEZHQIKLMNXOPRSTUFCYW', 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'))
SM, RO, AC, GR, CI, DI, IS = '̓', '̔', '́', '̀', '͂', '̈', 'ͅ'
MARK = {'v': AC, '\\': GR, "'": CI, 'j': SM, 'J': RO, '[': SM + AC, '{': RO + AC, ']': SM + GR, '}': RO + GR,
        '+': SM, '=': RO, '?': DI + AC, '|': IS}
CAP = {'!': SM, '@': RO, '#': SM + AC, '$': RO + AC, '%': SM + GR, '^': RO + GR, '&': SM + CI, '*': RO + CI}
def is_greek(t):
    if re.search(r'[;,<>\]&/]', t.rstrip(',')) and not re.fullmatch(r'[!@]?[A-Za-z\'"\[{}v?+|jJ]+', t): return False
    if re.search(r'[a-z][A-IK-Z]', t): return False          # 히브리어(역순 표기) 등
    if re.fullmatch(r'[A-Z][a-z]+,?', t) and not re.search(r'[vjJ\'"]', t): return False  # 영어 낱말
    return bool(re.fullmatch(r'[!@#$%^&*]?[A-Za-z\'"\[{}\]\\v?+|=]+', t))
def conv(t):
    out = []; pending = ''
    i = 0
    while i < len(t):
        ch = t[i]
        if ch in CAP and i + 1 < len(t) and t[i+1] in U:
            out.append(U[t[i+1]] + CAP[ch]); i += 2; continue
        if ch == '"': out.append('ς')
        elif ch in L: out.append(L[ch])
        elif ch in U: out.append(U[ch])
        elif ch in MARK and out:
            if unicodedata.normalize('NFD', out[-1])[0] in 'αεηιουωΑΕΗΙΟΥΩρΡ': out[-1] += MARK[ch]
        else: out.append(ch)
        i += 1
    s = ''.join(out)
    s = re.sub(r'σ$', 'ς', s)
    # 숨표는 악센트보다 먼저 (유니코드 정규 순서)
    s = unicodedata.normalize('NFC', unicodedata.normalize('NFD', s))
    return s
if __name__ == '__main__':
    for t in ['!Ihsou\'"', 'a[nqrwpo"', 'pathvr', 'ejgeivrw', 'oujranov"', 'pneu\'ma', 'uiJov"', 'aJmartiva', 'o[clo"', '@Hrwvdh"', 'a{gio"', 'prau?"', 'oi+\'ko"', 'ou+\'"', '@Ierosovluma', 'Galilaiva', 'gh\'', 'eidon', 'yuch', 'Charity,', 'qh;x]yI', '!d;a', 'Cristov"', 'u{dwr', '@Hsai?a"']:
        print(t, is_greek(t), conv(t) if is_greek(t) else '-')
