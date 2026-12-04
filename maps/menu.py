import time
from functools import lru_cache, partial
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

highlight_color = (214, 158, 46)  # border color while the mouse is over a map or button


def menu_border(surface, rect, width):
    """Black border, highlighted while the mouse is over rect. Draw before what goes inside it."""
    nav.draw_border(surface, *rect, width, highlight_color if nav.is_hovered(rect) else (0, 0, 0))


def menu_button(surface, text, pos, size, *args):
    """Button with a border that highlights"""
    rect = nav.draw_button(surface, text, pos, size, *args)
    inside = surface.subsurface(rect).copy()
    menu_border(surface, rect, 3)
    surface.blit(inside, rect)
    return rect


def menu_icon(surface, image, center):
    """Clickable picture that grows a little while the mouse is over it"""
    rect = image.get_rect(center=center)
    if nav.is_hovered(rect):
        image = pygame.transform.rotozoom(image, 0, 1.07)
    surface.blit(image, image.get_rect(center=center))
    return rect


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
        level_surface = render_level_to_surface(gmap, (700, 600))  # map size without side window
        thumbnail = create_thumbnail(level_surface, (width, height))
        map_image_rect = thumbnail.get_rect(topleft=(x,y))
        menu_border(surface, map_image_rect, 3 if nav.is_hovered(map_image_rect) else 2)
        surface.blit(thumbnail, (x,y))

        maptxt = gmap.name.upper() + " (" + difficulty[gmap.difficulty] + ")"
        map_name_text = font.render(maptxt, True, font_color)  # Black text
        map_name_rect = map_name_text.get_rect(topleft=(x, y+127))  # leaves room for the border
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


def menu_colors(dark_mode):
    """Background and font colors"""
    if dark_mode:
        return (54, 69, 79), (250, 249, 246)
    return (245, 245, 220), (0, 0, 0)


@lru_cache
def more_sign():
    """Wooden sign that opens the More screen"""
    k = 4  # drawn large, then shrunk to smooth the edges
    img = pygame.Surface((100*k, 90*k), pygame.SRCALPHA)
    black, post, wood, grain = (0, 0, 0), (120, 72, 32), (196, 132, 68), (160, 102, 48)

    def scaled(points):
        return [(x*k, y*k) for x, y in points]

    pygame.draw.rect(img, black, (43*k, 4*k, 14*k, 82*k), border_radius=3*k)
    pygame.draw.rect(img, post, (46*k, 7*k, 8*k, 76*k), border_radius=2*k)

    # Grass at the foot of the post
    for x, lean in ((35, -5), (42, -2), (49, 1), (56, 3), (63, 6)):
        pygame.draw.polygon(img, black, scaled([(x-5, 88), (x+lean, 68), (x+7, 88)]))
    for x, lean in ((35, -5), (42, -2), (49, 1), (56, 3), (63, 6)):
        pygame.draw.polygon(img, (60, 200, 70), scaled([(x-2, 86), (x+lean, 74), (x+4, 86)]))

    # Plank, slightly crooked
    plank = pygame.Surface(img.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(plank, black, (8*k, 12*k, 84*k, 40*k), border_radius=5*k)
    pygame.draw.rect(plank, wood, (11*k, 15*k, 78*k, 34*k), border_radius=3*k)
    pygame.draw.line(plank, grain, (18*k, 20*k), (62*k, 20*k), k)
    pygame.draw.line(plank, grain, (36*k, 45*k), (82*k, 45*k), k)
    text = sys_font(None, 27*k).render("More", True, black)
    plank.blit(text, text.get_rect(center=(50*k, 33*k)))
    plank = pygame.transform.rotozoom(plank, 4, 1)
    img.blit(plank, plank.get_rect(center=img.get_rect().center))
    return pygame.transform.smoothscale(img, (100, 90))


def more_window(display, surface, window_size, account):
    """Screen of extra options. Returns the name of the one chosen, or None to go back."""
    options = ["Map Maker"]
    background_color, font_color = menu_colors(account.dark_mode)
    title = sys_font('Arial', 24, bold=True).render("More", True, font_color)
    x = window_size[0]//2 - 100
    while True:
        surface.fill(background_color)
        surface.blit(title, title.get_rect(center=(window_size[0]//2, 20)))
        rects = [menu_button(surface, name, (x, 80 + i*80), (200, 60)) for i, name in enumerate(options)]
        back_rect = menu_button(surface, "Back", (x, window_size[1] - 100), (200, 60), (90, 90, 110))
        display.flip()
        time.sleep(0.02)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.event.post(event)  # the map menu closes the game
                return None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_rect.collidepoint(event.pos):
                    return None
                for name, rect in zip(options, rects):
                    if rect.collidepoint(event.pos):
                        return name


def draw_map_window(display, surface, window_size, account=None, page=1):

    # For backward compatibility (should I still support no account)
    if hasattr(account, "dark_mode"):
        dark_mode = account.dark_mode
    else:
        dark_mode = False  # default should be False
        account.dark_mode = dark_mode
        account.save()

    background_color, font_color = menu_colors(dark_mode)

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

    # Draw new/load profile buttons
    x = window_width//3 - 100
    y = window_height - 100
    load_account_rect = menu_button(surface, "Load Profile", (x, y), (200, 60))
    x = window_width*2//3 - 100
    new_account_rect = menu_button(surface, "New Profile", (x, y), (200, 60))

    more_rect = menu_icon(surface, more_sign(), (100, window_height-70))

    rarrow_rect = None
    if nmaps > maps_per_page and (periodic_arrows or npages > page):
        rarrow_rect = menu_icon(surface, right_img, (window_width-70, window_height//2-60))

    larrow_rect = None
    if nmaps > maps_per_page and (periodic_arrows or page > 1):
        larrow_rect = menu_icon(surface, left_img, (50, window_height//2-60))

    if dark_mode:
        ldmode_image = lightmode_img
    else:
        ldmode_image = darkmode_img

    ldmode_rect = menu_icon(surface, ldmode_image, (window_width-70, window_height-70))

    display.flip()
    return map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, load_account_rect, new_account_rect, more_rect


def map_window(display, surface, window_size, account=None):

    page = 1
    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, load_account_rect, new_account_rect, more_rect = draw_map_window(display, surface, window_size, account, page)

    # loop to detect clicks
    noclicks = True
    map_id = None
    last_hovered = []
    while noclicks:
        time.sleep(0.02)  # Reduce idle CPU usage

        # Redraw when the mouse moves on or off something, to update the highlight
        clickable = map_rects + [larrow_rect, rarrow_rect, ldmode_rect, load_account_rect, new_account_rect, more_rect]
        hovered = [rect for rect in clickable if nav.is_hovered(rect)]
        if hovered != last_hovered:
            last_hovered = hovered
            map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _, _ = draw_map_window(display, surface, window_size, account, page)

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


                if more_rect.collidepoint(mouse_pos) or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3):
                    # Map maker: a new map from the More screen, or right-click a custom map to edit it
                    data = None
                    if more_rect.collidepoint(mouse_pos):
                        if more_window(display, surface, window_size, account) != "Map Maker":
                            map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _, _ = draw_map_window(display, surface, window_size, account, page)
                            continue
                    else:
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
