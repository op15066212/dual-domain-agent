"""Synthetic retry traces for review.md. Each frame lists visible request IDs."""
import unittest


def first_violation(frames, successful):
    """Check uniqueness throughout and exact membership after reload."""
    if not frames or None in frames:
        raise ValueError("incomplete trace")
    for index, frame in enumerate(frames, 1):
        if len(frame) != len(set(frame)):
            return index
    return None if set(frames[-1]) == successful else len(frames)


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

    def test_missing_evidence(self):
        for frames in ([], [('A',), None, ('A',)]):
            with self.assertRaises(ValueError):
                first_violation(frames, {'A'})
