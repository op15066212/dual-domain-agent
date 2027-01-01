"""Synthetic retry traces for review.md. Each frame lists visible request IDs."""
import unittest


def first_violation(frames, successful):
    """Return the first observed violation. Only complete traces can pass."""
    for index, frame in enumerate(frames, 1):
        if frame is not None and len(frame) != len(set(frame)):
            return index
    if frames and frames[-1] is not None and set(frames[-1]) != successful:
        return len(frames)
    if not frames or None in frames:
        raise ValueError("incomplete trace")
    return None


class RetryReview(unittest.TestCase):
    def test_same_final_frame_different_verdicts(self):
        normal = [('A',), ('A',), ('A',)]
        repeated = [('A',), ('A', 'A'), ('A',)]
        self.assertEqual(normal[-1], repeated[-1])
        self.assertIsNone(first_violation(normal, {'A'}))
        self.assertEqual(first_violation(repeated, {'A'}), 2)

    def test_two_submissions_with_identical_text(self):
        submissions = {'A': 'hello', 'B': 'hello'}
        frames = [('A',), ('A', 'B'), ('A', 'B')]
        self.assertIsNone(first_violation(frames, set(submissions)))
        self.assertEqual(first_violation(frames[:2] + [('A',)], set(submissions)), 3)

    def test_missing_after_reload(self):
        self.assertEqual(first_violation([('A',), ('A',), ()], {'A'}), 3)

    def test_observed_failure_survives_missing_frames(self):
        for frames, observed in (
            ([None, ('A', 'A'), ('A',)], 2),
            ([('A', 'A'), None, None], 1),
            ([None, ('A',), ()], 3),
        ):
            with self.subTest(frames=frames):
                self.assertEqual(first_violation(frames, {'A'}), observed)

    def test_missing_evidence(self):
        for frames in ([], [('A',), None, ('A',)]):
            with self.assertRaises(ValueError):
                first_violation(frames, {'A'})
