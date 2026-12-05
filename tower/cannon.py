import math
import pygame
from assets import load_image
from .base import Tower

cannon_img_full = load_image('images/cannon.png')
cannon_img = pygame.transform.smoothscale(cannon_img_full, (50, 50))
cannon_img_ingame = pygame.transform.smoothscale(cannon_img_full, (70, 70))  # from the full picture, not the 50 x 50 one
cannon2_img = load_image('images/cannon2.png')
cannon2_img = pygame.transform.smoothscale(cannon2_img, (70, 70))
cannon3_img = load_image('images/cannon3.png')
cannon3_img = pygame.transform.smoothscale(cannon3_img, (75, 75))
cannon4_img = load_image('images/cannon4.png')
cannon4_img = pygame.transform.smoothscale(cannon4_img, (80, 80))

cannonball_img = load_image('images/cannonball.png')
cannonball1_img = pygame.transform.smoothscale(cannonball_img, (25, 25))
cannonball2_img = pygame.transform.smoothscale(cannonball_img, (32, 32))
cannonball3_img = pygame.transform.smoothscale(cannonball_img, (38, 38))
cannonball4_img = pygame.transform.smoothscale(cannonball_img, (45, 45))

explosion_img = load_image('images/explosion.png')
explosion1_img = pygame.transform.smoothscale(explosion_img, (80, 80))
explosion2_img = pygame.transform.smoothscale(explosion_img, (90, 90))
explosion3_img = pygame.transform.smoothscale(explosion_img, (100, 100))
explosion4_img = pygame.transform.smoothscale(explosion_img, (110, 110))
explosionMini_img = pygame.transform.smoothscale(explosion_img, (50, 50))


# some ideas names
#
# Heavy Cannon (or Gun if not room) / Bombard
# Giant Cannon  / Big Bertha / Mons Meg
# Doomsday (Gun) / Thor
class Cannon(Tower):

    price = 150
    name = 'Cannon'
    image = cannon_img
    in_game_image = cannon_img_ingame
    range = 120
    max_level = 4
    target_modes = ("first", "strong", "last", "close")
    footprint = (70,70)  # May make bigger

    # Does projectile just go in direct target was when launch - or does it continue
    # to move towards target with each step (homing missile).
    def __init__(self, position):
        super().__init__(position)
        self.range =  Cannon.range
        self.cost = Cannon.price
        self.image = Cannon.in_game_image
        self.level = 1
        self.attack_speed = 65
        self.upgrade_costs = [300, 750, 2000]
        self.glow_radius = 10
        self.glow_time = 5
        self.upgrade_name = "Heavy Gun"

    def load_images(self):
        if self.level == 1:
            self.image = self.__class__.in_game_image
        if self.level == 2:
            self.image = cannon2_img
        elif self.level == 3:
            self.image = cannon3_img
        elif self.level == 4:
            self.image = cannon4_img


    def level_up(self):
        self.level +=1
        if self.level == 2:
            self.attack_speed = 45
            self.image = cannon2_img
            #self.max_attacks = 7
            self.cost += self.upgrade_costs[0]
            self.upgrade_name = "Bombard"
            self.range = 130
            self.glow_radius = 16
        if self.level == 3:
            self.image = cannon3_img
            self.attack_speed = 33
            self.range = 140
            #self.image = cannon_img
            #self.max_attacks = 10
            self.cost += self.upgrade_costs[1]
            self.upgrade_name = "Doomsday"
            self.glow_radius = 20
        if self.level == 4:
            self.image = cannon4_img
            self.attack_speed = 22
            self.range = 150
            #self.image = cannon_img
            #self.max_attacks = 10
            self.cost += self.upgrade_costs[2]
            #self.upgrade_name = "Extra Spicy"
            self.glow_radius = 24 # 16

    def attack(self):
        score = 0
        spawn = False
        if self.target and self.attack_timer <= 0:
            self.attack_count += 1
            #score = self.target.take_damage(self.damage)
            # old -1  # tell it to release a projectile
            spawn = True
            self.reset_attack_timer()
            self.is_attacking = True
        else:
            self.is_attacking = False
        return score, spawn

    def update(self, enemies, gmap):
        score = 0
        spawn = False
        self.attack_timer -= 1
        if self.attack_timer <= 0:
            self.find_target(enemies, gmap)
            score, spawn = self.attack()
            #self.total_score += score
        else:
            self.is_attacking = False
        return score, spawn

    def get_projectile(self):
        projectile = CannonBall(self)
        return projectile


    def _get_start_nozzle_pos(self):
        if self.level == 1:
            return (self.position[0], self.position[1]+20)
        if self.level == 2:
            return (self.position[0], self.position[1]+23)
        elif self.level == 3:
            return (self.position[0], self.position[1]+21)
        elif self.level == 4:
            return (self.position[0], self.position[1]+24)


    def _get_nozzle_pos(self):
        """
        Calculate the nozzle position of a rotating cannon.

        Args:
        cannon_center (tuple): The center position (x, y) of the cannon.
        cannon_angle (float): The current rotation angle of the cannon in degrees.
        nozzle_offset_y (int): The vertical offset of the nozzle from the cannon center.

        Returns:
        tuple: The position of the nozzle after rotation.
        """
        # Original position of the nozzle (assuming it starts at x, y - 20)
        nozzle_position = self._get_start_nozzle_pos()

        # Rotate the nozzle position around the cannon center
        return self.rotate_point(self.position, nozzle_position, self.current_angle)


    def _nozzle_glow(self, window, glow_radius, col, c_alpha, noz_pos):
        # translucent - prob better
        nozzle_glow = pygame.Surface((glow_radius*2, glow_radius*2), pygame.SRCALPHA)
        pygame.draw.circle(nozzle_glow, (col[0], col[1], col[2], c_alpha), (glow_radius,glow_radius), glow_radius)
        glow_rect = nozzle_glow.get_rect(center=noz_pos)
        window.blit(nozzle_glow, glow_rect)
        # opaque
        #pygame.draw.circle(window, col, noz_pos, glow_radius)


    def show_viz_persist(self, window):
        self._animate_nozzle(window)
        if self.viz_persist > 0 and self.animating:
            self.viz_persist -= 1

    def _animate_nozzle(self, window):
        noz_pos = self._get_nozzle_pos()
        time_glowed = self.glow_time - self.viz_persist
        glow_color = (255, 192, 0) # (220, 20, 60)
        glow_radius = self.glow_radius - 2*time_glowed
        c_alpha = max(250 - 20*time_glowed, 0)  # 150  # higher is more opaque
        self._nozzle_glow(window, glow_radius, glow_color, c_alpha, noz_pos)

    def attack_animate(self, window):
        # Would like to make nozzle glow as fire, but again need to deal with rotation.
        self.viz_persist = self.glow_time
        self._animate_nozzle(window)
        self.viz_persist -= 1

    def get_target_angle(self):
        if not self.target:
            return 0
        if type(self.target) is list:
            target = self.target[0]
        else:
            target = self.target
        dx = target.position[0] - self.position[0]
        dy = target.position[1] - self.position[1]
        # prevent having to recalculate for nozzle glow
        self.current_angle = math.degrees(math.atan2(-dy, dx)) + 90
        return self.current_angle


# Should make projectile class - diff types and levels of projectile will be inherited.
class CannonBall(Tower):

    image = cannonball1_img

    def __init__(self, tower):
        super().__init__(tower.position)
        self.launcher = tower
        self.speed = 8
        self.target_pos = tower.target.position  # position when shoot
        self.active = True
        self.max_attacks = 4
        self.damage = 2
        self.image = CannonBall.image
        self.range = 50
        self.expl_image = explosion1_img
        if self.launcher.level == 2:
            self.speed = 10
            self.damage = 4
            self.max_attacks = 6
            self.image = cannonball2_img
            self.range = 60
            self.expl_image = explosion2_img
        if self.launcher.level == 3:
            # maybe add homing missiles
            self.speed = 12
            self.damage = 7
            self.max_attacks = 8
            self.image = cannonball3_img
            self.range = 70
            self.expl_image = explosion3_img
        if self.launcher.level == 4:
            # maybe add homing missiles
            self.speed = 15
            self.damage = 12
            self.max_attacks = 18
            self.image = cannonball4_img
            self.range = 90
            self.expl_image = explosion4_img  # Add fourth and prob viz perist

    def find_target(self, enemies, gmap):
        # Only place to call function - after just check self.cloud_attack
        tmp_target = []
        self.target = []
        self.see_ghosts = self.launcher.see_ghosts
        for enemy in enemies:
            if self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end:
                tmp_target.append(enemy)
        if tmp_target:
            self.target = self.create_sublist(tmp_target, self.max_attacks)
            #print(f"{len(self.target)=}")

    def update(self, enemies, gmap, window):
        dx, dy = self.target_pos[0] - self.position[0], self.target_pos[1] - self.position[1]
        distance = (dx**2 + dy**2)**0.5
        #print(f"{distance=} to {self.target_pos}")
        if distance > self.speed:
            dx, dy = dx / distance * self.speed, dy / distance * self.speed
        self.position = (self.position[0] + dx, self.position[1] + dy)
        # Check if the enemy has reached the target position
        if abs(self.position[0] - self.target_pos[0]) < self.speed and abs(self.position[1] - self.target_pos[1]) < self.speed:
            #print(f"blowing up at {self.position}")
            self.find_target(enemies, gmap)
            score, _ = self.attack()
            self.launcher.total_score += score
            self.active = False  # if dont remove they stop on paths and look like mines
            return score, False
        return 0, False

    def draw(self, window, enemies=None, active=False):
        x = self.position[0]
        y = self.position[1]
        if self.active:
            image_rect = self.image.get_rect(center=self.position)
            window.blit(self.image, image_rect.topleft)

    def attack_animate(self, window):
        if not self.active:
            explosion_rect = self.expl_image.get_rect(center=self.position)
            window.blit(self.expl_image, explosion_rect)

    #modified from burger
    def attack(self):
        score = 0
        if self.target and self.attack_timer <= 0:
            # If using IF this could be in generic one
            self.attack_count += 1
            if type(self.target) is list:
                for target in self.target:
                    # Do more damage to big enemies to simulate multiple projectiles hitting
                    multiplier = target.size
                    #print(f"Damage: {self.damage * multiplier}")
                    score += target.take_damage(self.damage * multiplier)
            else:
                # dont think ever here
                multiplier = self.target.size  # Do more damage to big enemies to simulate multiple projectiles hitting
                score = self.target.take_damage(self.damage * multiplier)
            self.reset_attack_timer()
            self.is_attacking = True  # Set to True when attacking
        else:
            self.is_attacking = False  # Set to False otherwise
        return score, False
