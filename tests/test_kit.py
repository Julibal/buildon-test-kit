"""Run: python3 tests/test_kit.py"""
import os, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from buildon_lite import LiteGrip
from buildon_lite.sim import Case, cases, pick_up


def test_beats_fixed_squeeze():
    tests = cases(200, seed=11)
    lite = sum(pick_up(c, LiteGrip(80, 3)) == "held" for c in tests)
    best = max(sum(pick_up(c, fixed=f) == "held" for c in tests) for f in (10, 20, 30, 40))
    print(f"  Lite held {lite} of 200, best fixed squeeze held {best}")
    assert lite > best


def test_stops_when_too_heavy():
    assert pick_up(Case("block", 12.0, 0.5, 500, 1), LiteGrip()) == "stopped"


def test_stops_when_empty():
    grip = LiteGrip()
    for i in range(600):
        c = grip.step(i * 0.01, 2.0, 0.0, max(0, i - 25) * 0.0002)
    assert c.state == "stopped", c


def test_examples_run():
    run = lambda *a: subprocess.run([sys.executable, *a], cwd=ROOT, capture_output=True, text=True)
    assert "Result: held" in run("examples/1_watch_one.py", "bottle").stdout
    assert "Fill in read_height()" in run("examples/3_your_robot.py").stderr


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            print(name)
            fn()
            print("  PASS")
