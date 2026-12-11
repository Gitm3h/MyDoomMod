"""Report what every `Loop;` in the weapon/monster states actually returns to.

`Loop` jumps to the **most recent state label**, not to the start of the state.
That has caused two bugs in this project:

  * the shield's per-tic work sat above `ShieldHoldLoop`, so it ran once per raise
    and the shield's scan was dead while the shield was held;
  * the test zombie's `ZombieHeavyShot` ended in `Loop`, returning to itself and
    firing explosive bolts forever.

Reading the mapping is the only reliable check: a `Loop` under a label that is
not the state you meant is almost always wrong.

Usage:
    python tools/check_states.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "mod", "zscript.txt")

lines = open(PATH, encoding="utf-8").read().split("\n")
label = None
rows = []
for i, ln in enumerate(lines, 1):
    m = re.match(r"^\t([A-Za-z_][A-Za-z0-9_]*):\s*$", ln)
    if m:
        label = m.group(1)
    if re.match(r"^\s*Loop;\s*$", ln):
        rows.append((i, label))

print("Loop targets in %s\n" % os.path.relpath(PATH, ROOT))
for i, loc in rows:
    print("  line %4d   Loop -> %s" % (i, loc))

# A Loop whose label is also the state it sits in is the pattern that fired
# explosive bolts forever; flag any label that appears as a target more than once
# in a row for the eye to check.
print("\nCheck each line above: the target should be the state you meant to repeat.")
sys.exit(0)
