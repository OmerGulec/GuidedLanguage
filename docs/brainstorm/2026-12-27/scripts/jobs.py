"""jobs.py PACK < jobs: loads the pack once and runs each line's arguments in a fork, three at a time."""
import gc, os, sys, traceback
from pathlib import Path
import compare
loaded = compare.load(Path(sys.argv[1])); gc.collect(); gc.freeze()
running = 0
for line in sys.stdin.read().splitlines():
    if running == int(os.environ.get("JOBS", 3)): os.wait(); running -= 1
    if os.fork() == 0:
        try: compare.run(loaded, *line.split())
        except Exception: traceback.print_exc()
        sys.stdout.flush(); os._exit(0)
    running += 1
while running: os.wait(); running -= 1
