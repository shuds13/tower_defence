import math
import random
import pygame
import sounds
from assets import load_image, sprite
from .base import Tower, shade_hidden

wizard_img = load_image('images/wizard.png')
wizard_img = sprite(wizard_img, (50, 50))
wizard2_img = load_image('images/wizard2.png')
wizard2_img = sprite(wizard2_img, (55, 55))
wizard3_img = load_image('images/wizard3.png')
wizard3_img = sprite(wizard3_img, (60, 60))
wizard4_img = load_image('images/wizard4.png')
wizard4_img = sprite(wizard4_img, (58, 60))
wizard5_img = load_image('images/wizard5.png')
wizard5_img = sprite(wizard5_img, (55, 66))


# Possible level names Arch Mage, Enchanter, Sorceror, Mage (Sorceror sounds evil to me)
# Why did a make default cloud attack 2 damage - thats crazy.
_sky_glow = []


def sky_glow():
    """A round gold glow, brightest in the middle, made once and stretched to size"""
    if not _sky_glow:
        size = 128
        glow = pygame.Surface((size, size), pygame.SRCALPHA)
        for r in range(size // 2, 0, -1):
            k = 1 - r / (size // 2)
            pygame.draw.circle(glow, (255, round(185 + 70 * k), round(50 + 170 * k), round(255 * min(1, 1.6 * k) ** 1.2)), (size // 2, size // 2), r)
        _sky_glow.append(glow)
    return _sky_glow[0]


class Wizard(Tower):

    price = 125
    name = 'Wizard'
    image = wizard_img
    range = 120
    max_level = 5
    crown_levels = (5,)  # The Ancient needs the map's crown
    target_modes = ("first", "strong", "last", "close")

    # Starfall (tier 5): cast with its button, then a long wait that carries over between rounds
    starfall_frames = 150  # how long the stars keep falling (60 frames is 1 second at normal speed)
    starfall_every = 5  # frames between strikes
    starfall_damage = 3  # per strike, times the enemy's size; every enemy on the map is struck
    starfall_cooldown_frames = 3600 #300  # testing (real value 3600): wait before it can be cast again (60 frames is 1 second)
    starfall_timer = 0  # class defaults also cover wizards loaded from saves made before tier 5
    starfall_cooldown = 0
    sight_barriers = ()  # barriers last seen when targeting, to cut out of the orb

    def __init__(self, position):
        super().__init__(position)
        self.range =  Wizard.range
        self.attack_speed = 50  # made a bit faster - but maybe reduce cloud freq.
        self.damage = 2
        self.cost = Wizard.price
        self.image = Wizard.image
        self.level = 1
        self.cloud_freq = 4
        self.attack_count = 0
        self.cloud_attack = False
        self.upgrade_costs = [200, 600, 1400, 6000]
        self.beam_width = 6
        self.ghostsight = True
        self.max_attacks = 2
        self.max_cloud_attacks = 8
        self.cloud_type = 1
        self.upgrade_name = "Enchanter"
        self.starfall_timer = 0
        self.starfall_cooldown = 0
        self.strikes = []  # (x, y, age) of each falling star being drawn

    def __setstate__(self, state):
        super().__setstate__(state)
        # Wizards saved before tier 5 existed, or before its price changed
        self.upgrade_costs = self.upgrade_costs[:3] + [6000]
        if self.level == 4:
            self.upgrade_name = "The Ancient"
        if self.level >= 5:
            self.damage = 3  # tier 5 damage has changed since saving (was 4, then 2)
        self.strikes = []

    def load_images(self):
        if self.level == 2:
            self.image = wizard2_img
        elif self.level == 3:
            self.image = wizard3_img
        elif self.level == 4:
            self.image = wizard4_img
        elif self.level == 5:
            self.image = wizard5_img

    def draw(self, window, enemies=None, active=False):
        """Dont rotate wizard"""
        new_rect = self.image.get_rect(center=self.image.get_rect(center=self.position).center)
        self.general_draw(window, self.image, new_rect)

    # thinking at first cloud should do 1 damage - maybe hit more though.
    def level_up(self):
        self.level +=1
        if self.level == 2:
            self.attack_speed = 30  # lower is better currently
            self.range =  130
            self.image = wizard2_img
            self.cloud_freq = 5  # ironially i think this needs to be less as attack speed is faster
            self.cost += self.upgrade_costs[0]
            self.beam_width = 7
            self.max_attacks = 3
            self.max_cloud_attacks = 14
            self.upgrade_name = "Mage"
        if self.level == 3:
            self.attack_speed = 12
            self.range =  150
            self.image = wizard3_img
            self.cloud_freq = 6  # less freq per regular attack (but more frequent in time)
            self.cost += self.upgrade_costs[1]
            self.beam_width = 8
            self.max_attacks = 4
            self.max_cloud_attacks = 25
            self.upgrade_name = "Arch Mage"
        if self.level == 4:
            # I want to introduce a new spell - maybe blow enemies back or something else.
            self.attack_speed = 8
            self.range =  170
            self.image = wizard4_img
            self.cloud_freq = 7
            self.cost += self.upgrade_costs[2]
            self.beam_width = 9
            self.max_attacks = 5
            self.max_cloud_attacks = 45
            self.upgrade_name = "The Ancient"
        if self.level == 5:
            self.attack_speed = 4
            self.damage = 3
            self.range = 190
            self.image = wizard5_img
            self.cloud_freq = 6
            self.cost += self.upgrade_costs[3]
            self.beam_width = 10
            self.max_attacks = 8
            self.max_cloud_attacks = 80  # gold clouds hit half as many again
            self.starfall_timer = 0
            self.starfall_cooldown = 0
            self.strikes = []

    def _is_cloud_attack(self):
        # The slow but elegant way
        if self.attack_count % self.cloud_freq == 0:
            self.cloud_attack = True
            self.cloud_type = 1
            cloud_number = self.attack_count // self.cloud_freq
            if self.level >= 5 and cloud_number % 3 == 0:
                self.cloud_type = 3  # gold: every third cloud
            elif self.level >= 4 and cloud_number % 2 == 0:
                self.cloud_type = 2  # cyan: every second cloud
        else:
            self.cloud_attack = False
        return self.cloud_attack

    def _is_multi_attack(self):
        # The Ancient's bolts always fork to several enemies
        if self.level >= 5 or self.attack_count % self.cloud_freq == 2:
            self.multi_attack = True
        else:
            self.multi_attack = False
        return self.multi_attack

    def get_color(self, cloud_type):
        if cloud_type == 1:
            return 128, 0, 128
        elif cloud_type == 2:
            #return 63, 0, 255
            return 0, 255, 255
        elif cloud_type == 3:
            return 255, 200, 40

    def draw_cloud(self, window, radius, alpha):
        """The orb, fainter where barriers hide enemies from the wizard (they are not hit there)"""
        radius = int(radius)
        if radius <= 0:
            return
        color = self.get_color(self.cloud_type)
        cloud = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        pygame.draw.circle(cloud, (*color, alpha), (radius, radius), radius)
        offset = (self.position[0] - radius, self.position[1] - radius)
        shade_hidden(cloud, self.position, radius, self.sight_barriers, offset, (*color, alpha // 2))
        # Trim the faint parts to the circle
        mask = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255, 255), (radius, radius), radius)
        cloud.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        window.blit(cloud, offset)

    def draw_lightning(self, screen, start_pos, end_pos, divisions, color):
        if divisions == 0:
            pygame.draw.line(screen, color, start_pos, end_pos, self.beam_width)
        else:
            mid_x = (start_pos[0] + end_pos[0]) // 2 + random.randint(-20, 20)
            mid_y = (start_pos[1] + end_pos[1]) // 2 + random.randint(-20, 20)
            mid_pos = (mid_x, mid_y)
            self.draw_lightning(screen, start_pos, mid_pos, divisions - 1, color)
            self.draw_lightning(screen, mid_pos, end_pos, divisions - 1, color)

    def show_viz_persist(self, window):
        # Currently only cloud persists - could also change in size/color etc
        # TODO avoid duplication
        radius = max(0, self.current_range() - 100//self.viz_persist)
        self.draw_cloud(window, radius, max(128 - 5*self.viz_persist, 0))
        if self.viz_persist > 0 and self.animating:
            self.viz_persist -= 1

    def get_staff_pos(self):
        if self.level == 1:
            return (self.position[0]+20, self.position[1]-10)
        elif self.level == 2:
            return (self.position[0]-17, self.position[1]-15)
        elif self.level == 3:
            return (self.position[0]+15, self.position[1]-16)
        elif self.level == 4:
            return (self.position[0]-18, self.position[1]-21)
        else:
            return (self.position[0]-19, self.position[1]-20)

    # Starfall
    def starfall_ready(self):
        return self.level >= 5 and self.starfall_timer == 0 and self.starfall_cooldown == 0

    def start_starfall(self):
        self.starfall_timer = self.__class__.starfall_frames
        sounds.play('nighthawk')

    def new_round(self):
        # A starfall still falling when the round ends stops, and its wait starts
        if self.starfall_timer > 0:
            self.starfall_timer = 0
            self.starfall_cooldown = self.__class__.starfall_cooldown_frames
        self.strikes = []

    def update(self, enemies, gmap):
        score = 0
        if self.level >= 5:
            if self.starfall_timer > 0:
                if self.starfall_timer % self.__class__.starfall_every == 0:
                    struck = [enemy for enemy in enemies if enemy.health > 0 and not enemy.reached_end]
                    for enemy in struck:
                        score += enemy.take_damage(self.__class__.starfall_damage * enemy.size)
                    # A new list each time, as round-start copies of the tower share the old one
                    self.strikes = self.strikes + [(enemy.position[0], enemy.position[1], 0) for enemy in struck[:40]]
                self.starfall_timer -= 1
                if self.starfall_timer == 0:
                    self.starfall_cooldown = self.__class__.starfall_cooldown_frames
            elif self.starfall_cooldown > 0:
                self.starfall_cooldown -= 1
        self.total_score += score
        hits, spawn = super().update(enemies, gmap)
        return hits + score, spawn

    def draw_over_enemies(self, window):
        """The starfall: the sky lit gold, and stars streaking down onto each enemy struck"""
        if self.starfall_timer > 0:
            glow = pygame.Surface((700, 600), pygame.SRCALPHA)
            glow.fill((255, 220, 120, 28 + 14 * ((self.starfall_timer // 6) % 2)))
            window.blit(glow, (0, 0))
            pygame.draw.circle(window, (255, 240, 180), self.get_staff_pos(), 9 + (self.starfall_timer // 3) % 4)
            pygame.draw.circle(window, (255, 255, 255), self.get_staff_pos(), 5)
            self.draw_cast(window, self.__class__.starfall_frames - self.starfall_timer)
        fall = 8  # frames a star takes to come down
        for x, y, age in self.strikes:
            if age < fall:
                t = (age + 1) / fall
                head = (x + 60 * (1 - t), y - 180 * (1 - t))
                tail = (head[0] + 18, head[1] - 54)
                pygame.draw.line(window, (255, 210, 90), tail, head, 4)
                pygame.draw.line(window, (255, 255, 230), ((tail[0] + head[0]) / 2, (tail[1] + head[1]) / 2), head, 2)
                pygame.draw.circle(window, (255, 255, 255), head, 4)
            else:
                k = age - fall  # burst where it lands
                pygame.draw.circle(window, (255, 230, 140), (x, y), 6 + 3 * k, 2)
                for i in range(5):
                    a = i * 2 * math.pi / 5 + 0.3
                    pygame.draw.line(window, (255, 255, 220), (x, y), (x + math.cos(a) * (4 + 3 * k), y + math.sin(a) * (4 + 3 * k)), 2)
        if self.animating:
            self.strikes = [(x, y, age + 1) for x, y, age in self.strikes if age < fall + 5]

    def draw_cast(self, window, age):
        """The start of a starfall: a flash at the staff and a cone of light shooting up into the sky"""
        beam_frames, flash_frames = 30, 8
        sx, sy = self.get_staff_pos()
        if age < beam_frames:
            fade = 1 if age < beam_frames // 2 else 1 - (age - beam_frames // 2) / (beam_frames - beam_frames // 2)
            top = sy * (1 - min(1, (age + 1) / 5))  # reaches the top of the sky in 5 frames
            light = pygame.Surface((700, 600), pygame.SRCALPHA)
            for half_width, color, alpha in ((70, (255, 210, 90), 70), (36, (255, 235, 160), 110), (12, (255, 255, 240), 200)):
                spread = half_width * (sy - top) / max(sy, 1)  # the cone widens as it rises
                pygame.draw.polygon(light, (*color, round(alpha * fade)), [(sx - 2, sy), (sx + 2, sy), (sx + spread, top), (sx - spread, top)])
            window.blit(light, (0, 0))
        self.draw_sky_flash(window, sx, age - 4)  # the beam reaches the sky after 4 frames
        if age < flash_frames:
            t = age / flash_frames
            flash = pygame.Surface((700, 600), pygame.SRCALPHA)
            flash.fill((255, 250, 220, round(110 * (1 - t))))
            window.blit(flash, (0, 0))
            pygame.draw.circle(window, (255, 255, 230), (sx, sy), 12 + 40 * t, 3)
            pygame.draw.circle(window, (255, 255, 255), (sx, sy), 14 * (1 - t) + 5)

    def draw_sky_flash(self, window, x, age):
        """Gold light bursting out across the top of the sky where the beam hits it"""
        spread_frames, glow_frames = 10, 45
        if age < 0 or age >= glow_frames:
            return
        t = min(1, (age + 1) / spread_frames)
        rx, ry = round(60 + 840 * t), round(40 + 190 * t)  # spreads out along the sky
        brightness = 1 if age < spread_frames else 1 - (age - spread_frames) / (glow_frames - spread_frames)
        glow = pygame.transform.smoothscale(sky_glow(), (2 * rx, 2 * ry))
        glow.fill((255, 255, 255, round(255 * brightness)), special_flags=pygame.BLEND_RGBA_MULT)
        window.blit(glow, (x - rx, -ry))

    def attack_animate(self, window):
        staff_position = self.get_staff_pos()
        if self.cloud_attack:
            self.draw_cloud(window, self.current_range(), 128)
            pygame.draw.circle(window, (255, 0, 0), staff_position, 15)  # Tower
            self.viz_persist = 5
        else:
            #pygame.draw.line(window, (255,0,255), self.position, self.target.position, self.beam_width)
            if type(self.target) is list:
                for target in self.target:
                    # pygame.draw.line(window, (255,0,255), staff_position, target.position, self.beam_width)
                    gold = self.level >= 5 and target.size >= 3  # extra damage on the biggest enemies
                    self.draw_lightning(window, staff_position, target.position, 3, (255, 192, 0) if gold else (255,0,255))
            else:
                # pygame.draw.line(window, (255,0,255), staff_position, self.target.position, self.beam_width)
                # testing lightning strike animation instead of straight line
                if self.level >= 4 and self.target.size > 1:
                    for nn in range(self.target.size):
                        self.draw_lightning(window, staff_position, self.target.position, 3, (255, 192, 0))
                else:
                    self.draw_lightning(window, staff_position, self.target.position, 3, (255,0,255))

    # Improve efficiency - cloud and multi-attack basically same
    def find_target(self, enemies, gmap):
        # Only place to call function - elsewhere just check self.cloud_attack
        self.sight_barriers = gmap.barriers()  # for drawing the orb
        if self._is_cloud_attack():
            tmp_target = []
            self.target = []
            for enemy in enemies:
                if self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end:
                    tmp_target.append(enemy)
            if tmp_target:
                max_hit = self.max_cloud_attacks * 3 // 2 if self.cloud_type == 3 else self.max_cloud_attacks
                self.target = self.create_sublist(tmp_target, max_hit)

            # why this - dont remember - not there for burger - could now set to None before
            # but why needed here and not for burger!
            if not self.target:
                self.target = None

        elif self._is_multi_attack():
            tmp_target = []
            self.target = []
            for enemy in enemies:
                if self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end:
                    tmp_target.append(enemy)
            if tmp_target:
                self.target = self.create_sublist(tmp_target, self.max_attacks)
        else:
            super().find_target(enemies, gmap)

    # Could be generic to deal with lists
    def attack(self):
        score = 0
        if self.target and self.attack_timer <= 0:
            # If using IF this could be in generic one
            self.attack_count += 1
            if type(self.target) is list:
                for target in self.target:
                    if self.level >= 5 and not self.cloud_attack:
                        multiplier = target.size if target.size >= 3 else 1.5 if target.size == 2 else 1  # The Ancient's forked bolts hit big enemies harder
                    elif target.size >=3:
                        multiplier = 2
                    else:
                        multiplier = 1
                    if self.cloud_attack and self.cloud_type == 2:  # cyan cloud only, not the multi bolt after it
                        multiplier += 1
                    elif self.cloud_attack and self.cloud_type == 3:  # gold cloud
                        multiplier += 2
                    score += target.take_damage(int(self.damage * multiplier))  # whole numbers (size 2 is 1.5x)
            else:
                #For lev 4 special power attack against size 2/3 enemies.
                multiplier = 1
                if self.level >= 4:
                    multiplier = self.target.size
                score = self.target.take_damage(self.damage*multiplier)
            self.reset_attack_timer()
            self.is_attacking = True
        else:
            self.is_attacking = False
        return score, False

    # TODO can now use burger algorithm to attach >2 - check if this fumc is different
    # And also may be same as cloud but for animation.
    def multi_attack(self):
        score = 0
        if self.target and self.attack_timer <= 0:
            # If using IF this could be in generic one
            self.attack_count += 1
            if type(self.target) is list:
                for target in self.target:
                    score += target.take_damage(self.damage)
            else:
                score = self.target.take_damage(self.damage)
            self.reset_attack_timer()
            self.is_attacking = True  # Set to True when attacking
        else:
            self.is_attacking = False  # Set to False otherwise
        return score

    # Also could be generic to deal with lists - is this used for wizard - check.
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
