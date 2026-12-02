import math
import random
import pygame
from .base import Map, Removable, img_dict, is_rect_out_box, removable_names


def rock_blobs(rect, rng, step=8):
    """Overlapping circles filling a rectangle, for a lumpy rock shape."""
    x, y, w, h = rect
    blobs = []
    # Circle centres stay a radius in from the ends, so the rounded ends finish at the rectangle's ends
    if h >= w:
        length = max(h - w, 0)
        for i in range(int(length / step) + 1):
            r = w / 2 + rng.uniform(0, 4)
            blobs.append((x + w / 2 + rng.uniform(-2, 2), y + w / 2 + min(i * step, length), r))
    else:
        length = max(w - h, 0)
        for i in range(int(length / step) + 1):
            r = h / 2 + rng.uniform(0, 4)
            blobs.append((x + h / 2 + min(i * step, length), y + h / 2 + rng.uniform(-2, 2), r))
    return blobs


def smooth_path(points, samples=10):
    """A curve through the points (Catmull-Rom), as many short sections."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(samples):
            t = j / samples
            out.append(tuple(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    out.append(points[-1])
    return out


def make_rock(w, h, seed):
    """A rough, irregular fallen rock filling a w x h space."""
    rng = random.Random(seed)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w / 2, h / 2
    corners = 11
    outline = []
    for i in range(corners):
        a = 2 * math.pi * i / corners + rng.uniform(-0.15, 0.15)
        k = rng.uniform(0.82, 1.0)
        outline.append((cx + math.cos(a) * (w / 2 - 2) * k, cy + math.sin(a) * (h / 2 - 2) * k))
    pygame.draw.polygon(surf, (72, 64, 58), outline)  # shadow side
    # Lit upper left face
    lit = [(cx + (x - cx) * 0.85 - w * 0.06, cy + (y - cy) * 0.85 - h * 0.07) for x, y in outline]
    pygame.draw.polygon(surf, (112, 101, 91), lit)
    top = [(cx + (x - cx) * 0.45 - w * 0.14, cy + (y - cy) * 0.4 - h * 0.18) for x, y in outline]
    pygame.draw.polygon(surf, (134, 122, 110), top)
    for _ in range(3):  # cracks
        x0, y0 = rng.uniform(w * 0.3, w * 0.7), rng.uniform(h * 0.3, h * 0.7)
        pygame.draw.line(surf, (66, 58, 52), (x0, y0), (x0 + rng.uniform(-w, w) * 0.18, y0 + rng.uniform(-h, h) * 0.18), 2)
    pygame.draw.polygon(surf, (40, 35, 32), outline, 2)
    return surf


# Rocks fallen into the cave, in three sizes and three shapes (removables store the key, not the image)
boulder_prices = {50: 150, 60: 200, 75: 250, 90: 300}


for size in boulder_prices:
    for shape in range(3):
        key = f"boulder{size}_{shape}_img"
        img_dict[key] = make_rock(size, int(size * 0.9), seed=size * 10 + shape)
        removable_names[key] = "boulder"


def fallen_boulder(x, y, size, shape):
    return Removable((x, y, size, int(size * 0.9)), boulder_prices[size], f"boulder{size}_{shape}_img")


class Cave(Map):
    """Inside a cave split into four caverns by rock ridges. Towers cannot see through rock.
    Fallen boulders cover most of the floor beside the path until removed."""
    rock_color = (46, 40, 38)
    rock_edge = (78, 68, 60)
    floor_color = (92, 82, 72)

    def __init__(self):
        super().__init__()
        self.name = "Cave"
        self.round_joints = True
        self.difficulty = 3
        self.background_color = self.rock_color  # rock outside the cave floor
        self.path_thickness = 22
        self.path_color = (150, 130, 102)
        self.paths = [smooth_path([
            (0, 200), (80, 215), (160, 170), (130, 95), (220, 70), (290, 115), (350, 110),  # top left cavern
            (420, 105), (500, 75), (610, 105), (625, 195), (560, 230), (560, 300),  # top right
            (600, 380), (590, 480), (480, 520), (420, 440), (350, 470),  # bottom right
            (270, 480), (230, 380), (130, 370), (90, 450), (150, 525), (60, 545), (0, 520)])]  # bottom left

        # Ridges splitting the cave into four caverns, with a gap where the path goes through
        self.ridges = [(330, 0, 40, 75), (325, 145, 50, 175),  # upper middle
                       (325, 320, 50, 115), (330, 505, 40, 95),  # lower middle
                       (0, 275, 325, 45),  # left
                       (375, 275, 145, 45), (600, 275, 100, 45),  # right
                       (280, 225, 140, 145)]  # big block in the middle
        rng = random.Random(7)  # same rock shapes every time
        self.blobs = [blob for rect in self.ridges for blob in rock_blobs(rect, rng)]
        # Boulders fallen from the roof cover most of the floor beside the path
        self.removables = [fallen_boulder(x, y, size, i % 3) for i, (x, y, size) in enumerate([
            (470, 98, 90), (178, 122, 90), (378, 126, 90), (422, 322, 90), (130, 390, 90),
            (38, 50, 75), (42, 118, 75), (142, 206, 75), (462, 406, 75), (166, 474, 75),
            (606, 30, 60), (470, 182, 60), (218, 206, 60), (34, 322, 60), (370, 478, 60), (602, 490, 60), (242, 502, 60),
            (386, 30, 50), (278, 46, 50), (270, 134, 50), (562, 142, 50), (602, 226, 50), (46, 230, 50),
            (514, 342, 50), (262, 370, 50), (538, 398, 50)])]
        # Cave floor inside the rocky edge all round
        top = [(x, self.top_y(x)) for x in range(30, 671, 10)]
        right = [(self.right_x(y), y) for y in range(30, 571, 10)]
        bottom = [(x, self.bottom_y(x)) for x in range(670, 29, -10)]
        left = [(self.left_x(y), y) for y in range(570, 29, -10)]
        self.floor = top + right + bottom + left
        # Darker and lighter patches on the cave floor
        self.patches = [(rng.uniform(40, 660), rng.uniform(40, 560), rng.uniform(6, 22), rng.choice((-1, 1))) for _ in range(70)]

    @staticmethod
    def top_y(x):
        return 34 + 9 * math.sin(x / 37) + 6 * math.sin(x / 13 + 2)

    @staticmethod
    def bottom_y(x):
        return 566 + 9 * math.sin(x / 41 + 1) + 6 * math.sin(x / 11)

    @staticmethod
    def left_x(y):
        return 34 + 9 * math.sin(y / 33 + 1) + 6 * math.sin(y / 12)

    @staticmethod
    def right_x(y):
        return 666 + 9 * math.sin(y / 39) + 6 * math.sin(y / 14 + 3)

    def paint_features(self, window):
        pygame.draw.polygon(window, self.floor_color, self.floor)
        for px, py, r, shade in self.patches:
            colour = (84, 74, 65) if shade < 0 else (100, 90, 79)
            pygame.draw.ellipse(window, colour, (px - r, py - r / 2, 2 * r, r))
        pygame.draw.polygon(window, self.rock_edge, self.floor, 3)
        window.blit(self.rock_layer(window.get_size()), (0, 0))
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)

    def rock_layer(self, size):
        """The ridges, drawn once: lumpy rock with an edge round each piece."""
        if getattr(self, '_rock_layer', None) is None or self._rock_layer.get_size() != size:
            fill = pygame.Surface(size, pygame.SRCALPHA)
            for rect in self.ridges:
                rounding = 8 if min(rect[2], rect[3]) < 100 else 45  # the big middle block is rounder
                pygame.draw.rect(fill, self.rock_color, rect, border_radius=rounding)  # solid core, so pieces join up
            for x, y, r in self.blobs:
                pygame.draw.circle(fill, self.rock_color, (x, y), r)
            layer = pygame.Surface(size, pygame.SRCALPHA)
            for piece in pygame.mask.from_surface(fill).connected_components():
                pygame.draw.polygon(layer, self.rock_edge, piece.outline(), 6)
            layer.blit(fill, (0, 0))
            self._rock_layer = layer
        return self._rock_layer

    def can_I_place(self, pos, w, h):
        for rock in self.barriers():
            if not is_rect_out_box(pos[0], pos[1], w, h, rock, wh=True):
                return False
        # Only on the cave floor (same 5px leeway as other obstacles)
        left, right = pos[0] - w / 2 + 5, pos[0] + w / 2 - 5
        top, bottom = pos[1] - h / 2 + 5, pos[1] + h / 2 - 5
        for x in (left, pos[0], right):
            if top < self.top_y(x) or bottom > self.bottom_y(x):
                return False
        for y in (top, pos[1], bottom):
            if left < self.left_x(y) or right > self.right_x(y):
                return False
        return True

    def barriers(self):
        """Rock and boulders block the towers' line of sight"""
        return self.ridges + [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)
