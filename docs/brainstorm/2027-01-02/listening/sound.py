import sys,json,sqlite3,pathlib,re
from collections import Counter,defaultdict
sys.path.insert(0,'.')
from lib import load
jp,en,src,occ,gr=load()
R=pathlib.Path('/home/user/guidedlanguage'); c=sqlite3.connect(f'file:{R}/data/packs/ja/pack.sqlite?mode=ro',uri=True)
CPS=6.1e6/300/3600   # docs/voices.md: 6.1M characters, some 300 hours
MB=4300/300          # MB an hour, same place
def show(n,k,ch,sec=None): h=(sec or ch/CPS)/3600; print(f'{n}: {k} pieces, {ch/1e6:.2f}M characters, {h:.0f} h, {h*MB/1000:.2f} GB')
text=lambda ps:sum(len(jp[p]) for p in ps if p in jp)
pg={}
for f in (R/'content/ja/words').glob('words-*.json'):
    d=json.load(open(f)); 
    for x in (d if isinstance(d,list) else next(iter(d.values()))): pg[x['id']]=x
print('pages',len(pg)); show('words with が',len(pg),0,len(pg)*1.1)
s={x['passage'] for x in pg.values()}|{x['gap']['passage'] for x in pg.values() if x.get('gap')}
k=s&set(jp); show('sentences of the word pages',len(k),text(k)*len(s)/len(k)); print('missing from this library',len(s)-len(k))
ex=n=0
for f in (R/'content/ja/grammar').rglob('*.md'):
    for l in f.read_text().splitlines():
        if re.match(r'^\s*([-*>|]|\d+\.)',l) and re.search('[ぁ-ん]',l): n+=1; ex+=len(''.join(re.findall('[ぁ-んァ-ヶ一-龠ー々。、？！]',l)))
show('lines of Japanese in the lessons, at most',n,ex)
L=defaultdict(list)
for t,p in c.execute('select text,passage from lines order by text,number'): L[t].append(p)
S=dict(c.execute('select id,source from texts')); full={t:l for t,l in L.items() if all(p in en for p in l)}
for s0 in ('rpc','mpc','vn','scp','bsd','manga'):
    ts=[t for t in full if S[t]==s0]; u={p for t in ts for p in full[t]}; print(len(ts),'texts',end=' '); show(s0,len(u),text(u))
u={p for l in full.values() for p in l}; print(len(full),'texts',end=' '); show('all texts with English',len(u),text(u))
freq=Counter(i for o in occ.values() for i in {x[2] for x in o if x[2].startswith('w:')}); com={i for i,_ in freq.most_common(1500)}
t=[p for p in jp if src[p]=='tatoeba' and p in occ and all(i in com for a,b,i,x,y in occ[p] if i[:2] in('w:','u:'))]; show('Tatoeba within the 1,500 commonest',len(t),text(t))
