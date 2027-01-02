"""Finite handoff examples. Expected decisions come from the original traces."""
import unittest
from itertools import product


def recoverable(reports, decisions):
    table = {}
    for report, decision in zip(reports, decisions, strict=True):
        if table.setdefault(report, decision) != decision:
            return False
    return True


class IndependentCorrespondence(unittest.TestCase):
    def test_transport_through_two_views(self):
        from itertools import permutations

        source = ('A', 'B', 'C')
        direct = {key: index for index, key in enumerate(source)}
        for middle in permutations(source):
            for order in permutations(range(3)):
                final = tuple(middle[i] for i in order)
                via = {key: order.index(middle.index(key)) for key in source}
                self.assertEqual(via == direct, final == source)
                for key in source:
                    self.assertEqual(final[via[key]], key)
                if final == ('A', 'C', 'B'):
                    self.assertEqual(via['A'], direct['A'])
                    self.assertNotEqual(via['B'], direct['B'])
                if middle != source and final == source:
                    self.assertTrue(any(middle[i] != key for key, i in direct.items()))

    def test_same_content_with_different_undo_boundaries(self):
        histories = [('A', 'B', 'C'), ('A', 'D', 'C')]
        visible = [h[-1] for h in histories]
        self.assertFalse(recoverable(visible, [h[-2] for h in histories]))
        self.assertTrue(recoverable(visible, [h[0] for h in histories]))
        self.assertTrue(recoverable([(h[-1], h[-2]) for h in histories],
                                    [h[-2] for h in histories]))

    def test_round_trip_can_preserve_the_wrong_labels(self):
        from itertools import permutations

        original = dict(zip('ABCD', range(7, 11)))
        for rows in permutations(original.values()):
            mapping = dict(zip(original, rows))
            inverse = {row: key for key, row in mapping.items()}
            self.assertEqual(set(rows), set(original.values()))
            self.assertTrue(all(inverse[mapping[k]] == k for k in original))
            # A withdrawal is specified by the original ledger, independently
            # of the candidate mapping. Compare both orders for each key.
            detected = set()
            for k in original:
                left = {mapping[x] for x in original if x != k}
                right = set(rows) - {original[k]}
                if left != right:
                    detected.add(k)
            self.assertEqual(detected, {k for k in original if original[k] != mapping[k]})
            self.assertEqual(not detected, mapping == original)

    def test_pairwise_overlap_is_not_a_common_source(self):
        from itertools import combinations

        records = [{'a', 'b'}, {'b', 'c'}, {'c', 'a'}]
        self.assertTrue(all(x & y for x, y in combinations(records, 2)))
        self.assertFalse(set.intersection(*records))
        # With independent sources allowed, every record has a witness.
        self.assertTrue(all(records))
        self.assertEqual(set.intersection(*records[:2]), {'b'})
        # A partial list need not exclude another shared source.
        completed = [choices | {'d'} for choices in records]
        self.assertEqual(set.intersection(*completed), {'d'})
        self.assertEqual(set.intersection(*completed[:2]), {'b', 'd'})


class Continuation(unittest.TestCase):
    def test_one_step_cannot_certify_future_equivalence(self):
        # Both drafts allow preview. Only the second observation, a source
        # check after preview, exposes the missing origin of the second draft.
        histories = [
            {'': 'draft', 'preview': 'draft', 'preview/check': verdict}
            for verdict in ('verified', 'unknown')
        ]
        short = [tuple(h[k] for k in ('', 'preview')) for h in histories]
        self.assertTrue(recoverable(short, short))
        self.assertFalse(recoverable(short, [h['preview/check'] for h in histories]))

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


class PartialContinuation(unittest.TestCase):
    def test_preview_cannot_stand_in_for_delivery(self):
        # Same authorized work, recipient and ticket. The sender retains the
        # right to submit only until the first actual attempt.
        traces = [
            (('preview',), 'submit'),
            (('preview', 'attempt'), 'check original receipt'),
            (('preview', 'attempt', 'received'), 'check takeover'),
            (('preview', 'attempt', 'received', 'started'), 'inspect output'),
        ]
        events, actions = zip(*traces)
        self.assertFalse(recoverable(['prepared'] * len(events), actions))
        for marker in ('attempt', 'received', 'started'):
            without = [tuple(e for e in row if e != marker) for row in events]
            self.assertFalse(recoverable(without, actions))
        self.assertTrue(recoverable(events, actions))

    def test_common_observations_miss_an_unavailable_action(self):
        pending = {'': 'unfinished', 'inspect': 'unfinished'}
        received = {**pending, 'return': 'unknown'}
        self.assertTrue(all(pending[w] == received[w] for w in pending.keys() & received.keys()))
        self.assertNotEqual(pending.keys(), received.keys())

    def test_permission_and_outcome_must_both_survive(self):
        # Each possible continuation is forbidden, allowed but unknown, or decided.
        forbidden = object()
        actions = ('inspect', 'return', 'inspect/return')
        cases = []
        for values in product((forbidden, 'unknown', 'done'), repeat=len(actions)):
            if values[0] is forbidden and values[2] is not forbidden:
                continue
            cases.append({a: v for a, v in zip(actions, values) if v is not forbidden})
        for x, y in product(cases, repeat=2):
            same_domain = x.keys() == y.keys()
            same_shared = all(x[w] == y[w] for w in x.keys() & y.keys())
            restored = all(x.get(w, forbidden) == y.get(w, forbidden) for w in actions)
            self.assertEqual(restored, same_domain and same_shared)
        self.assertFalse(recoverable(['same', 'same'], [forbidden, 'unknown']))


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
