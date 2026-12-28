import sys,pickle,time
sys.path.insert(0,'/home/user/guidedlanguage/server')
from pathlib import Path
from store.pack import read_pack,read_eligible,read_words
t=time.time()
P=Path(sys.argv[1]); 
pack=read_pack(P); print('pack',time.time()-t,flush=True)
el=read_eligible(P); w=read_words(P)
print(time.time()-t, len(pack.passages),len(pack.columns),len(pack.texts),pack.text_offered.sum())
pickle.dump((pack,el,w),open(sys.argv[2],'wb'),protocol=5); print(time.time()-t)
