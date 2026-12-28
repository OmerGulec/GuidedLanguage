exec(open('/tmp/w/base.py').read())
import heapq,random
t0=time.time()
M=pickle.load(open('/tmp/w/model.pkl','rb')); globals().update({k:M[k] for k in M})
G,gr=pickle.load(open('/tmp/w/gr.pkl','rb'))
ids=sorted({c[0] for c in cols}); ix={i:n for n,i in enumerate(ids)}
ci=np.array([ix[c[0]] for c in cols]); NC=len(cols)
u=np.unique(ap.astype(np.int64)*len(ids)+ci[ac]); f=np.bincount(u%len(ids),minlength=len(ids)); freq={i:int(f[ix[i]]) for i in ids}
order,pages,n2=targets(list(W.values()),freq); order=[i for i in order if i in ix]; T=len(order); N2=np.array([i in n2 for i in order])
BIG=10**6; tr={i:n for n,i in enumerate(order)}
cc=np.bincount(ac,minlength=NC); card={}
for n,(i,s) in enumerate(cols):
    if i in tr and (i not in card or cc[n]>cc[card[i]]): card[i]=n
crank=np.full(NC,BIG); ctar=np.full(NC,-1)
for n,(i,s) in enumerate(cols):
    if i in grammar: crank[n]=-1
    elif i in tr and (s is None or card[i]==n): crank[n]=tr[i]
for i,n in card.items(): ctar[n]=tr[i]
ar=crank[ac]; o=np.lexsort((ar,ap)); aps,ars=ap[o],ar[o]
last=np.r_[aps[1:]!=aps[:-1],True]; prev=np.r_[False,aps[1:]==aps[:-1]]
top=np.full(NP,-1); top[aps[last]]=ars[last]; sec=np.full(NP,-1); x=np.flatnonzero(last&prev); sec[aps[x]]=ars[x-1]
LATE=1000
rows=np.flatnonzero((ctar[ac]>=0)&(pw[ap]>1)); rp,rt,rr=ap[rows],ctar[ac[rows]],ar[rows]
oth=np.where(rr==top[rp],sec[rp],top[rp]); ok=oth<=np.maximum(rr+LATE,1000)
# per sentence: the words whose card can show it
usable=collections.defaultdict(list)
for p,t in zip(rp[ok].tolist(),rt[ok].tolist()): usable[p].append(t)
# every word of the path in a sentence, for what is met in reading
held=collections.defaultdict(list)
for p,t in zip(rp.tolist(),rt.tolist()): held[p].append(t)
for p,ks in gr.items():
    if pw[p]>1:
        held[p]=held[p]+[T+k for k in ks]
        if top[p]<BIG: usable[p]=usable[p]+[T+k for k in ks]
NT=T+len(G)
un=np.bincount(ap,weights=pr*(ar==BIG),minlength=NP); iw=(ar>=0)
def lines_at(text,k,need=None):
    """the lines of a text read once k words are known: its stretches, longest first"""
    raise NotImplementedError
words=np.bincount(ap,weights=iw,minlength=NP)
snaps=(1000,2000,3000,4000,5000,T)
rd={}
for k in snaps:
    miss=np.bincount(ap,weights=pr*(ar>=k),minlength=NP); known=np.bincount(ap,weights=iw*(ar<k),minlength=NP)
    rd[k]=((miss<1.5),(known-.95*words))
from core.stretches import _longest
def covered(text,k):
    r,m=rd[k]; ls=texts[text]; got=set(); m=m.tolist() if not isinstance(m,list) else m; rd[k]=(r,m)
    while True:
        best=None; run=[]
        for n,p in [*enumerate(ls),(len(ls),-1)]:
            if p>=0 and (pw[p]<3 or p in got): continue
            if p>=0 and r[p]: run.append(n); continue
            c=_longest(run,ls,m)
            if c and c[2]>=3 and (best is None or c[2]>best[2]): best=c
            run=[]
        if best is None: return got
        got|={ls[n] for n in range(best[0],best[1]+1)}
size={t:sum(len(tx[p]) for p in ls) for t,ls in texts.items()}
from pipeline.scripts import read_translations
from pipeline.library import TRANSLATIONS,left_out
done=set(read_translations(TRANSLATIONS,'*/*.tsv')); lo=left_out()
english={t for t in texts if t in done or t.split('-')[0] in('bsd','manga')}
pool=[t for t in texts if t not in english and t not in lo and size[t]]
S={'rpc':'chat','mpc':'chat','vn':'vn','scp':'scp','bsd':'work','manga':'manga'}; kind=lambda t:S[t.split('-')[0]]
if __name__=='__main__': print('english',collections.Counter(map(kind,english)),'pool',collections.Counter(map(kind,pool)),{s:sum(size[t] for t in pool if kind(t)==s) for s in('chat','vn','scp')},'targets',T,'points',len(G),time.time()-t0,flush=True)
