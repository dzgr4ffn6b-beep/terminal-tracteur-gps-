import math
import unittest

from tracteur_terminal.guidance import ABLine, Guidance


class TestABLine(unittest.TestCase):
    def test_heading_north(self):
        line = ABLine(0.0, 0.0, 0.0, 100.0)
        self.assertAlmostEqual(line.heading_rad(), 0.0)
        self.assertAlmostEqual(line.length_m(), 100.0)

    def test_heading_east(self):
        line = ABLine(0.0, 0.0, 100.0, 0.0)
        self.assertAlmostEqual(line.heading_rad(), math.pi / 2)

    def test_same_point_rejected(self):
        with self.assertRaises(ValueError):
            ABLine(1.0, 1.0, 1.0, 1.0)

    def test_cross_track(self):
        line = ABLine(0.0, 0.0, 0.0, 100.0)
        self.assertAlmostEqual(line.cross_track_error_m(10.0, 50.0), 10.0)
        self.assertAlmostEqual(line.along_track_m(10.0, 50.0), 50.0)


class TestGuidance(unittest.TestCase):
    def test_flow(self):
        g = Guidance()
        self.assertEqual(g.mode, Guidance.IDLE)
        g.set_point_a(0.0, 0.0)
        self.assertEqual(g.mode, Guidance.WAITING_B)
        g.set_point_b(0.0, 100.0)
        self.assertEqual(g.mode, Guidance.ACTIVE)
        self.assertAlmostEqual(g.cross_track_error_m(7.0, 50.0), 7.0)

    def test_set_b_without_a(self):
        g = Guidance()
        with self.assertRaises(RuntimeError):
            g.set_point_b(1.0, 1.0)

    def test_pass_index(self):
        g = Guidance()
        g.set_point_a(0.0, 0.0)
        g.set_point_b(0.0, 1000.0)
        self.assertEqual(g.estimate_pass_index(1.0, 50.0, 3.0), 1)
        self.assertEqual(g.estimate_pass_index(7.0, 50.0, 3.0), 3)
        self.assertEqual(g.estimate_pass_index(-1.0, 50.0, 3.0), 0)

    def test_reset(self):
        g = Guidance()
        g.set_point_a(0.0, 0.0)
        g.set_point_b(0.0, 10.0)
        g.reset()
        self.assertEqual(g.mode, Guidance.IDLE)
        self.assertIsNone(g.cross_track_error_m(1.0, 1.0))


if __name__ == "__main__":
    unittest.main()
