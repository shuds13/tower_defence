import pygame
import sounds
from assets import load_image
from .base import Tower

fighter_img = load_image('images/tower1.png')
fighter_img = pygame.transform.smoothscale(fighter_img, (50, 50))
fighter2_img = load_image('images/tower1_lev2.png')
fighter2_img = pygame.transform.smoothscale(fighter2_img, (50, 50))
fighter3_img = load_image('images/tower1_lev3.png')
fighter3_img = pygame.transform.smoothscale(fighter3_img, (55, 55))
fighter4_img = load_image('images/tower1_lev4.png')
fighter4_img = pygame.transform.smoothscale(fighter4_img, (60, 60))
fighter5_img = load_image('images/tower1_lev5.png')  # placeholder art
fighter5_img = pygame.transform.smoothscale(fighter5_img, (64, 64))


class Fighter(Tower):

    price = 50
    name = 'Fighter'
    image = fighter_img
    range = 100
    max_level = 5
    target_modes = ("first", "strong", "last", "close")
    crown_levels = (5,)  # Nighthawk needs the map's crown
    death_star_damage = {1: 4, 2: 7, 3: 9}  # level 5 damage per shot by enemy size
    idle_frames = 60  # frames since the level 5 beam last had a target (class default covers older saves)

    def __init__(self, position):
        super().__init__(position)
        self.range =  Fighter.range
        self.attack_speed = 40
        self.damage = 1
        self.cost = Fighter.price
        self.image = Fighter.image
        self.level = 1
        self.upgrade_costs = [40, 180, 400, 2500]
        self.beam_width = 5
        self.upgrade_name = "Rapid Fire"

    def __setstate__(self, state):
        super().__setstate__(state)
        # Fighters saved before level 5 existed
        if len(self.upgrade_costs) < 4:
            self.upgrade_costs.append(2500)
        if self.level == 4:
            self.upgrade_name = "Nighthawk"

    def load_images(self):
        if self.level == 2:
            self.image = fighter2_img
        elif self.level == 3:
            self.image = fighter3_img
        elif self.level == 4:
            self.image = fighter4_img
        elif self.level == 5:
            self.image = fighter5_img

    def level_up(self):
        self.level +=1
        if self.level == 2:
            self.attack_speed = 27  # lower is better currently
            self.range =  110
            self.image = fighter2_img
            self.cost += self.upgrade_costs[0]
            # TODO does not curently give level name in inset. For that maybe want it to be on
            # level rather than one before - and upgrade will see level - or do list upgrade_costs
            # or level_name and a function that gets it for upgrade.
            self.upgrade_name = "Destroyer"
        if self.level == 3:
            self.attack_speed = 10  # lower is better currently
            self.range =  120
            self.image = fighter3_img
            self.cost += self.upgrade_costs[1]
            self.upgrade_name = "Raptor"
        if self.level == 4:
            self.attack_speed = 6  # (if dam 1 then make faster)
            self.range =  140
            self.image = fighter4_img
            self.cost += self.upgrade_costs[2]
            self.damage = 2
            self.beam_width = 7
            self.upgrade_name = "Nighthawk"
        if self.level == 5:
            # Stealth jet: faster, ghost sight, and a Death Star beam (both nose beams join into one)
            self.attack_speed = 2
            self.range = 150
            self.image = fighter5_img
            self.cost += self.upgrade_costs[3]
            self.ghostsight = True

    def new_round(self):
        self.idle_frames = 60  # so the power-up sound plays on the first shot of each round

    def update(self, enemies, gmap):
        result = super().update(enemies, gmap)
        if self.level >= 5:
            # Power-up sound when the beam starts firing after being idle for a second
            if self.is_attacking:
                if self.idle_frames >= 60:
                    sounds.play('nighthawk')
                self.idle_frames = 0
            elif self.target is None:
                self.idle_frames += 1
        return result

    def attack(self):
        if self.level < 5:
            return super().attack()
        score = 0
        if self.target and self.attack_timer <= 0:
            self.attack_count += 1
            # Death Star beam: more damage against bigger enemies
            score = self.target.take_damage(self.__class__.death_star_damage[self.target.size])
            self.reset_attack_timer()
            self.is_attacking = True
        else:
            self.is_attacking = False
        return score, False

    def _get_nose_positions(self):
        # Level 5 image has two noses; offsets from centre in the unrotated (pointing up) image
        left = (self.position[0] - 6, self.position[1] - 29)
        right = (self.position[0] + 4, self.position[1] - 29)
        return self.rotate_point(self.position, left, self.angle), self.rotate_point(self.position, right, self.angle)

    def attack_animate(self, window):
        if self.level < 5:
            super().attack_animate(window)
            return
        # Beams from both noses meet just in front of the jet, then fire as one big beam
        left_nose, right_nose = self._get_nose_positions()
        mid = ((left_nose[0] + right_nose[0]) / 2, (left_nose[1] + right_nose[1]) / 2)
        tx, ty = self.target.position
        dx, dy = tx - mid[0], ty - mid[1]
        dist = max((dx**2 + dy**2)**0.5, 1)
        join_dist = min(18, dist / 2)
        join = (mid[0] + dx / dist * join_dist, mid[1] + dy / dist * join_dist)
        # Bigger enemies get a stronger beam: thicker, with red edges
        size = self.target.size
        green, core, red = (60, 255, 60), (220, 255, 220), (255, 30, 30)
        beam_width = 7 + 2 * size
        core_width = 2 + size
        pygame.draw.line(window, green, left_nose, join, 3)
        pygame.draw.line(window, green, right_nose, join, 3)
        pygame.draw.line(window, green, join, self.target.position, beam_width)
        pygame.draw.line(window, core, join, self.target.position, core_width)
        if size >= 2:
            # Red lines just outside each edge of the beam
            px, py = -dy / dist, dx / dist  # unit vector across the beam
            off = beam_width / 2 + 1
            for side in (1, -1):
                start = (join[0] + side * px * off, join[1] + side * py * off)
                end = (tx + side * px * off, ty + side * py * off)
                pygame.draw.line(window, red, start, end, 2)
        pygame.draw.circle(window, core, (int(join[0]), int(join[1])), 3 + size)
