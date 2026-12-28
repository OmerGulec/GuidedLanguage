"""Analyses the fetched SCP stories as the build does, four at once"""
import sys,pickle,time,logging
sys.path.insert(0,'/home/user/guidedlanguage/server')
from multiprocessing import Pool
from pipeline import stories
from pipeline.build import *
def library():
    meanings=read_meanings(CONTENT/"meanings.tsv")
    entries=with_meanings(read_jmdict(fetch(JMDICT_URL)),meanings); by_id={e.id:e for e in entries}
    lexicon=Lexicon(entries,read_readings(CONTENT/"readings.tsv"),read_links(CONTENT/"links.tsv"))
    analyser=Analyser(); phrases=read_phrases(CONTENT/"phrases.tsv")
    return Library(analyser,lexicon,read_counters(CONTENT/"counters.tsv"),Grammar([*read_rules(GRAMMAR_RULES),*phrase_rules(phrases,by_id,analyser)]),read_splits(SPLITS),read_agreed(SAMPLES),{w.id:w for w in map(word,entries)},{word(by_id[p.entry]).id:by_id[p.entry] for p in phrases})
L=None
def start():
    global L; L=library()
def one(s):
    n=len(L.occurrences); seen=set(L.passages); t=text_of(s,L)
    ps=[l.passage for l in t.lines]; new=[p for p in dict.fromkeys(ps) if p not in seen]
    occ=[(o.passage,o.item,o.spelling,o.phonetic,o.start,o.end,o.probability) for o in L.occurrences[n:]]
    return s.name,s.about,[u.text for u in s.utterances],ps,{p:L.passages[p].text for p in new},occ
if __name__=='__main__':
    t0=time.time(); left=sources.left_out()
    ss=[s for s in stories.read_stories() if s.name not in left]
    print(len(ss),'stories',sum(len(u.text) for s in ss for u in s.utterances),'characters',time.time()-t0,flush=True)
    with Pool(4,start) as p: out=p.map(one,ss,chunksize=8)
    pickle.dump(out,open('/tmp/w/scp.pkl','wb')); print(time.time()-t0)
