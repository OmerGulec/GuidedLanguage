from datetime import *
from core.events import *; from core.state import derive; from core.settings import Settings
s=Settings(); U=timezone.utc
def ev(i,at,p): return Event(str(i),at,"x",p)
for name,days in {"3 passes in Oct-Nov 2024":[(2024,10,1),(2024,10,4),(2024,11,1)],"6 passes to Jan 2025":[(2024,8,1),(2024,8,2),(2024,8,6),(2024,8,20),(2024,10,5),(2025,1,15)],"2 passes, then a miss":[(2024,10,1),(2024,10,8),(2024,12,1)]}.items():
    es=[ev(0,datetime(*days[0],12,tzinfo=U),Introduced("te.and","import"))]
    for n,d in enumerate(days): es.append(ev(n+1,datetime(*d,12,tzinfo=U),Reviewed("te.and/sentence", not("miss" in name and n==len(days)-1),"import")))
    now=datetime(2026,12,28,9,tzinfo=U)
    before=derive(es,s).cards["te.and/sentence"]
    for passed in (True,False):
        c=derive(es+[ev(99,now,Reviewed("te.and/sentence",passed,"self"))],s).cards["te.and/sentence"]
        print(name,"| pass" if passed else "| fail","-> back in",(c.memory.due-now).days,"days, lapses",c.lapses,"suspended",c.suspended)
# mark by hand then one pass; and imported+ticked then fail
m=[ev(0,datetime(2026,12,13,tzinfo=U),Marked("to.with","known","hand"))]
c=derive(m+[ev(1,datetime(2026,12,28,9,tzinfo=U),Reviewed("to.with/sentence",True,"self"))],s).cards["to.with/sentence"]; print("ticked only, pass ->",(c.memory.due-datetime(2026,12,28,9,tzinfo=U)).days, "graduated",c.graduated)
c=derive(m+[ev(1,datetime(2026,12,28,9,tzinfo=U),Reviewed("to.with/sentence",False,"self"))],s); print("ticked only, fail -> suspended/reteach",c.cards["to.with/sentence"].suspended)
b=[ev(0,datetime(2024,10,1,tzinfo=U),Reviewed("mo.also/sentence",True,"import")),ev(1,datetime(2024,10,9,tzinfo=U),Reviewed("mo.also/sentence",True,"import")),ev(2,datetime(2026,12,13,tzinfo=U),Marked("mo.also","known","hand"))]
c=derive(b+[ev(3,datetime(2026,12,28,9,tzinfo=U),Reviewed("mo.also/sentence",False,"self"))],s); print("imported and ticked, fail -> reteach",c.cards["mo.also/sentence"].suspended,"lapses",c.cards["mo.also/sentence"].lapses)
# reading halved by cards never asked
from core.state import due_cards
es=[ev(i,datetime(2025,6,1,tzinfo=U),Reviewed(f"w:{i}/cloze",True,"import")) for i in range(200)]
st=derive(es,s); print("200 old cloze cards, none ever asked by the Reader goal: counted due", due_cards(st.cards,st.marks,st.made_due,date(2026,12,28),s),"halving past",s.halving_due)
