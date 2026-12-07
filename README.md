# BuildON test kit

Try a robot grip that adjusts its own squeeze. Start on your computer, then move to your own robot.

This kit is free and holds **Lite**, a simple grip we wrote for testing. It is not our product, and the product's code is not here. See [prices](https://grip.buildonhq.org/#prices) for what each plan includes.

## Try it in two minutes

You need Python 3.9 or newer. Nothing else to install.

```
git clone https://github.com/Julibal/buildon-test-kit
cd buildon-test-kit
python3 examples/1_watch_one.py
python3 examples/2_test_500.py
```

The first command shows one pick-up, step by step. The second runs 500 and compares Lite with a fixed squeeze:

| Grip | Held, out of 500 |
|---|---|
| Best fixed squeeze (20 N) | 366 |
| Lite | 435 |

Those numbers come from the practice robot in this kit. In BuildON's own, harder simulator, the best fixed squeeze held 70.6%, Lite held 83.4% and the product held 99.6%. All of these are simulations.

## Put it on your robot

1. Open `examples/3_your_robot.py`.
2. Fill in the five short functions marked `TODO`. They read your robot and send it the squeeze.
3. Run it with `--dry` first. The robot reads its sensors but doesn't move.
4. Run it with an empty plastic bottle.

Your robot needs a two-finger gripper, and must report three things 30 to 250 times a second:

| Signal | Unit | Where it usually comes from |
|---|---|---|
| Squeeze per finger | newtons | Gripper motor current |
| Load on the hand, without the hand's own weight | newtons | Wrist force sensor or arm torques |
| Hand height | metres | Arm position |

The full guide is at https://grip.buildonhq.org/guide/

## Use robot language from a video

Open https://grip.buildonhq.org/camera/ on a phone, upload a video or film your hand, and save the robot language. Then:

```
python3 examples/4_play_robot_data.py robot-language.json
```

## What is here

| File | What it does |
|---|---|
| `buildon_lite/grip.py` | The Lite grip |
| `buildon_lite/sim.py` | The practice robot |
| `examples/` | Four examples to run or fill in, and a ROS 2 starting point |
| `tests/test_kit.py` | Checks that everything works |

## Safety

Lite has only been tested in simulation. Keep your robot's own safety stops on, set `max_squeeze` and `max_weight` for your gripper, stay clear of the arm and keep a hand on the emergency stop.

Questions, or a robot that keeps dropping something? julius@buildonhq.org
