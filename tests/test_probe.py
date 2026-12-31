import unittest
from itertools import permutations, product

from examples.probe import Case, collisions, examples, plan, replay, test_of as probe


class ProbeTests(unittest.TestCase):
    def test_replay(self):
        for name, rows, checks, limit, observations, expected in examples():
            def observe(t):
                self.assertTrue(t.allowed)
                return observations[t.name]

            with self.subTest(name=name):
                for order in permutations(checks):
                    status, action, spent, trace = replay(rows, order, limit + 1, 1, observe)
                    self.assertEqual(action, expected)
                    self.assertLessEqual(spent, limit)
                    self.assertEqual(len(trace), len(set(t for t, _ in trace)))
                    if name in ("same", "protected", "overlap"):
                        self.assertEqual(spent, 0)
                    if name in ("outside", "missing"):
                        self.assertEqual(spent, 2)
                        self.assertEqual(status, "revise" if name == "outside" else "unknown")
                if name.startswith("tray"):
                    self.assertEqual(collisions(rows), [("0", "1")])
                    self.assertEqual(replay(rows, checks, 3, 1, observe, baseline=True)[:3],
                                     ("unknown", None, 1))

    def test_one_probe_against_pair_oracle(self):
        # Independent pairwise characterization from AWM.Loop.decisive_iff.
        for values in product(("0", "1", "0|1"), repeat=3):
            q = probe("observe", 2, *values)
            for acts in product("ab", repeat=3):
                rows = [Case(str(i), "s", action) for i, action in enumerate(acts)]
                decisive = all(x == y or a.isdisjoint(b)
                               for (x, a), (y, b) in product(zip(acts, q.readings), repeat=2))
                self.assertEqual(plan(rows, [q], 3, 1) is not None, decisive)

    def test_cost_and_invalid_inputs(self):
        rows = [Case(x, "s", x) for x in "ab"]
        q = probe("observe", 1, "0", "1")
        self.assertIsNone(plan(rows, [q], 1, 0, {q.trial.identity}))
        for cost in (True, 0, -1, 2):
            self.assertIsNone(plan(rows, [probe("x", cost, "0", "1")], 2, 1))
        for bad in ([q, q], [probe("x", 1, "0")]):
            with self.assertRaises(ValueError):
                plan(rows, bad, 1, 0)
        self.assertIsNone(plan([], [], 1, 0))
        self.assertIsNone(plan(rows, [q], True, 0))

    def test_partial_information_is_not_a_guarantee(self):
        rows = [Case(x, "s", x) for x in "ab"]
        tests = [probe("x", 1, "0|?", "1|?")]
        read = lambda _: "0"
        self.assertEqual(replay(rows, tests, 1, 0, read)[:3], ("unknown", None, 0))
        self.assertEqual(replay(rows, tests, 1, 0, read, baseline=True)[:3],
                         ("decided", "a", 1))

    def test_held_out_repair(self):
        # A device can be reused only when both interlocks are engaged.
        rows = [Case(str(i), "offline", "reuse" if i == 0 else "repair") for i in range(3)]
        tests = [probe("indicator", 1, "off", "off", "off"),
                 probe("scan", 4, "ok", "fault", "fault"),
                 probe("switch", 2, "ok", "bad", "ok"),
                 probe("valve", 1, "ok", "ok", "bad")]
        for order in permutations(tests):
            self.assertEqual(plan(rows, order, 5, 1)[0], 3)
            for i, row in enumerate(rows):
                readings = {p.trial: next(iter(p.readings[i])) for p in order}
                self.assertEqual(replay(rows, order, 4, 1, readings.get)[1], row.action)
                self.assertEqual(replay(rows, order, 4, 1, readings.get, baseline=True)[1],
                                 "repair" if i == 2 else None)

    def test_compared_costs_and_failures(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from examples.probe import compare

        with redirect_stdout(StringIO()):
            self.assertEqual(list(compare()), [(6, 0, 5, 8, 1, 21), (11, 0, 0, 3, 1, 24)])

    def test_distinct_trials_can_share_a_name_but_not_an_identity(self):
        from dataclasses import replace
        rows = [Case(x, "s", x) for x in "ab"]
        first = probe("first", 1, "0", "0")
        second = probe("second", 1, "0", "1")
        second = replace(second, trial=replace(second.trial, name="first"))
        self.assertEqual(plan(rows, [first, second], 1, 0), (1, 1))
        self.assertEqual(collisions([rows[0], Case("b", "s", "a")]), [])
