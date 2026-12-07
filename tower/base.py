from assets import card_versions
import math
import pygame

def line_intersects_rect(p1, p2, rect):
    """
    Check if a line segment intersects a rectangle.

    Args:
    p1, p2 (tuple): Points representing the line segment (x1, y1), (x2, y2).
    rect (tuple): The rectangle (x, y, width, height).

    Returns:
    bool: True if the line intersects the rectangle, False otherwise.
    """
    rect_x, rect_y, rect_w, rect_h = rect
    rect_top_left = (rect_x, rect_y)
    rect_top_right = (rect_x + rect_w, rect_y)
    rect_bottom_left = (rect_x, rect_y + rect_h)
    rect_bottom_right = (rect_x + rect_w, rect_y + rect_h)

    def ccw(A, B, C):
        return (C[1]-A[1]) * (B[0]-A[0]) > (B[1]-A[1]) * (C[0]-A[0])

    def intersect(A, B, C, D):
        return ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D)

    # Check if the line intersects any of the sides of the rectangle
    return (intersect(p1, p2, rect_top_left, rect_top_right) or
            intersect(p1, p2, rect_top_right, rect_bottom_right) or
            intersect(p1, p2, rect_bottom_right, rect_bottom_left) or
            intersect(p1, p2, rect_bottom_left, rect_top_left))


def draw_sight(window, centre, radius, barriers, color, light_alpha=35, shadow_alpha=120):
    """Fill a tower's range circle, shading the parts hidden behind barriers.

    Line of sight runs from the tower centre to the enemy centre, so the hidden area behind
    a rect is bounded by the lines from the centre through its two outermost corners.
    """
    radius = int(radius)
    if radius <= 0:
        return
    cx, cy = centre
    size = 2 * radius + 2
    ox, oy = cx - radius - 1, cy - radius - 1  # window position of the surface
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(surf, (*color[:3], light_alpha), (radius + 1, radius + 1), radius)

    shade_hidden(surf, centre, radius, barriers, (ox, oy), (0, 0, 0, shadow_alpha))

    # Trim the shadows to the circle
    mask = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(mask, (255, 255, 255, 255), (radius + 1, radius + 1), radius)
    surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    window.blit(surf, (ox, oy))


def shade_hidden(surf, centre, radius, barriers, offset, shade):
    """Paint the parts of a range circle hidden behind barriers in shade (a transparent shade cuts
    them out). offset is the window position of surf. May paint past the circle's edge."""
    cx, cy = centre
    ox, oy = offset
    far = 2 * radius
    for rect in barriers:
        r = pygame.Rect(rect)
        if r.collidepoint(cx, cy):
            continue
        # Skip rects wholly outside the range
        nx, ny = min(max(cx, r.left), r.right), min(max(cy, r.top), r.bottom)
        if (nx - cx) ** 2 + (ny - cy) ** 2 > radius ** 2:
            continue
        corners = [r.topleft, r.topright, r.bottomright, r.bottomleft]
        vecs = [(x - cx, y - cy) for x, y in corners]
        # The outermost corners are the pair with the widest angle between them
        best = None
        for i in range(4):
            for j in range(i + 1, 4):
                (ax, ay), (bx, by) = vecs[i], vecs[j]
                ang = math.atan2(ax * by - ay * bx, ax * bx + ay * by)
                if best is None or abs(ang) > abs(best[0]):
                    best = (ang, i, j)
        ang, i, j = best
        start = math.atan2(vecs[i][1], vecs[i][0])
        steps = max(2, int(abs(ang) / 0.2) + 1)
        points = [(corners[i][0] - ox, corners[i][1] - oy)]
        for k in range(steps + 1):
            a = start + ang * k / steps
            points.append((cx + far * math.cos(a) - ox, cy + far * math.sin(a) - oy))
        points.append((corners[j][0] - ox, corners[j][1] - oy))
        pygame.draw.polygon(surf, shade, points)
        pygame.draw.rect(surf, shade, r.move(-ox, -oy))


class Tower:

    animating = True  # False while the game is paused: drawing then leaves animations where they are
    price = 0
    name = 'Tower'
    image = None
    range = 100
    max_level = 1
    footprint = (50,50)  # for distance to place towers - this should not change for a tower (image size may)
    new_tower = False
    target_modes = ()  # Targeting options offered in the inset window (empty = no choice)
    target_mode = "first"  # class default also covers towers loaded from older saves
    crown_levels = ()  # tower levels that need the map's crown (earned by winning level 60)

    def __init__(self, position):
        self.position = position
        self.range_mod = 1
        self.range =  Tower.range
        self.attack_speed = 40
        self.attack_timer = 0
        self.target = None
        self.damage = 1
        self.is_attacking = False
        self.cost = Tower.price
        self.angle = 0
        self.attack_count = 0
        self.viz_persist = 0
        self.level = 1
        self.total_score = 0
        self.ghostsight = False  # can this character see ghosts unassisted
        self.beam_width = 5
        self.image_angle_offset = 0
        self.upgrade_name = "Upgrade"
        self.speed_mod = 1
        self.highlight = False
        self.attack_tower = True
        self.image = self.__class__.image  # Might not need to put this in inherited towers now.
        self.target = None


    # For pickling override __getstate__
    def __getstate__(self):
        state = self.__dict__.copy()
        del state['image']  # Remove the non-picklable attribute
        del state['target']
        state.pop('smother_cloud', None)  # cached glue image, redrawn on the next spray
        #self.target = None  # can I do this rather than deleting
        return state

    def __setstate__(self, state):
        self.__dict__ = state
        self.image = self.__class__.image  # Restore the non-picklable attribute
        self.target = None
        self.viz_persist = 0  # no attack effects left over from when it was saved
        self.load_images()

    def load_images(self):
        pass

    def new_round(self):
        """Called before each round starts."""
        pass

    def draw_over_enemies(self, window):
        """Effects drawn on top of the enemies (e.g. the tier 5 wizard's starfall)"""
        pass

    def card_picture(self):
        """Picture for the tower card; can be a larger version of the game image"""
        return card_versions.get(self.image, self.image)

    def card_fit(self):
        """Largest width and height of the tower card picture, and how far to raise it"""
        return 100, 90, 0

    @classmethod
    def level_names(cls):
        """Name of each level (the upgrade that reached it); level 1 has none. Worked out once per tower type."""
        if '_level_names' not in cls.__dict__:
            tower = cls((0, 0))
            names = {1: ''}
            while tower.level < cls.max_level:
                name = tower.upgrade_name
                tower.level_up()
                names[tower.level] = name
            cls._level_names = names
        return cls._level_names

    def level_name(self):
        return self.level_names().get(self.level, '')

    def next_level_taken(self, towers):
        """True if the next upgrade is tier 5 and another tower of this type already has it (one of each allowed)."""
        return self.level + 1 >= 5 and any(other is not self and type(other) is type(self) and other.level >= 5
                                           for other in towers)

    def max_level_at(self, map_crowned=False):
        """Highest tower level that can be reached; crown levels need the map's crown."""
        top = self.__class__.max_level
        while not map_crowned and top > 1 and top in self.__class__.crown_levels:
            top -= 1
        return top

    def current_range(self):
        return self.range * self.range_mod

    def level_up(self):
        pass

    def show_viz_persis(self, window):
        pass

    def reset_attack_timer(self):
        # Keep the fraction of a frame left over from this shot, so speed boosts give their exact
        # percentage on average (e.g. a 1.8 frame interval fires at gaps of 2,2,2,2,1).
        # A tower that was waiting with nothing to shoot carries nothing over, so it cannot save up shots.
        leftover = self.attack_timer if self.attack_timer > -1 else 0
        self.attack_timer = leftover + self.attack_speed * self.speed_mod

    def is_visible(self, enemy, gmap):
        if enemy.invis and not self.see_ghosts:
            return False

        barriers = gmap.barriers()
        for barrier in barriers:
            if line_intersects_rect(self.position, enemy.position, barrier):
                return False
        return True

    def can_target(self, enemy, gmap):
        return self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end

    # Enemies are sorted front first (by distance travelled) each frame.
    def find_target(self, enemies, gmap):
        if self.target_mode == "first":
            self.target = next((enemy for enemy in enemies if self.can_target(enemy, gmap)), None)
            return
        candidates = [enemy for enemy in enemies if self.can_target(enemy, gmap)]
        if not candidates:
            self.target = None
        elif self.target_mode == "strong":
            # value includes what the enemy spawns on death; ties go to the one further along
            self.target = max(candidates, key=lambda enemy: enemy.value)
        elif self.target_mode == "last":
            self.target = candidates[-1]
        elif self.target_mode == "close":
            self.target = min(candidates, key=lambda enemy: (enemy.position[0] - self.position[0])**2 + (enemy.position[1] - self.position[1])**2)
        else:
            self.target = candidates[0]

    def next_target_mode(self):
        modes = self.__class__.target_modes
        self.target_mode = modes[(modes.index(self.target_mode) + 1) % len(modes)]

    def option_text(self):
        """Text for the small clickable option in the tower box, or None if there is no option."""
        if self.__class__.target_modes:
            return f"Target: {self.target_mode.capitalize()}  >"
        return None

    def next_option(self):
        self.next_target_mode()

    def in_range(self, enemy):
        distance = ((self.position[0] - enemy.position[0])**2 + (self.position[1] - enemy.position[1])**2)**0.5
        return distance <= self.current_range()

    def attack(self):
        score = 0
        if self.target and self.attack_timer <= 0:
            self.attack_count += 1
            score = self.target.take_damage(self.damage)
            self.reset_attack_timer()
            self.is_attacking = True
        else:
            self.is_attacking = False
        return score, False  # 2nd is whether to spawn a projectile

    def update(self, enemies, gmap):
        score = 0
        spawn = False
        self.attack_timer -= 1
        if self.attack_timer <= 0:
            self.find_target(enemies, gmap)
            score, spawn = self.attack()
            self.total_score += score
        else:
            self.is_attacking = False
        return score, spawn

    def get_target_angle(self):
        if not self.target:
            return 0
        if type(self.target) is list:
            target = self.target[0]
        else:
            target = self.target
        dx = target.position[0] - self.position[0]
        dy = target.position[1] - self.position[1]
        return math.degrees(math.atan2(-dy, dx)) - 90  # Subtract 90 degrees if the image points up

    def general_draw(self, window, image, rect):
        if self.highlight:
            pygame.draw.rect(window, (0,160,0), rect, 3)
        window.blit(image, rect.topleft)

    def draw(self, window, enemies=None, active=False):
        """Rotate an image while keeping its center."""
        angle = self.get_target_angle()

        # Keep from immediatly returning to upright.
        if angle == 0:
            angle = self.angle
        else:
            self.angle = angle

        rotated_image = pygame.transform.rotate(self.image, angle)
        new_rect = rotated_image.get_rect(center=self.image.get_rect(center=self.position).center)
        self.general_draw(window, rotated_image, new_rect)

    def is_clicked(self, point):
        # Take account of tower footprint
        # Due to overlap (see navigation.py) in tower placement could clash and will get first placed.
        # For that reason minus some overlap (margin) here.
        margin = 5
        w1 = (self.__class__.footprint[0] // 2) - margin
        h1 = (self.__class__.footprint[1] // 2) - margin
        return abs(self.position[0] - point[0]) < w1 and abs(self.position[1] - point[1]) < h1

    def attack_animate(self, window):
        pygame.draw.line(window, (255, 0, 0), self.position, self.target.position, self.beam_width)

    def rotate_point(self, origin, point, angle):
        """
        Rotate a point counterclockwise by a given angle around a given origin.

        Args:
        origin (tuple): The rotation center (x, y).
        point (tuple): The point to rotate (x, y).
        angle (float): The rotation angle in degrees.

        Returns:
        tuple: The new position of the point after rotation.
        """
        # Convert angle to radians
        angle_rad = math.radians(-angle)

        # Shift the point to the origin
        ox, oy = origin
        px, py = point

        # Rotate and shift back
        qx = ox + math.cos(angle_rad) * (px - ox) - math.sin(angle_rad) * (py - oy)
        qy = oy + math.sin(angle_rad) * (px - ox) + math.cos(angle_rad) * (py - oy)
        return qx, qy

    def create_sublist(self,input_list, N):
        """
        Create a sublist of N equally spaced elements from the input list.
        If the input list has N or fewer elements, the sublist is a copy of the input list.
        """
        if len(input_list) <= N:
            # If the input list is smaller than or equal to N, return a copy of the input list
            return input_list.copy()
        else:
            # Calculate the step size for equally spaced elements
            step = len(input_list) / N
            # Create the sublist using list comprehension
            return [input_list[int(i * step)] for i in range(N)]
