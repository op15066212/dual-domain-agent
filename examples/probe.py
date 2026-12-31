"""Small finite decision experiments. Run python -B -m examples.probe."""
from dataclasses import dataclass
from functools import cache
from itertools import combinations

from .explore import Trial, choose


@dataclass(frozen=True)
class Case:
    name: str
    summary: str
    action: str


@dataclass(frozen=True)
class Probe:
    trial: Trial
    # Each set contains all possible readings for the corresponding case.
    readings: tuple[frozenset[str], ...]


def collisions(cases):
    """Witnesses against using just the summary to decide."""
    return [(a.name, b.name) for a, b in combinations(cases, 2)
            if a.summary == b.summary and a.action != b.action]


def plan(cases, probes, budget, reserve, seen=frozenset()):
    """Return (worst total cost, first probe index), or None if no guarantee."""
    if (not cases or type(budget) is not int or type(reserve) is not int
            or not 0 <= reserve <= budget):
        return None
    if len({p.trial.identity for p in probes}) != len(probes):
        raise ValueError("one outcome table per trial identity")
    if any(len(p.readings) != len(cases) or not all(p.readings) for p in probes):
        raise ValueError("missing predictions are not impossible events")

    @cache
    def solve(live, left, used):
        if len({cases[i].action for i in live}) == 1:
            return (0, None)
        options = []
        for j, p in enumerate(probes):
            t = p.trial
            if choose([t], left, reserve, used) is None:
                continue
            branches = {}
            for i in live:
                for reading in p.readings[i]:
                    branches.setdefault(reading, set()).add(i)
            # If this reading leaves everyone possible, skipping this test
            # can do at least as well under the same fixed predictions.
            if any(group == live for group in branches.values()):
                continue
            worst = 0
            for group in branches.values():
                tail = solve(frozenset(group), left - t.cost, used | {t.identity})
                if tail is None:
                    break
                worst = max(worst, tail[0])
            else:
                options.append((t.cost + worst, t.cost, t.identity, j))
        if options:
            cost, _, _, index = min(options)
            return cost, index
        return None

    return solve(frozenset(range(len(cases))), budget, frozenset(seen))


def replay(cases, probes, budget, reserve, observe, *, baseline=False):
    """Observe only chosen trials. Return status, action, charged cost and trace."""
    spent, seen, trace = 0, set(), []
    if (not cases or type(budget) is not int or type(reserve) is not int
            or not 0 <= reserve <= budget):
        return "unknown", None, 0, []
    while True:
        if len({c.action for c in cases}) == 1:
            return "decided", cases[0].action, spent, trace
        left = budget - spent
        if baseline:
            trial = choose([p.trial for p in probes], left, reserve, seen)
            j = next((i for i, p in enumerate(probes) if p.trial is trial), None)
        else:
            result = plan(cases, probes, left, reserve, seen)
            j = None if result is None else result[1]
        if j is None:
            return "unknown", None, spent, trace
        p = probes[j]
        spent += p.trial.cost
        seen.add(p.trial.identity)
        value = observe(p.trial)
        trace.append((p.trial.name, value))
        if value is None:
            return "unknown", None, spent, trace
        keep = [i for i, readings in enumerate(p.readings) if value in readings]
        if not keep:
            return "revise", None, spent, trace
        cases = [cases[i] for i in keep]
        probes = [Probe(q.trial, tuple(q.readings[i] for i in keep)) for q in probes]


def test_of(name, cost, *predictions, allowed=True):
    return Probe(Trial(name, cost, "which action?", name, allowed),
                 tuple(frozenset(values.split("|")) for values in predictions))


def examples():
    from .awm import Tray, predict
    start = Tray(1, 0, 0)
    targets = [Tray(0, 1, 0), Tray(0, 0, 1)]
    trays = [Case(str(i), str(t.total), "swap" if predict(start, "swap") == t else "stop")
             for i, t in enumerate(targets)]
    total = test_of("total", 1, "1", "1")
    slot = test_of("right", 2, "0", "1")
    noisy = test_of("blur", 1, "0|?", "1|?")
    for i, t in enumerate(targets):
        yield "tray" + str(i), trays, [total, slot], 2, {"total": "1", "right": str(t.right)}, trays[i].action
    yield "normal", trays, [slot], 2, {"right": "0"}, "swap"
    yield "noise", trays, [noisy, slot], 2, {"blur": "?", "right": "1"}, "stop"
    yield "overlap", trays, [noisy], 2, {"blur": "?"}, None
    yield "outside", trays, [slot], 2, {"right": "2"}, None
    yield "missing", trays, [slot], 2, {"right": None}, None
    yield "protected", trays, [test_of("write", 1, "0", "1", allowed=False), slot], 1, {}, None
    yield "same", [Case("a", "x", "wait"), Case("b", "x", "wait")], [slot], 2, {}, "wait"
    # Held out from the design: two boxes, either may exceed the limit.
    cases = [Case(str((a, b)), "13", "ship" if max(a, b) <= 8 else "split")
             for a, b in [(6, 7), (9, 4), (4, 9)]]
    checks = [test_of("sum", 1, "13", "13", "13"),
              test_of("left", 1, "ok", "over", "ok"),
              test_of("right", 1, "ok", "ok", "over")]
    for i, c in enumerate(cases):
        yield "boxes" + str(i), cases, checks, 2, dict(sum="13", left="over" if i == 1 else "ok",
                                                        right="over" if i == 2 else "ok"), c.action


    # New domain after the rule was fixed: two independent interlocks.
    states = [(True, True), (False, True), (True, False)]
    devices = [Case(str(i), "offline", "reuse" if a and b else "repair")
               for i, (a, b) in enumerate(states)]
    sensors = [test_of("indicator", 1, "off", "off", "off"),
               test_of("scan", 4, "ok", "fault", "fault"),
               test_of("switch", 2, "ok", "bad", "ok"),
               test_of("valve", 1, "ok", "ok", "bad")]
    for i, (a, b) in enumerate(states):
        yield "device" + str(i), devices, sensors, 3, {
            "indicator": "off", "switch": "ok" if a else "bad",
            "valve": "ok" if b else "bad",
        }, devices[i].action


def compare():
    """Counts are over the declared fixtures, not independent samples."""
    for old in [True, False]:
        decided = wrong = missed = unknown = revise = cost = 0
        print("baseline" if old else "candidate")
        for name, rows, tests, limit, answers, expected in examples():
            status, action, spent, trace = replay(
                rows, tests, limit + 1, 1, lambda t: answers[t.name], baseline=old)
            print(name, collisions(rows), "expected", expected, status, action, spent, trace)
            decided += status == "decided"
            wrong += action is not None and action != expected
            missed += action is None and expected is not None
            unknown += status == "unknown"
            revise += status == "revise"
            cost += spent
        yield decided, wrong, missed, unknown, revise, cost


if __name__ == "__main__":
    for result in compare():
        print("decided wrong missed unknown revise cost:", *result)
