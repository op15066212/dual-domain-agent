"""Finite handoff examples. Expected decisions come from the original traces."""
import unittest
from itertools import product


def recoverable(reports, decisions):
    table = {}
    for report, decision in zip(reports, decisions, strict=True):
        if table.setdefault(report, decision) != decision:
            return False
    return True


class Continuation(unittest.TestCase):
    def test_minimal_states_and_updates(self):
        # An independent oracle reads the full history, including duplicates.
        histories = [''.join(xs) for n in range(6) for xs in product('EA', repeat=n)]

        def signature(history):
            return tuple('E' in history + w and 'A' in history + w
                         for w in ('', 'E', 'A'))

        def advance(state, event):
            return state | {'E': 1, 'A': 2}[event]

        states = []
        for history in histories:
            state = 0
            for event in history:
                state = advance(state, event)
            states.append(state)
            for w in histories:
                result = state
                for event in w:
                    result = advance(result, event)
                self.assertEqual(result == 3, signature(history + w)[0], (history, w))
        signatures = [signature(x) for x in histories]
        self.assertEqual(len(set(signatures)), 4)
        self.assertTrue(recoverable(states, signatures))
        self.assertFalse(recoverable([s[0] for s in signatures], signatures))


class Reciprocity(unittest.TestCase):
    def test_evidence_not_just_last_frame(self):
        # Counts of one request on screen. None means a missing observation.
        traces = [(1, 1, 1), (1, 2, 1), (1, None, 1), (2, None, 1)]
        expected = ['pass', 'repair', 'unknown', 'repair']
        last = [row[-1] for row in traces]
        self.assertFalse(recoverable(last, expected))
        observations = ['repeat' if 2 in row else 'gap' if None in row else 'complete'
                        for row in traces]
        self.assertTrue(recoverable(zip(last, observations), expected))
        self.assertFalse(recoverable([2 in row for row in traces], expected))

    def test_permission_changes_action_not_observation(self):
        actions = [('pass', False), ('pass', True)]
        self.assertFalse(recoverable(['complete'] * 2, actions))
        self.assertTrue(recoverable([('complete', False), ('complete', True)], actions))

    def test_minimum_labels_by_independent_enumeration(self):
        # Two distinct reports, three possible decisions, four observations.
        for reports in product(range(2), repeat=4):
            for decisions in product(range(3), repeat=4):
                bound = max(len({d for h, d in zip(reports, decisions) if h == r})
                            for r in set(reports))
                for size in range(1, 4):
                    possible = any(recoverable(zip(reports, labels), decisions)
                                   for labels in product(range(size), repeat=4))
                    self.assertEqual(possible, size >= bound, (reports, decisions, size))

    def test_missing_report_cannot_silently_drop_a_case(self):
        with self.assertRaises(ValueError):
            recoverable(['ok'], ['pass', 'repair'])
