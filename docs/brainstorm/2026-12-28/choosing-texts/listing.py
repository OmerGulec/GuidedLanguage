import pickle,re,random
b,br,tx,sh,ab=pickle.load(open('/tmp/w/chosen.pkl','rb'))
import sys; sys.path.insert(0,'/home/user/guidedlanguage/server')
from pipeline.novels import GAMES
L={'vn-09-3411':'The heroes work out the way through the demon king\'s castle before the last battle.',
'scp-poehali':'A man wakes burnt after a crash, and it turns out to be Gagarin.',
'scp-the-interview-to-a-ghost':'An interviewer who doesn\'t know that she is the ghost.',
'scp-present-and-letter':'Someone picks a present, writes the letter that goes with it, and worries.',
'scp-rainyraven-1':'A man crawls under a vending machine for a coin. Horror, with a nasty end.',
'vn-08-0108':'A girl runs to the school a day early to see a boy she knew as a child.',
'scp-aisurakuto-1':'An engineer shows a new agent the pens that wipe a memory.',
'scp-anata-no-nozomi-ha':'The Foundation hopes to stay dull, so that nobody up there takes an interest.',
'scp-the-shadow-over-nyc':'A talk with the mayor of New York, who is H.P. Lovecraft.',
'scp-uninvited-terror-of-terror-contest':'A cyclist passes a black notebook and thinks of every story it could have started.',
'scp-mochitsuki-uni-mizuno':'An agent wants the sea urchin mascots on a colleague\'s shelf. Funny.',
'scp-nekomiya-tale-007':'Someone delivers juice to an office and forgets why.',
'scp-meteor-shower':'A tired man with bad dreams finds the star-shaped sweets of his childhood.',
'scp-the-site-which-used-to-be-a-library':'A short farewell to a library that is gone.',
'vn-01-A04_23c':'Friends look for a missing thing around the station with too many clues.',
'scp-trusty-prisoner-orientation':'A friendly recruiter talks a prisoner into a dangerous job.',
'scp-bad-foundation-02':'A bitter picture book about a tiny king who runs a tiny site.',
'scp-flowers-at-the-end':'A flower watches a man come to say goodbye. Sad.',
'vn-01-HO_C04_01':'Two boys quarrel over a card game bet that one of them doesn\'t remember.',
'scp-eoy2015-environment-weapon':'On a cold night a doctor and an agent watch a satellite nobody launched.',
'scp-kamone-voice-recording':'A secretary trapped after an attack records her days. She is a duck.',
'scp-ramune-sky':'A man brings ramune to the grave of a school friend who killed himself.',
'scp-aksk20260829':'A grandmother, her family, strawberries and trains, and what she has forgotten.',
'scp-ink-studio-273':'Radio messages from a man alone in the snow, still walking north. Long.',
'scp-gohou':'A man remembers a town where one alarm meant that you had to hide.',
'scp-icebreak':'A researcher goes to see a colleague who died.',
'vn-09-4328':'The hero\'s day with a little girl who calls him dad.',
'scp-maybe-notyet-dead':'A colleague vanished without a body. Is he dead?',
'vn-09-2416':'A fight against a child with the demon king\'s power.',
'scp-hae-no-hanasi':'Someone who no longer goes out tells you how clever flies are. Grim end.',
'scp-dawn-of-the-world':'One liberation front betrays the next, down to the one for spoons. Funny.',
'scp-the-little-girl':'A girl dies in the arms of her doctor in the snow. Sad.',
'scp-never-alone':'A man in hospital is visited by the one who only comes to the dying.',
'scp-secret-of-doctor':'A toy maker\'s book for children, with a grudge.',
'vn-09-1308':'The hero smashes a throne and finds stairs behind it.',
'vn-09-4303':'The lab examines a girl who won\'t wake up.',
'scp-tale-jp1-makai':'A camera guard chats with an agent. Light.',
'scp-ending-or-prologue':'A stranger explains politely to a captured doctor why his side has already won.',
'vn-01-HO_A04_02':'They look for a white-tailed cat in a recording and find two.',
'vn-06-023615':'A long mock battle in a forest against one woman with many forms.',
'scp-dreamboat':'A warship\'s dream, told like a poem.',
'vn-05-037503':'A fight that ends with a father who was once a hero.',
'vn-06-033703':'Tired players come home after the big tournament.',
'scp-box-garden':'A child is asked to play with a box of sand and figures, and may not be a child.',
'scp-insensitivity':'A retiring guard on how the knocking on the cell doors stopped bothering him.',
'vn-09-4336':'A girl wakes with two sets of memories that fight each other.',
'scp-owa':'Everyone who looks at this doctor ends up wanting to kill him.',
'scp-dear-dr-please-remember-us':'An assistant writes to the doctor who left them behind.'}
f=[t for t in b if t[1:3]!='pc']; ch=[t for t in b if t[1:3]=='pc']
assert set(f)==set(L),(set(f)^set(L))
def title(t):
    m=re.match(r'A short story, (.*), by (.*?), set in',ab[t] or '')
    return f'{m[1]} ({m[2]})' if m else GAMES[t[3:5]].title+', scene '+t[6:]
def first(t):
    # the first line that says something
    g=re.compile('こんにち|こんばん|おはよう|よろしく|宜しく|初めまして|はじめまして|お願い|どうも|ありがとう|こちらこそ')
    s=[x for x in tx[t] if not g.search(x) and len(x)>=12]; return (s or tx[t])[0][:60]
o=['# The texts chosen for translation, 28 December 2026','',f'{len(b)} texts: {len(ch)} chats, {sum(t.startswith("scp") for t in f)} SCP stories, {sum(t.startswith("vn") for t in f)} visual novel scenes. Stories and scenes come first, each with a line on what happens, written from its beginning, middle and end. Then ten chats drawn at random, whole. Then every chat by the first line that says something.','',
'SCP stories are CC BY-SA 3.0 by the authors named, at scp-jp.wikidot.com. The chats are from RealPersonaChat and the Multi-Relational Multi-Party Chat Corpus, CC BY-SA 4.0.','','## Stories and scenes','']
for n,t in enumerate(f,1): o.append(f'{n}. **{title(t)}:** {L[t]} {len("".join(tx[t])):,} characters.')
random.seed(2812); s=random.sample(ch,10)
o+=['','## Ten chats, drawn at random','']
for t in s: o+=[f'### {t}','']+[f'- {x}' for x in tx[t]]+['']
o+=['## Every chat','']+[f'- {t}: {first(t)}' for t in ch]
open('/mnt/project-files/guidedlanguage/chosen-texts.md','w').write('\n'.join(o)+'\n')
random.seed(12); r=random.sample(b,10)
for t in r: print(t, title(t) if t in L else first(t), '|', L.get(t,''))
random.seed(5); print([ (title(t),L[t]) for t in random.sample(f,3)])
for t in s: print('---',t,first(t),len(tx[t]))
