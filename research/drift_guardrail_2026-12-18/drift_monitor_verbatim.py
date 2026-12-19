from fractions import Fraction as Q
from dataclasses import dataclass


def exact(v):
    if type(v) not in (int, str, Q):
        raise ValueError("Exact rational required")
    return Q(v)


def norm(x, y):
    return x*x - x*y + y*y


@dataclass(frozen=True)
class Snapshot:
    sequence: int = 0
    current: tuple = (Q(0), Q(0))
    net: tuple = (Q(0), Q(0))
    energy: Q = Q(0)
    violations: int = 0

    @property
    def decision(self):
        if not self.sequence:
            return "IDK"

        return (
            "CLEAR_OBSERVED"
            if self.energy == 0
            else "NULL"
        )


class DriftMonitor:

    def __init__(self):
        self._state = Snapshot()

    def snapshot(self):
        return self._state

    def observe(self, sequence, x, y):
        old = self._state

        try:
            if (
                type(sequence) is not int
                or sequence != old.sequence + 1
            ):
                raise ValueError(
                    "Sequence gap or replay"
                )

            x, y = exact(x), exact(y)
            e = norm(x, y)

            new = Snapshot(
                sequence,
                (x, y),
                (
                    old.net[0] + x,
                    old.net[1] + y
                ),
                old.energy + e,
                old.violations + int(e != 0)
            )

            if e < 0 or new.energy < old.energy:
                raise ValueError(
                    "Invariant failure"
                )

        except (
            ValueError,
            TypeError,
            ZeroDivisionError,
            OverflowError
        ) as exc:
            return {
                "status": "IDK",
                "reason": str(exc),
                "committed": False
            }

        self._state = new

        return {
            "status": new.decision,
            "committed": True,
            "state": new,
            "authenticated": False
        }

    def reports(self, sequence, a, b, c):
        try:
            a, b, c = map(exact, (a, b, c))

            if min(a, b, c) < 0:
                raise ValueError(
                    "Negative resource report"
                )

        except (
            ValueError,
            TypeError,
            ZeroDivisionError,
            OverflowError
        ) as exc:
            return {
                "status": "IDK",
                "reason": str(exc),
                "committed": False
            }

        return self.observe(
            sequence,
            a - c,
            b - c
        )


# =====================================
# DEMONSTRATION
# =====================================

monitor = DriftMonitor()

transactions = [
    (4, 0),
    (0, 3),
    (-8, -8),
    (4, 5),
    (0, 0)
]

for sequence, (x, y) in enumerate(
    transactions, 1
):
    result = monitor.observe(sequence, x, y)
    state = monitor.snapshot()

    print("\nSEQUENCE:", state.sequence)
    print("CURRENT:", state.current)
    print("NET:", state.net)
    print("HISTORY:", state.energy)
    print("VIOLATIONS:", state.violations)
    print("DECISION:", result["status"])
