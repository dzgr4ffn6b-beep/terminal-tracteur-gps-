import math


class TramlinePattern:
    def __init__(self, interval_passes=0, track_spacing_m=0.0, track_width_m=0.0, first_track_offset_m=0.0):
        self.interval_passes = int(interval_passes)
        self.track_spacing_m = float(track_spacing_m)
        self.track_width_m = float(track_width_m)
        self.first_track_offset_m = float(first_track_offset_m)

    @property
    def enabled(self):
        return (
            self.interval_passes > 0
            and self.track_spacing_m > 0
            and self.track_width_m > 0
        )

    def is_tramline_pass(self, pass_index):
        if not self.enabled or pass_index < 1:
            return False
        return pass_index % self.interval_passes == 0

    def _track_centers_in_range(self, lo, hi):
        half = self.track_width_m / 2.0
        k_min = int(math.floor((lo - half - self.first_track_offset_m) / self.track_spacing_m)) - 1
        k_max = int(math.ceil((hi + half - self.first_track_offset_m) / self.track_spacing_m)) + 1
        return [
            self.first_track_offset_m + k * self.track_spacing_m
            for k in range(k_min, k_max + 1)
        ]

    def closed_section_indices(self, pass_index, pass_lateral_m, section_intervals):
        if not self.is_tramline_pass(pass_index):
            return set()
        half = self.track_width_m / 2.0
        field_intervals = [(pass_lateral_m + l, pass_lateral_m + r) for (l, r) in section_intervals]
        lo = min(l for (l, r) in field_intervals)
        hi = max(r for (l, r) in field_intervals)
        centers = self._track_centers_in_range(lo, hi)
        closed = set()
        for idx, (sec_l, sec_r) in enumerate(field_intervals):
            for c in centers:
                if sec_l < c + half and sec_r > c - half:
                    closed.add(idx)
                    break
        return closed
