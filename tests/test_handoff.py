"""Changing a plan, an instruction and permission have different consequences."""
import unittest
from itertools import product

from examples.handoff import inspect_scope, ring_errors, scope_counts


NEW = frozenset({'new'})
BOTH = NEW | {'live'}
EMPTY = frozenset()


class Handoff(unittest.TestCase):
    def test_handover_cannot_rewrite_the_commission(self):
        short = inspect_scope(BOTH, NEW, NEW, publish=True)
        self.assertEqual(short.omitted, {'live'})
        self.assertEqual(short.missing, {'live'})
        self.assertEqual(short.verdict, 'unknown')
        self.assertFalse(short.may_publish)
        expanded = inspect_scope(NEW, BOTH, NEW)
        self.assertEqual(expanded.added, {'live'})
        self.assertEqual(expanded.verdict, 'supported')
        self.assertFalse(expanded.may_publish)
        self.assertEqual(inspect_scope(EMPTY, BOTH, BOTH).verdict, 'unknown')

    def test_change_of_permission_does_not_change_findings(self):
        for allow in (False, True):
            r = inspect_scope(BOTH, NEW, BOTH, publish=allow)
            self.assertEqual(r.verdict, 'supported')
            self.assertEqual(r.may_publish, allow)

    def test_counterevidence_is_not_a_missing_observation(self):
        cases = (('unknown', EMPTY, EMPTY), ('refuted', EMPTY, NEW),
                 ('disputed', NEW, NEW), ('supported', NEW, EMPTY))
        for expected, seen, veto in cases:
            result = inspect_scope(NEW, BOTH, seen, veto, publish=True)
            self.assertEqual(result.verdict, expected)
            self.assertEqual(result.may_publish, expected == 'supported')
        self.assertEqual(inspect_scope(NEW, BOTH, NEW, BOTH - NEW).verdict, 'supported')

    def test_old_pass_depends_on_its_support(self):
        for backup in (EMPTY, NEW):
            self.assertEqual(inspect_scope(NEW, NEW, NEW | backup).verdict, 'supported')
            self.assertEqual(inspect_scope(NEW, NEW, backup).verdict,
                             'supported' if backup else 'unknown')

    def test_finite_witnesses(self):
        self.assertEqual(scope_counts(), (36, 4, 4))
        for w, n in product((False, True), repeat=2):
            self.assertEqual(ring_errors(w, n), 0 if w == n else 96)
