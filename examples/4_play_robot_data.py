"""Reads robot language saved from https://grip.buildonhq.org/camera/ and steps through it.

  python3 examples/4_play_robot_data.py robot-language.json
"""
import json, sys, time

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
data = json.load(open(sys.argv[1]))
col = {name: i for i, name in enumerate(data["columns"])}
print(f"{len(data['steps'])} steps, {data['seconds']} seconds. Grab at {data['grab_s']} s, let go at {data['release_s']} s.")
last = 0.0
for step in data["steps"]:
    t = step[col["time_s"]]
    time.sleep(max(0, t - last))
    last = t
    x, y, z = (step[col[k]] for k in ("x_m", "y_m", "z_m"))
    # Send these to your arm here. They are metres from the point where the hand grabbed the object:
    # x to the right, y away from the camera, z up.
    print(f"{t:5.2f} s   right {x:+.3f}   away {y:+.3f}   up {z:+.3f}   fingers {step[col['opening_m']] * 1000:3.0f} mm   {'closed' if step[col['closed']] else 'open'}")
