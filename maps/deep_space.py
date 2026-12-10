import math
import random
import pygame
from .base import Map, smooth_path

AREA = (700, 600)
_layers = {}  # drawn once: space and the planets under the paths, and the stardust trail over them

SPACE = (6, 6, 20)

# (centre, radius, colours from dark side to lit side, has rings)
PLANETS = [((190, 190), 82, ((60, 30, 20), (190, 110, 60), (250, 200, 140)), True),
           ((520, 400), 88, ((14, 30, 60), (50, 110, 190), (170, 220, 255)), False),
           ((520, 125), 44, ((40, 40, 44), (130, 126, 120), (220, 216, 206)), False),
           ((170, 460), 48, ((30, 50, 24), (90, 150, 70), (200, 240, 160)), False),
           # Moons either side of where the paths cross, so towers there cannot see far along them
           ((452, 300), 26, ((50, 36, 40), (150, 120, 120), (230, 210, 200)), False),
           ((262, 300), 26, ((40, 44, 56), (120, 128, 150), (210, 216, 236)), False)]


def planet_blocks(centre, radius):
    """Rectangles covering a planet, for blocking line of sight (a cross and a square make a rough circle)"""
    x, y = centre
    long, short = radius * 1.8, radius * 1.0
    square = radius * 1.45
    return [(x - long / 2, y - short / 2, long, short), (x - short / 2, y - long / 2, short, long),
            (x - square / 2, y - square / 2, square, square)]


class DeepSpace(Map):
    """Two paths loop round the planets and cross once. Each is a faint band like the Milky Way."""

    def __init__(self):
        super().__init__()
        self.name = "Deep Space"
        self.difficulty = 3
        self.background_color = SPACE
        self.path_color = (14, 14, 34)  # covered by the Milky Way band (paint_over_path)
        self.path_thickness = 18
        self.round_joints = True
        self.darkpath = True
        self.paths = [smooth_path([(0, 300), (70, 255), (78, 150), (130, 82), (220, 64), (300, 110), (350, 250),
                                   (385, 400), (425, 500), (505, 535), (610, 510), (650, 420), (700, 380)]),
                      smooth_path([(700, 180), (630, 212), (560, 232), (430, 222), (330, 330), (290, 420),
                                   (262, 535), (150, 566), (68, 505), (66, 420), (0, 430)])]

    def layers(self):
        if not _layers:
            _layers["under"] = self.draw_under()
            _layers["over"] = self.draw_over()
        return _layers["under"], _layers["over"]

    def draw_under(self):
        rng = random.Random(9)
        surface = pygame.Surface(AREA)
        surface.fill(SPACE)
        # Faint nebula clouds
        haze = pygame.Surface(AREA, pygame.SRCALPHA)
        for colour, cx, cy in (((90, 40, 140), 430, 260), ((30, 70, 140), 120, 330), ((140, 40, 80), 600, 60)):
            for _ in range(40):
                x, y, r = cx + rng.gauss(0, 70), cy + rng.gauss(0, 50), rng.uniform(20, 60)
                pygame.draw.circle(haze, (*colour, 6), (x, y), r)
        surface.blit(haze, (0, 0))
        for _ in range(500):  # stars
            x, y = rng.uniform(0, 700), rng.uniform(0, 600)
            b = rng.choice((90, 120, 160, 200, 255))
            pygame.draw.circle(surface, (b, b, min(255, b + 20)), (x, y), rng.choice((1, 1, 1, 1.5)))
        for centre, radius, colours, rings in PLANETS:
            self.draw_planet(surface, centre, radius, colours, rings, rng)
        return surface

    def draw_planet(self, surface, centre, radius, colours, rings, rng):
        dark, mid, light = colours
        cx, cy = centre
        if rings:  # back half of the rings, behind the planet
            self.draw_rings(surface, centre, radius, back=True)
        # Lit from the top left: circles shrinking towards the light
        steps = 24
        for i in range(steps):
            t = i / (steps - 1)
            colour = [round(a + (b - a) * min(1, t * 2)) if t < 0.5 else round(b + (c - b) * (t - 0.5) * 2)
                      for a, b, c in zip(dark, mid, light)]
            r = radius * (1 - 0.75 * t)
            pygame.draw.circle(surface, colour, (cx - (radius - r) * 0.45, cy - (radius - r) * 0.45), r)
        if rings:
            for k in range(5):  # cloud bands
                y = cy - radius * 0.6 + k * radius * 0.3
                half = math.sqrt(max(0, radius ** 2 - (y - cy) ** 2))
                pygame.draw.line(surface, dark, (cx - half + 4, y), (cx + half - 4, y), 3)
            self.draw_rings(surface, centre, radius, back=False)
        else:
            for _ in range(int(radius / 8)):  # craters and patches
                a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0, radius * 0.7)
                r = rng.uniform(radius * 0.06, radius * 0.16)
                x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
                pygame.draw.circle(surface, dark, (x, y), r)
                pygame.draw.circle(surface, mid, (x - 1, y - 1), r * 0.7)
        pygame.draw.circle(surface, (0, 0, 0), centre, radius, 2)

    def draw_rings(self, surface, centre, radius, back):
        cx, cy = centre
        rect = pygame.Rect(0, 0, radius * 3.0, radius * 0.8)
        rect.center = centre
        ring = pygame.Surface(rect.size, pygame.SRCALPHA)
        for k, colour in enumerate(((210, 180, 130, 180), (160, 130, 90, 150), (230, 210, 170, 170))):
            pygame.draw.ellipse(ring, colour, ring.get_rect().inflate(-k * 14, -k * 4), 3)
        half = rect.height // 2
        if back:
            surface.blit(ring, rect.topleft, (0, 0, rect.width, half))
        else:
            surface.blit(ring, (rect.left, rect.top + half), (0, half, rect.width, rect.height - half))

    def draw_over(self):
        """Each path as a band of the Milky Way: a soft glowing haze, thick with tiny stars"""
        rng = random.Random(4)
        surface = pygame.Surface(AREA, pygame.SRCALPHA)
        half = self.path_thickness / 2
        points = self.round_path_points()
        for radius, strength in ((half + 9, 45), (half + 2, 60), (half - 4, 50)):
            band = pygame.Surface(AREA, pygame.SRCALPHA)
            for i, (x, y) in enumerate(points):
                shade = 0.5 + 0.5 * math.sin(i / 40)  # drifts between blue and purple along the path
                pygame.draw.circle(band, (round(90 + 60 * shade), round(90 + 20 * shade), 200), (x, y), radius)
            band.fill((255, 255, 255, strength), special_flags=pygame.BLEND_RGBA_MULT)
            surface.blit(band, (0, 0))
        for x, y in points:  # dust of tiny stars, thickest along the middle
            for _ in range(2):
                sx, sy = x + rng.gauss(0, half * 0.6), y + rng.gauss(0, half * 0.6)
                b = rng.randint(120, 255)
                pygame.draw.circle(surface, (b, b, 255, rng.randint(90, 200)), (sx, sy), 1 if rng.random() < 0.9 else 1.5)
        return surface

    def paint_features(self, window):
        window.blit(self.layers()[0], (0, 0))

    def paint_over_path(self, window):
        window.blit(self.layers()[1], (0, 0))

    def can_I_place(self, pos, w, h):
        """Not on a planet: the tower's footprint (with the usual 5 pixels' leeway) must miss each one"""
        left, right = pos[0] - w / 2 + 5, pos[0] + w / 2 - 5
        top, bottom = pos[1] - h / 2 + 5, pos[1] + h / 2 - 5
        for (cx, cy), radius, _, _ in PLANETS:
            nx, ny = min(max(cx, left), right), min(max(cy, top), bottom)
            if (nx - cx) ** 2 + (ny - cy) ** 2 < radius ** 2:
                return False
        return True

    def barriers(self):
        """The planets block the towers' line of sight"""
        return [rect for centre, radius, _, _ in PLANETS for rect in planet_blocks(centre, radius)]
