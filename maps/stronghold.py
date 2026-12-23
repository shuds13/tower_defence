import math
import random
import pygame
from assets import sys_font
from placements import too_close_to_path
from .base import Map, MoneyBag, Removable, img_dict, is_rect_out_box, removable_names

AREA = (700, 600)
_layers = {}  # drawn once: "under" (the ground, moat and walls) and "over" (the gateways)

MOAT = (42, 62, 626, 506)
CASTLE = (70, 90, 570, 450)  # outside edge of the curtain wall
KEEP = (290, 260, 130, 110)

# The curtain wall and the walls joining it to the keep make four wards. All block the towers' sight.
WALLS = [
    (70, 90, 435, 22), (545, 90, 95, 22),  # north, with the drawbridge's gateway
    (70, 518, 460, 22), (570, 518, 70, 22),  # south
    (70, 90, 22, 40), (70, 170, 22, 370),  # west
    (618, 90, 22, 40), (618, 170, 22, 255), (618, 465, 22, 75),  # east, with the other drawbridge's gateway
    # Each of the next three has a gap where a tower can reach the routes on both sides
    (400, 112, 20, 38), (400, 215, 20, 45),  # keep to the north wall
    (420, 350, 48, 20), (542, 350, 76, 20),  # keep to the east wall
    (290, 370, 20, 85), (290, 495, 20, 23),  # keep to the south wall, with a gateway between the wards
    (92, 260, 83, 20), (249, 260, 41, 20),  # keep to the west wall
    (478, 230, 82, 14),  # inside the north east ward's bend
    (258, 112, 14, 88),  # inside the north west ward's bend
]
TURRETS = [(81, 101), (629, 101), (81, 529), (629, 529)]
GATES = [(70, 130, 22, 40), (618, 130, 22, 40), (530, 518, 40, 22), (290, 455, 20, 40), (505, 90, 40, 22), (618, 425, 22, 40)]
BRIDGES = [(42, 134, 28, 32), (640, 134, 28, 32), (534, 540, 32, 28)]  # fixed stone bridges over the moat

# Each route ends at a door of the keep, and each level uses the next one in turn
EAST, SOUTH, NORTH = 0, 1, 2
EAST_ROUTE = [(700, 150), (460, 150), (460, 215), (575, 215), (575, 310), (420, 310)]
SOUTH_ROUTE = [(550, 600), (550, 415), (460, 415), (460, 475), (140, 475), (140, 400), (240, 400), (240, 325), (290, 325)]
NORTH_ROUTE = [(625, 0), (625, 40), (32, 40), (32, 150), (230, 150), (230, 225), (300, 225), (300, 150), (355, 150), (355, 260)]
ROUTES = [EAST_ROUTE, SOUTH_ROUTE, NORTH_ROUTE]
# Where a route goes instead while its drawbridge is down: north joins east, and east joins south
DIVERTED = {
    NORTH: [(625, 0), (625, 40), (525, 40), (525, 150)] + EAST_ROUTE[1:],
    EAST: [(700, 150), (684, 150), (684, 445), (550, 445)] + SOUTH_ROUTE[1:],
}
# For each drawbridge: the gateway it shuts while up, and the deck when down
BRIDGE_GATES = {NORTH: (505, 90, 40, 22), EAST: (618, 425, 22, 40)}
BRIDGE_DECKS = {NORTH: (507, 58, 36, 56), EAST: (616, 427, 56, 36)}

BRIDGE_PRICE = 100
BRIDGE_PRICE_RISE = 100  # added each time that drawbridge is lowered

# A money bag appears on the keep's roof at level 1 and every so many levels after, worth more each time
BAG_EVERY = 10
BAG_VALUE = 100
BAG_VALUE_RISE = 100
BAG_SPOTS = [(321, 294), (389, 294), (355, 336), (321, 336), (389, 336), (355, 294)]


def draw_planks(surface, r):
    """A wooden deck with iron bands"""
    pygame.draw.rect(surface, (122, 82, 46), r)
    for x in range(r.left, r.right, 7):
        pygame.draw.line(surface, (82, 52, 28), (x, r.top), (x, r.bottom - 1), 1)
    for y in (r.top + 6, r.bottom - 9):
        pygame.draw.rect(surface, (62, 62, 68), (r.left, y, r.width, 3))
    pygame.draw.rect(surface, (48, 30, 18), r, 2)


def make_raised_drawbridge():
    """The drawbridge pulled up against its gateway, with the chains that lower it"""
    surf = pygame.Surface((56, 50), pygame.SRCALPHA)
    draw_planks(surf, pygame.Rect(8, 12, 40, 36))
    for x in (4, 51):
        for y in range(4, 48, 6):
            pygame.draw.ellipse(surf, (196, 196, 204), (x - 2, y, 5, 7), 1)
    return surf


def make_deck():
    surf = pygame.Surface((36, 56), pygame.SRCALPHA)
    draw_planks(surf, surf.get_rect())
    return surf


img_dict["drawbridge_img"] = make_raised_drawbridge()
img_dict["drawbridge_east_img"] = pygame.transform.rotate(img_dict["drawbridge_img"], -90)
removable_names["drawbridge_img"] = removable_names["drawbridge_east_img"] = "drawbridge"
deck_imgs = {NORTH: make_deck(), EAST: pygame.transform.rotate(make_deck(), -90)}


class Drawbridge(Removable):
    """Bought like an obstacle, but it is lowered for the rest of the level, and costs more each time"""
    verb = "Lower"
    button = "Lower"
    fades = False

    def __init__(self, location, img, route):
        super().__init__(location, BRIDGE_PRICE, img)
        self.route = route  # the route it diverts
        self.lowered = False
        self.available = False  # only on levels using its route


def make_drawbridges():
    return [Drawbridge((497, 62, 56, 50), "drawbridge_img", NORTH),
            Drawbridge((618, 417, 50, 56), "drawbridge_east_img", EAST)]


class Stronghold(Map):
    """Three routes into a castle, used in turn, each to its own door of the keep with walls between them.
    Lowering a drawbridge sends that level's enemies down another route instead."""
    grass = (74, 112, 58)
    stone = (134, 130, 124)
    stone_dark = (84, 80, 76)
    stone_light = (172, 168, 160)
    outline = (46, 43, 41)
    road = (178, 152, 112)

    def __init__(self):
        super().__init__()
        self.name = "Stronghold"
        self.difficulty = 4
        self.background_color = self.grass
        self.path_color = self.road
        self.path_thickness = 20
        self.round_joints = True
        self.alternate_paths = True
        self.route = None  # the route this level uses (none in the map menu)
        self.removables = make_drawbridges()

    def drawbridges(self):
        return [rem for rem in self.removables if isinstance(rem, Drawbridge)]

    def lowered(self, route):
        return any(bridge.lowered for bridge in self.drawbridges() if bridge.route == route)

    @property
    def paths(self):
        # Worked out from the drawbridges, so restarting a round or loading a save puts the right routes back
        return [DIVERTED[i] if self.lowered(i) else route for i, route in enumerate(ROUTES)]

    def map_update(self, lev, display=None, window=None, towers=None):
        """Each level uses the next route, with the drawbridges up again. Only that route's can be lowered"""
        self.route = (lev - 1) % len(ROUTES)
        for bridge in self.drawbridges():
            bridge.lowered = False
            bridge.available = bridge.route == self.route
        if (lev - 1) % BAG_EVERY == 0 and not any(isinstance(rem, MoneyBag) and rem.level == lev for rem in self.removables):
            count = (lev - 1) // BAG_EVERY
            self.removables.append(MoneyBag(BAG_SPOTS[count % len(BAG_SPOTS)], BAG_VALUE + BAG_VALUE_RISE * count, lev))

    def round_path_points(self, spacing=3):
        """All the roads are always drawn, with gaps where the drawbridges go"""
        if getattr(self, '_round_points', None) is None:
            gaps = [pygame.Rect(deck).inflate(18, 18) for deck in BRIDGE_DECKS.values()]
            points = []
            for path in ROUTES + list(DIVERTED.values()):
                for (x1, y1), (x2, y2) in zip(path, path[1:]):
                    steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / spacing))
                    points.extend((x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps) for i in range(steps))
                points.append(path[-1])
            self._round_points = [p for p in points if not any(gap.collidepoint(p) for gap in gaps)]
        return self._round_points

    def layer(self, name):
        if name not in _layers:
            _layers[name] = self.draw_over() if name == "over" else self.draw_under()
        return _layers[name]

    def draw_under(self):
        rng = random.Random(11)
        surface = pygame.Surface(AREA)
        surface.fill(self.grass)
        for _ in range(500):  # tufts
            x, y = rng.uniform(0, 700), rng.uniform(0, 600)
            pygame.draw.line(surface, rng.choice(((60, 96, 46), (90, 130, 70))), (x, y), (x + rng.uniform(-2, 2), y - 5), 1)
        # Moat
        moat = pygame.Rect(MOAT)
        pygame.draw.rect(surface, (92, 78, 54), moat.inflate(6, 6), border_radius=16)
        pygame.draw.rect(surface, (44, 88, 124), moat, border_radius=14)
        for _ in range(420):
            x, y = rng.uniform(moat.left + 6, moat.right - 16), rng.uniform(moat.top + 4, moat.bottom - 4)
            pygame.draw.line(surface, rng.choice(((74, 124, 160), (34, 72, 106))), (x, y), (x + rng.uniform(5, 12), y), 1)
        # Wards: worn flagstones
        castle = pygame.Rect(CASTLE)
        surface.fill((108, 102, 88), castle)
        for row, y in enumerate(range(castle.top, castle.bottom, 18)):
            for x in range(castle.left - (15 if row % 2 else 0), castle.right, 30):
                shade = rng.randint(-7, 7)
                flag = pygame.Rect(x + 1, y + 1, 28, 16).clip(castle)
                surface.fill((112 + shade, 106 + shade, 92 + shade), flag)
        for rect in BRIDGES:
            r = pygame.Rect(rect).inflate(4, 4)
            pygame.draw.rect(surface, self.stone, r)
            pygame.draw.rect(surface, self.outline, r, 2)
        for point in self.round_path_points():
            pygame.draw.circle(surface, (112, 92, 66), point, self.path_thickness / 2 + 2)
        for rect in WALLS:
            self.draw_wall(surface, pygame.Rect(rect), rng)
        for x, y in TURRETS:
            pygame.draw.circle(surface, self.outline, (x, y), 21)
            pygame.draw.circle(surface, self.stone, (x, y), 19)
            pygame.draw.circle(surface, self.stone_light, (x, y), 19, 3)
            pygame.draw.circle(surface, self.stone_dark, (x, y), 11)
        self.draw_keep(surface, rng)
        return surface

    def draw_wall(self, surface, r, rng):
        """A walkway between two rows of battlements"""
        pygame.draw.rect(surface, self.stone, r)
        for _ in range(r.width * r.height // 120):
            x, y = rng.uniform(r.left + 2, r.right - 3), rng.uniform(r.top + 2, r.bottom - 3)
            pygame.draw.circle(surface, rng.choice((self.stone_light, self.stone_dark)), (x, y), 1)
        if r.width >= r.height:
            for x in range(r.left + 2, r.right - 6, 14):
                for y in (r.top + 1, r.bottom - 6):
                    pygame.draw.rect(surface, self.stone_light, (x, y, 8, 5))
                    pygame.draw.rect(surface, self.stone_dark, (x, y, 8, 5), 1)
        else:
            for y in range(r.top + 2, r.bottom - 6, 14):
                for x in (r.left + 1, r.right - 6):
                    pygame.draw.rect(surface, self.stone_light, (x, y, 5, 8))
                    pygame.draw.rect(surface, self.stone_dark, (x, y, 5, 8), 1)
        pygame.draw.rect(surface, self.outline, r, 2)

    def draw_keep(self, surface, rng):
        keep = pygame.Rect(KEEP)
        self.draw_wall(surface, keep, rng)
        roof = keep.inflate(-28, -28)
        pygame.draw.rect(surface, (120, 44, 40), roof)
        corners = [roof.topleft, roof.topright, roof.bottomright, roof.bottomleft]
        for shade, a, b in (((146, 58, 50), 0, 1), ((104, 36, 34), 1, 2), ((86, 28, 28), 2, 3), ((128, 48, 44), 3, 0)):
            pygame.draw.polygon(surface, shade, [corners[a], corners[b], roof.center])
        for corner in corners:
            pygame.draw.line(surface, (70, 24, 24), corner, roof.center, 2)
        pygame.draw.rect(surface, self.outline, roof, 2)
        x, y = roof.center  # flag
        pygame.draw.line(surface, (40, 36, 34), (x, y), (x, y - 26), 3)
        pygame.draw.polygon(surface, (236, 196, 60), [(x + 2, y - 26), (x + 24, y - 20), (x + 2, y - 13)])

    def draw_over(self):
        """Posts either side of each gateway, and the keep's doors at the ends of the routes"""
        surface = pygame.Surface(AREA, pygame.SRCALPHA)
        for gx, gy, gw, gh in GATES:
            if (gx, gy, gw, gh) in ((505, 90, 40, 22), (530, 518, 40, 22)):  # through a wall running across
                posts = [(gx - 5, gy - 3, 9, gh + 6), (gx + gw - 4, gy - 3, 9, gh + 6)]
            else:
                posts = [(gx - 3, gy - 5, gw + 6, 9), (gx - 3, gy + gh - 4, gw + 6, 9)]
            for post in posts:
                pygame.draw.rect(surface, self.stone_light, post, border_radius=2)
                pygame.draw.rect(surface, self.outline, post, 2, border_radius=2)
        for door in ((412, 296, 12, 28), (286, 311, 12, 28), (341, 256, 28, 12)):
            pygame.draw.rect(surface, (74, 44, 24), door)
            pygame.draw.rect(surface, self.outline, door, 2)
        return surface

    def draw_arrows(self, window):
        """Arrows along the route this level's enemies take"""
        to_next = 20
        path = self.paths[self.route]
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            length = math.hypot(x2 - x1, y2 - y1)
            dx, dy = (x2 - x1) / length, (y2 - y1) / length
            while to_next < length:
                x, y = x1 + dx * to_next, y1 + dy * to_next
                pygame.draw.lines(window, (104, 66, 34), False, [(x - 4 * dx - 5 * dy, y - 4 * dy + 5 * dx), (x + 2 * dx, y + 2 * dy),
                                                                 (x - 4 * dx + 5 * dy, y - 4 * dy - 5 * dx)], 3)
                to_next += 45
            to_next -= length

    def paint_features(self, window):
        window.blit(self.layer("under"), (0, 0))

    def paint_over_path(self, window):
        for bridge in self.drawbridges():
            if bridge.lowered:
                window.blit(deck_imgs[bridge.route], BRIDGE_DECKS[bridge.route])
        if self.route is not None:
            self.draw_arrows(window)
        window.blit(self.layer("over"), (0, 0))
        for rem in self.removables:
            if isinstance(rem, MoneyBag):
                rem.draw(window)
        for bridge in self.drawbridges():
            if not bridge.lowered:
                window.blit(img_dict[bridge.img], bridge.loc)
                if bridge.available:  # price tag on the one that can be lowered this level
                    text = sys_font(None, 22).render(f"${bridge.price}", True, (255, 226, 110))
                    tag = text.get_rect(center=bridge.rect.center)
                    pygame.draw.rect(window, (30, 28, 48), tag.inflate(8, 6), border_radius=4)
                    window.blit(text, tag)

    def can_I_place(self, pos, w, h):
        """Anywhere in the wards, clear of the walls"""
        x, y, cw, ch = CASTLE
        if not (x < pos[0] < x + cw and y < pos[1] < y + ch):
            return False
        # Keep off the ways over the drawbridges and the roads they replace, whichever is in use now
        for path in ROUTES + list(DIVERTED.values()):
            if any(too_close_to_path(pos, a, b, w, h) for a, b in zip(path, path[1:])):
                return False
        return all(is_rect_out_box(pos[0], pos[1], w, h, rect, wh=True) for rect in WALLS + [KEEP] + list(BRIDGE_GATES.values()))

    def barriers(self):
        """Walls and the keep block the towers' line of sight, as do the drawbridges while they are up"""
        return WALLS + [KEEP] + [gate for route, gate in BRIDGE_GATES.items() if not self.lowered(route)]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        if sum(hasattr(rem, "route") for rem in removables) != 2:
            removables[:] = make_drawbridges()  # a game saved when there was one drawbridge
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        rem.lowered = True
        rem.available = False
        rem.price += BRIDGE_PRICE_RISE
