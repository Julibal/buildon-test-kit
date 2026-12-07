"""Watch one pick-up, step by step. Change the name to cup, bottle, box or can."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from buildon_lite import LiteGrip
from buildon_lite.sim import cases, pick_up

name = sys.argv[1] if len(sys.argv) > 1 else "bottle"
case = next((c for c in cases(50, seed=3) if c.name == name), None)
if not case:
    raise SystemExit("Choose egg, cup, bottle, box or can")
print(f"{name}: {case.weight * 1000:.0f} g. The grip doesn't know this.\n")
print("  time   squeeze     load   hand height   step")
grip, last = LiteGrip(), [-1.0]


def show(t, squeeze, load, hand, thing):
    if t - last[0] >= 0.1:
        last[0] = t
        print(f"{t:5.1f} s {squeeze:6.1f} N {load:6.1f} N {hand * 100:9.1f} cm   {grip.state}")


print("\nResult:", pick_up(case, grip, watch=show))
