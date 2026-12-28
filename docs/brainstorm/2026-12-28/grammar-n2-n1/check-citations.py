"""Check the cited sentences of lessons: the number, the text, the English, and that the rules are certain of the item."""
import re,sqlite3,sys
from langs.ja.analyser import Analyser
from langs.ja.grammar import Grammar, read_rules
from store.paths import GRAMMAR, GRAMMAR_RULES
db=sqlite3.connect('file:../data/packs/ja/pack.sqlite?mode=ro',uri=True)
a,g=Analyser(),Grammar(read_rules(GRAMMAR_RULES))
rows={}
for i in sys.argv[1:]:
    t=(GRAMMAR/f'{i}.md').read_text(encoding='utf-8')
    if '## Examples' not in t: print(i,'no Examples'); continue
    ls=[l for l in t.split('## Examples')[1].split('\n## ')[0].splitlines() if l.startswith('- ')]
    for l in ls:
        m=re.match(r'- (.*) \(Tatoeba (\d+)\)$',l)
        if not m: print(i,'??',l); continue
        r=db.execute("SELECT p.text,t.text FROM passages p JOIN translations t ON t.passage=p.id WHERE p.source='tatoeba' AND p.position=?",(int(m[2]),)).fetchall()
        ok=[x for x in r if m[1]==f'{x[0]} {x[1]}']
        if not ok: print(i,m[2],'differs:',m[1],r[:2]); continue
        if not any(f.uses==(i,) for f in g.find(a.tokens(ok[0][0]))): print(i,m[2],'not certain')
    for l in t.splitlines():
        if '—' in l or '–' in l: print(i,'dash:',l[:80])
print('cited checked')
