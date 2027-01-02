"""Pairs and sets of four in today's translated sentences. Twins: same content words, other grammar, other English.
Fours: A(word 1, form 1) B(word 1, form 2) C(word 2, form 1) D(word 2, form 2), all real, word 1 and 2 sounding close."""
import random, re, sys
from collections import Counter, defaultdict
from itertools import combinations
sys.path.insert(0,'/home/user/scratch')
from lib import load
jp,en,src,occ,gr=load()
import pickle,sqlite3
STYLE={"da","desu","masu","ne","yo","copula-forms","sentence-shape","masu-stem","yone","na","wa","kana","sa","zo","ze","no"}
SECTION=lambda f: pos.get(f,999)
pos={}
for g,(k,p) in gr.items():
    f=g.split('.')[0]
    if p is not None: pos[f]=min(pos.get(f,999),p)
norm=lambda s: re.sub(r"[^a-z0-9 ]","",s.lower()).strip()
groups=defaultdict(list); 
for p,o in occ.items():
    words=tuple(sorted({(a,i) for a,b,i,sp,pr in o if i.startswith(('w:','u:'))}))
    forms=frozenset(i.split('.')[0] for a,b,i,sp,pr in o if i in gr)
    key=tuple(sorted(i for a,i in words))
    if key: groups[key].append((p,forms))
n=mini=0; size=Counter(); form=Counter(); pool=[]; random.seed(20270102); band=Counter()
for key,m in groups.items():
    if len(m)<2: continue
    for (a,fa),(b,fb) in combinations(m[:40],2):
        d=(fa^fb)-STYLE
        if not d or norm(en[a])==norm(en[b]): continue
        n+=1; size[min(len(key),5)]+=1
        if len(d)==1: mini+=1; form[next(iter(d))]+=1
        if random.random()<0.02: pool.append((a,b,sorted(d)))
print('pairs',n,'one form apart',mini,'by words',sorted(size.items()))
print('top',form.most_common(12),'share',sum(c for _,c in form.most_common(9))/mini)
pickle.dump([(jp[a],en[a],jp[b],en[b],d) for a,b,d in pool],open('/home/user/scratch/pairs.pickle','wb'))
for x in random.sample(pool,40): a,b,d=x; print('|'.join([jp[a],en[a],jp[b],en[b],','.join(d)]))
