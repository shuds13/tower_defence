import time
from functools import partial
import pygame
import navigation as nav
from assets import load_image, sys_font
from accounts import new_profile, profile_menu
from .custom import CustomMap, load_custom_maps
from .editor import map_maker
from .base import darkmode_img, lightmode_img
from . import difficulty, map_classes  # set in __init__ before this module is imported


crown_img = load_image('images/crown.png')
crown_img = pygame.transform.scale(crown_img, (50, 50))
crownace_img = load_image('images/crown_ace.png')
crownace_img = pygame.transform.scale(crownace_img, (50, 50))
crown_extended_img = pygame.transform.scale(load_image('images/crown_extended.png'), (40, 40))  # placeholder art
save_img = load_image('images/save.png')
save_img = pygame.transform.scale(save_img, (40, 40))
right_img = load_image('images/right_chevron.png')
right_img = pygame.transform.scale(right_img, (60, 60))
left_img =  pygame.transform.flip(right_img, True, False)


maps_per_page = 6


periodic_arrows = True


def render_level_to_surface(gmap, size):
    # Create a new surface
    level_surface = pygame.Surface(size)
    level_surface.fill(gmap.background_color)
    gmap.paint_features(level_surface)

    # Draw the background
    #level_surface.blit(background_image, (0, 0))

    # Draw the path
    for path in gmap.paths:
        for i in range(len(path) - 1):
            # Increased thickness from 5 to 10, looks better in thumbnails
            pygame.draw.line(level_surface, gmap.path_color, path[i], path[i + 1], 10)

    return level_surface


def create_thumbnail(level_surface, thumbnail_size):
    return pygame.transform.scale(level_surface, thumbnail_size)


def options_window(display, surface, window_size):
    pygame.draw.rect(surface, (245, 245, 220), (0, 0, window_size[0], window_size[1]))  # alt color


def display_maps_page(display, surface, account, maps_page, width, height, font_color):

    start_x = 120
    start_y = 80
    col_size = 2
    x_offset = width+60
    y_offset = 200
    x = start_x
    y = start_y

    map_rects = []
    maps = []
    gmap = None

    font = sys_font(None, 24)

    for count, map_class in enumerate(maps_page):
        gmap = map_class()

        # Construct thumbnails
        # first cos not really border - solid
        # (but shouldn't matter - yet dont look right to me when black (dark mode - white looks fine)
        #nav.draw_border(surface, x, y, width, height, 4, font_color)

        level_surface = render_level_to_surface(gmap, (700, 600))  # map size without side window
        thumbnail = create_thumbnail(level_surface, (width, height))
        surface.blit(thumbnail, (x,y))
        map_image_rect = thumbnail.get_rect(topleft=(x,y))

        maptxt = gmap.name.upper() + " (" + difficulty[gmap.difficulty] + ")"
        map_name_text = font.render(maptxt, True, font_color)  # Black text
        map_name_rect = map_name_text.get_rect(topleft=(x, y+122))
        #map_name_rect = map_name_text.get_rect(topleft=(x, y+125))  # if border make y bigger
        surface.blit(map_name_text, map_name_rect.topleft)

        # This is the class
        if account is not None:
            pygame.display.set_caption("Menu selection (Profile: " + account.name + ")")
            if account.has_crown(gmap):
                if account.has_ace(gmap):
                    crown = crownace_img
                else:
                    crown = crown_img
                #crown_rect = crown.get_rect(topleft=(x, y+70))  # Appears over bottom left of map
                crown_rect = crown.get_rect(center=(x+width//2, y))
                surface.blit(crown, crown_rect.topleft)
                if account.has_extended_crown(gmap):
                    # Second crown, beside the first
                    ext_rect = crown_extended_img.get_rect(center=(x+width//2 + 40, y))
                    surface.blit(crown_extended_img, ext_rect.topleft)

            if gmap.name in account.maps_in_progress:
                save_rect = save_img.get_rect(center=(x, y+60))
                surface.blit(save_img, save_rect.topleft)
        else:
            pygame.display.set_caption("Menu selection")

        y+=y_offset
        map_rects.append(map_image_rect)
        maps.append(gmap)
        if (count+1) % col_size == 0:
            y = start_y
            x += x_offset

    return map_rects, maps


def menu_entries():
    """Everything shown in the map menu: the built-in maps, then custom maps (each makes its map when called)"""
    return list(map_classes) + [partial(CustomMap, data) for data in load_custom_maps()]


def get_nmaps_npages():
    nmaps = len(menu_entries())
    npages = nmaps // maps_per_page + (nmaps % maps_per_page > 0)
    return nmaps, npages


def draw_map_window(display, surface, window_size, account=None, page=1):

    # For backward compatibility (should I still support no account)
    if hasattr(account, "dark_mode"):
        dark_mode = account.dark_mode
    else:
        dark_mode = False  # default should be False
        account.dark_mode = dark_mode
        account.save()

    # light mode
    if dark_mode:
        background_color = (54, 69, 79)
        font_color = (250, 249, 246)
    else:
        background_color =  (245, 245, 220)
        font_color = (0,0,0)

    pygame.draw.rect(surface, background_color, (0, 0, window_size[0], window_size[1]))
    window_width = window_size[0]
    window_height = window_size[1]

    font_title = sys_font('Arial', 24, bold=True)  # Choose a font and size
    map_menu_text = font_title.render("Choose a map", True, font_color)
    map_menu_rect = map_menu_text.get_rect(center=(window_width//2, 20))
    surface.blit(map_menu_text, map_menu_rect.topleft)

    #loop and call
    width = 180
    height = 120

    nmaps, npages = get_nmaps_npages()

    start_map = (page-1)*maps_per_page
    end_map = min(start_map+maps_per_page, nmaps)
    maps_page = menu_entries()[start_map:end_map]
    map_rects, maps = display_maps_page(display, surface, account, maps_page, width, height, font_color)

    # Draw new/load profile and map maker buttons
    y = window_height - 100
    load_account_rect = nav.draw_button(surface, "Load Profile", (60, y), (200, 60))
    new_account_rect = nav.draw_button(surface, "New Profile", (290, y), (200, 60))
    map_maker_rect = nav.draw_button(surface, "Map Maker", (520, y), (200, 60), (0, 140, 60))

    rarrow_rect = None
    if nmaps > maps_per_page and (periodic_arrows or npages > page):
        rarrow_rect = right_img.get_rect(center=(window_width-70, window_height//2-60))
        surface.blit(right_img, rarrow_rect.topleft)

    larrow_rect = None
    if nmaps > maps_per_page and (periodic_arrows or page > 1):
        larrow_rect = left_img.get_rect(center=(50, window_height//2-60))
        surface.blit(left_img, larrow_rect.topleft)

    if dark_mode:
        ldmode_image = lightmode_img
    else:
        ldmode_image = darkmode_img

    ldmode_rect = ldmode_image.get_rect(center=(window_width-70, window_height-70))
    surface.blit(ldmode_image, ldmode_rect.topleft)

    display.flip()
    return map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, load_account_rect, new_account_rect, map_maker_rect


def map_window(display, surface, window_size, account=None):

    page = 1
    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, load_account_rect, new_account_rect, map_maker_rect = draw_map_window(display, surface, window_size, account, page)

    # loop to detect clicks
    noclicks = True
    map_id = None
    while noclicks:
        time.sleep(0.1)  # Reduce idle CPU usage
        for event in pygame.event.get():
            eleft = False
            eright = False
            mouse_pos = None
            if event.type == pygame.QUIT:
                noclicks = False
                return None, None
            elif event.type == pygame.KEYDOWN:
                mouse_pos = None
                if event.key == pygame.K_LEFT:
                    eleft = True
                    mouse_pos = (0,0)  # no doubt a better way but too tired - its 2am
                if event.key == pygame.K_RIGHT:
                    eright = True
                    mouse_pos = (0,0)  # no doubt a better way but too tired - its 2am
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()

            if mouse_pos is not None or eleft or eright:

                if new_account_rect.collidepoint(mouse_pos):
                    new_account = new_profile(surface)
                    if new_account is not None:
                        account = new_account
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _, _ = draw_map_window(display, surface, window_size, account, page)

                if load_account_rect.collidepoint(mouse_pos):
                    new_account = profile_menu(surface)
                    if new_account is not None:
                        account = new_account
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _, _ = draw_map_window(display, surface, window_size, account, page)

                if ldmode_rect.collidepoint(mouse_pos):
                    account.dark_mode = not account.dark_mode
                    account.save()
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _, _ = draw_map_window(display, surface, window_size, account, page)

                if rarrow_rect and rarrow_rect.collidepoint(mouse_pos) or eright:
                    if periodic_arrows:
                        nmaps, npages = get_nmaps_npages()
                        page = page + 1 if page < npages else 1
                    else:
                        page += 1
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _, _ = draw_map_window(display, surface, window_size, account, page)

                if larrow_rect and larrow_rect.collidepoint(mouse_pos) or eleft:
                    if periodic_arrows:
                        nmaps, npages = get_nmaps_npages()
                        page = page - 1 if page > 1 else npages
                    else:
                        page -= 1
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _, _ = draw_map_window(display, surface, window_size, account, page)


                if map_maker_rect.collidepoint(mouse_pos) or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3):
                    # Map maker: a new map from the button, or right-click a custom map to edit it
                    data = None
                    if not map_maker_rect.collidepoint(mouse_pos):
                        map_id = process_click(map_rects, mouse_pos)
                        if map_id is None or not isinstance(maps[map_id], CustomMap):
                            continue
                        data = maps[map_id].data
                    taken = [cls().name for cls in map_classes] + [d["name"] for d in load_custom_maps()]
                    saved = map_maker(display, surface, window_size, data, taken)
                    if saved is not None and saved["name"] in [d["name"] for d in load_custom_maps()]:
                        # Show the page with the saved map
                        names = [d["name"] for d in load_custom_maps()]
                        page = (len(map_classes) + names.index(saved["name"])) // maps_per_page + 1
                    nmaps, npages = get_nmaps_npages()
                    page = min(page, npages)
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _, _ = draw_map_window(display, surface, window_size, account, page)
                    continue

                map_id = process_click(map_rects, mouse_pos)
                if map_id is not None:
                    noclicks = False
                    break
    gmap = maps[map_id]
    return gmap, account


def process_click(map_rects, mouse_pos):
    # Upgrade tower
    for i, map_rect in enumerate(map_rects):
        if map_rect.collidepoint(mouse_pos):
            return i
    return None


def map_select():
    draw_map_window()
