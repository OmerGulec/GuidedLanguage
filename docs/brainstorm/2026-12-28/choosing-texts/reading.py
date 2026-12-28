"""What a learner who does as told reads by day 650, by the app's own rule (009): the source with the fewest turns, its longest stretch, lines read before not counted; ten words a day known the day they come, grammar known."""
exec(open('/tmp/w/pick.py').read().split("if __name__=='__main__':")[0])
import sys
from multiprocessing import Pool
Gr=pickle.load(open('/tmp/w/greedy.pkl','rb')); R_=Gr['R']
def upto(l,m):
    d=0; o=[]
    for t in l:
        if d>=m: break
        o.append(t); d+=size[t]
    return o
STEP=10; DAYS=650
def best(t,r,m,read):
    ls=texts[t]; b=None; run=[]
    for n,p in [*enumerate(ls),(len(ls),-1)]:
        if p>=0 and (pw[p]<3 or p in read): continue
        if p>=0 and r[p]: run.append(n); continue
        if len(run)>=3:
            c=_longest(run,ls,m)
            if c and c[2]>=3 and (b is None or c[2]>b[2]): b=c
        run=[]
    return b
def learn(a):
    label,extra,by_need=a; stock=sorted(english|set(extra)); by=collections.defaultdict(list)
    for t in stock: by[t.split('-')[0]].append(t)
    read=collections.defaultdict(set); turns=collections.Counter(); wordsread=collections.Counter(); met=collections.Counter(); seen=set(); chosenread=0; dry={}; out=[]; ex=set(extra); marks={}
    for d in range(30,DAYS,STEP):
        k=min(d*10,T)
        miss=np.bincount(ap,weights=pr*(ar>=k),minlength=NP); r=(miss<1.5).tolist(); m=(np.bincount(ap,weights=iw*(ar<k),minlength=NP)-.95*words).tolist()
        heaps={s:[] for s in by}
        def score(t,b):
            if not by_need: return -b[2]
            ps={texts[t][n] for n in range(b[0],b[1]+1)}-seen; g=collections.Counter(x for p in ps for x in held.get(p,()) if x<k or x>=T)
            return -sum(sum(1/(met[x]+i+1) for i in range(min(n,3))) for x,n in g.items() if met[x]<10)/(sum(pw[p] for p in ps)+20)
        for s,ts in by.items():
            for t in ts:
                b=best(t,r,m,read[t])
                if b: heaps[s].append((score(t,b),t,b))
            heapq.heapify(heaps[s])
            if not heaps[s]: dry.setdefault(s,[]).append(d)
        need=(100+2*d)*STEP; again=[]
        while need>0:
            c=[s for s in heaps if heaps[s]]
            if not c: break
            s=min(c,key=lambda s:(turns[s],heaps[s][0][0],s))
            v,t,b=heapq.heappop(heaps[s])
            if by_need:
                n=score(t,b)
                if heaps[s] and n>heaps[s][0][0]+1e-12: heapq.heappush(heaps[s],(n,t,b)); continue
            turns[s]+=1
            ps={texts[t][n] for n in range(b[0],b[1]+1)}; w=int(sum(pw[p] for p in ps)); need-=w; wordsread[s]+=w; chosenread+=w*(t in ex)
            for p in ps-seen:
                for x in held.get(p,()): met[x]+=1
            seen|=ps; read[t]|=ps
            b=best(t,r,m,read[t])
            if b: heapq.heappush(heaps[s],(score(t,b),t,b))
        if d+STEP in(100,200,300,400,500,650): marks[d+STEP]={s:wordsread[s]//1000 for s in by}
    a_=np.array([met[i] for i in range(NT)]); n=np.r_[N2,np.zeros(NT-T,bool)]
    return label,len(extra),marks,'chosen words read',chosenread,'days with nothing left',{s:(v[0],len(v)*STEP) for s,v in dry.items()},'met 1+/3+/10+',[int((a_[:T]>=x).sum()) for x in(1,3,10)],'N2',[int((a_[n]>=x).sum()) for x in(1,3,10)],'grammar points 1+/3+',[int((a_[T:]>=x).sum()) for x in(1,3)]
if __name__=='__main__':
    jobs=[('as it is',[],False),('as it is, texts picked for the words',[],True)]
    for b in (int(x) for x in sys.argv[2:]):
        u=upto(R_[sys.argv[1]],b*10000); jobs+=[(f'{sys.argv[1]} {b} batches',u,False),(f'{sys.argv[1]} {b} batches, texts picked for the words',u,True)]
    with Pool(4) as p:
        for x in p.imap(learn,jobs): print(*x,flush=True)
    print(time.time()-t0)
