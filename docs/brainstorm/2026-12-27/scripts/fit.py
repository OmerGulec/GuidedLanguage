import sys; sys.path.insert(0,"/home/user/review/numbers")
import compare as c, itertools
from pathlib import Path
from datetime import datetime
l=c.load(Path(sys.argv[1]))
for a in sys.argv[2:]:
    g,p,pool=a.split(",")
    s=c.owner(*l,7,float(g),float(p),int(pool))
    n=c.IMPORTED
    print(a,c.totals(s,datetime(2026,12,13,20,tzinfo=l[3].zone)),flush=True)
