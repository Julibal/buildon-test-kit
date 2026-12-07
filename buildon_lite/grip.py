"""BuildON Lite: a simple grip for trying the idea on your own robot.

It squeezes a little, pulls up slowly and squeezes more and more until the object
leaves the table. Then it adds some extra and carries on.

This is not BuildON's product. The product uses a different method, works with
noisy sensors, remembers objects and explains its failures.
"""
from dataclasses import dataclass


@dataclass
class Command:
    squeeze: float          # newtons per finger. Send this to your gripper.
    speed: str              # "hold" (stay still), "slow" (rise at `rise` m/s) or "go" (do your normal move)
    state: str              # "reach", "touch", "pull", "carry" or "stopped"
    note: str = ""
    rise: float = 0.02


class LiteGrip:
    def __init__(self, max_squeeze=40.0, max_weight=1.5, touch=2.0, growth=18.0, extra=1.3):
        self.max_squeeze = max_squeeze      # newtons per finger. Your gripper's safe limit.
        self.max_weight = max_weight        # kg
        self.touch, self.growth, self.extra = touch, growth, extra
        self.state, self.note, self.squeeze = "reach", "", 0.0
        self._rest, self._recent, self._t, self._start = [], [], None, None

    def step(self, t, squeeze, load, height):
        """Call this 30 to 250 times a second, from the moment the hand starts reaching.

        t        seconds
        squeeze  newtons per finger, from the gripper motor current
        load     newtons pulling down on the hand, without the hand's own weight
        height   metres, from the arm
        """
        dt = 0.01 if self._t is None else max(0.001, t - self._t)
        self._t = t
        if self._start is None:
            self._start = t
        if self.state == "reach":                           # zero the load sensor
            self._rest.append(load)
            if t - self._start >= 0.2 and len(self._rest) >= 5:
                self._zero = sum(self._rest) / len(self._rest)
                self.state, self.squeeze = "touch", self.touch
            return self._say("hold")
        load -= self._zero
        if self.state == "touch":                           # wait for the fingers to close
            if squeeze < 0.7 * self.touch:
                return self._say("hold")
            self.state, self._start, self._low = "pull", t, height
        if self.state == "pull":                            # squeeze more until the load stops rising
            self.squeeze += self.growth * dt
            if self.squeeze > self.max_squeeze:
                return self._stop("too heavy or too slippery")
            self._recent = [x for x in self._recent if t - x[0] < 0.16] + [(t, load)]
            half = len(self._recent) // 2
            if half >= 2 and height - self._low > 0.004 and t - self._recent[0][0] > 0.13:
                a = sum(x[1] for x in self._recent[:half]) / half
                b = sum(x[1] for x in self._recent[half:]) / (len(self._recent) - half)
                if b > 0.1 and b - a < 0.03 * b + 0.04:
                    if b / 9.81 > self.max_weight:
                        return self._stop("heavier than the limit")
                    self.squeeze = min(self.max_squeeze, self.squeeze * self.extra)
                    self.state = "carry"
            if self.state == "pull" and height - self._low > 0.018:     # pulled 18 mm and it still hasn't lifted
                return self._stop("nothing in the hand" if load < 0.2 else "too heavy or too slippery")
            return self._say("go" if self.state == "carry" else "slow")
        return self._say("hold" if self.state == "stopped" else "go")

    def _say(self, speed):
        return Command(self.squeeze, speed, self.state, self.note)

    def _stop(self, why):
        self.state, self.note = "stopped", why
        return self._say("hold")
