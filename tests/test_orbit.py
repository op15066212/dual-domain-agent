"""Test both the observations and the distinctions they erase."""
import unittest
from itertools import product
from pathlib import Path

from examples.orbit import futures, histories, observe, walk


class OrbitCases(unittest.TestCase):
    def test_same_report_all_futures(self):
        cases = futures()
        self.assertEqual({r for _, r, _ in cases}, {(((20, 1), (20, 1), (19, 0)), (0, 1))})
        self.assertEqual({w for _, _, w in cases}, {''.join(w) for w in product('EO', repeat=3)})
        self.assertEqual({ends[-1] % 8 for ends, _, _ in cases}, set(range(8)))
        with self.assertRaises(ValueError):
            observe(7)

    def test_exhaustive_sources_and_published_tables(self):
        doc = (Path(__file__).resolve().parents[1] / 'orbit-cases.md').read_text(encoding='utf8')
        for (x, middle, end), _, future in futures():
            self.assertIn(f'| {x} | {middle} | {end} | {end%8} | {future} |', doc)
        cases = list(histories())
        self.assertEqual([p[0] for p, _ in cases], [121468, 121469, 121470, 121471])
        self.assertEqual([min(p[1:]) for p, _ in cases], [30367, 45551, 60735, 145931])
        for points, word in cases:
            low = min(points[1:])
            answer = '是' if low > points[0] else '否'
            self.assertIn(f'| {points[0]} | {word} | {low} | {answer} |', doc)
        self.assertEqual({p[-2] for p, _ in cases}, {492520, 164173})
        self.assertEqual({walk(p[-1], 3)[1] for p, _ in cases}, {'EEO'})
