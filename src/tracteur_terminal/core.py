import math

from .geo import bearing_deg, latlon_to_local


class TerminalCore:
    def __init__(self, tractor, implement, tramline, coverage, guidance, controller, adapter, retrofit=None, on_event=None):
        self.tractor = tractor
        self.implement = implement
        self.tramline = tramline
        self.coverage = coverage
        self.guidance = guidance
        self.controller = controller
        self.adapter = adapter
        self.retrofit = retrofit
        self.on_event = on_event
        self.master_on = True
        self.last_fix = None
        self.last_xy = (0.0, 0.0)
        self.last_states = []
        self._heading_rad = 0.0
        self._prev_impl = None
        self._update_count = 0

    def _emit(self, event):
        if self.on_event is not None:
            self.on_event(event)

    def _update_heading(self, fix):
        if fix.speed_mps > 0.3 and fix.course_deg:
            self._heading_rad = math.radians(fix.course_deg)
        elif self.last_fix is not None and (fix.lat, fix.lon) != (self.last_fix.lat, self.last_fix.lon):
            b = bearing_deg(self.last_fix.lat, self.last_fix.lon, fix.lat, fix.lon)
            self._heading_rad = math.radians(b)

    def on_fix(self, fix):
        x, y = latlon_to_local(fix.lat, fix.lon, self.tractor["origine_lat"], self.tractor["origine_lon"])
        self._update_heading(fix)
        xte = self.guidance.cross_track_error_m(x, y)
        pass_lateral = xte if xte is not None else 0.0
        pass_index = self.guidance.estimate_pass_index(x, y, self.implement.width_m)
        states = self.controller.compute_states(
            x, y, self._heading_rad,
            pass_index=pass_index,
            pass_lateral_m=pass_lateral,
            master_on=self.master_on,
        )
        impl_x, impl_y = self.controller.implement_position(x, y, self._heading_rad)
        if self._prev_impl is not None and self.master_on:
            for i, on in enumerate(states):
                if not on:
                    continue
                s = self.implement.sections[i]
                c0 = self.controller.section_center(self._prev_impl[0], self._prev_impl[1], self._heading_rad, s.center_offset_m)
                c1 = self.controller.section_center(impl_x, impl_y, self._heading_rad, s.center_offset_m)
                self.coverage.mark_segment(c0[0], c0[1], c1[0], c1[1], s.width_m)
        self._prev_impl = (impl_x, impl_y)
        self.last_states = list(states)
        self.last_fix = fix
        self.last_xy = (x, y)
        self._update_count += 1
        self.adapter.send_section_states(states)
        if self.retrofit is not None:
            self.retrofit.apply(states)
        self._emit({
            "type": "update",
            "lat": fix.lat,
            "lon": fix.lon,
            "x": x,
            "y": y,
            "heading_deg": math.degrees(self._heading_rad) % 360.0,
            "xte_m": xte,
            "pass_index": pass_index,
            "pass_lateral_m": pass_lateral,
            "fix_quality": fix.quality,
            "sats": fix.sats,
            "hdop": fix.hdop,
            "rtk": fix.rtk,
            "speed_mps": fix.speed_mps,
            "states": list(states),
            "master_on": self.master_on,
            "worked_cells": len(self.coverage.cells),
        })
        return states

    def set_master(self, on):
        self.master_on = bool(on)
        self.adapter.send_working_set_master(self.master_on)

    def toggle_section(self, index):
        s = self.implement.sections[index]
        s.manual_off = not s.manual_off

    def emergency_stop(self):
        self.master_on = False
        if self.retrofit is not None:
            self.retrofit.all_off()
        self.adapter.send_section_states([False] * len(self.implement.sections))
