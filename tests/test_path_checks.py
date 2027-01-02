import unittest
from itertools import permutations, product

from examples.path_checks import compatible, distinguish


class PathChecks(unittest.TestCase):
    def test_every_binary_triangle_against_independent_truth_table(self):
        for p, q, r in product(range(2), repeat=3):
            views = [[{i: x, j: x ^ parity} for x in (0, 1)]
                     for i, j, parity in ((0, 1, p), (1, 2, q), (0, 2, r))]
            for pair in permutations(views, 2):
                self.assertTrue(compatible(pair))
            expected = {(a, b, c) for a, b, c in product((0, 1), repeat=3)
                        if (a != b) == p and (b != c) == q and (a != c) == r}
            for order in permutations(views):
                solutions = compatible(order)
                self.assertEqual({tuple(row[i] for i in range(3)) for row in solutions}, expected)
                self.assertEqual(len(compatible([*order, [{0: 0}]])), len(expected) // 2)

    def test_rollback_after_restart_and_renaming(self):
        labels = dict(a='ready', b='ready', c='ready', x='same', y='same', z='same',
                      restored='ok', lost='missing')
        edges = [('a', 'restart', 'x'), ('b', 'restart', 'y'), ('c', 'restart', 'z'),
                 ('x', 'undo', 'restored'), ('y', 'undo', 'lost'), ('z', 'undo', 'restored')]
        d = distinguish(labels, edges)
        self.assertEqual(d['a', 'b'], 2)
        self.assertNotIn(('a', 'c'), d)
        self.assertEqual(d, distinguish(labels, reversed(edges)))
        self.assertEqual(distinguish(labels, edges + [('c', 'restart', 'y')])['a', 'c'], 2)

    def test_identical_traces_can_hide_a_choice(self):
        # Left commits early. Right can still choose after opening.
        labels = dict.fromkeys('LRxyz', 'ready')
        edges = [('L', 'open', 'x'), ('L', 'open', 'y'), ('R', 'open', 'z'),
                 ('x', 'save', 'x'), ('y', 'undo', 'y'),
                 ('z', 'save', 'x'), ('z', 'undo', 'y')]
        d = distinguish(labels, edges)
        self.assertEqual(d['L', 'R'], 2)
        self.assertEqual(d['R', 'L'], 2)
        with self.assertRaises(ValueError):
            distinguish(labels, edges + [('L', 'cancel', '?')])
