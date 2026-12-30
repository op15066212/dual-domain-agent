"""Examples use a fixed audit target, independent of candidate selection."""
import unittest
from itertools import product

from examples.subject import TRAIN, PROBES, accepts, candidates, cross_measure, identify, labels, learn, profile, score


class SubjectTests(unittest.TestCase):
    def test_two_measures_on_both_records(self):
        refs = {'A': ('report', 'A'), 'B': ('report', 'B')}
        inputs = [('A', ('report', 'A')), ('B', ('report', 'B'))]
        self.assertEqual(list(cross_measure('report', refs, inputs)),
                         [('A', ('A', 'B'), 'A'), ('B', ('A', 'B'), 'B')])
    def test_diagnostic_examples(self):
        self.assertEqual(len(candidates(TRAIN)), 4)
        self.assertEqual(candidates(TRAIN + PROBES), [tuple(range(5))])
        self.assertEqual(learn(), candidates(TRAIN + PROBES))
        # A cheaper-looking representation can discard a critical distinction.
        self.assertEqual(score((), TRAIN + PROBES), 22)
        self.assertEqual(score(learn()[0], TRAIN + PROBES), 22)
        self.assertFalse(labels(PROBES[1]))
        self.assertTrue(accepts((0, 1, 2, 3), PROBES[1]))

    def test_evidence_identity(self):
        old = ('report', 'signed by A')
        new = ('report', 'signed by B')
        refs = {'v1': old, 'v2': new}
        self.assertEqual(identify('report', new, refs), 'v2')
        self.assertEqual(identify('report', old, refs), 'v1')
        for missing in (None, ('other', new[1]), ('report', ''), ('report', 'signed')):
            self.assertIsNone(identify('report', missing, refs))
        self.assertIsNone(identify('other', new, refs))
        self.assertIsNone(identify('report', new, {**refs, 'copy': new}))

    def test_partition_depends_on_interventions(self):
        never = (7, 9, 9, False, True, True)
        self.assertEqual(profile(never, [7]), profile(PROBES[1], [7]))
        self.assertNotEqual(profile(never, [7, 9]), profile(PROBES[1], [7, 9]))

    def test_permutation_and_larger_alphabet(self):
        rule, = learn()
        for ids, errors in [((7, 9), 2), (('red', 'blue', 'green'), 6)]:
            rows = list(product(ids, ids, ids, (False, True), (False, True), (False, True)))
            self.assertEqual(sum(accepts(rule[:-1], x) != labels(x) for x in rows), errors)
            self.assertTrue(all(accepts(rule, x) == labels(x) for x in rows))
            self.assertEqual(len({profile(x, ids) for x in rows}), len(ids) + 1)
