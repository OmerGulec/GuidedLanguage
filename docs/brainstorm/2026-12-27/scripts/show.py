import json,glob,sys
P="/home/user/review/numbers/results-pace/"
print(f"{'job':34} clr 1stw 1stg read | "+" | ".join("d%d min revs due wrd gram read full one <½"%d for d in (7,28,84)))
for f in sorted(glob.glob(P+"*.json")):
    r=json.load(open(f)); h=r["head"]
    if len(sys.argv)>1 and sys.argv[1] not in f: continue
    print(f"{h['job']:34} {h['cleared']} {h['first_word']} {h['first_grammar']} {h['first_reading']} | "+" | ".join(f"{c['minutes']:.0f} {c['reviews']:.0f} {c['left']} {c['words']} {c['grammar']}+{c['credited']} {c['read']:.0f} {c['full']} {c['one']:.0f} {c.get('old_below_half','-')}" for c in r["cells"]))
