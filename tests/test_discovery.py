import subprocess
from pathlib import Path
import unittest
from itertools import permutations, product

from examples.discovery import (Task, certificate, evaluate, propose, subsets,
                                transfer, verifier_pool, verify)
from examples.rotation import same


class DiscoveryTests(unittest.TestCase):
    def test_blind_solver_against_enumeration(self):
        for order, start, pair, opened, arm, budget in product(
            permutations("天月火"), "天月火", permutations("天月火", 2),
            (False, True), ("menu", "construct", "given"), (1, 2, 3)
        ):
            task = Task("".join(order), start, "".join(pair), budget=budget)
            answers = [evaluate(task, opened, arm, x) for x in order if x != start]
            # Truth varies behind the same public request.
            self.assertEqual([t[:2] for t in answers[0][3]], [t[:2] for t in answers[1][3]])
            known = start not in pair or (opened and budget >= 3 and arm != "menu")
            for decision, expected, status, trace, cost in answers:
                self.assertEqual(decision, expected if known else "unknown")
                self.assertLessEqual(cost + 1, budget)
                if trace:
                    mask, predicted, actual = trace[0]
                    self.assertEqual(set(predicted), {0, 1})
                    self.assertIn(actual, predicted)
                    self.assertIn(mask, certificate(task, opened)[1])
                else:
                    self.assertEqual(cost, 0)
                if not known:
                    self.assertEqual(status, "indistinguishable" if not opened else
                                     "budget" if budget < 3 else "missed")

    def test_exhaustion(self):
        t = Task("ABC", "A", "AB")
        self.assertEqual(subsets(t, False), ("ABC",))
        self.assertEqual(set(subsets(t, True)), set(verifier_pool()))
        self.assertEqual(certificate(t, True), ("available", ("B", "C", "AB", "AC")))
        self.assertEqual(propose(t, True, "given"), ("C", (0, 1)))
        self.assertEqual(propose(t, True, "construct"), ("AB", (1, 0)))
        for bad in [("AAZ", "A", "AZ"), ("ABC", "AB", "AB"),
                    ("ABC", "A", "AA"), ("ABC", "A", "AB", 1)]:
            with self.assertRaises(ValueError):
                Task(*bad)

    def test_recode_before_probing(self):
        for checksum, target, expected in [(2, "B", "swap"), (3, "C", "stop")]:
            task = Task("ABC", "A", "AB", checksum)
            self.assertEqual(evaluate(task, False, "menu", target),
                             (expected, expected, "already", [], 0))
        with self.assertRaises(ValueError):
            evaluate(task, False, "menu", "B")

    def test_verifier(self):
        for strict in (False, True):
            accepted = [m for m in verifier_pool() if verify(m, strict)]
            # Execute on both vectors, independently of the verifier.
            valid = {m for m in verifier_pool()
                     if len({sum(v[i] for i, x in enumerate("ABC") if x in m)
                             for v in [(0, 1, 0), (0, 0, 1)]}) == 2}
            self.assertEqual((len(valid), len(set(accepted) - valid),
                              len(valid - set(accepted)), accepted[0] in valid),
                             (4, 0, 0, True) if strict else (4, 2, 2, False))

    def test_held_out_verifier_and_trace(self):
        # Reorder and rename the entire frozen pool, including the first bad candidate.
        for labels in permutations("641"):
            remap = str.maketrans("ABC", "".join(labels))
            pool = [m.translate(remap) for m in verifier_pool()]
            valid = [m for m in pool if len(set(m) - {labels[0]}) == 1]
            accepted = [m for m in pool if verify(m, True, *labels[1:])]
            self.assertEqual(accepted, valid)
            self.assertNotIn(next(m for m in pool if verify(m, False, *labels[1:])), valid)
        subprocess.run(["node", "examples/replay-observations.mjs"],
                       cwd=Path(__file__).resolve().parents[1], check=True,
                       stdout=subprocess.DEVNULL)

    def test_other_domains(self):
        for x in map("".join, permutations("ABCD")):
            for flip in (True, False):
                self.assertEqual(transfer("ABCD", x, flip=flip), same("ABCD", x, flip=flip))
            self.assertEqual(transfer("ABCD", x, fixed=True), x == "ABCD")
