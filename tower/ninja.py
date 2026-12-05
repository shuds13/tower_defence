import math
import pygame
from assets import load_image
from .base import Tower
from .cannon import explosionMini_img

ninja_img = load_image('images/ninja.png')
ninja_img = pygame.transform.smoothscale(ninja_img, (50, 50))
ninja2_img = load_image('images/ninja2.png')
ninja2_img = pygame.transform.smoothscale(ninja2_img, (50, 50))
ninja3_img = load_image('images/ninja3.png')
ninja3_img = pygame.transform.smoothscale(ninja3_img, (50, 50))
ninja4_img = load_image('images/ninja4.png')
ninja4_img = pygame.transform.smoothscale(ninja4_img, (50, 50))
ninja5_img = load_image('images/ninja5.png')  # trial art
ninja5_card_img = ninja5_img  # full size, for the tower card
ninja5_img = pygame.transform.smoothscale(ninja5_img, (46, 60))

shuriken_img = load_image('images/shuriken.png')
shuriken_img = pygame.transform.smoothscale(shuriken_img, (25, 25))
shuriken_img2 = shuriken_img
shuriken_img3 = shuriken_img
shuriken_img4 = shuriken_img
shuriken_dark_img = load_image('images/shuriken_darkpath.png')
shuriken_dark_img = pygame.transform.smoothscale(shuriken_dark_img, (25, 25))
shuriken_red_img = load_image('images/shuriken_red.png')
shuriken_red_img = pygame.transform.smoothscale(shuriken_red_img, (30, 30))


class Ninja(Tower):

    price = 100
    name = 'Ninja'
    image = ninja_img
    range = 80
    max_level = 5
    crown_levels = (5,)  # tier 5 needs the map's crown
    target_modes = ("first", "strong", "last", "close")
    footprint = (40,50)  # May make bigger

    shurikens = {1: shuriken_img, 2:shuriken_img2, 3:shuriken_img3, 4:shuriken_img4, 5:shuriken_img4}

    def __init__(self, position):
        super().__init__(position)
        self.range =  Ninja.range
        self.cost = Ninja.price
        self.image = Ninja.image
        self.level = 1
        self.attack_speed = 55
        self.upgrade_costs = [160, 480, 1200, 4200] # rough - need to decide
        self.upgrade_name = "Spirit Eye"
        self.damage = 1  # same as normal shuriken
        self.multi_attack = 1
        self.spawn_attack_factor = 1
        self.tmp_score_check = 0
        self.darkpath = False  # set from the map each update

    def load_images(self):
        if self.level == 2:
            self.image = ninja2_img
        elif self.level == 3:
            self.image = ninja3_img
        elif self.level == 4:
            self.image = ninja4_img
        elif self.level == 5:
            self.image = ninja5_img

    def level_up(self):
        self.level +=1
        if self.level == 2:
            self.attack_speed = 45
            self.image = ninja2_img
            self.cost += self.upgrade_costs[0]
            self.upgrade_name = "Iron Wind"   # provisional - working on it
            self.range = 90
            self.ghostsight = True
        if self.level == 3:
            # Alternates between a close strike and throwing a shuriken
            self.attack_speed = 20
            self.spawn_attack_factor = 2
            self.multi_attack = 2  # close strike hits multi_attack + 1, so 3 enemies
            self.image = ninja3_img
            self.cost += self.upgrade_costs[1]
            self.upgrade_name = "Red Reaper"
            self.ghostsight = True
            self.range = 100
            self.red_damage = 3  # close strike and red shuriken direct hit
        if self.level == 4:
            # "Reap the whirlwind"
            # different for spawn and non-spawn attacks
            self.image = ninja4_img
            self.attack_speed = 8
            self.spawn_attack_factor = 5
            self.multi_attack = 4
            #self.red_damage = 3  # should be same as shuriken damage - red shuriken - dpeneds on enemy size.
            self.cost += self.upgrade_costs[2]
            self.range = 100
            self.ghostsight = True

            self.orbit_angle = 0  # Starting angle in degrees
            self.orbit_radius = 36  # Radius of the orbit (adjust as needed)
            self.shuriken_rotation_angle = 0  # For shuriken spinning effect
            self.shuriken_rotation_speed = 10  # Degrees per frame for shuriken rotation
            self.orbit_speed = 5  # Degrees per frame for orbit movement
            self.num_orbit_stars = 1
            self.upgrade_name = "Blue Lotus"
        if self.level == 5:
            self.image = ninja5_img
            self.attack_speed = 3
            self.multi_attack = 14  # close strike hits multi_attack + 1, so 15 enemies
            self.red_damage = 5  # close strike and red shuriken direct hit
            self.cost += self.upgrade_costs[3]
            self.range = 115
            self.num_orbit_stars = 3
            self.orbit_radius = 42


    # soon to make first/strong/close options
    # this is to get closest in range - else can use default find_target
    #def find_target(self, enemies, gmap):
        #tmp_target = []
        #self.target = []
        #for enemy in enemies:
            #if self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end:
                #tmp_target.append(enemy)
        #if tmp_target:
            #self.target = self.find_close(tmp_target)

    #def find_close(self, enemies):
        #"""Return the closest enemy or None"""
        #closest_enemy = None
        #closest_dist = float('inf')  # Start with a very high value
        #for enemy in enemies:
            #dist = ((self.position[0] - enemy.position[0])**2 + (self.position[1] - enemy.position[1])**2)**0.5
            #if dist < closest_dist:
                #closest_dist = dist
                #closest_enemy = enemy
        #return closest_enemy

    def card_picture(self):
        return ninja5_card_img if self.level == 5 else self.image

    def use_red_shuriken(self):
        # whether to realesae a red shuriken
        return self.level >= 3 and self.target.size >= 2

    def attack_score(self):
        if self.use_red_shuriken():
            score = self.target.take_damage(self.red_damage)
        else:
            score = self.target.take_damage(self.damage)
        self.tmp_score_check+=score
        return score

    def attack(self):
        score = 0
        spawn = False
        if self.target and self.attack_timer <= 0:  # why attack_timer here and in update?
            self.attack_count += 1
            # Hits first then spawns shuriken from that position
            score = self.attack_score()
            spawn = True
            self.reset_attack_timer()
            self.is_attacking = True
        else:
            self.is_attacking = False
        #self.tmp_score_check+=score
        return score, spawn

    def strike_attack(self, enemies, gmap):
        score = 0
        spawn = False
        if self.target and self.attack_timer <= 0:  # why attack_timer here and in update?
        #if self.attack_timer <= 0:  # why attack_timer here and in update?
            self.attack_count += 1

            if self.attack_count % self.spawn_attack_factor == 0:
                # Hits first then spawns shuriken from that position
                score = self.attack_score()
                #self.tmp_score_check+=score
                spawn = True
            else:
                # even though found a target - going to calc multiple targets now.
                tmp_target = []
                self.target = []
                for enemy in enemies:
                    if self.in_range(enemy) and self.is_visible(enemy, gmap) and not enemy.reached_end:
                        self.target.append(enemy)
                        if len(self.target) > self.multi_attack:
                            break
                for target in self.target:
                    # shouldn't this be single damage or red damage for large....
                    score += target.take_damage(self.red_damage)
                self.tmp_score_check+=score
                spawn = False
            self.reset_attack_timer()
            self.is_attacking = True
        else:
            self.is_attacking = False
        return score, spawn

    def update(self, enemies, gmap):
        score = 0
        spawn = False
        self.darkpath = gmap.darkpath
        self.attack_timer -= 1
        if self.attack_timer <= 0:

            # Hits first then spawns shuriken from there
            self.find_target(enemies, gmap)
            if self.level >= 3:
                score, spawn = self.strike_attack(enemies, gmap)
            else:
                #self.find_target(enemies, gmap)
                score, spawn = self.attack()
            self.total_score += score
            #self.tmp_score_check+=score
        else:
            self.is_attacking = False
        return score, spawn

    def get_projectile(self):
        if self.use_red_shuriken():
            projectile = RedShuriken(self)
        else:
            projectile = Shuriken(self)
        return projectile

    def draw(self, window, enemies=None, active=False):
        """Dont rotate burger"""
        new_rect = self.image.get_rect(center=self.image.get_rect(center=self.position).center)
        self.general_draw(window, self.image, new_rect)

        if self.level >= 4 and active:
            if self.target:
                booster = 5 * self.speed_mod
            else:
                booster = 1

            if self.animating:
                self.orbit_angle = (self.orbit_angle + self.orbit_speed*booster) % 360
                self.shuriken_rotation_angle = (self.shuriken_rotation_angle + self.shuriken_rotation_speed) % 360

            # Rotate the shuriken image
            rotated_image = pygame.transform.rotozoom(shuriken_red_img, self.shuriken_rotation_angle, 1)

            # Stars spaced evenly around the ninja
            stars = getattr(self, 'num_orbit_stars', 1)
            for i in range(stars):
                angle_rad = math.radians(self.orbit_angle + i * 360 / stars)
                shuriken_x = self.position[0] + self.orbit_radius * math.cos(angle_rad)
                shuriken_y = self.position[1] + self.orbit_radius * math.sin(angle_rad)
                image_rect = rotated_image.get_rect(center=(shuriken_x, shuriken_y))
                window.blit(rotated_image, image_rect.topleft)

    def attack_animate(self, window):
        if type(self.target) is not list:
            if self.use_red_shuriken():
                image = shuriken_red_img
            elif self.darkpath:
                image = shuriken_dark_img
            else:
                image = self.shurikens[self.level]
            mid_point = ((self.position[0] + self.target.position[0]) // 2,
                        (self.position[1] + self.target.position[1]) // 2)
            shuriken_rect = image.get_rect(center=mid_point)
            window.blit(image, shuriken_rect)


# Should make projectile class - diff types and levels of projectile will be inherited.
class Shuriken(Tower):

    # For now same - but can be diff for each level
    image = shuriken_img
    image2 = shuriken_img2
    image3 = shuriken_img3
    image4 = shuriken_img4

    def __init__(self, tower):
        super().__init__(tower.target.position)
        self.launcher = tower
        self.angle
        self.speed = 8
        self.hit_tolerance = 8
        self.hit_enemies = [tower.target]  # Ninja already hit this enemy when throwing
        self.target_pos = tower.target.position  # position when shoot
        self.path = tower.target.path
        self.path_index = tower.target.path_index
        self.distance = 0
        self.distance_since_hit = 0
        self.num_hits = 0
        self.active = True
        self.max_attacks = 4
        self.damage = 1
        self.image = Shuriken.image
        self.expl_image = explosionMini_img
        self.hit_range = 80
        self.show_expl = False  # general option
        self.show_blast = False  # whether to show this cycle
        self.blast_cycles = 0

        if self.launcher.level == 2:
            self.image = Shuriken.image2
            self.hit_range = 100
            self.damage = 1
            self.max_attacks = 6
        if self.launcher.level == 3:
            self.image = Shuriken.image3
            self.hit_range = 160
            self.speed = 10
            self.damage = 1
            self.max_attacks = 32
        if self.launcher.level == 4:
            self.image = Shuriken.image4
            self.hit_range = 180
            self.damage = 1  # tried 2
            self.max_attacks = 64
        if self.launcher.level == 5:
            self.image = Shuriken.image4
            self.hit_range = 180
            self.damage = 1
            self.max_attacks = 200

        if self.launcher.darkpath:
            self.image = shuriken_dark_img  # RedShuriken overrides this after super().__init__

    def is_between(self, old_pos, new_pos, enemy_pos):
        # Check if enemy position is close to the line segment defined by old_pos and new_pos
        x0, y0 = enemy_pos
        x1, y1 = old_pos
        x2, y2 = new_pos

        dx = x2 - x1
        dy = y2 - y1
        line_length_sq = dx * dx + dy * dy

        if line_length_sq == 0:
            # The line segment is a point
            distance_sq = (x0 - x1) ** 2 + (y0 - y1) ** 2
            return distance_sq <= self.hit_tolerance ** 2

        # Parameter t of the projection of the enemy onto the line
        t = ((x0 - x1) * dx + (y0 - y1) * dy) / line_length_sq
        t = max(0, min(1, t))  # Clamp t to [0, 1] to stay within the segment

        # Closest point on the segment
        closest_x = x1 + t * dx
        closest_y = y1 + t * dy

        # Distance from enemy to the closest point
        distance_sq = (x0 - closest_x) ** 2 + (y0 - closest_y) ** 2

        return distance_sq <= self.hit_tolerance ** 2

    def update(self, enemies, gmap, window):
        # Move towards the next point in the path
        score = 0
        self.see_ghosts = self.launcher.see_ghosts
        if self.path_index >= 0:
            target_pos = self.path[self.path_index]  # For backward movement
            dx, dy = self.position[0] - target_pos[0], self.position[1] - target_pos[1]
            distance = (dx ** 2 + dy ** 2) ** 0.5
            if distance > self.speed:
                dx, dy = dx / distance * self.speed, dy / distance * self.speed

            old_position = self.position
            self.position = (self.position[0] - dx, self.position[1] - dy)

            self.distance += self.speed
            self.distance_since_hit += self.speed
            #print(f"{self.distance_since_hit=}  {self.distance=}")

            for enemy in enemies:
                if enemy in self.hit_enemies or enemy.reached_end:
                    continue  # Skip enemies already hit by this projectile

                if self.is_between(old_position, self.position, enemy.position):
                    score += enemy.take_damage(self.damage)

                    self.num_hits += 1
                    self.hit_enemies.append(enemy)  # Add enemy to hit list
                    self.distance_since_hit = 0

                    # To show mini-explosion (streak of ninja power) each hit
                    # self.attack_animate(window)
                    # todo - see why animate was separated - pass window to update....

                    if self.show_expl:
                        #explosion_rect = self.expl_image.get_rect(center=self.position)
                        #window.blit(self.expl_image, explosion_rect)
                        self.show_blast = True
                        self.blast_cycles = 1

                    if self.num_hits >= self.max_attacks:
                        self.active = False
                        break

                # shows up much more for some reason? And see rectangle???
                # explosion_rect = self.expl_image.get_rect(center=self.position)
                # window.blit(self.expl_image, explosion_rect)
                # if self.show_expl:
                    # print('here')
                    # explosion_rect = self.expl_image.get_rect(center=self.position)
                    # window.blit(self.expl_image, explosion_rect)

            # Check if reached the target position
            if abs(self.position[0] - target_pos[0]) < self.speed and \
               abs(self.position[1] - target_pos[1]) < self.speed:
                self.path_index -= 1

            #self.distance += self.speed

        # Check if the projectile has reached the end of the path
        if self.distance_since_hit > self.hit_range or self.path_index < 0:
            self.active = False

        self.launcher.tmp_score_check += score
        #print(f"tmp_score_check {self.launcher.tmp_score_check}")
        self.launcher.total_score += score

        return score, False  # Temporary return values - maybe right - launch gets score...


    def draw(self, window, enemies=None, active=False):
        x = self.position[0]
        y = self.position[1]
        if self.active:
            #self.angle = (self.angle + 45) % 360
            if self.animating:
                self.angle = (self.angle + 20) % 360  # try roate slower
            rotated_image = pygame.transform.rotate(self.image, self.angle)
            image_rect = rotated_image.get_rect(center=self.position)
            window.blit(rotated_image, image_rect.topleft)
            #print(f"{self.target=}")


    def attack_animate(self, window):
        # quite like mini explosion effect except at end of level when looks like explosion
        if self.show_blast or not self.active:
            explosion_rect = self.expl_image.get_rect(center=self.position)
            window.blit(self.expl_image, explosion_rect)
            if self.animating:
                self.blast_cycles -= 1
            if self.blast_cycles <= 0:
                self.show_blast = False


class RedShuriken(Shuriken):

    # For now same - but can be diff for each level
    image = shuriken_red_img

    def __init__(self, tower):
        super().__init__(tower)
        self.hit_tolerance = 10
        self.max_attacks = 12
        self.damage = 3
        self.image = RedShuriken.image
        self.expl_image = explosionMini_img
        self.hit_range = 120
        self.show_expl = True
