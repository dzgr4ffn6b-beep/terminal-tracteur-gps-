import math
import unittest

from tracteur_terminal.geo import (
    along_track_m,
    bearing_deg,
    cross_track_error_m,
    destination_latlon,
    haversine_m,
    latlon_to_local,
    local_to_latlon,
    move_point,
)


class TestGeo(unittest.TestCase):
    def test_latlon_to_local_north(self):
        x, y = latlon_to_local(48.001, 2.0, 48.0, 2.0)
        self.assertAlmostEqual(x, 0.0, places=3)
        self.assertAlmostEqual(y, 111.195, delta=0.05)

    def test_latlon_to_local_east(self):
        x, y = latlon_to_local(48.0, 2.001, 48.0, 2.0)
        self.assertAlmostEqual(y, 0.0, places=3)
        self.assertAlmostEqual(x, 111.195 * math.cos(math.radians(48.0)), delta=0.05)

    def test_roundtrip(self):
        lat, lon = local_to_latlon(123.4, -56.7, 48.0, 2.0)
        x, y = latlon_to_local(lat, lon, 48.0, 2.0)
        self.assertAlmostEqual(x, 123.4, places=6)
        self.assertAlmostEqual(y, -56.7, places=6)

    def test_haversine(self):
        d = haversine_m(48.0, 2.0, 48.001, 2.0)
        self.assertAlmostEqual(d, 111.195, delta=0.05)

    def test_bearing(self):
        self.assertAlmostEqual(bearing_deg(48.0, 2.0, 48.001, 2.0), 0.0, places=1)
        self.assertAlmostEqual(bearing_deg(48.0, 2.0, 48.0, 2.001), 90.0, places=1)
        self.assertAlmostEqual(bearing_deg(48.0, 2.0, 47.999, 2.0), 180.0, places=1)

    def test_cross_track_error_sign(self):
        self.assertAlmostEqual(cross_track_error_m(3.0, 5.0, 0.0, 0.0, 0.0, 10.0), 3.0)
        self.assertAlmostEqual(cross_track_error_m(-2.0, 5.0, 0.0, 0.0, 0.0, 10.0), -2.0)

    def test_along_track(self):
        self.assertAlmostEqual(along_track_m(0.0, 5.0, 0.0, 0.0, 0.0, 10.0), 5.0)
        self.assertAlmostEqual(along_track_m(0.0, -3.0, 0.0, 0.0, 0.0, 10.0), -3.0)

    def test_move_point(self):
        x, y = move_point(0.0, 0.0, 0.0, 10.0)
        self.assertAlmostEqual(x, 0.0)
        self.assertAlmostEqual(y, 10.0)
        x, y = move_point(0.0, 0.0, math.pi / 2, 10.0)
        self.assertAlmostEqual(x, 10.0, places=6)
        self.assertAlmostEqual(y, 0.0, places=6)

    def test_destination(self):
        lat, lon = destination_latlon(48.0, 2.0, 0.0, 111.195)
        self.assertAlmostEqual(lat, 48.001, delta=0.0001)
        self.assertAlmostEqual(lon, 2.0, delta=0.0001)


if __name__ == "__main__":
    unittest.main()
