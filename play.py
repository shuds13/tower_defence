#!/usr/bin/env python

# Author: Stephen Hudson

import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
import pygame
import sys
import random
import touch

# Create the window before the game modules load their images, so the images are converted for fast drawing
pygame.init()
pygame.display.set_caption("Tower Defense Game")
window_size = (900, 600)
window = touch.open_window(window_size)

from enemy import Enemy
from tower import Tower, tower_types, Totem, CannonBall, Burger, Wizard, draw_sight
import placements as place
import navigation as nav
import levels as lev
from maps import map_window, img_dict, removable_names
import sounds
import hints
from accounts import Account, load_profile, load_most_recent_profile, save_profile
from game_metrics import Game
from assets import sys_font

pygame.font.init()  # Initialize font module

# Current defaults: 30 / 150 / 1
initial_lives = 30
initial_money = 150
initial_level = 1
print_total_money = False
init_last_round_restarts = 5
unlimited_restarts = True  # False limits each game to the number above (either way, an ace needs none used)
restart_testing = False
unlock_tier5 = False  # testing: tier 5 upgrades without the map's crown (default False)


def tier5_unlocked(account, gmap):
    """Whether tier 5 upgrades are allowed on this map (needs the map's crown)"""
    return unlock_tier5 or account.has_crown(gmap)


print_pos = False

clock = pygame.time.Clock()

side_panel_width = 200
side_panel_height = window_size[1]  # same as the game window height
side_panel_rect = pygame.Rect(window_size[0] - side_panel_width, 0, side_panel_width, side_panel_height)

if not touch.android:
    icon = pygame.image.load('images/icon.ico') #pygame.Surface()
    pygame.display.set_icon(icon)

inset_window = {
    'active': False,
    'x': 4,  # X position of the window
    'xl': 4,
    'xr': window_size[0] - side_panel_width - 204,
    'y': window_size[1] - 316,  # Y position of the window
    'width': 200,
    'height': 312,
    'tower': None,
    'totem': None
}

projectiles = []

try:
    account = load_most_recent_profile()
except Exception:
    # create new default profile
    save_profile("default")
    account = load_profile("default.pkl")

test_setup = []  # Empty list means no setup.

Game.unlimited_restarts = unlimited_restarts

# test_setup = [(1,(360,300),4), (3, (400,300), 1)]

game = Game(initial_money, initial_level, initial_lives, init_last_round_restarts,
            lev, print_total_money, inset_window, test_setup)

def reset_game(gmap=None):
    game = Game(initial_money, initial_level, initial_lives, init_last_round_restarts,
                lev, print_total_money, inset_window, test_setup)
    if gmap is not None:
        gmap = gmap.fresh()  # Reset map - only needed if removables.
        game.set_map(gmap)
        # in case starting at a different level: right track and map layout for that level
        game.reset_level(gmap, pygame.display, window)
    return game, gmap

def in_range(my_range, mouse_x, mouse_y, obj):
    distance = ((mouse_x - obj.position[0])**2 + (mouse_y - obj.position[1])**2)**0.5
    return distance <= my_range

def in_range2(my_range, mouse_x, mouse_y, obj):
    distance = ((obj.position[0] - mouse_x)**2 + (obj.position[1] - mouse_y)**2)**0.5
    return distance <= my_range

# Can use gmap attributes inline but for now
def set_map(gmap):
    global pygame, map_name, paths, background_color, path_thickness, path_color
    map_name = gmap.name
    paths = gmap.paths
    #background_color = gmap.background_color  # should use in place - esp if can change
    path_thickness = gmap.path_thickness
    path_color = gmap.path_color
    pygame.display.set_caption("Tower Defense Game" + f" ({gmap.name})")
    return gmap

def select_map():
    global pygame, window, window_size, game, account  # send to func
    gmap, account = map_window(pygame.display, window, window_size, account)
    if gmap is None:
        game.running = False
        return
    gmap = set_map(gmap)
    game.set_map(gmap)
    # TODO put this in account (profile) function.
    if gmap.name in account.maps_in_progress:
        game = account.maps_in_progress[gmap.name]
        game.inset_window = inset_window  # saved games keep an old copy of the tower box settings
        game.restart_round(lev, gmap, decrement=False)  # TODO lev could just be imported in game_metrics
    # Set up the first round (right track and map layout, also when starting on a later level)
    game.reset_level(gmap, pygame.display, window)
    return gmap

play_again_button = None  # To store the button rectangle
start_level_button = None  # To store the button rectangle
paused = False  # round paused with the play/pause button
paused_random_state = None  # random state when paused, reused each paused frame so random flicker stays still
vanishing = []  # obstacles being cleared: [image, rect, frames left]
vanish_frames = 45
restart_round_button = None
hint_button = None
close_game_over = None
round_lost_box = False  # the Game Over box is showing
crown_continue_button = None  # crown achieved box (after the crown level)
crown_maps_button = None
maps_button = None
surge_button = None  # shown when the Burger King is set to manual surge
starfall_button = None  # shown when there is a tier 5 wizard

opts_play_again = False
opts_maps = False
opts_restart = False

alert_message = ""
alert_timer = 0

aiming = False  # touch screen: a finger is holding a tower over the map, placed when it lifts
aim_pos = None  # where that tower was last drawn
pressed_at = 0
# restart_timer = 20000

clean_cycle_needed = True

gmap = select_map()
options_button = nav.draw_options_cog(window)

def select_tower_type(tower_types):
    for i in range(len(tower_types)):
        if tower_option_rects[i].collidepoint(mouse_pos):
            return i
    return None

def update_inset_totems(inset_window):
    my_totem = None
    tower = inset_window['tower']
    inset_window['totem'] = None
    if tower.__class__.name != "Totem":
        for totem in game.totems:
            if totem.tower_in_range(tower):
                if my_totem is None or totem.level > my_totem.level:
                    my_totem = totem
        inset_window['totem'] = my_totem

def manual_surge_burger():
    """The tier 5 Burger set to manual surge, if there is one (only one tier 5 of each allowed)."""
    return next((t for t in game.towers if isinstance(t, Burger) and t.level >= 5 and t.surge_mode == "manual"), None)

def starcaller():
    """The tier 5 Wizard, if there is one (only one tier 5 of each allowed)."""
    return next((t for t in game.towers if isinstance(t, Wizard) and t.level >= 5), None)

def show_tower_info(inset_window):
    for tower in game.towers:
        if tower.is_clicked(mouse_pos):
            inset_window['active'] = True
            inset_window['tower'] = tower
            update_inset_totems(inset_window)
            # Move the clicked tower on top
            game.towers.remove(tower)
            game.towers.append(tower)
            return True
    return False

def draw_scene(surface):
    """Everything under the towers: the map, side panel and paths. Returns the tower buttons and the options button."""
    surface.fill(gmap.background_color)  # Clear screen
    gmap.paint_features(surface)

    # Cleared obstacles fade out while swelling slightly
    for image, rect, frames_left in vanishing:
        done = 1 - frames_left / vanish_frames
        size = (round(rect.width * (1 + 0.3 * done)), round(rect.height * (1 + 0.3 * done)))
        faded = pygame.transform.smoothscale(image, size)
        faded.set_alpha(round(255 * frames_left / vanish_frames))
        surface.blit(faded, faded.get_rect(center=rect.center))

    buttons = nav.draw_side_panel(surface, side_panel_rect, game.current_tower_type), nav.draw_options_cog(surface)

    # Draw the paths - try drawing before towers how does it look
    surface.set_clip(pygame.Rect(0, 0, side_panel_rect.x, window_size[1]))  # path ends stay off the side panel
    for path in (paths if not gmap.round_joints else []):
        for i in range(len(path) - 1):
            pygame.draw.line(surface, (path_color), path[i], path[i+1], path_thickness)
    if gmap.round_joints:  # curved paths: circles packed along the path give an even width with no notches
        for point in gmap.round_path_points():
            pygame.draw.circle(surface, path_color, point, path_thickness / 2)
    surface.set_clip(None)
    gmap.paint_over_path(surface)
    return buttons

scene_picture = None  # draw_scene's picture, kept while nothing in it changes
scene_shows = None  # what it was drawn from
scene_buttons = None

def blit_scene(surface):
    """draw_scene, reusing the last picture if it would look the same"""
    global scene_picture, scene_shows, scene_buttons
    shows = (gmap, game.level_num, gmap.background_color, game.current_tower_type,
             [list(path) for path in paths], [(rem, dict(vars(rem))) for rem in gmap.get_removables()])
    if shows != scene_shows:
        if scene_picture is None:
            scene_picture = pygame.Surface(window_size).convert()
        scene_buttons = draw_scene(scene_picture)
        scene_shows = shows
    surface.blit(scene_picture, (0, 0))
    return scene_buttons

pacer = touch.Pacer()
unseen = pygame.Surface((1, 1)).convert()

def place_tower(pos):
    """Put down the chosen tower, or say why not"""
    global alert_message, alert_timer
    if place.is_valid_position(game.current_tower_type, pos, paths, game.towers, options_button, gmap):
        if game.player_money >= game.current_tower_type.price:
            newtower = game.current_tower_type(position=pos)
            game.towers.append(newtower)
            if isinstance(newtower, Totem):
                game.totems.append(newtower)
            sounds.play('place')
            game.player_money -= game.current_tower_type.price
            game.current_tower_type = None  # This deselects tower when put down (could be option)
        else:
            alert_message = "Not enough money!"
            alert_timer = 120  # Display message for 2 seconds (assuming 60 FPS)
    else:
        alert_message = "Cant place here"
        alert_timer = 120  # Display message for 2 seconds (assuming 60 FPS)

game.set_money_per_hit()

# Game loop
while game.running:

    paths = gmap.paths
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game.running = False
        elif event.type == pygame.APP_WILLENTERBACKGROUND:  # switched to another app
            paused = game.active
            aiming = False
        elif touch.on and touch.is_back(event):
            game.current_tower_type = None
            game.inset_window['active'] = False
        elif event.type == pygame.MOUSEBUTTONUP and aiming:
            aiming = False
            if game.current_tower_type is not None and event.pos[0] < side_panel_rect.x:
                place_tower(aim_pos or touch.aim(event.pos, pressed_at))
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos if touch.on else pygame.mouse.get_pos()
            aiming = False
            aim_pos = None
            pressed_at = pygame.time.get_ticks()

            # Crown achieved box: only its buttons respond while it is showing
            if game.crown_popup:
                if crown_continue_button and crown_continue_button.collidepoint(mouse_pos):
                    game.crown_popup = False
                elif crown_maps_button and crown_maps_button.collidepoint(mouse_pos):
                    game.crown_popup = False
                    game, _ = reset_game()
                    projectiles = []
                    gmap = select_map()
                continue

            # For helping make maps - comment out when done
            if print_pos:
                print(mouse_pos)

            if options_button.collidepoint(mouse_pos):
                #nav.draw_options_window(pygame.display, window, options_button)
                opts_play_again, opts_maps, opts_restart = nav.draw_options_window(pygame.display, window, options_button, game)
                # prevents restart round from working
                # continue  # stops you accidently placing tower on cog and dont need to send it to is_valid_position

            if surge_button and surge_button.collidepoint(mouse_pos):
                burger = manual_surge_burger()
                if game.active and not paused and burger is not None and burger.surge_ready():
                    burger.start_surge()
                continue

            if starfall_button and starfall_button.collidepoint(mouse_pos):
                wizard = starcaller()
                if game.active and not paused and wizard is not None and wizard.starfall_ready():
                    wizard.start_starfall()
                continue

            bag = gmap.money_bag_at(mouse_pos)
            if bag and not game.game_over:
                game.player_money += bag.value
                game.total_money += bag.value
                gmap.get_removables().remove(bag)
                sounds.play('sell')
                amount = sys_font(None, 36).render(f"+${bag.value}", True, (255, 226, 110))
                vanishing.append([amount, amount.get_rect(center=bag.rect.center), vanish_frames])
                continue

            gmap.background_mod(mouse_pos, window)

            #if game.game_over or restart_testing:
            if opts_restart or restart_round_button and nav.is_click_inside_rect(mouse_pos, restart_round_button):
                game.restart_round(lev, gmap)
                game.reset_level(gmap, pygame.display, window)
                projectiles = []
                opts_restart = False
                continue  # so the click does not also select a tower under the button

            if close_game_over and  nav.is_click_inside_rect(mouse_pos, close_game_over):
                close_game_over = None
                game.displayed_game_over = True
            replay = opts_play_again or play_again_button and nav.is_click_inside_rect(mouse_pos, play_again_button)
            if replay and not opts_play_again and restart_round_button:  # the round could still be restarted
                replay = nav.are_you_sure(pygame.display, window, "This restarts from level 1")
            if replay:
                game, gmap = reset_game(gmap=gmap)
                projectiles = []
                opts_play_again = False
            if opts_maps or maps_button and nav.is_click_inside_rect(mouse_pos, maps_button):
                game, _ = reset_game()
                projectiles = []
                gmap = select_map()
                opts_maps = False
                continue
            elif round_lost_box:
                continue  # only the box's buttons respond while it is showing
            else:
                # Play button starts the level, then pauses and resumes it
                if start_level_button and nav.is_click_inside_rect(mouse_pos, start_level_button):
                    if game.active:
                        paused = not paused
                    else:
                        game.active = True
                        paused = False
                    continue
                if not game.active:
                    if hint_button and nav.is_click_inside_rect(mouse_pos, hint_button):
                        hint_button = None
                        game.shown_hint = True
                        continue
                # Is cross clicked to deselect a tower
                if tower_option_rects[-1].collidepoint(mouse_pos):
                    game.current_tower_type = None
                    continue

                # Select a tower
                new_type = select_tower_type(tower_types)
                if new_type is not None:
                    game.current_tower_type = tower_types[new_type]
                    aiming = touch.on  # can be dragged straight onto the map
                    continue

            if game.current_tower_type is None:
                clicked_nav = False
                # Process clicks in the info window
                if game.inset_window['active']:
                    # should use object for inset window parameters
                    game.player_money, alert_message, alert_timer, clicked_nav = nav.process_inset_window(
                        mouse_pos, game.towers, game.totems, game.inset_window, upgrade_button, sell_button, target_button, game.player_money,
                        alert_message, alert_timer, game.game_over, game.level_num, tier5_unlocked(account, gmap)
                    )
                else:
                    removables = gmap.get_removables()
                    if removables:  #unnecessary
                        for rem in removables:
                            if rem.available and rem.rect.collidepoint(mouse_pos):
                                name = removable_names.get(rem.img, "obstacle")
                                if nav.remove_window(pygame.display, window, name, img_dict[rem.img], rem.price, game.player_money, rem.verb, rem.button):
                                    game.player_money -= rem.price
                                    gmap.remove(rem, pygame.display, window)
                                    if rem.fades:
                                        vanishing.append([img_dict[rem.img], pygame.Rect(rem.loc), vanish_frames])
                                break

                # If user clicked on tower - open the info (inset) window
                if not clicked_nav:
                    if show_tower_info(game.inset_window):
                        # card on the other side from the tower, so it doesn't hide its range
                        if game.inset_window['tower'].position[0] < (window_size[0] - side_panel_width) / 2:
                            game.inset_window['x'] = game.inset_window['xr']
                        else:
                            game.inset_window['x'] = game.inset_window['xl']
                        upgrade_button, sell_button, target_button = nav.draw_inset_window(window, game.inset_window, game.player_money, game.level_num, tier5_unlocked(account, gmap), game.towers, gmap.barriers())

            # Place a tower
            elif touch.on:
                aiming = True  # placed when the finger lifts
            else:
                place_tower(mouse_pos)

    # prevent flash of level when close from map screen
    if not game.running:
        break

    if not game.active:
        paused = False

    if game.game_over:
        pygame.display.flip()  # Update the full display Surface to the screen
        # restart_timer -= 1
        # if restart_timer <=0:
            # game.running = False
        game.active = False

    # Work this out every time then okay with buying selling etc...
    for tower in game.towers:
        tower.speed_mod = 1
        tower.range_mod = 1
        tower.see_ghosts = tower.ghostsight  # set to natural ghostsight for character at level

    # Each tower is boosted by the highest level totem in range (boosts do not stack)
    for tower in game.towers:
        best_totem = None
        for totem in game.totems:
            if totem.tower_in_range(tower) and (best_totem is None or totem.level > best_totem.level):
                best_totem = totem
        if best_totem is not None:
            best_totem.boost(tower)

    stepping = game.active and not paused  # advance the round this frame
    Tower.animating = stepping or not game.active  # between rounds, idle animations still run
    if paused:
        if paused_random_state is None:
            paused_random_state = random.getstate()
        random.setstate(paused_random_state)
    else:
        paused_random_state = None
    if stepping:
        # Spawn a new enemy at intervals if the max number has not been reached
        if not game.level.done():
            game.enemy_spawn_timer += 1
            if game.enemy_spawn_timer >= game.level.interval():

                #path = paths[0]
                path = paths[game.path_id]
                game.level.spawn_enemy(game.enemies, path)  # Type will be determined also by level
                game.enemy_spawn_timer = 0
                game.level.update()

                # Distribute enemies evenly over paths

                if len(paths) > 1 and not gmap.alternate_paths:
                    if game.path_id == len(paths) - 1:
                        game.path_id = 0
                    else:
                        game.path_id += 1

        # Update positions of all enemies
        for enemy in game.enemies:
            enemy.move()

            # Check if the enemy has reached the end of the path (should stop the double use of reached_end !)
            if enemy.reached_end:
                game.lives -= enemy.value  # Decrease the lives
            else:
                hits = 0
                if enemy.toxic_glued:
                    hits += enemy.toxic_damage()
                if enemy.smother_timer > 0 and not enemy.reached_end:
                    hits += enemy.smother_damage()
                game.process_hits(hits)
                if enemy.health <= 0 and enemy.spawn_on_die:
                    enemy.spawn_func(game.enemies)

        # May not need both conditions as reached_end is set to True when killed
        game.enemies = [enemy for enemy in game.enemies if enemy.health > 0 and not enemy.reached_end]

        # Single reorder to keep targeting first: the enemy with least distance left is first
        game.enemies.sort(key=lambda enemy: enemy.distance_left())

        # Check win condition
        if not game.enemies and game.lives > 0 and game.level.done():
            if clean_cycle_needed == False:
                game.level_complete(pygame.display, window, window_size, lev, gmap, init_last_round_restarts, account)
                clean_cycle_needed = True
            else:
                for tower in game.towers:
                    tower.target = None
                projectiles = []
                clean_cycle_needed = False

        if game.lives <= 0:
            game.game_over = True
            game.active = False  # stop now, so towers do not update (and e.g. re-surge) for the rest of this frame
            game.current_tower_type = None
            game.failed_map(gmap, account)

            for tower in game.towers:
                tower.target = None
                tower.new_round()  # clear round effects such as the Burger King surge

            projectiles = []
            clean_cycle_needed = False

        # Remove enemies that have reached the end of the path
        game.enemies = [enemy for enemy in game.enemies if not enemy.reached_end]


    # Render game state ------------------------------------------------------
    # On a touch screen, drawing is skipped for some frames when the game falls behind. What is drawn then goes
    # to a tiny surface that is never shown, so everything that changes as it is drawn carries on as normal.
    showing = not touch.on or pacer.show(can_skip=stepping)
    canvas = window if showing else unseen
    if not showing:
        pass
    elif touch.on and not vanishing:
        tower_option_rects, options_button = blit_scene(window)
    else:
        tower_option_rects, options_button = draw_scene(window)
    for item in vanishing:
        item[2] -= 1
    vanishing[:] = [item for item in vanishing if item[2] > 0]

    if alert_timer > 0:
        alert_text = sys_font(None, 36).render(alert_message, True, (255, 0, 0))  # Red color
        canvas.blit(alert_text, (350, 10))
        alert_timer -= 1

    for tower in game.towers:
        if stepping and game.active:
            hits, spawn_proj = tower.update(game.enemies, gmap)
            if spawn_proj:
                projectile = tower.get_projectile()
                projectiles.append(projectile)
            tower.draw(canvas, game.enemies, game.active)
            if hits >= 0:
                game.process_hits(hits)
        else:
            tower.draw(canvas, game.enemies, game.active)
        tower.highlight = False

    if stepping and game.active:
        # projecitles will be game.projecitles of course
        for projectile in projectiles:
            # not spawning from projectiles right now - could be used for richochet/cluster bombs...
            hits, _ = projectile.update(game.enemies, gmap, canvas)
            game.process_hits(hits)

    if stepping and game.active:
        for enemy in game.enemies:
            if enemy.health <= 0 and enemy.spawn_on_die:
                #enemy.spawn_func(path, game.enemies)  # to do with multiple path -
                enemy.spawn_func(game.enemies)  # to do with multiple path -

        # careful of thse between tower.update and animate - could be why sometimes dont see attack
        # SH TODO  bring attack and animate together.
        # Remove dead enemies - and reached_end check for enemies spawned - who moved in spawn_func

        game.enemies = [enemy for enemy in game.enemies if enemy.health > 0 and not enemy.reached_end]

    font = sys_font(None, 36)

    if game.lives_highlight > 0:
        lives_text = font.render(f"Lives: {game.lives}", True, (0, 255, 0))
        game.lives_highlight -= 1
    else:
        lives_text = font.render(f"Lives: {game.lives}", True, gmap.font_color)

    canvas.blit(lives_text, (10, 10))

    # In your game loop, within the rendering section
    font = sys_font(None, 36)
    money_text = font.render(f"Money: ${int(game.player_money)}", True, gmap.font_color)
    canvas.blit(money_text, (10, 50))  # Adjust position as needed

    font = sys_font(None, 36)
    lives_text = font.render(f"Level: {game.level_num}", True, gmap.font_color)
    canvas.blit(lives_text, (200, 10))

    # Draw enemies
    for enemy in game.enemies:
        enemy.draw(canvas)

    if game.active: # see if this condition prevents lurking projectiles
        for projectile in projectiles:
            projectile.draw(canvas) # testing


    # Draw tower attacks
    # TODO remind me why this section is separate from above where finds target - though this is just animation
    # I check enemy is not reached_end inside for each tower targetting (prevents multiple tower targeting)
    # one thing is - drawing after enemies - so goes on top
    keep_animate = False
    if keep_animate or game.active:
        for tower in game.towers:
            if tower.viz_persist:
                tower.show_viz_persist(canvas)
            if tower.is_attacking and tower.target:
                tower.attack_animate(canvas)
        for projectile in projectiles:
            projectile.attack_animate(canvas)
    canvas.set_clip(pygame.Rect(0, 0, side_panel_rect.x, window_size[1]))  # effects stay off the side panel
    for tower in game.towers:
        tower.draw_over_enemies(canvas)
    canvas.set_clip(None)

    projectiles = [p for p in projectiles if p.active]


    if game.current_tower_type is not None and showing and (aiming or not touch.on):
        mouse_x, mouse_y = pygame.mouse.get_pos()
        if touch.on:
            aim_pos = mouse_x, mouse_y = touch.aim((mouse_x, mouse_y), pressed_at)

        use_ghost_image = True
        if use_ghost_image:
            # This line ensures image has alpha channel (some do, some dont)
            try:
                current_tower_type_mod = game.current_tower_type.in_game_image.convert_alpha()
            except AttributeError:
                current_tower_type_mod = game.current_tower_type.image.convert_alpha()
            ghost_tower_image = place.create_ghost_image(current_tower_type_mod, alpha=128)
        else:
            ghost_tower_image = game.current_tower_type.image

        # Show ghost image if not in side panel (-10 just for aesthetic reasons)
        if mouse_x < (window_size[0] - side_panel_width - 10):
            ghost_tower_rect = ghost_tower_image.get_rect(center=(mouse_x, mouse_y))
            canvas.blit(ghost_tower_image, ghost_tower_rect.topleft)

            range_color = (255,0,0)
            if place.is_valid_position(game.current_tower_type, (mouse_x, mouse_y), paths, game.towers, options_button, gmap):
                if game.player_money >= game.current_tower_type.price:
                    range_color = (0,255,0)
                else:
                    range_color = (255, 165, 0)  # orange

            #pygame.draw.circle(canvas, range_color, (mouse_x, mouse_y), game.current_tower_type.range, 1)  # Range

            show_range = game.current_tower_type.range
            if game.current_tower_type.name == "Totem":
                for tower in game.towers:
                    if in_range(game.current_tower_type.range, mouse_x, mouse_y, tower):
                        if tower.__class__.name != "Totem":  # dont highlight totem here
                            tower.highlight = True
            else:
                # Make totems glow gives more info - but little pic might be nice!
                # also if adjust range need most powerful totem
                my_totem = None
                # if totem adjusts tower ranges - need to show here - maybe draw range line
                # down here rather than above
                for totem in game.totems:
                    totem.highlight = False
                    if in_range2(totem.range, mouse_x, mouse_y, totem):
                        totem.highlight = True
                        if my_totem is None or totem.level > my_totem.level:
                            #print('in range')
                            my_totem = totem
                            show_range = (game.current_tower_type.range * totem.range_boost)

            draw_sight(canvas, (mouse_x, mouse_y), show_range, gmap.barriers(), range_color)
            pygame.draw.circle(canvas, range_color, (mouse_x, mouse_y), show_range, 1)


    if not game.active and not game.shown_hint:
        hint_button = hints.generate_hint(canvas, game.level_num, game.inset_window)

    if game.inset_window['active']:
        update_inset_totems(game.inset_window)
    inset_buttons = None
    if showing:
        inset_buttons = nav.draw_inset_window(window, game.inset_window, game.player_money, game.level_num, tier5_unlocked(account, gmap), game.towers, gmap.barriers())
    if inset_buttons is not None:
        # Keep click areas current (e.g. an option line appears after an upgrade)
        upgrade_button, sell_button, target_button = inset_buttons

    # Manual surge button (only during a round, so it does not clash with the hint box)
    burger = manual_surge_burger()
    surge_button = nav.draw_surge_button(canvas, burger, game.inset_window) if burger is not None and game.active else None
    wizard = starcaller()
    starfall_button = nav.draw_starfall_button(canvas, wizard, game.inset_window, slot=1 if surge_button else 0) if wizard is not None and game.active else None

    if game.crown_popup:
        crown_continue_button, crown_maps_button = nav.draw_crown_window(canvas, game.aced)

    if game.game_over:  # Game over condition
        font = sys_font(None, 72)

        round_lost_box = not game.map_complete and not game.displayed_game_over
        if game.map_complete and not game.displayed_game_over:
            close_game_over = nav.draw_map_complete_window(canvas, game.aced, game.extended_complete)
        elif not game.map_complete and not round_lost_box:
            game_over_text = font.render("Game Over", True, (255, 0, 0))
            text_rect = game_over_text.get_rect(center=((window_size[0] - 100) / 2, window_size[1] / 2 - 50))
            canvas.blit(game_over_text, text_rect)

        # TODO Buttons are not none after start - even if not drawn
        # click only looked for if game_over - you could reset button to None at that point!
        if round_lost_box:
            restart_round_button, play_again_button, maps_button, close_game_over = nav.draw_round_lost_window(canvas, game)
        else:
            # Side panel buttons, once the box is closed
            play_again_button, maps_button = nav.play_button(canvas, window_size)
            restart_round_button = None
            if not game.map_complete:
                restart_round_button = nav.draw_restart_button(canvas, game, (text_rect.centerx, text_rect.bottom + 35))
        start_level_button = None
    else:
        round_lost_box = False
        close_game_over = None
        play_again_button = None
        maps_button = None
        restart_round_button = None
        start_level_button = nav.start_level_button(canvas, window_size, game.active and not paused)

    if showing:
        pygame.display.flip()  # Update the full display Surface to the screen
    if touch.on:
        pacer.wait(nav.frames_per_second)
    else:
        clock.tick(nav.frames_per_second)  # Maintain 60 frames per second

# Pause for a few seconds to display the game over message
#pygame.time.wait(200)

pygame.quit()
