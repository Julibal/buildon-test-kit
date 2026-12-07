"""500 pick-ups with hidden weight and friction: Lite against a fixed squeeze."""
import os, sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from buildon_lite import LiteGrip
from buildon_lite.sim import cases, pick_up

tests = cases(500, seed=2026)
for newtons in (10, 20, 40):
    print(f"Fixed {newtons} N  ", dict(Counter(pick_up(c, fixed=newtons) for c in tests)), flush=True)
print("Lite        ", dict(Counter(pick_up(c, LiteGrip(max_squeeze=80, max_weight=3)) for c in tests)))
