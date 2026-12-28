import pickle,re,sys,collections
sys.path.insert(0,'/home/user/guidedlanguage/server')
from pipeline.novels import GAMES
B=pickle.load(open('/tmp/w/better.pkl','rb')); g=pickle.load(open('/tmp/w/scp.pkl','rb')); ab={x[0]:x[1] for x in g}
def odd(t):
    ls=B['texts'][t]; s=''.join(ls)
    rep=1-len(set(ls))/len(ls)
    return rep>.12 or s.count('█')>=8 or len(re.findall(r'[A-Za-z0-9０-９\[\]>=_#/]',s))/len(s)>.07
f=[t for t in B['fic'] if not odd(t)]; print('odd in form',len(B['fic'])-len(f),collections.Counter(t[:2] for t in f))
def title(t):
    m=re.match(r'A short story, (.*), by (.*?), set in',ab.get(t,'')); return f'{m[1]} / {m[2]}' if m else (GAMES[t[3:5]].title if t[:2]=='vn' else '')
keep=set(B['chats_good']+f); pick=lambda d:{t:v for t,v in d.items() if t in keep}
D='/mnt/project-files/.task-notes/cmsg_01BJYDTMXtjwubBq5oCUcsZp9MZNxkPAASCa6FvCqjYw2T/again/'
pickle.dump(dict(chats=B['chats_good'],fiction=f,size=pick(B['size']),TC=pick(B['TC']),TR=pick(B['TR']),TA=pick(B['TA']),base=B['base'],subject=B['sub'],about={t:title(t) for t in f},texts=pick(B['texts']),share=pick(B['share']),T=6640),open(D+'state.pkl','wb'))
