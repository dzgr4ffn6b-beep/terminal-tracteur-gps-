import math


class CoverageGrid:
    def __init__(self, cell_m=1.0):
        if cell_m <= 0:
            raise ValueError("cell_m doit être strictement positif")
        self.cell_m = cell_m
        self.cells = set()

    def key(self, x, y):
        return (int(math.floor(x / self.cell_m)), int(math.floor(y / self.cell_m)))

    def is_worked(self, x, y):
        return self.key(x, y) in self.cells

    def mark_point(self, x, y):
        self.cells.add(self.key(x, y))

    def mark_segment(self, x0, y0, x1, y1, width_m):
        length = math.hypot(x1 - x0, y1 - y0)
        if length > 0.0:
            ux = (x1 - x0) / length
            uy = (y1 - y0) / length
        else:
            ux, uy = 0.0, 1.0
        px = -uy
        py = ux
        half = width_m / 2.0
        step = self.cell_m / 2.0
        steps = max(1, int(math.ceil(length / step)))
        cross_steps = max(1, int(math.ceil(width_m / step)))
        for i in range(steps + 1):
            t = length * i / steps
            cx = x0 + ux * t
            cy = y0 + uy * t
            for j in range(cross_steps + 1):
                s = -half + width_m * j / cross_steps
                self.cells.add(self.key(cx + px * s, cy + py * s))

    def fraction_worked(self, x, y, radius_m, samples=12):
        if radius_m <= 0.0:
            return 1.0 if self.is_worked(x, y) else 0.0
        worked = 0
        for k in range(samples):
            a = 2.0 * math.pi * k / samples
            if self.is_worked(x + radius_m * math.cos(a), y + radius_m * math.sin(a)):
                worked += 1
        return worked / samples

    def worked_cell_centers(self):
        return [
            ((cx + 0.5) * self.cell_m, (cy + 0.5) * self.cell_m)
            for (cx, cy) in self.cells
        ]
