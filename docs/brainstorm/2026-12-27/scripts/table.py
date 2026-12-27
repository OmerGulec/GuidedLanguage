import json,glob
K="reviews grammar_reviews fail due_all due_goal new new_grammar minutes read offered days_with_new days_with_reading full one texts old_true_recall old_true_below_half old_never_asked credited_app_value credited_true credited_due_past_90_days credited_asked".split()
print("day",*K,"lessons",sep=" | ")
for f in sorted(glob.glob("/home/user/review/numbers/results/*.json")):
    r=json.load(open(f)); print("##",f.split("/")[-1],r["seconds"],"day1",r.get("day1",{}).get("asked"),[p for p,_ in r.get("day1",{}).get("grammar_at",[])], "first new day",next((i+1 for i,d in enumerate(r["log"]) if d.get("new")),None),"first reading",next((i+1 for i,d in enumerate(r["log"]) if d.get("read")),None),"unready",len(r["unready"]),sorted({b for _,b in r["unready"]}))
    if r["start"] and "today-full" in f: print("start",*[r["start"].get(k) for k in K],r["totals"],sep=" | ")
    for c in r["cells"]: print(c["day"],*[c.get(k,"") for k in K],c["lessons"],sep=" | ")
