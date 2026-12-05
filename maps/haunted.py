import math
import random
import pygame
from .base import Map, Removable, bigtree_img, gravestone_img, img_dict, is_rect_out_box, tree1_img


AREA = (700, 600)
_layers = {}  # drawn once: the night ground under everything, and the stones and mist over the path


class Haunted(Map):
    path_edge = (34, 38, 86)
    stone = (118, 128, 206)
    stone_edge = (64, 72, 140)

    def __init__(self):
        super().__init__()
        self.name = "Haunted"
        self.difficulty = 2
        self.alternate_paths = True

        path1 = [(0, 300), (110, 300), (110, 150), (207, 156), (201, 265), (330, 265),
                 (330, 375), (432, 368),(426, 369), (434, 45), (526, 50), (533, 302), (700, 310)]

        path2 = [(0, 300), (110, 300), (120, 436), (207, 436), (201, 265), (330, 265),
                 (327, 562), (440, 566),(545, 520),(533, 387),(700, 436)]

            #(330, 0), (330, 90), (450, 90), (450, 160), (540, 160), (540, 350),
                #(430, 350), (430, 300),(330, 300), (330, 450), (200,450), (200,150),
                #, , ]

        self.paths = [path1, path2]
        self.background_color = (0,25,40) #night
        self.path_thickness = 25
        #self.path_color = (238, 220, 130)  # dev color
        self.path_color = (89,100,187) # Real color
        self.round_joints = True  # rounded corners

        self.tree1 = (345, 190, 70, 160)
        self.tree2 = (450, 170, 70, 160)
        self.tree3 = (220, 70, 90, 180)
        self.tree4 = (570, 140, 70, 160)
        self.tree5 = (11, 100, 70, 160)
        self.tree6 = (220, 290, 90, 180)
        self.tree7 = (11, 320, 70, 160)
        self.gravestone = (130, 250, 50, 80)
        self.more_gravestones = [(55, 478, 50, 80), (165, 478, 50, 80), (600, 472, 50, 80), (355, 95, 50, 80)]

        self.objects = [self.tree1, self.tree2, self.tree3, self.tree4, self.tree5, self.tree6, self.tree7, self.gravestone] + self.more_gravestones

        # Haunted house over the best tower spot (inside the bottom loop) - can be bought out of the way
        self.removables = [Removable((343, 392, 140, 137), 500, "haunted_house_img")]

    def layers(self):
        if not _layers:
            _layers["under"] = self.draw_under()
            _layers["over"] = self.draw_over()
        return _layers["under"], _layers["over"]

    def draw_under(self):
        """Night sky glow, a full moon, patchy grass and the dark edge of the path"""
        rng = random.Random(13)
        surface = pygame.Surface(AREA)
        top, bottom = (8, 22, 44), (0, 28, 34)
        for y in range(AREA[1]):
            t = y / AREA[1]
            pygame.draw.line(surface, [round(a + (b - a) * t) for a, b in zip(top, bottom)], (0, y), (AREA[0], y))
        for _ in range(60):  # darker and lighter patches of grass
            x, y, w = rng.uniform(0, 700), rng.uniform(20, 600), rng.uniform(30, 90)
            color = rng.choice(((4, 34, 40), (2, 20, 32), (6, 38, 44)))
            pygame.draw.ellipse(surface, color, (x - w / 2, y - w / 6, w, w / 3))
        for _ in range(120):  # tufts
            x, y = rng.uniform(0, 700), rng.uniform(30, 600)
            for dx in (-3, 0, 3):
                pygame.draw.line(surface, (12, 56, 58), (x + dx, y), (x + dx * 1.6, y - 6), 1)
        glow = pygame.Surface(AREA, pygame.SRCALPHA)
        for radius, alpha in ((150, 10), (110, 14), (80, 20), (60, 28)):
            pygame.draw.circle(glow, (190, 210, 255, alpha), (640, 60), radius)
        surface.blit(glow, (0, 0))
        pygame.draw.circle(surface, (226, 230, 214), (640, 60), 36)
        for x, y, rad in ((628, 50, 7), (652, 70, 5), (640, 78, 4), (650, 45, 3)):  # craters
            pygame.draw.circle(surface, (200, 204, 190), (x, y), rad)
        for point in self.round_path_points():
            pygame.draw.circle(surface, self.path_edge, point, self.path_thickness / 2 + 3)
        return surface

    def draw_over(self):
        """Worn stepping stones along the path, then wisps of mist drifting across"""
        rng = random.Random(29)
        surface = pygame.Surface(AREA, pygame.SRCALPHA)
        points = self.round_path_points()
        placed = []
        for x, y in points[::7]:
            if all(math.dist((x, y), p) > 16 for p in placed):  # paths that overlap share their stones
                placed.append((x, y))
                w, h = rng.uniform(10, 15), rng.uniform(8, 11)
                x += rng.uniform(-3, 3)
                y += rng.uniform(-3, 3)
                pygame.draw.ellipse(surface, (*self.stone_edge, 220), (x - w / 2 - 1, y - h / 2 - 1, w + 2, h + 2))
                pygame.draw.ellipse(surface, (*self.stone, 200), (x - w / 2, y - h / 2, w, h))
        for _ in range(14):
            x, y, w = rng.uniform(0, 700), rng.uniform(60, 590), rng.uniform(90, 180)
            for k in range(3):
                pygame.draw.ellipse(surface, (190, 210, 230, 12), (x - w / 2 + k * 12, y - 12 + k * 4, w - k * 24, 22 - k * 6))
        return surface

    def paint_over_path(self, window):
        window.blit(self.layers()[1], (0, 0))

    def paint_features(self, window):
        window.blit(self.layers()[0], (0, 0))
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)
        window.blit(tree1_img, self.tree1)
        window.blit(tree1_img, self.tree2)
        window.blit(bigtree_img, self.tree3)
        window.blit(tree1_img, self.tree4)
        window.blit(tree1_img, self.tree5)
        window.blit(bigtree_img, self.tree6)
        window.blit(tree1_img, self.tree7)
        window.blit(gravestone_img, self.gravestone)
        for stone in self.more_gravestones:
            window.blit(gravestone_img, stone)

    def can_I_place(self, pos, w, h):
        for obj in self.objects + [removable.loc for removable in self.removables]:
            if not is_rect_out_box(pos[0], pos[1], w, h, obj, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        return self.objects + [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)
