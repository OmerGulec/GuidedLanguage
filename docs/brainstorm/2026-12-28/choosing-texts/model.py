"""The library as arrays: every text with its lines, every sentence with the words it needs, and for each wanted word the sentences its card could show. Old pack for chats, novels, work, manga, Tatoeba; the SCP stories analysed anew."""
exec(open('/tmp/w/base.py').read())
import os
C='/tmp/w/model.pkl'
def make():
    pack,el,words=pickle.load(open('/tmp/w/old.pkl','rb')); W={w.id:w for w in words}
    from store.texts import open_texts
    import sqlite3
    db=sqlite3.connect('file:'+R+'data/packs/ja/pack.sqlite?mode=ro',uri=True)
    pid={p:i for i,p in enumerate(pack.passages)}
    cols=[(c.item,c.spelling) for c in pack.columns]; cx={c:i for i,c in enumerate(cols)}
    ap=[pack.appearance_passages]; ac=[pack.appearance_columns]; pr=[pack.appearance_probabilities]
    pw=pack.passage_words.tolist(); src=[pack.sources[i] for i in pack.passage_sources]; el=el.tolist()
    texts={t:[int(x) for x in pack.text_lines[pack.text_starts[n]:pack.text_starts[n+1]]] for n,t in enumerate(pack.texts)}
    offered={t for t,o in zip(pack.texts,pack.text_offered) if o}
    body=dict(db.execute("select id,text from passages where source!='tatoeba'")); tx={pid[p]:s for p,s in body.items()}
    about={}
    # the stories read today
    P,A,V=[],[],[]
    for name,ab,utt,ps,new,occ in pickle.load(open('/tmp/w/scp.pkl','rb')):
        about[name]=ab
        for p,s in new.items():
            if p not in pid: pid[p]=len(pw); pw.append(0); src.append('scp'); el.append(False); tx[pid[p]]=s
        fresh=[o for o in occ if pid[o[0]]>=len(pack.passages)]
        spans=collections.defaultdict(set); best={}
        for p,i,sp,ph,a,b,q in fresh:
            spans[p].add((a,b)); k=(p,(i,None if ph else sp)); best[k]=max(best.get(k,0),q)
        for p,s in spans.items(): pw[pid[p]]=len(s)
        for (p,c),q in best.items():
            if c not in cx: cx[c]=len(cols); cols.append(c)
            P.append(pid[p]); A.append(cx[c]); V.append(q)
        if name not in texts: texts[name]=[pid[p] for p in ps]
    ap=np.concatenate([*ap,np.array(P,int)]); ac=np.concatenate([*ac,np.array(A,int)]); pr=np.concatenate([*pr,np.array(V,float)])
    # a sentence met twice in stories read by different workers counts once
    k=np.unique(ap.astype(np.int64)*len(cols)+ac,return_index=True)[1]; ap,ac,pr=ap[k],ac[k],pr[k]
    return dict(cols=cols,ap=ap,ac=ac,pr=pr,pw=np.array(pw),src=np.array(src),el=np.array(el),texts=texts,offered=offered,tx=tx,about=about,grammar=pack.grammar,W=W,NP=len(pw),pids=list(pid))
if __name__=='__main__':
    t0=time.time(); M=make(); pickle.dump(M,open(C,'wb'),protocol=5); print(M['NP'],len(M['texts']),time.time()-t0)
