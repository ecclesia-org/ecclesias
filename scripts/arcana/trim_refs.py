import re,sys,glob,json
LABELS=r'(본서|AC|AE|AR|HH|TCR|DP|DLW|NJFD|NJHD|CL|BE|LJ|CLJ|WH|EU|ISB|Ath|DLDW|PTW)'
BR=re.compile(r'\((?=[^()]*?'+LABELS.replace('(','(?:',1)+r')([^()]*?\d[^()]*?)\)')
SEG=re.compile(LABELS+r'\s*((?:\d+(?:\s*-\s*\d+)?\s*[.,]?\s*)+)')
NUM=re.compile(r'\d+(?:\s*-\s*\d+)?')
def allowed(n):
    a=int(re.match(r'\d+',n).group())
    return 1<=a<=1676 or 6074<=a<=6357 or 9202<=a<=11466
def parse(inner):
    segs=[]
    for m in SEG.finditer(inner):
        nums=[re.sub(r'\s+','',x) for x in NUM.findall(m.group(2))]
        segs.append([m.group(1),nums])
    last=list(SEG.finditer(inner))
    if not last: return None
    end=last[-1].end(); tail=inner[end:]
    # tail like '항 참조' / ' 항' — keep space style
    m=re.match(r'\s*(항.*)$',tail.strip()) 
    lead=inner[:last[0].start()]
    if lead.strip(): return None   # 앞에 다른 글이 있으면 건드리지 않음
    sp=' ' if re.search(r'\d\s+항',inner) else ''
    return segs, sp+tail.strip()
def render(segs,tail):
    parts=[f"{lab} "+". ".join(nums) for lab,nums in segs if nums]
    if not parts: return None
    return "("+". ".join(parts)+tail+")"
def process(text, limit=9):
    brs=[]
    for m in BR.finditer(text):
        r=parse(m.group(1))
        if r: brs.append([m,r[0],r[1]])
    log={'removed_bonseo':[], 'before':0,'after':0}
    for b in brs:
        for seg in b[1]:
            log['before']+=len(seg[1])
            if seg[0]=='본서':
                keep=[n for n in seg[1] if allowed(n)]
                log['removed_bonseo']+= [n for n in seg[1] if not allowed(n)]
                seg[1]=keep
    brs=[b for b in brs] 
    total=sum(len(s[1]) for b in brs for s in b[1])
    live=[b for b in brs if any(s[1] for s in b[1])]
    quota={id(b):0 for b in live}
    budget=limit
    # 1차: 괄호마다 1개씩(앞에서부터)
    for b in live:
        if budget==0: break
        quota[id(b)]=1; budget-=1
    # 2차: 남은 몫을 앞 괄호부터 고르게
    changed=True
    while budget>0 and changed:
        changed=False
        for b in live:
            if budget==0: break
            if quota[id(b)]<sum(len(s[1]) for s in b[1]):
                quota[id(b)]+=1; budget-=1; changed=True
    new=text; offset=0
    for b in brs:
        q=quota.get(id(b),0)
        segs=[[l,list(n)] for l,n in b[1]]
        # 괄호 안에서 묶음(본서·AC…)을 번갈아 고름
        pick={i:[] for i in range(len(segs))}; idx=[0]*len(segs); c=0
        while c<q:
            moved=False
            for i,(l,n) in enumerate(segs):
                if c<q and idx[i]<len(n):
                    pick[i].append(n[idx[i]]); idx[i]+=1; c+=1; moved=True
            if not moved: break
        segs=[[l,pick[i]] for i,(l,n) in enumerate(segs)]
        rep=render(segs,b[2]) if q>0 else None
        log['after']+=sum(len(p) for p in pick.values()) if q>0 else 0
        m=b[0]; s,e=m.start()+offset,m.end()+offset
        if rep is None:
            # 괄호째 지움(앞 빈칸 하나도)
            s2=s-1 if s>0 and new[s-1]==' ' else s
            new=new[:s2]+new[e:]; offset-=(e-s2)
        else:
            new=new[:s]+rep+new[e:]; offset+=len(rep)-(e-s)
    return new,log
if __name__=='__main__':
    tot={'files':0,'changed':0}
    rep=[]
    for f in sorted(glob.glob(sys.argv[1]+'/content/posts/arcana-v*.md')):
        t=open(f,encoding='utf-8').read()
        n,log=process(t)
        tot['files']+=1
        if n!=t:
            tot['changed']+=1
            rep.append((f.split('/')[-1],log['before'],log['after'],log['removed_bonseo']))
            if len(sys.argv)>2 and sys.argv[2]=='write': open(f,'w',encoding='utf-8').write(n)
    print(tot)
    for r in rep: print(r)
