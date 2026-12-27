"""The server's answers for the screens to draw: a simulated learner who brought grammar along.
answers.py PACK FOLDER"""
import json, sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from fastapi.testclient import TestClient
from api.app import create_app
from api.word_pages import read_word_pages
from tests.dev import EMAIL, PASSWORD, learner_database
pack, folder = Path(sys.argv[1]), Path(sys.argv[2])
NOW = datetime(2026, 12, 27, 9, tzinfo=UTC)
users = learner_database("importer", pack, folder, NOW)
clock = {"now": NOW}
client = TestClient(create_app(users, pack, lambda: clock["now"], word_pages=read_word_pages()))
client.post("/api/session", json={"email": EMAIL, "password": PASSWORD})
n = 0
def send(**payload):
    global n; n += 1
    at = clock["now"] - timedelta(minutes=5) + timedelta(seconds=n)
    r = client.post("/api/events", json=[{"id": f"s{n}", "at": at.isoformat(), "payload": payload}]).json(); assert r["added"] == 1, r
get = lambda part: client.get(f"/api/study/next?part={part}").json()
today = lambda: client.get("/api/today").json()
screens = []
def shot(name, part, path, **more): screens.append({"name": name, "part": part, "path": path, **more})
shot("1-today", "today", "/", today=today())
page = get("lessons"); shot("2-lesson", "lessons", "/lessons", next=page)
print("skip", page["step"]["item"]["id"]); send(kind="marked", item=page["step"]["item"]["id"], status="known", reason="lesson")
done = 0
while (page := get("lessons"))["step"]["kind"] == "page":
    if done == 0: shot("2b-after-skip", "lessons", "/lessons", next=page, answered=1)
    print("read", page["step"]["item"]["id"]); send(kind="introduced", item=page["step"]["item"]["id"], reason="lesson"); done += 1
shot("3-question", "lessons", "/lessons", next=page, answered=done); shot("4-answer", "lessons", "/lessons", next=page, answered=done, shown=True)
while (card := get("lessons"))["step"]["kind"] == "card":
    p = card["step"]["passage"]; print("ask", card["step"]["card"], p and p["text"], p and p["translation"])
    send(kind="reviewed", card=card["step"]["card"], passed=True, method="self", passage=p and p["id"])
shot("5-today-after-lessons", "today", "/", today=today())
shot("6-new-with-reviews-left", "new", "/new", next=get("new"))
# A learned grammar card, unmarked in front: the same learner some weeks on, on a day it is due.
found = False
for days in range(1, 40):
    clock["now"] = NOW + timedelta(days=days)
    client.post("/api/session", json={"email": EMAIL, "password": PASSWORD})
    for _ in range(300):
        c = get("reviews"); s = c["step"]
        if s["kind"] != "card": break
        if s["rung"] == "sentence" and not s["marked"] and s["passage"] and len(s["passage"]["text"]) > 8:
            print("graduated", days, s["card"], s["passage"]["text"]); found = True
            shot("7-learned-question", "reviews", "/reviews", next=c, answered=12); shot("8-learned-answer", "reviews", "/reviews", next=c, answered=12, shown=True); break
        send(kind="reviewed", card=s["card"], passed=True, method="self")
    if found: break
Path(sys.argv[2], "screens.json").write_text(json.dumps(screens, ensure_ascii=False))
print([s["name"] for s in screens])
