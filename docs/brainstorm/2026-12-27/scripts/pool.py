"""Runs pace.py jobs side by side from one loaded pack: pool.py PACK JOBS WORKERS"""
import gc, os, sys
from pathlib import Path
import pace
import compare as c
loaded = c.load(Path(sys.argv[1])); gc.collect(); gc.freeze()
jobs = [j.split() for j in Path(sys.argv[2]).read_text().splitlines() if j.strip()]
running = 0
for job in jobs:
    if running == int(sys.argv[3]): os.wait(); running -= 1
    if os.fork() == 0:
        try: pace.run(loaded, *job)
        except BaseException as e: print("FAILED", job, repr(e), flush=True)
        os._exit(0)
    running += 1
while running: os.wait(); running -= 1
print("ALL DONE", flush=True)
