"""A small practice robot, so you can try the grip before touching a real one.

Two soft fingers, one object, a table. The weight and friction are hidden from the grip.
It leaves out tilting, soft objects and odd shapes. A real robot will be harder.
"""
import random
from dataclasses import dataclass

OBJECTS = {   # weight in kg, friction, squeeze that breaks it in newtons
    "egg": ((0.05, 0.07), (0.3, 0.7), (20, 40)),
    "cup": ((0.02, 0.3), (0.3, 0.8), (6, 15)),
    "bottle": ((0.05, 1.0), (0.25, 0.8), (40, 80)),
    "box": ((0.1, 1.5), (0.25, 0.7), (60, 150)),
    "can": ((0.3, 1.5), (0.2, 0.6), (60, 120)),
}


@dataclass
class Case:
    name: str
    weight: float
    friction: float
    breaks_at: float
    seed: int


def cases(n, seed=1):
    r, out, names = random.Random(seed), [], list(OBJECTS)
    while len(out) < n:
        name = names[len(out) % 5]
        c = Case(name, *(r.uniform(*x) for x in OBJECTS[name]), r.randrange(10**9))
        if c.weight * 14 / (2 * c.friction) < min(c.breaks_at, 80):     # skip ones nothing could lift safely
            out.append(c)
    return out


def pick_up(case, grip=None, fixed=None, rate=100, noise=0.15, watch=None):
    """One pick-up with a grip (anything with .step) or a fixed squeeze. Returns "held", "dropped", "crushed" or "stopped"."""
    r, dt = random.Random(case.seed), 0.001
    offset, every = r.uniform(-0.3, 0.3), max(1, round(1 / rate / dt))
    t = squeeze = hand = speed = thing = slid = load = 0.0
    want, move, rise, going = fixed or 0.0, "hold", 0.02, None
    while t < 12:
        step = round(t / dt)
        if step % every == 0:
            if grip:
                c = grip.step(t, max(0, squeeze + r.gauss(0, 0.03 + 0.02 * squeeze)), load + offset + r.gauss(0, noise), hand)
                want, move, rise = c.squeeze, c.speed, c.rise
                if c.state == "stopped":
                    return "stopped"
            else:
                move = "hold" if t < 0.4 else "go"
            if watch:
                watch(t, squeeze, load, hand, thing)
        squeeze += (want - squeeze) * dt / 0.04
        if squeeze > case.breaks_at:
            return "crushed"
        if move == "go" and going is None:
            going = hand
        target = 0.0 if move == "hold" else rise if move == "slow" else min(0.4, max(0.0, 6 * (going + 0.2 - hand)))
        change = max(-3.0, min(3.0, (target - speed) / 0.02))
        speed += change * dt
        hand += speed * dt
        limit = 2 * case.friction * squeeze                              # the most the fingers can pull
        pull = 3000 * (hand - thing - slid)                              # soft finger pads
        if pull > limit:
            slid += (pull - limit) / 3000
            pull = limit
        load = max(0.0, pull)
        if load >= case.weight * 9.81 or thing > 0:                      # off the table: it follows the fingers
            thing = max(0.0, hand - slid - case.weight * (9.81 + max(0, change)) / 3000)
        if slid > 0.02:
            return "dropped"
        if going is not None and hand > going + 0.19:
            return "held" if thing > 0.15 else "dropped"
        t += dt
    return "dropped"
