from .geo import destination_latlon
from .gps import Fix


class SimulatedGpsSource:
    def __init__(self, start_lat, start_lon, heading_deg=0.0, speed_mps=5.0, swath_m=3.0, field_length_m=200.0, step_m=2.0, passes=8):
        self.lat = start_lat
        self.lon = start_lon
        self.heading_deg = heading_deg
        self.speed_mps = speed_mps
        self.swath_m = swath_m
        self.field_length_m = field_length_m
        self.step_m = step_m
        self.passes = passes
        self.pass_index = 1
        self._remaining = field_length_m
        self._t = 0.0

    def next_fix(self):
        self.lat, self.lon = destination_latlon(self.lat, self.lon, self.heading_deg, self.step_m)
        self._remaining -= self.step_m
        self._t += self.step_m / max(self.speed_mps, 0.1)
        if self._remaining <= 0.0:
            perp = (self.heading_deg + 90.0) % 360.0
            self.lat, self.lon = destination_latlon(self.lat, self.lon, perp, self.swath_m)
            self.heading_deg = (self.heading_deg + 180.0) % 360.0
            self.pass_index += 1
            if self.pass_index > self.passes:
                self.pass_index = 1
            self._remaining = self.field_length_m
        return Fix(
            lat=self.lat,
            lon=self.lon,
            quality=4,
            sats=14,
            hdop=0.7,
            speed_mps=self.speed_mps,
            course_deg=self.heading_deg,
            timestamp=self._t,
            rtk=True,
        )
