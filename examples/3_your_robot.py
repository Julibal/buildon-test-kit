"""Lite on your own robot. Fill in the five functions marked TODO.

  python3 examples/3_your_robot.py --dry     reads the sensors, moves nothing
  python3 examples/3_your_robot.py           one pick-up

Before you start: put the open fingers around the object, set max_squeeze and
max_weight for your gripper, and keep a hand on the emergency stop.
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from buildon_lite import LiteGrip

RATE = 100            # times a second. 30 is the least, 100 or more is better.
LIFT = 0.20           # metres


def read_squeeze():
    """TODO: newtons per finger. Often motor current x a number you measure once with a kitchen scale."""
    raise NotImplementedError("read_squeeze")


def read_load():
    """TODO: newtons pulling down on the hand, without the hand's own weight."""
    raise NotImplementedError("read_load")


def read_height():
    """TODO: height of the hand in metres."""
    raise NotImplementedError("read_height")


def set_squeeze(newtons):
    """TODO: tell the gripper how hard to squeeze."""
    raise NotImplementedError("set_squeeze")


def move_up(speed):
    """TODO: move the hand straight up at this speed in metres a second. 0 means stay still."""
    raise NotImplementedError("move_up")


def main(dry):
    if dry:
        print("Press down gently on the hand. The load should change. Stop with Ctrl+C.")
        while True:
            print(f"squeeze {read_squeeze():6.2f} N   load {read_load():6.2f} N   height {read_height():.4f} m")
            time.sleep(0.2)
    grip = LiteGrip(max_squeeze=20, max_weight=0.5)       # gentle limits for the first try
    start, top = time.monotonic(), None
    try:
        while True:
            t, height = time.monotonic() - start, read_height()
            c = grip.step(t, read_squeeze(), read_load(), height)
            set_squeeze(c.squeeze)
            if c.state == "stopped":
                print("Stopped:", c.note)
                break
            if c.speed == "go":
                top = top or height + LIFT
                if height >= top:
                    print(f"Held at {c.squeeze:.1f} N")
                    break
            move_up({"hold": 0.0, "slow": c.rise, "go": 0.1}[c.speed])
            time.sleep(max(0, 1 / RATE - (time.monotonic() - start - t)))
    finally:
        try:
            move_up(0)
        except NotImplementedError:
            pass


if __name__ == "__main__":
    try:
        main("--dry" in sys.argv)
    except NotImplementedError as e:
        raise SystemExit(f"Fill in {e}() in examples/3_your_robot.py first.")
    except KeyboardInterrupt:
        pass
