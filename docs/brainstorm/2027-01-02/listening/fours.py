import sys,json,sqlite3,random,re
from collections import defaultdict,Counter
from itertools import combinations
sys.path.insert(0,'/home/user/scratch')
from lib import load
jp,en,src,occ,gr=load()
STYLE={"da","desu","masu","ne","yo","copula-forms","sentence-shape","masu-stem","yone","na","wa","kana","sa","zo","ze","no"}
c=sqlite3.connect('file:/home/user/guidedlanguage/data/packs/ja/pack.sqlite?mode=ro',uri=True)
read={}; role={}
for i,r,ro in c.execute("select id,readings,role from words"):
    r=json.loads(r); read[i]=r[0] if r else ''; role[i]=ro
print(Counter(role.values()).most_common(6))
kata=lambda s:''.join(chr(ord(x)-96) if 'ァ'<=x<='ヶ' else x for x in s)
def close(a,b):
    a,b=kata(a),kata(b)
    if a==b or not a or not b: return False
    if len(a)==len(b): return sum(x!=y for x,y in zip(a,b))==1 and len(a)>1
    if abs(len(a)-len(b))>1: return False
    s,l=sorted((a,b),key=len); return len(s)>1 and any(l[:k]+l[k+1:]==s for k in range(len(l)))
norm=lambda s: re.sub(r"[^a-z0-9 ]","",s.lower()).strip()
# rest of the words -> word -> forms -> passages
T=defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
sizes=Counter()
for p,o in occ.items():
    ws=sorted({(a,i) for a,b,i,sp,pr in o if i.startswith(('w:','u:'))}); ids=[i for a,i in ws]
    if not ids or len(ids)>7: continue
    f=frozenset(i.split('.')[0] for a,b,i,sp,pr in o if i in gr)-STYLE
    for k in range(len(ids)): T[tuple(sorted(ids[:k]+ids[k+1:]))][ids[k]][f].append(p)
fours=threes=0; bysize=Counter(); ex=[]; words=Counter(); forms=Counter(); three_ex=Counter(); sets=set()
for rest,by in T.items():
    cand=[w for w in by if len(by[w])>=2]
    L=list(by)
    for w1,w2 in combinations(L,2):
        if len(by[w1])<1 or len(by[w2])<1: continue
        both=by[w1].keys()&by[w2].keys()
        if not both or not close(read.get(w1,''),read.get(w2,'')): continue
        if len(both)>=2:
            for f1,f2 in combinations(sorted(both,key=sorted),2):
                fours+=1; bysize[len(rest)+1]+=1; words[tuple(sorted((w1,w2)))]+=1; forms[tuple(sorted(f1^f2))]+=1
                ex.append((rest,w1,w2,f1,f2))
        threes+=sum(len((by[w1].keys()|by[w2].keys())-{f}) for f in both)
print('fours',fours,'by words in the sentence',sorted(bysize.items()),'threes (one corner unwritten)',threes)
name=lambda i: read.get(i,i)
print('word pairs',len(words),[(name(a),name(b),n) for (a,b),n in words.most_common(25)])
print('form diffs',len(forms),forms.most_common(15))
random.seed(4)
def show(x):
    rest,w1,w2,f1,f2=x
    return ' || '.join(f"{jp[p]} = {en[p]}" for p in (random.choice(T[rest][w][f]) for w in (w1,w2) for f in (f1,f2)))
for x in random.sample(ex,14): print('-',show(x))
print('3+ words:'); big=[x for x in ex if len(x[0])>=2]
for x in random.sample(big,min(12,len(big))): print('-',show(x))
