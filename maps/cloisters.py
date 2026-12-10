import random
import pygame
from .base import Map, Removable, img_dict, is_rect_out_box, removable_names

AREA = (700, 600)
_layers = {}  # drawn once: the courtyards and walls under the path, and the gateposts over it

# Walls split the map into four courtyards and block the towers' line of sight. There are two gateways
# through the middle wall, and one through each side.
WALLS = [
    (335, 0, 30, 180), (335, 220, 30, 160), (335, 420, 30, 180),  # down the middle
    (0, 285, 60, 30), (100, 285, 235, 30),  # across the left
    (365, 285, 235, 30), (640, 285, 60, 30),  # across the right
    (190, 100, 30, 80), (480, 420, 30, 80),  # short walls in the top left and bottom right
]
GATES = [(335, 180, 30, 40), (335, 380, 30, 40), (60, 285, 40, 30), (600, 285, 40, 30)]


def make_fountain(size):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size / 2
    pygame.draw.circle(surf, (52, 48, 44), (c, c), c)
    pygame.draw.circle(surf, (162, 156, 144), (c, c), c - 3)
    pygame.draw.circle(surf, (60, 110, 160), (c, c), c - 12)
    for r in range(int(c - 16), 6, -8):  # ripples
        pygame.draw.circle(surf, (110, 160, 210), (c, c), r, 1)
    pygame.draw.circle(surf, (162, 156, 144), (c, c), 11)
    pygame.draw.circle(surf, (200, 230, 255), (c, c - 2), 5)
    return surf


def make_hedge(w, h, seed):
    rng = random.Random(seed)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(surf, (22, 56, 26), (0, 0, w, h), border_radius=8)
    pygame.draw.rect(surf, (36, 84, 38), (2, 2, w - 4, h - 4), border_radius=7)
    for _ in range(w * h // 40):
        x, y = rng.uniform(5, w - 5), rng.uniform(5, h - 5)
        pygame.draw.circle(surf, rng.choice(((46, 102, 46), (30, 74, 34), (56, 116, 52))), (x, y), rng.uniform(2, 4))
    return surf


img_dict["fountain_img"] = make_fountain(110)
removable_names["fountain_img"] = "fountain"
img_dict["hedge_across_img"] = make_hedge(100, 36, 1)
img_dict["hedge_down_img"] = make_hedge(36, 100, 2)
removable_names["hedge_across_img"] = "hedge"
removable_names["hedge_down_img"] = "hedge"


class Cloisters(Map):
    """Four walled courtyards, with two paths sharing them. Fountains and hedges cover the best tower spots
    until bought out of the way."""
    lawn = (58, 104, 54)
    lawn_stripe = (64, 112, 58)
    stone = (128, 122, 112)
    stone_dark = (78, 72, 66)
    stone_light = (162, 156, 144)

    def __init__(self):
        super().__init__()
        self.name = "Cloisters"
        self.difficulty = 3
        self.background_color = self.lawn
        self.path_color = (196, 174, 128)  # gravel
        self.path_thickness = 20
        self.round_joints = True
        # Each path turns half way round onto the other: top left, top right, out through the bottom right;
        # and bottom right, bottom left, out through the top left. Enemies are shared out between them.
        self.paths = [[(170, 0), (170, 60), (60, 60), (60, 200), (410, 200), (410, 50), (620, 50), (620, 345), (700, 345)],
                      [(530, 600), (530, 540), (640, 540), (640, 400), (290, 400), (290, 550), (80, 550), (80, 255), (0, 255)]]
        self.removables = [
            Removable((130, 375, 110, 110), 800, "fountain_img"),  # bottom left, inside the path's loop
            Removable((460, 115, 110, 110), 800, "fountain_img"),  # top right, inside the path's loop
            Removable((215, 220, 100, 36), 300, "hedge_across_img"),  # top left, between the two paths
            Removable((385, 344, 100, 36), 300, "hedge_across_img"),  # bottom right, between the two paths
            Removable((100, 90, 36, 100), 250, "hedge_down_img"),  # top left
            Removable((564, 410, 36, 100), 250, "hedge_down_img"),  # bottom right
        ]

    def layers(self):
        if not _layers:
            _layers["under"] = self.draw_under()
            _layers["over"] = self.draw_over()
        return _layers["under"], _layers["over"]

    def draw_under(self):
        """Striped lawns, the gravel's edge and the stone walls"""
        rng = random.Random(7)
        surface = pygame.Surface(AREA)
        surface.fill(self.lawn)
        for x in range(0, AREA[0], 40):  # mown stripes
            pygame.draw.rect(surface, self.lawn_stripe, (x, 0, 20, AREA[1]))
        for _ in range(160):  # tufts and daisies
            x, y = rng.uniform(0, 700), rng.uniform(0, 600)
            if rng.random() < 0.15:
                pygame.draw.circle(surface, (236, 236, 220), (x, y), 2)
            else:
                pygame.draw.line(surface, (44, 86, 42), (x, y), (x + rng.uniform(-2, 2), y - 4), 1)
        for point in self.round_path_points():
            pygame.draw.circle(surface, (120, 104, 76), point, self.path_thickness / 2 + 2)
        for rect in WALLS:
            self.draw_wall(surface, pygame.Rect(rect), rng)
        return surface

    def draw_wall(self, surface, r, rng):
        """Stone blocks with a lit top edge"""
        pygame.draw.rect(surface, self.stone, r)
        course = 10
        across = r.width >= r.height
        if across:
            for row, y in enumerate(range(r.top, r.bottom, course)):
                pygame.draw.line(surface, self.stone_dark, (r.left, y), (r.right, y), 1)
                for x in range(r.left + (12 if row % 2 else 0), r.right, 24):
                    pygame.draw.line(surface, self.stone_dark, (x, y), (x, min(y + course, r.bottom)), 1)
        else:
            for col, x in enumerate(range(r.left, r.right, course)):
                pygame.draw.line(surface, self.stone_dark, (x, r.top), (x, r.bottom), 1)
                for y in range(r.top + (12 if col % 2 else 0), r.bottom, 24):
                    pygame.draw.line(surface, self.stone_dark, (x, y), (min(x + course, r.right), y), 1)
        for _ in range(r.width * r.height // 300):  # weathering
            x, y = rng.uniform(r.left + 2, r.right - 2), rng.uniform(r.top + 2, r.bottom - 2)
            pygame.draw.circle(surface, rng.choice((self.stone_light, self.stone_dark)), (x, y), 1)
        pygame.draw.line(surface, self.stone_light, r.topleft, (r.right - 1, r.top), 2)
        pygame.draw.line(surface, self.stone_light, r.topleft, (r.left, r.bottom - 1), 2)
        pygame.draw.rect(surface, (52, 48, 44), r, 2)

    def draw_over(self):
        """Stone posts either side of each gateway the paths run through"""
        surface = pygame.Surface(AREA, pygame.SRCALPHA)
        for gx, gy, gw, gh in GATES:
            if gw > gh:  # gateway in a wall running across: posts left and right
                posts = [(gx - 6, gy - 2, 8, gh + 4), (gx + gw - 2, gy - 2, 8, gh + 4)]
            else:  # gateway in a wall running down: posts above and below
                posts = [(gx - 2, gy - 6, gw + 4, 8), (gx - 2, gy + gh - 2, gw + 4, 8)]
            for post in posts:
                pygame.draw.rect(surface, self.stone_light, post, border_radius=2)
                pygame.draw.rect(surface, (52, 48, 44), post, 2, border_radius=2)
        return surface

    def paint_features(self, window):
        window.blit(self.layers()[0], (0, 0))
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)

    def paint_over_path(self, window):
        window.blit(self.layers()[1], (0, 0))

    def can_I_place(self, pos, w, h):
        for rect in self.barriers():
            if not is_rect_out_box(pos[0], pos[1], w, h, rect, wh=True):
                return False
        return True

    def barriers(self):
        """Walls, fountains and hedges block the towers' line of sight"""
        return WALLS + [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)
