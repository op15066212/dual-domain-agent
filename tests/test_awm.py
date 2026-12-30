import unittest

from examples.awm import Observation, Tray, failures, predict


class AWMTests(unittest.TestCase):
    def test_equal_total_keeps_decisive_difference(self):
        start = Tray(1, 0, 0)
        movable, frozen = Tray(0, 1, 0), Tray(0, 0, 1)
        self.assertEqual(movable.total, frozen.total)
        self.assertEqual(predict(start, 'swap'), movable)
        self.assertEqual(failures(Observation(start, 'swap', movable)), ())
        self.assertEqual(failures(Observation(start, 'swap', frozen)), ('右槽不变',))

    def test_new_observation_only_refutes_total(self):
        start = Tray(1, 0, 0)
        observed = Observation(start, 'add', Tray(2, 0, 0))
        self.assertIsNone(predict(start, 'add'))
        self.assertEqual(failures(observed), ('总数守恒',))
        self.assertEqual(predict(start, 'add', allow_add=True), observed.after)
        held_out = Tray(2, 3, 4)
        self.assertEqual(predict(held_out, 'add', allow_add=True), Tray(3, 3, 4))
        self.assertEqual(predict(held_out, 'swap', allow_add=True), Tray(3, 2, 4))
