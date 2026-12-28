"""One more round of reading. verdicts.tsv holds every story read (name, out|light|sad|dark, a line); chats-read.tsv the chats taken out.
    python3 -I round.py [FICTION] [lay DIR]   keep what was read and kept, fill up by words from what may be fit, lay the unread out
    python3 -I round.py FICTION write PATH    the final list, best first: only stories read and kept
unfit(): unread stories left out by script: sexual words, suicide or gore, more than five words of the series in 1,000 characters."""
import collections,heapq,pickle,re,sys
from pathlib import Path
H=Path(__file__).parent; S=pickle.load(open(H/'state.pkl','rb')); globals().update(S)
FICTION=float(sys.argv[1]) if len(sys.argv)>1 else .5; TOTAL,TO_A_SUBJECT=600_000,3
rows=lambda f:[l.split('\t') for l in (H/f).read_text().splitlines() if l.strip()]
V={r[0]:r[1:] for r in rows('verdicts.tsv')}; before={r[0].split()[0] for r in rows('out-before-reading.txt')}
kept={t for t,v in V.items() if v[0]!='out'}; out={t for t,v in V.items() if v[0]=='out'}|before|{r[0] for r in rows('chats-read.tsv') if r[1]=='out'}
SEXUAL=re.compile('おっぱい|えっち|エッチ|パンツ|ぱんつ|下着|太もも|ふともも|スカート|揉[まみむめ]|谷間|巨乳|貧乳|性的|発情|押し倒|裸(?!足|眼)|水着|ろりこん|ロリコン|変態|キス|ちゅー|触手|お尻|スリーサイズ|ハーレム|夜這い|子作り|処女|童貞|セックス|股間|娼婦|レイプ|風俗')
DEATH=re.compile('首を(?:吊|括)|首吊|自殺|自死|飛び降り|遺書|死にたい|リストカット|臓物|内臓|肉塊|肉片|脳漿|生首|食人|人肉|虐待')
SERIES=re.compile('財団|収容|オブジェクト|SCP|サイト-|クラス|機動部隊|異常|アノマリー|団体|プロトコル|エージェント|オリエンテーション|クリアランス|O5|記憶処理|現実改変|Euclid|Keter')
kind=lambda t:{'rpc':'chat','mpc':'chat'}.get(t.split('-')[0],t.split('-')[0]); BEGUN=re.compile('対話[0-9０-９]|前回の(?:対話|会話|チャット)|(?:先ほど|さっき)の(?:対話|会話|チャット)|聞きそびれ|(?:先ほど|先程)は|また(?:お会い|お話)でき')
def unfit(t):
    s='\n'.join(texts[t])
    if SEXUAL.search(s): return 'sexual words'
    if kind(t)=='chat': return 'begins in an earlier chat' if BEGUN.search('\n'.join(texts[t][:6])) or '対話４' in s else None
    if DEATH.search(s): return 'suicide or gore'
    if kind(t)=='scp' and len(SERIES.findall(s))/size[t]>.005: return 'too much of the series'
bad={t:u for t in chats+fiction if t not in V and t not in out and (u:=unfit(t))}
U=[0]
for i in range(1,11): U.append(U[-1]+1/i)
u=lambda n:U[min(n,10)]
def choose(pool,forced=()):
    global c,r,a
    c,r,a=(x.copy() for x in base); left={'chat':TOTAL*(1-FICTION),'fiction':TOTAL*FICTION}; subjects=collections.Counter(); chosen=[]
    gain=lambda t:sum(u(c[w]+n)-u(c[w]) for w,n in TC[t].items() if c[w]<10)+sum(u(r[w]+n)-u(r[w]) for w,n in TR[t].items() if r[w]<10)
    def take(t):
        for A,B in((c,TC),(r,TR),(a,TA)):
            for w,n in B[t].items(): A[w]+=n
        chosen.append(t); left['chat' if kind(t)=='chat' else 'fiction']-=size[t]; subjects[subject.get(t)]+=kind(t)=='chat'
    for t in forced: take(t)
    heap=[(-gain(t)/(size[t]+100),t) for t in pool if t not in forced]; heapq.heapify(heap)
    while heap:
        _,t=heapq.heappop(heap)
        if left['chat' if kind(t)=='chat' else 'fiction']<=0 or (kind(t)=='chat' and subjects[subject[t]]>=TO_A_SUBJECT): continue
        s=gain(t)/(size[t]+100)
        if heap and s<-heap[0][0]-1e-12: heapq.heappush(heap,(-s,t)); continue
        take(t)
    return chosen
start=tuple(x.copy() for x in base)
def report(chosen):
    at=lambda n,x,s=slice(0,T):int((x[s]>=n).sum()); d=lambda i,n:at(n,(c,r,a)[i])-at(n,start[i])
    print(len(chosen),'texts',dict(collections.Counter(map(kind,chosen))),{k:sum(size[t] for t in chosen if (kind(t)=='chat')==(k=='chat')) for k in('chat','fiction')},'characters')
    print('more words with 3 sentences for their card',d(0,3),'with 10',d(0,10),'met in reading at all',d(1,1),'ten times',d(1,10),'in ten sentences of texts',d(2,10))
fit=[t for t in chats+fiction if t not in out and t not in bad]
if __name__=='__main__':
    if sys.argv[2:3]==['write']:
        chosen=choose([t for t in fit if kind(t)=='chat' or t in kept]); report(chosen); Path(sys.argv[3]).write_text(''.join(t+'\n' for t in chosen),encoding='utf-8',newline='\n')
    else:
        chosen=choose(fit,sorted(kept)); report(chosen); new=[t for t in chosen if kind(t)!='chat' and t not in V]
        print('read and kept',len(kept),sum(size[t] for t in kept),'| left out unread',collections.Counter((kind(t),b) for t,b in bad.items()),'| new to read',len(new),sum(size[t] for t in new))
        if sys.argv[2:3]==['lay']:
            D=Path(sys.argv[3]); D.mkdir(exist_ok=True); part=[]; n=1
            def close():
                global part,n
                if part: (D/f'more-{n:02}.txt').write_text('\n\n'.join(part)); n+=1; part=[]
            for t in new:
                part.append(f'=== {t} | {about.get(t,"")} | {size[t]} characters\n'+'\n'.join(texts[t]))
                if sum(map(len,part))>24000: close()
            close()
