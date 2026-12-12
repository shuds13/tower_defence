"""Explosions drawn in code: flash, fireball, sparks and smoke"""
import math
import random
import pygame

_discs = {}  # soft-edged discs by (radius, colour)
_glows = {}  # additive glows by (radius, brightness step)

# fire cools from white through yellow and orange to deep red
FIRE = [(255, 255, 235), (255, 236, 140), (255, 190, 60), (250, 130, 30), (215, 70, 20), (150, 35, 15), (80, 25, 15)]
SMOKE = (58, 52, 48)


def fire_colour(f):
    f = min(max(f, 0), 0.999) * (len(FIRE) - 1)
    i = int(f)
    a, b, t = FIRE[i], FIRE[i + 1], f - i
    return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


def soft_disc(radius, colour):
    """Disc of the colour, solid in the middle and fading at the edge"""
    radius = max(2, int(radius) // 2 * 2)
    colour = tuple(c // 8 * 8 for c in colour)
    key = (radius, colour)
    if key not in _discs:
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -1):
            edge = r / radius
            a = 255 if edge < 0.4 else int(255 * (1 - (edge - 0.4) / 0.6) ** 1.3)
            pygame.draw.circle(surf, colour + (a,), (radius, radius), r)
        _discs[key] = surf
    return _discs[key]


def glow(radius, brightness):
    """Warm light, for adding on top of the scene"""
    radius = max(2, int(radius) // 2 * 2)
    step = max(0, min(8, round(brightness * 8)))
    key = (radius, step)
    if key not in _glows:
        surf = pygame.Surface((radius * 2, radius * 2))
        for r in range(radius, 0, -1):
            f = (1 - r / radius) ** 1.6 * step / 8
            surf_col = (int(255 * f), int(200 * f), int(120 * f))
            pygame.draw.circle(surf, surf_col, (radius, radius), r)
        _glows[key] = surf
    return _glows[key]


def blit_disc(window, pos, radius, colour, alpha):
    if alpha <= 0 or radius < 1:
        return
    surf = soft_disc(radius, colour)
    surf.set_alpha(int(alpha))
    window.blit(surf, surf.get_rect(center=(int(pos[0]), int(pos[1]))))


def blit_glow(window, pos, radius, brightness):
    if brightness <= 0.05 or radius < 2:
        return
    surf = glow(radius, brightness)
    window.blit(surf, surf.get_rect(center=(int(pos[0]), int(pos[1]))), special_flags=pygame.BLEND_RGB_ADD)


class Explosion:
    """size is roughly the radius of the fireball at its biggest"""

    def __init__(self, pos, size):
        self.pos = pos
        self.size = size
        self.age = 0
        self.fire_life = 18 if size > 30 else 13
        self.life = self.fire_life + 12  # smoke lingers after the fire
        rnd = random.uniform
        self.puffs = []  # [offset x, offset y, start radius, end radius, delay]
        for i in range(12 if size > 30 else 7):
            a = rnd(0, 2 * math.pi)
            d = rnd(0.15, 0.6) * size if i else 0
            self.puffs.append([math.cos(a) * d, math.sin(a) * d, size * rnd(0.25, 0.4), size * rnd(0.5, 0.75), random.randint(0, 4)])
        self.sparks = []  # [x, y, vx, vy, life]
        for i in range(16 if size > 30 else 7):
            a = rnd(0, 2 * math.pi)
            v = rnd(0.6, 1.0) * size
            self.sparks.append([pos[0], pos[1], math.cos(a) * v, math.sin(a) * v, random.randint(8, 15)])
        self.smoke = []  # [offset x, offset y, radius, delay]
        for i in range(6 if size > 30 else 3):
            a = rnd(0, 2 * math.pi)
            d = rnd(0, 0.5) * size
            self.smoke.append([math.cos(a) * d, math.sin(a) * d, size * rnd(0.35, 0.5), random.randint(6, 10)])

    @property
    def done(self):
        return self.age >= self.life

    def step(self):
        self.age += 1
        for s in self.sparks:
            s[0] += s[2] * 0.25
            s[1] += s[3] * 0.25
            s[2] *= 0.86
            s[3] *= 0.86

    def draw(self, window):
        x, y = self.pos
        t = self.age
        # smoke, under the fire
        for ox, oy, r, delay in self.smoke:
            st = t - delay
            if st < 0:
                continue
            f = st / (self.life - delay)
            if f >= 1:
                continue
            rise = st * 0.5
            blit_disc(window, (x + ox * (1 + f * 0.4), y + oy - rise), r * (0.7 + 0.6 * f), SMOKE, 170 * (1 - f) ** 1.5 * min(1, st / 3))
        # fireball
        for ox, oy, r0, r1, delay in self.puffs:
            ft = t - delay
            if ft < 0:
                continue
            f = ft / self.fire_life
            if f >= 1:
                continue
            grow = 1 - (1 - min(1, f * 2.2)) ** 2
            r = r0 + (r1 - r0) * grow
            px, py = x + ox * (0.5 + grow * 0.7), y + oy * (0.5 + grow * 0.7) - f * 8
            alpha = 255 * min(1, (1 - f) * 2.2)
            blit_disc(window, (px, py), r, fire_colour(f * 1.15 + 0.15), alpha)  # cooler outside
            blit_disc(window, (px, py - r * 0.1), r * 0.7, fire_colour(f * 1.15 - 0.05), alpha * 0.6)  # hotter core
        f = t / self.fire_life
        if f < 1:
            blit_glow(window, (x, y), self.size * (1.1 + 0.3 * f), 0.5 * (1 - f) ** 2)
        # sparks
        for sx, sy, vx, vy, life in self.sparks:
            if t >= life:
                continue
            k = 1 - t / life
            col = fire_colour(0.15 + 0.5 * (1 - k))
            pygame.draw.line(window, col, (sx, sy), (sx - vx * 0.6, sy - vy * 0.6), 3 if k > 0.5 else 2)
            blit_glow(window, (sx, sy), 10, 0.8 * k)
        # white-hot flash at the start
        if t < 2:
            blit_glow(window, (x, y), self.size * 1.2, 0.6 - t * 0.3)
            blit_disc(window, (x, y), self.size * 0.45 * (1 + t * 0.3), FIRE[0], 255 - t * 90)
