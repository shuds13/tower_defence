import math
import random
import pygame
from .base import Map, smooth_path

AREA = (700, 600)
_layers = {}  # drawn once: the scenery under the path, and the bark drawn over it


def leaf_cluster(surface, rng, cx, cy, size):
    """A clump of oak leaves: overlapping round blobs, dark underneath and lit on top"""
    blobs = [(cx + rng.uniform(-size, size), cy + rng.uniform(-size * 0.6, size * 0.6), rng.uniform(0.45, 0.75) * size)
             for _ in range(9)]
    for x, y, r in blobs:
        pygame.draw.circle(surface, (16, 40, 22), (x, y + 3), r + 2)  # shadow and outline
    for x, y, r in blobs:
        pygame.draw.circle(surface, rng.choice(((38, 92, 44), (46, 104, 48), (34, 82, 40))), (x, y), r)
    for x, y, r in blobs:
        pygame.draw.circle(surface, (72, 138, 64), (x - r * 0.3, y - r * 0.35), r * 0.45)  # light catching the top


def acorn(surface, x, y):
    pygame.draw.ellipse(surface, (40, 24, 12), (x - 5, y - 3, 10, 13))
    pygame.draw.ellipse(surface, (170, 110, 50), (x - 4, y - 2, 8, 11))
    pygame.draw.ellipse(surface, (40, 24, 12), (x - 6, y - 5, 12, 7))
    pygame.draw.ellipse(surface, (110, 74, 40), (x - 5, y - 4, 10, 5))


class OldOak(Map):
    """Four branches of an old oak, joining into a trunk that runs down to the exit."""
    bark = (112, 74, 44)
    bark_edge = (44, 26, 16)
    bark_grain = (84, 54, 32)

    def __init__(self):
        super().__init__()
        self.name = "Old Oak"
        self.difficulty = 4
        self.round_joints = True
        self.background_color = (34, 30, 52)
        self.path_color = self.bark
        self.path_thickness = 18
        self.darkpath = True  # dark bark, so the ninja throws the light shuriken
        # Enemies take turns between the branches
        self.paths = [smooth_path(points) for points in [
            [(0, 163), (165, 178), (160, 306), (282, 453), (345, 470), (345, 600)],
            [(0, 368), (141, 315), (283, 474), (328, 473), (329, 600)],
            [(700, 192), (515, 182), (527, 310), (404, 456), (354, 468), (358, 600)],
            [(700, 364), (542, 325), (413, 470), (367, 475), (373, 600)]]]

    def layers(self):
        if not _layers:
            _layers["under"] = self.draw_under()
            _layers["over"] = self.draw_over()
        return _layers["under"], _layers["over"]

    def draw_under(self):
        """Dusk sky, the leafy canopy, the ground and the dark edge of the bark"""
        rng = random.Random(3)
        surface = pygame.Surface(AREA)
        top, bottom = (28, 26, 54), (92, 58, 62)
        for y in range(AREA[1]):
            t = y / AREA[1]
            pygame.draw.line(surface, [round(a + (b - a) * t) for a, b in zip(top, bottom)], (0, y), (AREA[0], y))
        for _ in range(40):  # first stars
            pygame.draw.circle(surface, (200, 200, 220), (rng.uniform(0, 700), rng.uniform(0, 120)), rng.choice((1, 1, 1.5)))
        # Canopy along the top and around where the branches come in at the sides
        for x, y, size in [(60, 40, 46), (150, 20, 50), (250, 50, 44), (350, 18, 52), (450, 48, 46), (550, 22, 50),
                           (650, 50, 46), (20, 110, 40), (690, 130, 38), (110, 95, 34), (590, 100, 34),
                           (300, 105, 30), (420, 110, 30), (20, 260, 34), (680, 285, 34)]:
            leaf_cluster(surface, rng, x, y, size)
        # Ground at the foot of the trunk, with roots spreading out
        pygame.draw.ellipse(surface, (30, 44, 26), (150, 560, 400, 90))
        pygame.draw.ellipse(surface, (42, 60, 32), (180, 572, 340, 70))
        for x0, x1, y1 in [(330, 268, 592), (330, 290, 600), (372, 432, 592), (372, 410, 600)]:
            pygame.draw.line(surface, self.bark_edge, (x0, 575), (x1, y1), 10)
            pygame.draw.line(surface, self.bark, (x0, 575), (x1, y1), 6)
        for x, y in [(250, 585), (455, 588), (300, 572), (420, 570)]:
            acorn(surface, x, y)
        for point in self.round_path_points():
            pygame.draw.circle(surface, self.bark_edge, point, self.path_thickness / 2 + 3)
        return surface

    def draw_over(self):
        """Grain lines along the bark"""
        rng = random.Random(5)
        surface = pygame.Surface(AREA, pygame.SRCALPHA)
        for path in self.paths:
            points = [path[0]]
            for p in path[1:]:
                if math.dist(p, points[-1]) >= 6:
                    points.append(p)
            for offset in (-4.5, 0, 4.5):
                line = []
                for a, b in zip(points, points[1:]):
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    length = math.hypot(dx, dy)
                    line.append((a[0] - dy / length * offset, a[1] + dx / length * offset))
                # Broken lines, like cracks in bark
                i = rng.randrange(4)
                while i < len(line) - 1:
                    run = rng.randint(3, 8)
                    pygame.draw.lines(surface, (*self.bark_grain, 200), False, line[i:i + run + 1], 2)
                    i += run + rng.randint(2, 5)
        return surface

    def paint_features(self, window):
        window.blit(self.layers()[0], (0, 0))

    def paint_over_path(self, window):
        window.blit(self.layers()[1], (0, 0))
