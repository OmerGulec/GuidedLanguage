"""My own checks: which sentences day 1's grammar cards get, and a review cap of 100 in today's app and in the revised plan."""
import sys, json, math
from dataclasses import replace
from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
import compare as c
from core.passages import card_passages, SETTLED, KNOWN_REST
from core.values import values
from core.unknowns import unknowns
from core.cards import Card
c.OUT = Path("/home/user/review/numbers/results-mine")
L = c.load(Path(sys.argv[1])); pack, rank, eligible, settings = L
what = sys.argv[2]
if what == "passages":
    sim = c.owner(*L, 7); now = datetime(2026,12,27,20,tzinfo=settings.zone)
    v = values(sim.state, pack, settings, now, "reading"); u = unknowns(v, pack)
    idx = {col: n for n, col in enumerate(pack.columns)}
    for i in sorted({*c.IMPORTED, *c.TICKS}):
        if i not in pack.grammar or pack.grammar[i].kind != "use": continue
        col = next(n for k, n in idx.items() if k.item == i)
        rows = np.flatnonzero((pack.appearance_columns == col) & eligible[pack.appearance_passages] & (pack.appearance_probabilities >= SETTLED))
        ps = pack.appearance_passages[rows]
        rest = u[ps] - (1 - v[col])
        # taught here = only credited grammar counts, nothing has had a lesson yet
        print(f"{i:14} value {v[col]:.2f}  certain sentences {len(ps):6}  rest known {(rest<KNOWN_REST).sum():6}")
else:
    cap = int(sys.argv[3]); seed = int(sys.argv[4]); L = (pack, rank, eligible, replace(settings, review_cap=cap))
    c.B["today"] = (False, False, None, 0, "reviews new reading")
    c.B["plan-restart"] = (True, False, None, 0, "lessons reviews new reading")
    c.run(L, "owner", what, "30", str(seed), "7,28,84")
