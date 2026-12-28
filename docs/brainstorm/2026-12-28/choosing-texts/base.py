import sys,pickle,time,json,glob,collections,numpy as np
sys.path.insert(0,'/home/user/guidedlanguage/server')
R='/home/user/guidedlanguage/'
def hira(s): return ''.join(chr(ord(x)-0x60) if 'ァ'<=x<='ヶ' else x for x in s)
def targets(words, freq):
    """ids of the paged words by frequency, then the N2 words without a page by frequency"""
    pages={v['id']:v for f in glob.glob(R+'content/ja/words/*.json') for v in json.load(open(f)) if 'id' in v}
    forms={hira(p['word']) for p in pages.values()}
    m=[x for x in json.load(open('/mnt/project-files/guidedlanguage/words-missing/missing.json')) if x['kind']=='word' and hira(x['w']) not in forms and 'n2' in x['src'] and not set(x['src'])&{'n5','n4','n3'}]
    by={}
    for w in words:
        for f in w.spellings+w.readings: by.setdefault(hira(f),[]).append(w)
    ids=[]
    for x in m:
        cs=[w for w in by.get(hira(x['w']),[]) if not x['r'] or hira(x['r']) in map(hira,w.readings)] or by.get(hira(x['w']),[])
        b=max(cs,key=lambda w:freq.get(w.id,0),default=None)
        if b: ids.append(b.id)
    n2=[i for i in dict.fromkeys(ids) if i not in pages]
    order=sorted(pages,key=lambda i:(-freq.get(i,0),i))+sorted(n2,key=lambda i:(-freq.get(i,0),i))
    return order,set(pages),set(n2)
