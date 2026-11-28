import unittest

from tracteur_terminal.gps import Fix, NmeaParser, make_sentence, parse_nmea, valid_sentence

GGA = "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47"
RMC = "$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A"
VTG = "$GPVTG,054.7,T,034.4,M,005.5,N,010.2,K*48"


class TestChecksum(unittest.TestCase):
    def test_make_sentence_matches_examples(self):
        self.assertEqual(make_sentence("GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,"), GGA)
        self.assertEqual(make_sentence("GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W"), RMC)
        self.assertEqual(make_sentence("GPVTG,054.7,T,034.4,M,005.5,N,010.2,K"), VTG)

    def test_valid_sentence(self):
        self.assertTrue(valid_sentence(GGA))
        self.assertFalse(valid_sentence("$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*00"))
        self.assertFalse(valid_sentence("GPGGA,123519*47"))


class TestParse(unittest.TestCase):
    def test_gga(self):
        msg = parse_nmea(GGA)
        self.assertEqual(msg["type"], "GGA")
        self.assertAlmostEqual(msg["lat"], 48 + 7.038 / 60.0)
        self.assertAlmostEqual(msg["lon"], 11 + 31.0 / 60.0)
        self.assertEqual(msg["quality"], 1)
        self.assertEqual(msg["sats"], 8)
        self.assertAlmostEqual(msg["hdop"], 0.9)

    def test_rmc(self):
        msg = parse_nmea(RMC)
        self.assertEqual(msg["status"], "A")
        self.assertAlmostEqual(msg["speed_knots"], 22.4)
        self.assertAlmostEqual(msg["course_deg"], 84.4)

    def test_vtg(self):
        msg = parse_nmea(VTG)
        self.assertAlmostEqual(msg["course_deg"], 54.7)
        self.assertAlmostEqual(msg["speed_kmh"], 10.2)

    def test_south_west_negative(self):
        msg = parse_nmea(make_sentence("GPGGA,000000,4807.038,S,01131.000,W,1,08,0.9,0,M,0,M,,"))
        self.assertLess(msg["lat"], 0.0)
        self.assertLess(msg["lon"], 0.0)

    def test_invalid_returns_none(self):
        self.assertIsNone(parse_nmea("$GPGGA,bad*00"))


class TestNmeaParser(unittest.TestCase):
    def test_feed_updates_fix(self):
        p = NmeaParser()
        msgs = p.feed(GGA + "\r\n" + RMC + "\r\n" + VTG + "\n")
        self.assertEqual(len(msgs), 3)
        self.assertAlmostEqual(p.fix.lat, 48 + 7.038 / 60.0)
        self.assertAlmostEqual(p.fix.lon, 11 + 31.0 / 60.0)
        self.assertAlmostEqual(p.fix.speed_mps, 10.2 / 3.6)
        self.assertAlmostEqual(p.fix.course_deg, 54.7)
        self.assertEqual(p.fix.quality, 1)
        self.assertFalse(p.fix.rtk)

    def test_rtk_flag(self):
        p = NmeaParser()
        rtk_gga = make_sentence("GPGGA,123519,4807.038,N,01131.000,E,4,12,0.7,545.4,M,46.9,M,,")
        p.feed(rtk_gga + "\n")
        self.assertTrue(p.fix.rtk)
        self.assertEqual(p.fix.quality, 4)

    def test_invalid_lines_ignored(self):
        p = NmeaParser()
        msgs = p.feed("$GPGGA,xxxx*00\n\n$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47\n")
        self.assertEqual(len(msgs), 1)
        self.assertIsInstance(p.fix, Fix)


if __name__ == "__main__":
    unittest.main()
