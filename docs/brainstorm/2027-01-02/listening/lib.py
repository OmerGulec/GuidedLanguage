"""The translated sentences of the 27 December library, with today's English laid over it."""
import sqlite3, pickle, pathlib, re
from collections import defaultdict
R=pathlib.Path('/home/user/guidedlanguage'); K=pathlib.Path('/home/user/scratch/lib.pickle')
def load():
    if K.exists(): return pickle.loads(K.read_bytes())
    c=sqlite3.connect(f'file:{R}/data/packs/ja/pack.sqlite?mode=ro',uri=True)
    en=dict(c.execute("select passage,text from translations")); n0=len(en)
    line={(t,n):p for t,n,p in c.execute("select text,number,passage from lines")}
    done={t for (t,) in c.execute("select distinct text from line_translations")}
    added=set()
    for f in sorted((R/'content/ja/translations').glob('*/*.tsv')):
        text=None
        for l in f.read_text().splitlines():
            if l.startswith('## '): text=l[3:].strip(); continue
            a=l.split('\t',1)
            if text and len(a)==2 and a[0].isdigit() and a[1].strip():
                p=line.get((text,int(a[0])))
                if p and text not in done: added.add(text)
                if p: en.setdefault(p,a[1].strip())
    jp={}; src={}
    for p,s,t in c.execute("select id,source,text from passages"):
        if p in en: jp[p]=t; src[p]=s
    occ=defaultdict(list)
    for p,i,sp,a,b,pr in c.execute("select passage,item,spelling,start,end,probability from occurrences"):
        if p in en: occ[p].append((a,b,i,sp,pr))
    for v in occ.values(): v.sort()
    gr={i:(k,pos) for i,k,pos in c.execute("select id,kind,position from grammar")}
    print('with English in pack',n0,'now',len(en),'texts added',len(added))
    out=(jp,en,src,dict(occ),gr); K.write_bytes(pickle.dumps(out,5)); return out
if __name__=='__main__':
    import time; t=time.time(); jp,en,src,occ,gr=load(); print(len(jp),time.time()-t)
    from collections import Counter; print(Counter(src.values()))
    p=next(iter(jp)); print(jp[p],en[p],occ.get(p))
