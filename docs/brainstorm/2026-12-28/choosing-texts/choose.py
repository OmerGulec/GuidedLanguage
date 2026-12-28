exec(open('/tmp/w/pick.py').read().split("if __name__=='__main__':")[0])
Gr=pickle.load(open('/tmp/w/greedy.pkl','rb')); b=[]; d=0
for t in Gr['R']['both']:
    if d>=600000: break
    b.append(t); d+=size[t]
open(R+'content/ja/texts/chosen.txt','w',encoding='utf-8',newline='\n').write(''.join(t+'\n' for t in b))
# the words each brings that had fewer than ten sentences for their card
c=Gr['base_c'].copy(); cr=Gr['base_r'].copy(); brings={}
for t in b:
    s=sorted((w for w in set(Gr['TC'][t])|set(Gr['TR'][t]) if w<T and (c[w]<3 or cr[w]<1)),key=lambda w:c[w]+cr[w])
    brings[t]=[(W[order[w]].spellings or W[order[w]].readings)[0] for w in s]
    for w,n in Gr['TC'][t].items(): c[w]+=n
    for w,n in Gr['TR'][t].items(): cr[w]+=n
pickle.dump((b,brings,{t:[tx[p] for p in texts[t]] for t in b},{t:Gr['share'][t] for t in b},{t:about.get(t,'') for t in b}),open('/tmp/w/chosen.pkl','wb'))
print(len(b),d,collections.Counter(map(kind,b)),{k:sum(size[t] for t in b if kind(t)==k) for k in('chat','vn','scp')},'words',int(sum(pw[p] for t in b for p in texts[t])))
