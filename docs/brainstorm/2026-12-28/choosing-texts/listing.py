"""The list the owner reads on the phone, from the chosen texts and what was written on each story: python3 -I listing.py CHOSEN OUT"""
import pickle,random,re,sys
from pathlib import Path
H=Path(__file__).parent; S=pickle.load(open(sys.argv[3] if len(sys.argv)>3 else H/'state.pkl','rb')); texts,size,about,subject=(S[k] for k in('texts','size','about','subject'))
V={r[0]:r[1:] for r in(l.split('\t') for l in(H/'verdicts.tsv').read_text().splitlines())}
chosen=Path(sys.argv[1]).read_text().split(); stories=[t for t in chosen if t[1:3]!='pc']; chats=[t for t in chosen if t[1:3]=='pc']
FIRST=['scp-good-bye-fox','scp-choose-our-own-destiny','scp-bankin-tzopfaufschneider','scp-gohou','scp-miyageubusuna-jizoukuzushi']
def title(t):
    name,_,author=about[t].partition(' / '); return f'{name} ({author})' if author else f'{name}, scene {t[6:]}'
line=lambda t:f'- **{title(t)}:** {V[t][1]} {size[t]:,} characters.'
GREETING=re.compile('こんにち|こんばん|おはよう|よろしく|宜しく|初めまして|はじめまして|お願い|どうも|ありがとう|こちらこそ')
opening=lambda t:([x for x in texts[t] if not GREETING.search(x) and len(x)>=12] or texts[t])[0][:60]
o=['# The texts chosen for translation, 28 December 2026','',f'{len(chosen)} texts: {len(stories)} stories and scenes, every one read to its end, and {len(chats)} chats. No line here gives an ending away.','','SCP stories are CC BY-SA 3.0 by the authors named, at scp-jp.wikidot.com. The chats are from RealPersonaChat and the Multi-Relational Multi-Party Chat Corpus, CC BY-SA 4.0.','','## Five to read first','']
o+=[line(t) for t in FIRST]
for mood in('light','sad','dark'):
    these=[t for t in stories if V[t][0]==mood]; o+=['',f'## {mood.capitalize()}: {len(these)}','']+[line(t) for t in these if t not in FIRST]
random.seed(2812)
o+=['','## Three chats, drawn at random','']
for t in random.sample(chats,3): o+=[f'### {t}','']+[f'- {x}' for x in texts[t]]+['']
o+=['## Every chat, by the first line that says something','']+[f'- {opening(t)}' for t in chats]
Path(sys.argv[2]).write_text('\n'.join(o)+'\n'); print(len(stories),[(m,sum(V[t][0]==m for t in stories)) for m in('light','sad','dark')],len(chats))
