import math


class Section:
    def __init__(self, index, center_offset_m, width_m):
        self.index = index
        self.center_offset_m = center_offset_m
        self.width_m = width_m
        self.manual_off = False
        self.state = False

    def interval(self):
        half = self.width_m / 2.0
        return (self.center_offset_m - half, self.center_offset_m + half)


class Implement:
    def __init__(self, name, width_m, nb_sections, hitch_distance_m=3.0, kind="outil"):
        if nb_sections < 1:
            raise ValueError("nb_sections doit être >= 1")
        if width_m <= 0:
            raise ValueError("La largeur doit être > 0")
        self.name = name
        self.width_m = width_m
        self.hitch_distance_m = hitch_distance_m
        self.kind = kind
        sw = width_m / nb_sections
        self.sections = [
            Section(i, -width_m / 2.0 + (i + 0.5) * sw, sw)
            for i in range(nb_sections)
        ]

    def section_intervals(self):
        return [s.interval() for s in self.sections]


class SectionController:
    def __init__(self, implement, coverage, tramline=None, overlap_threshold=0.9, sample_radius_m=0.5):
        self.implement = implement
        self.coverage = coverage
        self.tramline = tramline
        self.overlap_threshold = overlap_threshold
        self.sample_radius_m = sample_radius_m

    def implement_position(self, tractor_x, tractor_y, heading_rad):
        dx = math.sin(heading_rad)
        dy = math.cos(heading_rad)
        return (
            tractor_x - dx * self.implement.hitch_distance_m,
            tractor_y - dy * self.implement.hitch_distance_m,
        )

    def section_center(self, implement_x, implement_y, heading_rad, offset_m):
        rx = math.cos(heading_rad)
        ry = -math.sin(heading_rad)
        return (implement_x + rx * offset_m, implement_y + ry * offset_m)

    def compute_states(self, tractor_x, tractor_y, heading_rad, pass_index=1, pass_lateral_m=0.0, master_on=True):
        impl_x, impl_y = self.implement_position(tractor_x, tractor_y, heading_rad)
        closed = set()
        if self.tramline is not None:
            closed = self.tramline.closed_section_indices(
                pass_index, pass_lateral_m, self.implement.section_intervals()
            )
        states = []
        for s in self.implement.sections:
            if not master_on or s.manual_off or s.index in closed:
                s.state = False
            else:
                cx, cy = self.section_center(impl_x, impl_y, heading_rad, s.center_offset_m)
                frac = self.coverage.fraction_worked(cx, cy, self.sample_radius_m)
                s.state = frac < self.overlap_threshold
            states.append(s.state)
        return states
