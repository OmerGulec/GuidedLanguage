exec(open('/tmp/w/pick.py').read())
import multiprocessing; Pool=multiprocessing.get_context('fork').Pool
from pipeline.novels import SEXUAL,SUGGESTIVE
def cov(a): t,k=a; return a,covered(t,k)
if __name__=='__main__':
    flagged={t for t in pool if kind(t)=='scp' and (SEXUAL.search(s:=' '.join(tx[p] for p in texts[t])) or len(SUGGESTIVE.findall(s))>1)}
    serial={t for t in pool if kind(t)=='scp' and re_.search(about.get(t,''))} if (re_:=__import__('re').compile(r'後編|中編|下巻|第[2-9二三四五六七八九十]+[話章回部]|[Pp]art[ .]?[2-9]|その[2-9二三四五]|[#＃][2-9]|[ 　:：-][2-9２-９], by|[2-9２-９]話')) else set()
    print('scp left out by words',len(flagged),'later parts of a series',len(serial),flush=True)
    markup=re_.__class__ and __import__('re').compile(r'\[\[|@import|CSS|インポート|プルダウン|リロード|ネタバレ|»|クリック|スクロール|ゐ|ゑ|画像を|この画像|下の画像')
    broken={t for t in pool if kind(t)=='scp' and markup.search(' '.join(tx[p] for p in texts[t]))}
    hand=set(open('/tmp/w/hand.txt').read().split())
    print('leftovers of a page, or its pictures',len(broken),'by hand',len(hand),flush=True)
    cand=[t for t in pool if t not in flagged|serial|broken|hand]
    jobs=[(t,T) for t in english]+[(t,k) for t in cand for k in (T,)]
    with Pool(4) as p: CV=dict(p.imap_unordered(cov,jobs,chunksize=100))
    print('covered',time.time()-t0,flush=True)
    base_c=np.zeros(NT,int); base_r=np.zeros(NT,int); base_a=np.zeros(NT,int)
    ps={p for p in range(NP) if src[p]=='tatoeba' and el[p]}|{p for t in english for p in texts[t]}
    for p in ps:
        for w in usable.get(p,()): base_c[w]+=1
    seen_r=set().union(*(CV[t,T] for t in english)); seen_a={p for t in english for p in texts[t]}
    for p in seen_r:
        for w in held.get(p,()): base_r[w]+=1
    for p in seen_a:
        for w in held.get(p,()): base_a[w]+=1
    def tally(c,r,a):
        w=slice(0,T); g=slice(T,NT); n=np.r_[N2,np.zeros(NT-T,bool)]
        return dict(cards3=int((c[w]>=3).sum()),cards10=int((c[w]>=10).sum()),read1=int((r[w]>=1).sum()),read10=int((r[w]>=10).sum()),any10=int((a[w]>=10).sum()),n2cards3=int((c[n]>=3).sum()),n2cards10=int((c[n]>=10).sum()),n2read1=int((r[n]>=1).sum()),n2read10=int((r[n]>=10).sum()),gram10=int((r[g]>=10).sum()),gram3=int((r[g]>=3).sum()))
    print('now',tally(base_c,base_r,base_a),'N2 words',int(N2.sum()))
    H=np.r_[0,np.cumsum(1/np.arange(1,11))]
    TC={t:collections.Counter(w for p in set(texts[t]) for w in usable.get(p,())) for t in cand}
    TR={t:collections.Counter(w for p in CV[t,T] for w in held.get(p,())) for t in cand}
    TA={t:collections.Counter(w for p in set(texts[t]) for w in held.get(p,())) for t in cand}
    counted={t:sum(pw[p]>=3 for p in texts[t]) for t in cand}
    share={t:sum(p in CV[t,T] for p in texts[t])/max(1,counted[t]) for t in cand}
    U=lambda n:H[min(n,10)]
    def run(ts,wc,wr,limit,label,greedy=True,step=100000,quiet=False,after=()):
        c,r,a=base_c.copy(),base_r.copy(),base_a.copy()
        for t in after:
            for w,n in TC[t].items(): c[w]+=n
            for w,n in TR[t].items(): r[w]+=n
            for w,n in TA[t].items(): a[w]+=n
        chosen=[]; done=0; nxt=step; tot=0; kinds=collections.Counter(); prevU=0; start=tally(c,r,a)
        def gain(t):
            return sum(wc*(U(c[w]+n)-U(c[w])) for w,n in TC[t].items() if c[w]<10)+sum(wr*(U(r[w]+n)-U(r[w])) for w,n in TR[t].items() if r[w]<10)
        if greedy: h=[(-gain(t)/(size[t]+100),t) for t in ts]; heapq.heapify(h)
        it=iter(ts); out=[]
        while done<limit:
            if greedy:
                if not h: break
                _,t=heapq.heappop(h); g=gain(t)
                if h and g/(size[t]+100)<-h[0][0]-1e-12: heapq.heappush(h,(-g/(size[t]+100),t)); continue
            else:
                t=next(it,None)
                if t is None: break
                g=gain(t)
            for w,n in TC[t].items(): c[w]+=n
            for w,n in TR[t].items(): r[w]+=n
            for w,n in TA[t].items(): a[w]+=n
            tot+=g; done+=size[t]; chosen.append(t); kinds[kind(t)]+=1
            if done>=nxt:
                n=tally(c,r,a); out.append((done//10000,len(chosen),dict(kinds),round((tot-prevU),0),{k:n[k]-start[k] for k in n})); prevU=tot; nxt+=step
        if not quiet:
            print('\n'+label)
            for x in out: print(' batches',x[0],'texts',x[1],x[2],'worth',x[3],*(f'{k}+{v}' for k,v in x[4].items()))
        return chosen
    fair=[t for t in cand if share[t]>=1/3 and len(CV[t,T])>=5]
    print('candidates',collections.Counter(map(kind,cand)),'a third readable by the end',collections.Counter(map(kind,fair)),flush=True)
    print('further spellings',len(extra_sp),sorted(extra_sp,key=lambda x:-x[1])[:12])
    allk=collections.Counter(map(kind,[t for t in pool if t not in flagged])); print('share of those without English a third readable',{s:round(sum(share.get(t,0)>=1/3 for t in cand if kind(t)==s)/sum(kind(t)==s for t in cand),2) for s in('chat','vn','scp')})
    first=pickle.load(open('/tmp/w/chosen.pkl','rb'))[0]; assert all(t in TC for t in first)
    def upto(l,m):
        d=0; o=[]
        for t in l:
            if d>=m: break
            o.append(t); d+=size[t]
        return o
    full=sum(size[t] for t in first)-1
    run(first,1,1,full,'the first choice',False,step=full)
    if SPELL:
        new=upto(run(fair,1,1,700000,'chosen again'),600000)
        s=set(new)&set(first); print('of the first in the new',len(s),'of',len(first),'by length',round(sum(size[t] for t in s)/full,2),'new texts',len(set(new)-s),collections.Counter(map(kind,new)))
        more=run([t for t in fair if t not in set(first)],1,1,400000,'on top of the first choice',after=first)
        pickle.dump(dict(new=new,more=more,share=share,size=size),open('/tmp/w/again.pkl','wb'))
        # going in order
        cw=np.bincount(ci[ac],minlength=len(ids)); common=np.zeros(len(ids),bool); w_=np.array([i[:2] in('w:','u:') for i in ids]); common[np.argsort(-cw*w_)[:1000]]=True
        e1=np.bincount(ap,weights=common[ci[ac]],minlength=NP); e2=np.bincount(ap,weights=w_[ci[ac]],minlength=NP)
        ease={t:e1[texts[t]].sum()/max(1,e2[texts[t]].sum()) for t in cand}
        for q in('stories','chats'): run(sorted([t for t in cand if (kind(t)=='chat')==(q=='chats')],key=lambda t:-ease[t]),1,1,600000,q+' in order',False,step=600000)
    else:
        A=pickle.load(open('/tmp/w/again.pkl','rb')); n=sum(size[t] for t in A['new'])-1; run(A['new'],1,1,n,'the new choice, in the app as it is',False,step=n)
    print(time.time()-t0)
