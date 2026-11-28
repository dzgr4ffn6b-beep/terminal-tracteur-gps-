import unittest

from tracteur_terminal.tramline import TramlinePattern


def sulky_intervals():
    return [(-1.5, -1.0), (-1.0, -0.5), (-0.5, 0.0), (0.0, 0.5), (0.5, 1.0), (1.0, 1.5)]


class TestTramline(unittest.TestCase):
    def setUp(self):
        self.pattern = TramlinePattern(
            interval_passes=8,
            track_spacing_m=24.0,
            track_width_m=0.75,
            first_track_offset_m=12.0,
        )

    def test_enabled(self):
        self.assertTrue(self.pattern.enabled)
        self.assertFalse(TramlinePattern().enabled)

    def test_is_tramline_pass(self):
        self.assertFalse(self.pattern.is_tramline_pass(1))
        self.assertFalse(self.pattern.is_tramline_pass(7))
        self.assertTrue(self.pattern.is_tramline_pass(8))
        self.assertTrue(self.pattern.is_tramline_pass(16))

    def test_closed_sections_on_track(self):
        closed = self.pattern.closed_section_indices(8, 11.8, sulky_intervals())
        self.assertEqual(closed, {2, 3, 4})

    def test_no_closure_on_normal_pass(self):
        self.assertEqual(self.pattern.closed_section_indices(7, 11.8, sulky_intervals()), set())

    def test_no_closure_when_disabled(self):
        p = TramlinePattern()
        self.assertEqual(p.closed_section_indices(8, 11.8, sulky_intervals()), set())

    def test_both_tracks(self):
        closed = self.pattern.closed_section_indices(8, -11.9, sulky_intervals())
        self.assertEqual(closed, {2, 3})


if __name__ == "__main__":
    unittest.main()
