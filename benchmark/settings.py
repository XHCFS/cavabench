"""name, frame rate and decay time of the recordings, one line each, as analysis/run.sh takes them
usage: settings.py HALF [PATTERN]"""
import sys
from fetch import recordings

rows = recordings(*sys.argv[1:])
assert rows, f"no recording for {sys.argv[1:]}"
for r in rows:
    print(r["name"], r["fs"], r["tau"])
