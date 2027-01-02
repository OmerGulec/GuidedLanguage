"""Of the lines of the texts that may be offered: in how many does the last verb or adjective carry a form that turns the meaning."""
import sys,sqlite3,random
from collections import Counter
sys.path.insert(0,'.')
from lib import load
jp,en,src,occ,gr=load()
c=sqlite3.connect('file:/home/user/guidedlanguage/data/packs/ja/pack.sqlite?mode=ro',uri=True)
role=dict(c.execute('select id,role from words'))
PLAIN={"da","desu","masu","ne","yo","copula-forms","sentence-shape","masu-stem","yone","na","wa","kana","sa","zo","ze","no","ka","na-final","mo","ga","o","ni","de","to","te","wa","e","relative","adverbial","kosoado","mon"}
freq=Counter(i for o in occ.values() for i in {x[2] for x in o if x[2].startswith('w:')}); com={i for i,_ in freq.most_common(3750)}
n=k=0; forms=Counter(); ex=[]
for p,o in occ.items():
    if src[p]=='tatoeba': continue
    w=[z for z in o if z[2][:2] in('w:','u:')]
    if len(w)<2 or not all(z[2] in com for z in w): continue
    n+=1; v=[z for z in w if role.get(z[2]) in('action','describing')]
    if not v: continue
    a=v[-1][0]; f={z[2].split('.')[0] for z in o if z[0]>=v[-1][0] and z[2] in gr}-PLAIN
    if f and len(jp[p])-a<=16: k+=1; forms.update(f); ex.append(jp[p][a:])
print(n,k,round(k/n,2),len(forms),forms.most_common(25)); random.seed(1); print(random.sample(ex,15))
