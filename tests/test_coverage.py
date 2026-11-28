import unittest

from tracteur_terminal.coverage import CoverageGrid


class TestCoverage(unittest.TestCase):
    def test_mark_segment(self):
        cov = CoverageGrid(cell_m=1.0)
        cov.mark_segment(0.0, 0.0, 10.0, 0.0, 2.0)
        self.assertTrue(cov.is_worked(5.0, 0.5))
        self.assertTrue(cov.is_worked(5.0, -0.5))
        self.assertFalse(cov.is_worked(5.0, 5.0))
        self.assertFalse(cov.is_worked(20.0, 0.0))

    def test_fraction_worked(self):
        cov = CoverageGrid(cell_m=1.0)
        cov.mark_segment(0.0, 0.0, 10.0, 0.0, 2.0)
        self.assertEqual(cov.fraction_worked(5.0, 0.0, 0.5), 1.0)
        self.assertEqual(cov.fraction_worked(50.0, 50.0, 1.0), 0.0)

    def test_invalid_cell(self):
        with self.assertRaises(ValueError):
            CoverageGrid(cell_m=0.0)

    def test_worked_cell_centers(self):
        cov = CoverageGrid(cell_m=2.0)
        cov.mark_point(1.0, 1.0)
        centers = cov.worked_cell_centers()
        self.assertEqual(centers, [(1.0, 1.0)])


if __name__ == "__main__":
    unittest.main()
