import sys; sys.path[:0]=['/tmp/w','/home/user/guidedlanguage/server']
import points as P, pickle,re,collections,time
from multiprocessing import Pool
D={**{'N2 '+k:v for k,v in P.N2.items()},**{'N1 '+k:v for k,v in P.N1.items()}}
def f(rows):
    rx=[(k,re.compile(v)) for k,v in D.items()]
    return [(i,[n for n,(k,r) in enumerate(rx) if r.search(s)]) for i,s in rows]
if __name__=='__main__':
    t=time.time(); M=pickle.load(open('/tmp/w/model.pkl','rb')); 
    import sqlite3
    tx=list(M['tx'].items())
    db=sqlite3.connect('file:/home/user/guidedlanguage/data/packs/ja/pack.sqlite?mode=ro',uri=True)
    ix={p:i for i,p in enumerate(M['pids'])}
    tx+= [(ix[p],s) for p,s in db.execute("select id,text from passages where source='tatoeba'")]
    with Pool(4) as p: out=[y for r in p.imap_unordered(f,[tx[i:i+20000] for i in range(0,len(tx),20000)]) for y in r if y[1]]
    pickle.dump((list(D),dict(out)),open('/tmp/w/gr.pkl','wb')); print(len(D),len(out),time.time()-t)
    c=collections.Counter(); 
    for i,ks in out:
        if M['el'][i]: c.update(ks)
    print('english sentences per point',sorted((c[n],k) for n,k in enumerate(D))[:70])
