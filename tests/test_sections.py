import math
import unittest

from tracteur_terminal.coverage import CoverageGrid
from tracteur_terminal.sections import Implement, SectionController
from tracteur_terminal.tramline import TramlinePattern


class TestImplement(unittest.TestCase):
    def test_sections_geometry(self):
        imp = Implement("semoir", 3.0, 6, hitch_distance_m=4.0)
        self.assertEqual(len(imp.sections), 6)
        for s in imp.sections:
            self.assertAlmostEqual(s.width_m, 0.5)
        centers = [s.center_offset_m for s in imp.sections]
        self.assertEqual(centers, [-1.25, -0.75, -0.25, 0.25, 0.75, 1.25])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Implement("x", 0.0, 6)
        with self.assertRaises(ValueError):
            Implement("x", 3.0, 0)


class TestSectionController(unittest.TestCase):
    def setUp(self):
        self.imp = Implement("semoir", 3.0, 6, hitch_distance_m=4.0)
        self.cov = CoverageGrid(cell_m=0.5)
        self.ctrl = SectionController(self.imp, self.cov)

    def test_implement_behind_tractor(self):
        ix, iy = self.ctrl.implement_position(0.0, 0.0, 0.0)
        self.assertAlmostEqual(ix, 0.0)
        self.assertAlmostEqual(iy, -4.0)

    def test_all_on_when_no_coverage(self):
        states = self.ctrl.compute_states(0.0, 0.0, 0.0)
        self.assertEqual(states, [True] * 6)

    def test_all_off_when_covered(self):
        self.cov.mark_segment(-2.0, -4.0, 2.0, -4.0, 3.0)
        states = self.ctrl.compute_states(0.0, 0.0, 0.0)
        self.assertEqual(states, [False] * 6)

    def test_master_off(self):
        states = self.ctrl.compute_states(0.0, 0.0, 0.0, master_on=False)
        self.assertEqual(states, [False] * 6)

    def test_manual_off(self):
        self.imp.sections[2].manual_off = True
        states = self.ctrl.compute_states(0.0, 0.0, 0.0)
        self.assertFalse(states[2])
        self.assertTrue(states[0])
        self.assertTrue(states[5])

    def test_tramline_closes_section(self):
        pattern = TramlinePattern(8, 24.0, 0.75, 12.0)
        ctrl = SectionController(self.imp, self.cov, tramline=pattern)
        states = ctrl.compute_states(0.0, 0.0, 0.0, pass_index=8, pass_lateral_m=11.8)
        self.assertFalse(states[2])
        self.assertFalse(states[3])
        self.assertFalse(states[4])
        self.assertEqual(sum(states), 3)
        states = ctrl.compute_states(0.0, 0.0, 0.0, pass_index=7, pass_lateral_m=11.8)
        self.assertEqual(states, [True] * 6)

    def test_heading_rotation(self):
        ix, iy = self.ctrl.implement_position(0.0, 0.0, math.pi / 2)
        self.assertAlmostEqual(ix, -4.0)
        self.assertAlmostEqual(iy, 0.0, places=6)
        cx, cy = self.ctrl.section_center(0.0, 0.0, math.pi / 2, 1.0)
        self.assertAlmostEqual(cx, 0.0, places=6)
        self.assertAlmostEqual(cy, -1.0, places=6)


if __name__ == "__main__":
    unittest.main()
