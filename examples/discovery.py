"""Finite, non-mutating measurements. Run python -B -m examples.discovery."""
from dataclasses import dataclass
from itertools import combinations, permutations

from .probe import Case, plan, test_of
from .rotation import key, same


@dataclass(frozen=True)
class Task:
    labels: str
    start: str
    swap: str
    # Optional public receipt: one-based sum of occupied position indices.
    checksum: int | None = None
    budget: int = 3

    def __post_init__(self):
        if (len(self.labels) != 3 or len(set(self.labels)) != 3
                or self.start not in tuple(self.labels)
                or len(self.swap) != 2 or len(set(self.swap)) != 2
                or not set(self.swap) <= set(self.labels)
                or type(self.budget) is not int or self.budget < 1
                or (self.checksum is not None and
                    (type(self.checksum) is not int or self.checksum not in (1, 2, 3)
                     or self.labels[self.checksum - 1] == self.start))):
            raise ValueError("invalid public task")

    def hypotheses(self):
        return tuple(x for i, x in enumerate(self.labels, 1)
                     if x != self.start and self.checksum in (None, i))

    @property
    def fixed(self):
        return next(x for x in self.labels if x not in self.swap)


def subsets(task, opened):
    """Canonical representatives of all legal nonempty position sets."""
    sizes = (1, 2, 3) if opened else (3,)
    return tuple("".join(xs) for k in sizes for xs in combinations(task.labels, k))


def predict(task, mask):
    return tuple(int(x in mask) for x in task.hypotheses())


def consequence(task, candidate):
    # Derive the result of the operation without asking the evaluator.
    end = task.start.translate(str.maketrans(task.swap, task.swap[::-1]))
    return "swap" if candidate == end else "stop"


def propose(task, opened, arm):
    """Solver input contains neither a target nor an action label."""
    legal = subsets(task, opened)
    menus = {"menu": (task.labels,), "construct": legal,
             "given": (task.labels, task.fixed) if opened else (task.labels,)}
    masks = menus[arm]
    cases = [Case(x, "1", consequence(task, x)) for x in task.hypotheses()]
    probes = [test_of(m, 1 if m == task.labels else 2,
                      *map(str, predict(task, m))) for m in masks]
    choice = plan(cases, probes, task.budget, 1)
    if choice is None:
        return "unknown", ()
    if choice[1] is None:
        return cases[0].action, ()
    m = masks[choice[1]]
    return m, predict(task, m)


def certificate(task, opened):
    """Independent enumeration, unlimited repeat counts add no information."""
    xs = task.hypotheses()
    if len(xs) == 1 or task.start == task.fixed:
        return "already", ()
    # For two possible ball locations, a nonconstant bit suffices.
    separating = tuple(m for m in subsets(task, opened)
                       if len(set(m) & set(xs)) == 1)
    if not separating:
        return "indistinguishable", ()
    return ("budget" if task.budget < 3 else "available"), separating


def evaluate(task, opened, arm, target):
    """Keep the answer on this side of the interface until after prediction."""
    if target not in task.hypotheses():
        raise ValueError("target contradicts public evidence")
    request, forecast = propose(task, opened, arm)
    trace = []
    decision = request
    if forecast:
        bits = [int(x == target) for x in task.labels]
        reading = sum(bits[i] for i, x in enumerate(task.labels) if x in request)
        trace.append((request, forecast, reading))
        remaining = {consequence(task, x) for x, v in zip(task.hypotheses(), forecast)
                     if v == reading}
        decision = remaining.pop() if len(remaining) == 1 else "unknown"
    # Independent oracle: physically exchange entries of the initial vector.
    state = [int(x == task.start) for x in task.labels]
    i, j = map(task.labels.index, task.swap)
    state[i], state[j] = state[j], state[i]
    expected = "swap" if state[task.labels.index(target)] else "stop"
    status, _ = certificate(task, opened)
    if decision == "unknown" and status == "available":
        status = "missed"
    return decision, expected, status, trace, 2 * len(trace)


def verifier_pool():
    """Candidate functions are sets of measurements, not solver answers."""
    # Tuple order fixes the tie-break for both verifiers.
    return ("A", "ABC", "AB", "C", "AC", "B", "BC")


def verify(mask, strict, first="B", second="C"):
    # Visible check: first target B returns 1. Contract: distinguish B from C.
    return (first in mask) != (second in mask) if strict else first in mask


def transfer(word, other, fixed=False, flip=False):
    if fixed:
        return word == other
    return key(word, flip=flip) == key(other, flip=flip)


def main():
    for opened in (False, True):
        for arm in ("menu", "construct", "given"):
            for labels in permutations("ABC"):
                task = Task("".join(labels), "A", "AB")
                for target in task.hypotheses():
                    print(opened, arm, task.labels, target, evaluate(task, opened, arm, target))
    for strict in (False, True):
        print("accepted", strict, [m for m in verifier_pool() if verify(m, strict)])
    for word, other in [("ABCD", "BCDA"), ("ABCD", "DCBA")]:
        for flip in (False, True):
            assert transfer(word, other, flip=flip) == same(word, other, flip=flip)


if __name__ == "__main__":
    main()
