import math

from .geo import along_track_m, cross_track_error_m


class ABLine:
    def __init__(self, ax, ay, bx, by):
        if (ax, ay) == (bx, by):
            raise ValueError("Les points A et B doivent être distincts")
        self.ax = ax
        self.ay = ay
        self.bx = bx
        self.by = by

    def length_m(self):
        return math.hypot(self.bx - self.ax, self.by - self.ay)

    def heading_rad(self):
        return math.atan2(self.bx - self.ax, self.by - self.ay)

    def cross_track_error_m(self, x, y):
        return cross_track_error_m(x, y, self.ax, self.ay, self.bx, self.by)

    def along_track_m(self, x, y):
        return along_track_m(x, y, self.ax, self.ay, self.bx, self.by)


class Guidance:
    IDLE = "idle"
    WAITING_B = "waiting_b"
    ACTIVE = "active"

    def __init__(self):
        self.mode = self.IDLE
        self.line = None
        self.point_a = None

    def set_point_a(self, x, y):
        self.point_a = (x, y)
        self.mode = self.WAITING_B

    def set_point_b(self, x, y):
        if self.point_a is None:
            raise RuntimeError("Le point A doit être défini avant le point B")
        self.line = ABLine(self.point_a[0], self.point_a[1], x, y)
        self.mode = self.ACTIVE

    def reset(self):
        self.mode = self.IDLE
        self.line = None
        self.point_a = None

    def cross_track_error_m(self, x, y):
        if self.line is None:
            return None
        return self.line.cross_track_error_m(x, y)

    def estimate_pass_index(self, x, y, swath_width_m):
        if self.line is None or swath_width_m <= 0:
            return 1
        xte = self.line.cross_track_error_m(x, y)
        return int(math.floor(xte / swath_width_m)) + 1
