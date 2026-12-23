import math
import pygame
import sounds
from assets import load_image, sys_font


lightmode_img = load_image('images/lightmode.png')
lightmode_img = pygame.transform.scale(lightmode_img, (50, 50))
darkmode_img = load_image('images/darkmode.png')
darkmode_img = pygame.transform.scale(darkmode_img, (50, 50))

#moon_img = load_image('images/moon.png')
#moon_img = pygame.transform.scale(moon_img, (50, 50))

house1_img = load_image('images/house1.png')
house1_img = pygame.transform.scale(house1_img, (160, 140))
house2_img = load_image('images/house2.png')
house2_img = pygame.transform.scale(house2_img, (160, 140))
house3_img = load_image('images/house3.png')
house3_img = pygame.transform.scale(house3_img, (160, 140))
tree_img = load_image('images/tree1.png')
tree1_img = pygame.transform.scale(tree_img, (70, 160))
bigtree_img = pygame.transform.scale(tree_img, (90, 180))
shorttree_img = pygame.transform.scale(tree_img, (90, 60))
shortwidetree_img = pygame.transform.scale(tree_img, (160, 60))
gianttree_img = pygame.transform.scale(tree_img, (130, 260))

explosion_img = load_image('images/explosion.png')

candle_img = load_image('images/candle.png')
candle_img = pygame.transform.scale(candle_img, (40, 80))
#eye_img = load_image('images/eye.png')
#eye_img = pygame.transform.scale(eye_img, (90, 90))

gravestone_img = load_image('images/gravestone.png')
gravestone_img = pygame.transform.scale(gravestone_img, (55, 88))

haunted_house_img = pygame.transform.smoothscale(load_image('images/haunted_house.png'), (140, 137))

# What each removable is called in the remove window
removable_names = {"bigtree_img": "tree", "shorttree_img": "tree", "shortwidetree_img": "trees", "gianttree_img": "giant tree",
                   "house1_img": "house", "house2_img": "house", "house3_img": "house", "candle_img": "candle",
                   "gravestone_img": "gravestone", "haunted_house_img": "haunted house"}

# Used in removables so does not store images
img_dict = {
    "bigtree_img": bigtree_img,
    "shorttree_img": shorttree_img,
    "shortwidetree_img": shortwidetree_img,
    "gianttree_img": gianttree_img,
    "house1_img": house1_img,
    "house2_img": house2_img,
    "house3_img": house3_img,
    "candle_img": candle_img,
    "gravestone_img": gravestone_img,
    "haunted_house_img": haunted_house_img,
    #"eye_img": eye_img,
    }



# May put this elsewhere
def get_bounding_box(polygon):
    min_x = min(polygon, key=lambda point: point[0])[0]
    min_y = min(polygon, key=lambda point: point[1])[1]
    max_x = max(polygon, key=lambda point: point[0])[0]
    max_y = max(polygon, key=lambda point: point[1])[1]

    return min_x, min_y, max_x, max_y


def is_point_inside_bounding_box(pos, bounding_box):
    x, y = pos
    min_x, min_y, max_x, max_y = bounding_box
    return min_x <= x <= max_x and min_y <= y <= max_y


def is_rect_in_box(center_x, center_y, rect_w, rect_h, bounding_box, wh=False):
    min_x, min_y, max_x, max_y = bounding_box
    if wh:  # The rectangle specified x,y,w,h instead of x,y,x,y
        max_x += min_x
        max_y += min_y
        bounding_box = (min_x, min_y, max_x, max_y)

    overlap = 15
    rect_w -= overlap
    rect_h -= overlap
    rect_x = center_x - rect_w / 2
    rect_y = center_y - rect_h / 2

    # Check if all corners of the rectangle are inside the bounding box
    # SH seems a bit overill dont need check rect_x < bb[2] - if checking ect_x + rect_w <= bb[2]
    return (bounding_box[0] <= rect_x <= bounding_box[2] and
            bounding_box[0] <= rect_x + rect_w <= bounding_box[2] and
            bounding_box[1] <= rect_y <= bounding_box[3] and
            bounding_box[1] <= rect_y + rect_h <= bounding_box[3])


def is_rect_out_box(center_x, center_y, rect_w, rect_h, bounding_box, wh=False):
    min_x, min_y, max_x, max_y = bounding_box
    if wh:  # The rectangle specified x,y,w,h instead of x,y,x,y
        max_x += min_x
        max_y += min_y
        bounding_box = (min_x, min_y, max_x, max_y)

    overlap = 10 #10
    rect_w -= overlap
    rect_h -= overlap
    rect_x = center_x - rect_w / 2
    rect_y = center_y - rect_h / 2

    # Check if all corners of the rectangle are inside the bounding box
    return ((bounding_box[2] <= rect_x or rect_x+rect_w <= bounding_box[0]) or
            (bounding_box[3] <= rect_y or rect_y+rect_h <= bounding_box[1]))


def in_shape(pos, polygon):
    bounding_box = get_bounding_box(polygon)
    #print(bounding_box)
    return is_point_inside_bounding_box(pos, bounding_box)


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


class Map():
    round_joints = False  # draw a circle at each path point (smooths curves made of many short sections)

    def __init__(self):
        self.alternate_paths = False
        self.font_color = (255, 255, 255)
        self.darkpath = False  # True for dark paths - ninja uses a light shuriken

    def progress_key(self):
        """What a profile records this map's crowns under"""
        return self.__class__

    def fresh(self):
        """A new copy of this map, as at the start (e.g. with removables back)"""
        return self.__class__()

    def paint_features(self, window):
        pass

    def paint_over_path(self, window):
        """Drawn after the path, for markings on it (e.g. road lines)"""
        pass

    def round_path_points(self, spacing=3):
        """Points every few pixels along all paths, for drawing curved paths with circles (worked out once)."""
        if getattr(self, '_round_points', None) is None:
            points = []
            for path in self.paths:
                for (x1, y1), (x2, y2) in zip(path, path[1:]):
                    steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / spacing))
                    points.extend((x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps) for i in range(steps))
                points.append(path[-1])
            self._round_points = points
        return self._round_points

    def can_I_place(self, pos, w, h):
        return True

    def barriers(self):
        """A list of barriers"""
        return []

    def get_removables(self):
        """List of removable objects"""
        return []

    def set_removables(self, removables):
        pass

    def money_bag_at(self, pos):
        return next((rem for rem in self.get_removables() if isinstance(rem, MoneyBag) and rem.rect.collidepoint(pos)), None)

    def background_mod(self, pos, window):
        pass

    def remove(self, rem, display, window):
        sounds.play('fireball')
        # Need to find a good way to just remove prompt box before showing explosion.
        #sounds.play('pop')  # this is not right either - no better than place sound - need explosion sound
        #expl_img = pygame.transform.scale(explosion_img, (rem.loc[2], rem.loc[3]))
        #explosion_rect = expl_img.get_rect(topleft=(rem.loc[0], rem.loc[1]))
        #window.blit(expl_img, explosion_rect)
        #display.flip()
        #time.sleep(1)
        #pass

    # if a map changes at any point
    def map_update(self, lev, display=None, window=None, towers=None): #, newstart=False):
        pass


class Removable():
    # Wording of the remove window, and whether the picture fades out when bought
    verb = "Clear"
    button = "Remove"
    fades = True
    available = True  # whether it can be bought at the moment

    # TODO hmm if store img - will need to remove when pickle - or store image dictionary lookup.
    def __init__(self, location, price, img):
        self.loc = location
        self.price = price
        self.img = img
        self.rect = pygame.Rect(self.loc)


def make_money_bag():
    surf = pygame.Surface((32, 36), pygame.SRCALPHA)
    for grow, color in ((0, (70, 46, 22)), (2, (190, 142, 78))):
        pygame.draw.ellipse(surf, color, (grow, 10 + grow, 32 - 2 * grow, 26 - 2 * grow))
        pygame.draw.polygon(surf, color, [(8 + grow, 1 + grow), (24 - grow, 1 + grow), (20, 14), (12, 14)])
    pygame.draw.line(surf, (120, 40, 30), (10, 11), (22, 11), 3)  # tie
    return surf


img_dict["money_bag_img"] = make_money_bag()


class MoneyBag(Removable):
    """Money lying on the map, picked up with a click. Kept with the removables, so restarting a round puts it back"""
    available = False  # not something to buy

    def __init__(self, centre, value, level):
        rect = pygame.Rect(0, 0, 32, 36)
        rect.center = centre
        super().__init__(tuple(rect), 0, "money_bag_img")
        self.value = value
        self.level = level  # when it appeared

    def draw(self, window):
        window.blit(img_dict[self.img], self.loc)
        dollar = sys_font(None, 24).render("$", True, (60, 38, 16))
        window.blit(dollar, dollar.get_rect(center=(self.rect.centerx, self.rect.top + 20)))
        text = sys_font(None, 18).render(f"${self.value}", True, (255, 226, 110))
        tag = text.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 3))
        pygame.draw.rect(window, (30, 28, 48), tag.inflate(4, 2), border_radius=3)
        window.blit(text, tag)
