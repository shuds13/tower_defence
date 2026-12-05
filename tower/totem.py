import random
import pygame
from assets import load_image
from .base import Tower

totem_img_full = load_image('images/totem.png')
totem_img = pygame.transform.smoothscale(totem_img_full, (50, 50))
totem_img_ingame = pygame.transform.smoothscale(totem_img_full, (70, 70))  # from the full picture, not the 50 x 50 one
totem2_img = load_image('images/totem2.png')
totem2_img = pygame.transform.smoothscale(totem2_img, (73, 73))
totem3_img = load_image('images/totem3.png')
totem3_img = pygame.transform.smoothscale(totem3_img, (80, 80))
totem4_img = load_image('images/totem4.png')
totem4_img = pygame.transform.smoothscale(totem4_img, (90, 90))


# Maybe the Demons need more than ghost sight - 3rd level wizard or 3rd level totem.
class Totem(Tower):

    price = 200
    name = 'Totem'
    image = totem_img
    in_game_image = totem_img_ingame
    range = 100
    max_level = 4
    footprint = (60,70)

    def __init__(self, position):
        super().__init__(position)
        self.range =  Totem.range
        self.cost = Totem.price
        self.image = Totem.in_game_image
        self.level = 1
        self.upgrade_costs = [250, 500, 1000]
        self.upgrade_name = "Ghost Sight"
        self.attack_tower = False
        self.range_boost = 1.10

    def load_images(self):
        if self.level == 1:
            self.image = self.__class__.in_game_image
        if self.level == 2:
            self.image = totem2_img
        elif self.level == 3:
            self.image = totem3_img
        elif self.level == 4:
            self.image = totem4_img

    def level_up(self):
        self.level +=1
        if self.level == 2:
            self.image = totem2_img
            self.cost += self.upgrade_costs[0]
            self.range =  110
            self.upgrade_name = "Arcane Energy"  # For now.
            self.range_boost = 1.15
        if self.level == 3:
            self.range =  120
            self.image = totem3_img
            self.cost += self.upgrade_costs[1]
            self.upgrade_name = "Eye of Moloch"
            self.range_boost = 1.15
        if self.level == 4:
            self.range =  130
            self.image = totem4_img
            self.cost += self.upgrade_costs[2]
            self.attack_tower = True
            self.attack_speed = 2
            self.range_boost = 1.20

    def find_target(self, enemies, gmap):
        self.target = None
        for enemy in enemies:
            # No check vis for now - I think he should see everything.
            if enemy.size >= 3 and not enemy.reached_end:
                self.target = enemy
                break
        if self.target is None:
            self.is_attacking = False

    def attack(self):
        score = 0
        if self.target and self.attack_timer <= 0:
            self.attack_count += 1
            score = self.target.take_damage(self.damage)
            self.reset_attack_timer()
            self.is_attacking = True
        #else:
            #self.is_attacking = False
        return score, False

    def update(self, enemies, gmap):
        spawn = False
        if self.level < 4:
            return 0, spawn
        score = 0
        self.attack_timer -= 1
        self.find_target(enemies, gmap)
        score, spawn = self.attack()
        self.total_score += score
        #else:
            #self.is_attacking = False
        return score, spawn

    def _get_eye_pos(self):
        if self.level == 2:
            return (self.position[0]-2, self.position[1]-24), (self.position[0]+8, self.position[1]-24)
        elif self.level == 3:
            return (self.position[0]-6, self.position[1]-25), (self.position[0]+8, self.position[1]-25)
        elif self.level == 4:
            return (self.position[0]-9, self.position[1]-18), (self.position[0]+11, self.position[1]-18)

    def attack_animate(self, window):
        eye_pos = self._get_eye_pos()
        glow_color = (220, 20, 60)
        glow_radius = 9
        c_alpha = 150  # higher is more opaque
        self._make_eye_glow(window, glow_radius, glow_color, c_alpha, eye_pos[0])
        self._make_eye_glow(window, glow_radius, glow_color, c_alpha, eye_pos[1])
        pygame.draw.line(window, glow_color, eye_pos[0], self.target.position, 8)
        pygame.draw.line(window, glow_color, eye_pos[1], self.target.position, 8)
        # this is actually circle on target
        # Animate target glow (an alt could be to use mini burger splat).
        targx = self.target.position[0] + random.randint(-2, 2)
        targy = self.target.position[1] + random.randint(-2, 2)
        target_pos = (targx, targy)
        self._make_eye_glow(window, glow_radius, glow_color, c_alpha, target_pos)

    def _make_eye_glow(self, window, glow_radius, col, c_alpha, eye_pos):
        eyeglow = pygame.Surface((glow_radius*2, glow_radius*2), pygame.SRCALPHA)
        pygame.draw.circle(eyeglow, (col[0], col[1], col[2], c_alpha), (glow_radius,glow_radius), glow_radius)
        glow_rect = eyeglow.get_rect(center=eye_pos)
        window.blit(eyeglow, glow_rect)

    def draw(self, window, enemies=None, active=False):
        """Dont rotate toetem"""
        new_rect = self.image.get_rect(center=self.image.get_rect(center=self.position).center)
        self.general_draw(window, self.image, new_rect)

        if enemies is None:
            return

        # If ghosts/spirits on screen eyes glow - oh will have to change position based on level.
        if self.level >= 2 and any(enemy.invis for enemy in enemies):
            c_alpha = 128 + 15*self.level
            glow_radius = self.level + 3
            eye_pos = self._get_eye_pos()
            glow_color = (250, 250, 51)
            self._make_eye_glow(window, glow_radius, glow_color, c_alpha, eye_pos[0])
            self._make_eye_glow(window, glow_radius, glow_color, c_alpha, eye_pos[1])

    def tower_in_range(self, tower):
        distance = ((self.position[0] - tower.position[0])**2 + (self.position[1] - tower.position[1])**2)**0.5
        return distance <= self.current_range()

    # Currently totem mods dont stack - but more powerful one in radius should take effect.
    def boost(self, tower):
        if tower.__class__.name == "Totem":
            # dont boost totems - including self
            return
        # Not changing range for now.
        tower.range_mod = self.range_boost  # should do attack_boost in same way.
        if self.level >= 1:
            tower.speed_mod = 0.9
        if self.level >= 2:
            tower.see_ghosts = True
        if self.level >= 3:
            tower.speed_mod = 0.75 # while addin nothing else - boost a bit
        if self.level >= 4:
            tower.speed_mod = 0.65 # while addin nothing else - boost a bit
