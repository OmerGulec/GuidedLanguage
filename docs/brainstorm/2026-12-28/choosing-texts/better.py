"""Chooses for good reading as well as for words: chats that stay with a subject and tell something, three at most on one subject, and mixes of chats and fiction."""
src_=open('/tmp/w/greedy3.py').read(); i=src_.index("    print('further spellings'"); 
exec(src_[:i].replace("if __name__=='__main__':","if True:",1))
import math,re as rx
C=[t for t in cand if kind(t)=='chat']
thing=np.array([i in W and W[i].role=='thing' for i in ids]); lead=(W[ids[0]] if ids[0] in W else None)
appear=collections.defaultdict(list)
for p,a_ in zip(ap.tolist(),ac.tolist()): appear[p].append(ci[a_])
L_={t:[set(appear[p]) for p in texts[t]] for t in C}
df=collections.Counter(w for t in C for w in set().union(*L_[t]) if thing[w]); nC=len(C)
common_={w for w,n in df.items() if n>nC*.12}
HELLO=rx.compile('こんにち|こんばん|おはよう|よろしく|宜しく|はじめまして|初めまして|ありがと|こちらこそ|お願いし|そうなんです|そうですね|そうですよね|なるほど|いいですね')
sub,feat={},{}
for t in C:
    c=collections.Counter(w for l in L_[t] for w in l if thing[w] and w not in common_)
    s=sorted(c,key=lambda w:-c[w]*math.log(nC/df[w])*(c[w]>1)); top3=s[:3]; sub[t]=s[0] if s and c[s[0]]>1 else None
    ls=[tx[p] for p in texts[t]]; n=len(ls)
    feat[t]=(sum(any(w in l for w in top3) for l in L_[t])/n, float(np.mean([len(x) for x in ls])), -sum(len(x)<14 or bool(HELLO.search(x) and len(x)<22) for x in ls)/n)
F_=np.array([feat[t] for t in C]); rk=F_.argsort(0).argsort(0)/len(C); q={t:float(v) for t,v in zip(C,(rk[:,0]*2+rk[:,1]+rk[:,2])/4)}
good=[t for t in C if q[t]>=np.median(list(q.values())) and sub[t] is not None]
fairset=set(fair); chats_all=[t for t in C if t in fairset]; chats_good=[t for t in good if t in fairset]; fic=[t for t in fair if kind(t)!='chat']
print('chats a third readable',len(chats_all),'and in the better half',len(chats_good),'fiction',collections.Counter(map(kind,fic)),{s:sum(size[t] for t in fic if kind(t)==s) for s in('scp','vn')})
start=tally(base_c,base_r,base_a)
def mix(chats,share_fic,total=600000,cap=3,label=''):
    c,r,a=base_c.copy(),base_r.copy(),base_a.copy(); left={'chat':total*(1-share_fic),'fic':total*share_fic} if share_fic is not None else {'chat':9**9,'fic':9**9}; out=[]; done=0; subj=collections.Counter(); tot=0
    g_=lambda t:sum(U(c[w]+n)-U(c[w]) for w,n in TC[t].items() if c[w]<10)+sum(U(r[w]+n)-U(r[w]) for w,n in TR[t].items() if r[w]<10)
    h=[(-g_(t)/(size[t]+100),t) for t in chats+fic]; heapq.heapify(h)
    while h and done<total:
        _,t=heapq.heappop(h); k='chat' if kind(t)=='chat' else 'fic'
        if left[k]<=0 or (k=='chat' and cap and sub[t] is not None and subj[sub[t]]>=cap): continue
        g=g_(t); s=g/(size[t]+100)
        if h and s<-h[0][0]-1e-12: heapq.heappush(h,(-s,t)); continue
        for A,B in((c,TC),(r,TR),(a,TA)):
            for w,n in B[t].items(): A[w]+=n
        out.append(t); done+=size[t]; left[k]-=size[t]; tot+=g
        if k=='chat': subj[sub[t]]+=1
    n=tally(c,r,a); ks=collections.Counter(map(kind,out)); fl=sum(size[t] for t in out if kind(t)!='chat')/done
    print(f'{label:46} worth {tot:4.0f}',dict(ks),f'fiction {fl:.0%} of the length',*(f'{x}+{n[x]-start[x]}' for x in('cards3','cards10','read1','read10','any10','n2cards3','n2read1','gram10')),flush=True); return out
res={}
res['all']=mix(chats_all,None,cap=0,label='words alone')
res['cap']=mix(chats_all,None,label='three to a subject')
res['good']=mix(chats_good,None,label='better chats, three to a subject')
for s in(.4,.5,.6,.75): res[s]=mix(chats_good,s,label=f'the same, fiction {s:.0%}')
name=lambda w:(W[ids[w]].spellings or W[ids[w]].readings)[0]
sc=collections.Counter(name(sub[t]) for t in res['all'] if kind(t)=='chat' and sub[t] is not None); print('subjects of the words-alone list',sc.most_common(25),'none',sum(sub[t] is None for t in res['all'] if kind(t)=='chat'))
f1=set(t for t in res['all'] if kind(t)=='chat'); print('of its chats in the better half',round(sum(t in set(good) for t in f1)/len(f1),2))
random.seed(3); o=sorted(chats_all,key=lambda t:q[t])
for lab,pool_ in(('LOW',o[:400]),('MIDDLE',o[len(o)//2-150:len(o)//2+150]),('HIGH',o[-400:])):
    for t in random.sample(pool_,2): print(lab,t,round(q[t],2),name(sub[t]) if sub[t] is not None else '-',' / '.join(tx[p] for p in texts[t][4:17])[:330])
pickle.dump(dict(res=res,q=q,sub={t:(None if s is None else name(s)) for t,s in sub.items()},share=share,size=size,TC={t:TC[t] for t in chats_good+fic},TR={t:TR[t] for t in chats_good+fic},TA={t:TA[t] for t in chats_good+fic},base=(base_c,base_r,base_a),chats_good=chats_good,fic=fic,texts={t:[tx[p] for p in texts[t]] for t in chats_good+fic}),open('/tmp/w/better.pkl','wb'))
print(time.time()-t0)
