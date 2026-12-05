import math
import random
import pygame
import sounds
from assets import load_image
from enemy import GOO_FILL, GOO_SHINE, make_goo
from .base import Tower

gluegun_img = load_image('images/glue_gun.png')
gluegun_img = pygame.transform.smoothscale(gluegun_img, (50, 50))
gluegun2_img = load_image('images/glue_gun2.png')
gluegun2_img = pygame.transform.smoothscale(gluegun2_img, (50, 50))
gluegun3_img = load_image('images/glue_gun3.png')
gluegun3_img = pygame.transform.smoothscale(gluegun3_img, (50, 50))
gluegun4_img = load_image('images/glue_gun4.png')
gluegun4_img = pygame.transform.smoothscale(gluegun4_img, (55, 55))
gluegun5_img = load_image('images/glue_gun5.png')  # trial art
gluegun5_img = pygame.transform.smoothscale(gluegun5_img, (53, 75))


# Level names: Big Blobs (or Splatter), Toxic, Toxic Storm (or Toxic Deluge/Tsunami/drench/barrage or similar)
class GlueGunner(Tower):

    price = 80
    name = 'Glue Gunner'
    image = gluegun_img
    range = 100
    max_level = 5
    crown_levels = (5,)  # Gloopocalypse needs the map's crown
    glue_times = {1: 180, 2: 240, 3: 300, 4: 360, 5: 360}  # frames before glue wears off (also wears off after glue_layers hits)
    nozzle_offsets = {1: (2, -24), 2: (-2, -25), 3: (5, -25), 4: (10, -24), 5: (11, -37)}  # nozzle tip from centre, unrotated image
    # Tier 5 smother: a big spray encases one enemy, stopping it while acid works
    smother_every_frames = 60  # time between big sprays
    smother_cooldown = 0
    smother_frames = 150  # how long a normal enemy is stopped
    smother_frames_large = 60  # large (size 3) enemies break free sooner
    smother_spray_frames = 10  # how long the big spray stays on screen
    smother_radius = 50  # every enemy this close to the sprayed enemy gets smothered too
    smother_max = 8  # most enemies smothered by one spray
    smother_acid = 4  # acid damage every quarter second while smothered
    smother_spray_target = None  # position the last big spray hit (class default covers older saves)

    def __init__(self, position):
        super().__init__(position)
        self.range =  GlueGunner.range
        self.attack_speed = 40
        self.damage = 1
        self.cost = GlueGunner.price
        #self.image = GlueGunner.image
        self.level = 1
        self.upgrade_costs = [120, 280, 900, 3800]
        self.beam_width = 7
        self.slow_factor = [0.5, 0.8, 0.9]
        self.glue_layers = 2
        self.image_angle_offset = 130
        self.glue_color = (244, 187, 68)
        self.max_attacks = 2
        self.upgrade_name = "Big Blobs"  # could do better!
        self.attack_tower = False

    def load_images(self):
        if self.level == 2:
            self.image = gluegun2_img
        elif self.level == 3:
            self.image = gluegun3_img
        elif self.level == 4:
            self.image = gluegun4_img
        elif self.level == 5:
            self.image = gluegun5_img

    def __setstate__(self, state):
        super().__setstate__(state)
        # Glue gunners saved before tier 5 existed
        if len(self.upgrade_costs) < 4:
            self.upgrade_costs.append(3800)
        if self.level == 4:
            self.upgrade_name = "Gloopocalypse"

    def level_up(self):
        self.level +=1
        if self.level == 2:
            self.attack_speed = 32
            self.range =  110
            self.image = gluegun2_img
            self.cost += self.upgrade_costs[0]
            self.glue_layers = 3
            self.beam_width = 9
            self.max_attacks = 3
            self.slow_factor = [0.4, 0.7, 0.9]
            self.upgrade_name = "Toxic Glue"

        if self.level == 3:
            self.attack_speed = 28
            self.image = gluegun3_img
            self.cost += self.upgrade_costs[1]
            self.slow_factor = [0.4, 0.6, 0.8]
            self.beam_width = 10
            self.glue_layers = 4
            # try colors - want to show up on green enemies
            self.glue_color = (124, 252, 0) # (15, 255, 80)
            self.toxic_time = 150
            self.max_toxic_big_reattacks = 1
            self.max_toxic_giant_reattacks = 2
            self.upgrade_name = "Toxic Storm"
            self.attack_tower = True

        if self.level == 4:
            self.attack_speed = 12
            self.range =  120
            self.image = gluegun4_img
            self.cost += self.upgrade_costs[2]
            self.slow_factor = [0.3, 0.4, 0.7]
            self.beam_width = 12
            # try colors - want to show up on green enemies
            self.glue_color = (124, 252, 0) # (15, 255, 80)
            self.toxic_time = 60 # 75
            self.glue_layers = 6
            self.max_attacks = 6
            self.max_toxic_big_reattacks = 2  # Repeatedly attack same enemy - takes toxic damage for each
            self.max_toxic_giant_reattacks = 5
            self.attack_tower = True
            self.upgrade_name = "Gloopocalypse"

        if self.level == 5:
            self.image = gluegun5_img
            self.cost += self.upgrade_costs[3]
            self.beam_width = 22
            self.glue_color = (60, 160, 25)  # darker, stronger toxic glue
            self.toxic_time = 30  # toxic glue ticks twice as often as level 4
            self.attack_speed = 8
            self.range = 130
            self.max_attacks = 10

    def can_I_reglue(self, enemy):
        if not enemy.toxic_glued:
            return True
        if self.level >= 3:
            if enemy.size > 2 and enemy.toxic_attacks <= self.max_toxic_giant_reattacks:
                return True
            elif enemy.size > 1 and enemy.toxic_attacks <= self.max_toxic_big_reattacks:
                #print(f"{enemy.toxic_attacks=}")
                return True
        return False


    # Shoot slower and hit multiple targets - closest - not spread
    # could avoid some duplication here
    def find_target(self, enemies, gmap):
        self.target = []
        count = 0

        if not enemies:
            self.target = None

        for enemy in enemies:
            if self.target and not self._in_spray_arc(self.target[0], enemy):
                continue  # one barrel: only glue enemies roughly in the direction of the first target
            if self.level >= 3 and self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end and self.can_I_reglue(enemy):
                count += 1  # TODO this updates whether same enemy or different...
                self.target.append(enemy)
                enemy.toxic_attacks += 1
                if count >= self.max_attacks:
                    break
            elif self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end and not enemy.glued:
                count += 1
                self.target.append(enemy)
                if count >= self.max_attacks:
                    break

    spray_arc_degrees = 60  # glue only goes to enemies within this angle either side of the first target

    def _in_spray_arc(self, first, enemy):
        a1 = math.atan2(first.position[1] - self.position[1], first.position[0] - self.position[0])
        a2 = math.atan2(enemy.position[1] - self.position[1], enemy.position[0] - self.position[0])
        diff = abs((a2 - a1 + math.pi) % (2 * math.pi) - math.pi)
        return math.degrees(diff) <= self.__class__.spray_arc_degrees

    def get_target_angle(self):
        # Turn the barrel towards the big smother spray while it is showing
        if self.viz_persist > 0 and self.smother_spray_target is not None:
            dx = self.smother_spray_target[0] - self.position[0]
            dy = self.smother_spray_target[1] - self.position[1]
            return math.degrees(math.atan2(-dy, dx)) - 90
        return super().get_target_angle()

    # Needs to take account of rotation
    #def get_nozzle_pos(self):
        #if self.level == 1:
            #return self.position
            #return (self.position[0]+20, self.position[1]-10)
        #elif self.level == 2:
            #return (self.position[0]-17, self.position[1]-15)
        #elif self.level == 3:
            #return (self.position[0]+15, self.position[1]-16)

    def _get_nozzle_pos(self):
        # The image is drawn rotated by self.angle (see Tower.draw), so rotate the tip the same way
        ox, oy = self.__class__.nozzle_offsets[self.level]
        tip = (self.position[0] + ox, self.position[1] + oy)
        return self.rotate_point(self.position, tip, self.angle)

    def attack_animate(self, window):
        nozzle = self._get_nozzle_pos()
        for target in self.target:
            pygame.draw.line(window, self.glue_color, nozzle, target.position, self.beam_width)

    def new_round(self):
        self.smother_cooldown = 0
        self.viz_persist = 0

    def update(self, enemies, gmap):
        result = super().update(enemies, gmap)
        if self.level >= 5:
            if self.smother_cooldown > 0:
                self.smother_cooldown -= 1
            else:
                self._smother_one(enemies, gmap)
        return result

    def _smother_one(self, enemies, gmap):
        """Big spray at the strongest cluster in range (total health); globs everything clustered round it."""
        cls = self.__class__
        candidates = [e for e in enemies if e.can_be_smothered() and self.can_target(e, gmap)]
        if not candidates:
            return
        r2 = cls.smother_radius ** 2
        def cluster(centre):
            cx, cy = centre.position
            return [e for e in candidates if (e.position[0] - cx) ** 2 + (e.position[1] - cy) ** 2 <= r2]
        target = max(candidates, key=lambda c: sum(e.value for e in cluster(c)))  # ties go to the one further along
        self.smother_cooldown = cls.smother_every_frames
        group = cluster(target)
        for enemy in group[:cls.smother_max]:
            frames = cls.smother_frames_large if enemy.size >= 3 else cls.smother_frames
            enemy.smother(self, frames, cls.smother_acid)
        self.smother_spray_target = target.position
        # Glob of goo sized to just cover the enemies it caught (by their own size), drawn once for this spray
        caught = group[:cls.smother_max]
        def half_size(e):
            if e.image is not None:
                return e.image.get_width() / 2, e.image.get_height() / 2
            return 10 * e.size, 10 * e.size
        left = min(e.position[0] - half_size(e)[0] for e in caught)
        right = max(e.position[0] + half_size(e)[0] for e in caught)
        top = min(e.position[1] - half_size(e)[1] for e in caught)
        bottom = max(e.position[1] + half_size(e)[1] for e in caught)
        rx, ry = (right - left) / 2 + 6, (bottom - top) / 2 + 5
        self.smother_cloud = make_goo(rx, ry, random.random())
        self.smother_cone_width = max(8, min(30, rx * 0.6))  # spray widens to roughly the splat
        self.smother_cloud_centre = ((left + right) / 2, (top + bottom) / 2)
        self.viz_persist = self.__class__.smother_spray_frames
        sounds.play('glue')

    def show_viz_persist(self, window):
        """The big smother spray: a wide cone of glue from the barrel that lingers for a few frames."""
        if self.smother_spray_target is not None:
            nozzle = self._get_nozzle_pos()
            tx, ty = self.smother_spray_target
            dx, dy = tx - nozzle[0], ty - nozzle[1]
            dist = max((dx * dx + dy * dy) ** 0.5, 1)
            px, py = -dy / dist, dx / dist
            near, far = 6, getattr(self, 'smother_cone_width', 30)  # half widths at the barrel and at the target
            cone = [(nozzle[0] + px * near, nozzle[1] + py * near), (tx + px * far, ty + py * far),
                    (tx - px * far, ty - py * far), (nozzle[0] - px * near, nozzle[1] - py * near)]
            spray = pygame.Surface(window.get_size(), pygame.SRCALPHA)
            pygame.draw.polygon(spray, GOO_FILL + (170,), cone)
            pygame.draw.line(spray, GOO_SHINE + (200,), nozzle, (tx, ty), 5)
            window.blit(spray, (0, 0))
            cloud = getattr(self, 'smother_cloud', None)
            if cloud is not None:
                surface, (ox, oy) = cloud
                cx, cy = getattr(self, 'smother_cloud_centre', (tx, ty))
                window.blit(surface, (int(cx - ox), int(cy - oy)))
        if self.viz_persist > 0 and self.animating:
            self.viz_persist -= 1

    # TODO - work out how more than one lev 4 toxic glue gunner combine - can they both attack
    # prob should be so they can both attack either no. times or until so many glue strikes on big target...
    # slow - currently not quite right - they both attack but only one claims the toxic hits!!!!
    # cos enemy has only one attribute toxic_glued_by - but really needs one for each hit!
    # Need an obj or list of dictionaries to do this. Not sorting this out right now.
    # For each tower hit - record damage per toxic drain.
    def attack(self):
        score = 0
        if self.target and self.attack_timer <= 0:
            self.attack_count += 1
            sounds.play('glue')
            #score = self.target.take_damage(self.damage)
            for target in self.target:
                target.slow_factor = self.slow_factor[target.size-1]
                target.speed = target.base_speed * target.slow_factor
                target.glued = self.glue_layers
                target.glue_timer = self.__class__.glue_times[self.level]
                target.glue_color = self.glue_color
                if self.level >= 3:
                    target.toxic_glued = True
                    target.toxic_glued_by = self
                    target.toxic_timer = self.toxic_time
                    target.toxic_time = self.toxic_time  # do another pass on this - very tired - dont want to set two values here.
            self.reset_attack_timer()
            self.is_attacking = True  # Set to True when attacking
        else:
            self.is_attacking = False  # Set to False otherwise
        return score, False
