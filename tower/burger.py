import math
import random
import pygame
import sounds
from assets import load_image, sprite
from .base import Tower

burger_img = load_image('images/burger.png')
burger_img = sprite(burger_img, (50, 50))
burger2_img = load_image('images/burger2.png')
burger2_img = sprite(burger2_img, (52, 52))
burger3_img = load_image('images/burger3.png')
burger3_img = sprite(burger3_img, (55, 55))
burger4_img = load_image('images/burger4.png')
burger4_img = sprite(burger4_img, (60, 60))
burger5_img = load_image('images/burger_king.png')  # trying the Burger King image (also used by the enemy)
burger5_img = sprite(burger5_img, (90, 90))  # image is narrow, so drawn larger to look bigger than the Whopper
splat_img = load_image('images/splat.png')


class Burger(Tower):

    price = 65
    name = 'Burger'
    image = burger_img
    range = 60
    max_level = 5
    crown_levels = (5,)  # Burger King needs the map's crown

    # Surge from level 3: ring of fire and double damage for a short time (red eyes at level 5)
    surge_level = 3
    surge_frames_by_level = {3: 60, 4: 120, 5: 240}  # how long a surge lasts (60 frames is 1 second at normal speed)
    surge_cooldown_frames = 480  # wait after a surge ends before the next can start (8 seconds)
    surge_min_value_by_level = {3: 20, 4: 30, 5: 50}  # surge when enemies in range add up to this much health (including what they spawn)
    surge_timer = 0  # frames of surge left (class defaults also cover older saves)
    surge_cooldown = 0
    surge_mode = "auto"  # "auto" surges by itself; "manual" waits for the surge button
    eye_offsets = ((-10, 3), (9, 4))  # eyes on the level 5 image (drawn at 90x90), from the centre of the image
    king_raise = 10  # the level 5 image is drawn this much higher, so the burger (not the horns) sits on the spot

    def __init__(self, position):
        super().__init__(position)
        self.range =  Burger.range
        self.attack_speed = 60
        self.damage = 1
        self.cost = Burger.price
        #self.image = Burger.image  # all of these can be done in base class: self.thing = self.__class__.thing
        self.level = 1
        self.max_attacks = 4
        self.upgrade_costs = [85, 220, 680, 3200]
        # range_mod cant be used here - so would have to update when update range_mod
        self.splat_img = pygame.transform.scale(splat_img, (self.range+60, self.range+60))
        self.upgrade_name = "With cheese"

    def load_images(self):
        if self.level == 2:
            self.image = burger2_img
        elif self.level == 3:
            self.image = burger3_img
        elif self.level == 4:
            self.image = burger4_img
        elif self.level == 5:
            self.image = burger5_img

    def level_up(self):
        self.level +=1
        if self.level == 2:
            self.attack_speed = 45  # lower is better currently
            self.range =  70
            self.image = burger2_img
            self.max_attacks = 6
            self.cost += self.upgrade_costs[0]
            self.splat_img = pygame.transform.scale(splat_img, (self.range+60, self.range+60))
            self.upgrade_name = "Extra Spicy"
        if self.level == 3:
            self.attack_speed = 20
            self.range =  75
            self.image = burger3_img
            self.max_attacks = 8
            self.cost += self.upgrade_costs[1]
            self.splat_img = pygame.transform.scale(splat_img, (self.range+60, self.range+60))
            self.upgrade_name = "Whopper"
        if self.level == 4:
            self.attack_speed = 8
            self.range =  80
            self.image = burger4_img
            self.max_attacks = 15
            self.cost += self.upgrade_costs[2]
            self.splat_img = pygame.transform.scale(splat_img, (self.range+60, self.range+60))
            self.upgrade_name = "Burger King"
        if self.level == 5:
            self.attack_speed = 6
            self.range =  100
            self.image = burger5_img
            self.max_attacks = 30
            self.cost += self.upgrade_costs[3]
            self.splat_img = pygame.transform.scale(splat_img, (self.range+60, self.range+60))
            self.damage = 3 # not sure - with damage 2 and other stats nothing got past

    # For pickling override __getstate__
    def __getstate__(self):
        state = self.__dict__.copy()
        del state['image']
        del state['splat_img']  # Remove the non-picklable attribute
        state.pop('splat_size', None)  # splat is resized on the next attack
        del state['target']
        #print('im here')
        for k,v in state.items():
            if isinstance(v, pygame.Surface):
                print(k)
        return state

    def __setstate__(self, state):
        self.__dict__ = state
        self.image = self.__class__.image  # Restore the non-picklable attribute
        self.load_images()
        self.splat_img = pygame.transform.scale(splat_img, (self.range+60, self.range+60))
        self.target = None
        # Burgers saved before level 5 existed
        if len(self.upgrade_costs) < 4:
            self.upgrade_costs.append(3200)
        if self.level == 4:
            self.upgrade_name = "Burger King"

    # Splat attack!
    def attack(self):
        score = 0
        if self.target and self.attack_timer <= 0:
            # If using IF this could be in generic one
            self.attack_count += 1
            if type(self.target) is list:
                for target in self.target:
                    # Do more damage to big enemies to simulate multiple projectiles hitting
                    #multiplier = target.size  # maybe too strong?
                    if target.size >=3:
                        multiplier = 2
                    else:
                        multiplier = 1
                    if self.surge_timer > 0:
                        multiplier *= 2
                    score += target.take_damage(self.damage * multiplier)
            else:
                # dont think ever here
                multiplier = self.target.size  # Do more damage to big enemies to simulate multiple projectiles hitting
                #print('single', multiplier)
                score = self.target.take_damage(self.damage * multiplier)
            self.reset_attack_timer()
            self.is_attacking = True  # Set to True when attacking
        else:
            self.is_attacking = False  # Set to False otherwise
        return score, False

    def new_round(self):
        self.surge_timer = 0
        self.surge_cooldown = 0

    def option_text(self):
        if self.level >= 5:
            return f"Surge: {self.surge_mode.capitalize()}  >"
        return None

    def next_option(self):
        self.surge_mode = "manual" if self.surge_mode == "auto" else "auto"

    def surge_ready(self):
        return self.level >= 5 and self.surge_timer == 0 and self.surge_cooldown == 0

    def start_surge(self):
        self.surge_timer = self.__class__.surge_frames_by_level[self.level]
        sounds.play('fireball')

    def update(self, enemies, gmap):
        if self.level >= self.__class__.surge_level:
            self._update_surge(enemies, gmap)
        return super().update(enemies, gmap)

    def _update_surge(self, enemies, gmap):
        if self.surge_timer > 0:
            self.surge_timer -= 1
            if self.surge_timer == 0:
                self.surge_cooldown = self.__class__.surge_cooldown_frames
            return
        if self.surge_cooldown > 0:
            self.surge_cooldown -= 1
            return
        if self.surge_mode == "manual" and self.level >= 5:
            return  # waits for the surge button (manual surge is only for level 5)
        strength = sum(enemy.value for enemy in enemies if self.can_target(enemy, gmap))
        if strength >= self.__class__.surge_min_value_by_level[self.level]:
            self.start_surge()

    def _draw_ring_of_fire(self, window):
        cx, cy = self.position
        scale = self.image.get_width() / 90  # sized for the level 5 image
        glow_r = round(50 * scale)
        glow = pygame.Surface((2 * glow_r + 20, 2 * glow_r + 20), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 120, 0, 70), (glow_r + 10, glow_r + 10), glow_r)
        window.blit(glow, glow.get_rect(center=(cx, cy)))
        flames = 18
        for i in range(flames):
            angle = 2 * math.pi * i / flames + random.uniform(-0.1, 0.1)
            ux, uy = math.cos(angle), math.sin(angle)
            px, py = -uy, ux  # across the flame
            base = 38 * scale
            length = random.uniform(8, 18) * scale
            half = random.uniform(4, 6) * scale
            b = (cx + ux * base, cy + uy * base)
            tip = (cx + ux * (base + length), cy + uy * (base + length))
            colour = random.choice(((255, 60, 0), (255, 140, 0), (255, 210, 40)))
            pygame.draw.polygon(window, colour, [(b[0] + px * half, b[1] + py * half), tip, (b[0] - px * half, b[1] - py * half)])

    def _draw_red_eyes(self, window):
        for ox, oy in self.__class__.eye_offsets:
            centre = (self.position[0] + ox, self.position[1] - self.__class__.king_raise + oy)
            glow = pygame.Surface((24, 24), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 0, 0, 110), (12, 12), 11)
            window.blit(glow, glow.get_rect(center=centre))
            pygame.draw.circle(window, (255, 40, 40), centre, 4)
            pygame.draw.circle(window, (255, 220, 200), centre, 1)

    def card_fit(self):
        # The Burger King's horns make his picture tall: let it be taller, so the burger is not shrunk
        return (100, 106, 6) if self.level >= 5 else super().card_fit()

    def draw(self, window, enemies=None, active=False):
        """Dont rotate burger"""
        surging = self.level >= self.__class__.surge_level and self.surge_timer > 0
        if surging:
            self._draw_ring_of_fire(window)
        raise_by = self.__class__.king_raise if self.level >= 5 else 0
        new_rect = self.image.get_rect(center=(self.position[0], self.position[1] - raise_by))
        self.general_draw(window, self.image, new_rect)
        if surging and self.level >= 5:
            self._draw_red_eyes(window)

    def find_target(self, enemies, gmap):
        # Only place to call function - after just check self.cloud_attack
        tmp_target = []
        self.target = []
        for enemy in enemies:
            if self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end:
                tmp_target.append(enemy)
        if tmp_target:
            self.target = self.create_sublist(tmp_target, self.max_attacks)

    # Could do retention of image like wizard cloud but its actually ok
    def attack_animate(self, window):
        # Size the splat to the real range (including totem boost); the splat's blobs fill about 85% of its image
        size = int(2 * self.current_range() / 0.85)
        if getattr(self, 'splat_size', None) != size:
            self.splat_img = pygame.transform.scale(splat_img, (size, size))
            self.splat_size = size
        image_rect = self.splat_img.get_rect(center=self.position)
        window.blit(self.splat_img, image_rect)
        # draw burger back on top of splat
        self.draw(window)
