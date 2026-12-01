import copy
import math
import random
import pygame
from assets import load_image, sys_font
import navigation as nav
import time
import sounds
import spiral
from accounts import profile_menu, new_profile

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

lightmode_img = load_image('images/lightmode.png')
lightmode_img = pygame.transform.scale(lightmode_img, (50, 50))
darkmode_img = load_image('images/darkmode.png')
darkmode_img = pygame.transform.scale(darkmode_img, (50, 50))

#moon_img = load_image('images/moon.png')
#moon_img = pygame.transform.scale(moon_img, (50, 50))

house1_img = load_image('images/house1.png')
house1_img = pygame.transform.scale(house1_img, (160, 140))
house2_img = load_image('images/house2.png')
house2_img = pygame.transform.scale(house2_img, (160, 140))
house3_img = load_image('images/house3.png')
house3_img = pygame.transform.scale(house3_img, (160, 140))
tree_img = load_image('images/tree1.png')
tree1_img = pygame.transform.scale(tree_img, (70, 160))
bigtree_img = pygame.transform.scale(tree_img, (90, 180))
shorttree_img = pygame.transform.scale(tree_img, (90, 60))
shortwidetree_img = pygame.transform.scale(tree_img, (160, 60))
gianttree_img = pygame.transform.scale(tree_img, (130, 260))

explosion_img = load_image('images/explosion.png')

candle_img = load_image('images/candle.png')
candle_img = pygame.transform.scale(candle_img, (40, 80))
#eye_img = load_image('images/eye.png')
#eye_img = pygame.transform.scale(eye_img, (90, 90))

gravestone_img = load_image('images/gravestone.png')
gravestone_img = pygame.transform.scale(gravestone_img, (55, 88))

haunted_house_img = pygame.transform.smoothscale(load_image('images/haunted_house.png'), (140, 137))

# What each removable is called in the remove window
removable_names = {"bigtree_img": "tree", "shorttree_img": "tree", "shortwidetree_img": "trees", "gianttree_img": "giant tree",
                   "house1_img": "house", "house2_img": "house", "house3_img": "house", "candle_img": "candle",
                   "gravestone_img": "gravestone", "haunted_house_img": "haunted house"}

# Used in removables so does not store images
img_dict = {
    "bigtree_img": bigtree_img,
    "shorttree_img": shorttree_img,
    "shortwidetree_img": shortwidetree_img,
    "gianttree_img": gianttree_img,
    "house1_img": house1_img,
    "house2_img": house2_img,
    "house3_img": house3_img,
    "candle_img": candle_img,
    "gravestone_img": gravestone_img,
    "haunted_house_img": haunted_house_img,
    #"eye_img": eye_img,
    }

maps_per_page = 6
periodic_arrows = True

# May put this elsewhere
def get_bounding_box(polygon):
    min_x = min(polygon, key=lambda point: point[0])[0]
    min_y = min(polygon, key=lambda point: point[1])[1]
    max_x = max(polygon, key=lambda point: point[0])[0]
    max_y = max(polygon, key=lambda point: point[1])[1]

    return min_x, min_y, max_x, max_y

def is_point_inside_bounding_box(pos, bounding_box):
    x, y = pos
    min_x, min_y, max_x, max_y = bounding_box
    return min_x <= x <= max_x and min_y <= y <= max_y

def is_rect_in_box(center_x, center_y, rect_w, rect_h, bounding_box, wh=False):
    min_x, min_y, max_x, max_y = bounding_box
    if wh:  # The rectangle specified x,y,w,h instead of x,y,x,y
        max_x += min_x
        max_y += min_y
        bounding_box = (min_x, min_y, max_x, max_y)

    overlap = 15
    rect_w -= overlap
    rect_h -= overlap
    rect_x = center_x - rect_w / 2
    rect_y = center_y - rect_h / 2

    # Check if all corners of the rectangle are inside the bounding box
    # SH seems a bit overill dont need check rect_x < bb[2] - if checking ect_x + rect_w <= bb[2]
    return (bounding_box[0] <= rect_x <= bounding_box[2] and
            bounding_box[0] <= rect_x + rect_w <= bounding_box[2] and
            bounding_box[1] <= rect_y <= bounding_box[3] and
            bounding_box[1] <= rect_y + rect_h <= bounding_box[3])


def is_rect_out_box(center_x, center_y, rect_w, rect_h, bounding_box, wh=False):
    min_x, min_y, max_x, max_y = bounding_box
    if wh:  # The rectangle specified x,y,w,h instead of x,y,x,y
        max_x += min_x
        max_y += min_y
        bounding_box = (min_x, min_y, max_x, max_y)

    overlap = 10 #10
    rect_w -= overlap
    rect_h -= overlap
    rect_x = center_x - rect_w / 2
    rect_y = center_y - rect_h / 2

    # Check if all corners of the rectangle are inside the bounding box
    return ((bounding_box[2] <= rect_x or rect_x+rect_w <= bounding_box[0]) or
            (bounding_box[3] <= rect_y or rect_y+rect_h <= bounding_box[1]))


def in_shape(pos, polygon):
    bounding_box = get_bounding_box(polygon)
    #print(bounding_box)
    return is_point_inside_bounding_box(pos, bounding_box)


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
            if type(gmap) in account.maps_complete:
                if type(gmap) in account.maps_aced:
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


def get_nmaps_npages():
    nmaps = len(map_classes)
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
    maps_page = map_classes[start_map:end_map]
    map_rects, maps = display_maps_page(display, surface, account, maps_page, width, height, font_color)

    # Draw new/load profile buttons
    x = window_width//3 - 100
    y = window_height - 100
    load_account_rect = nav.draw_button(surface, "Load Profile", (x, y), (200, 60))
    x = window_width*2//3 - 100
    new_account_rect = nav.draw_button(surface, "New Profile", (x, y), (200, 60))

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
    return map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, load_account_rect, new_account_rect


def map_window(display, surface, window_size, account=None):

    page = 1
    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, load_account_rect, new_account_rect = draw_map_window(display, surface, window_size, account, page)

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
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _  = draw_map_window(display, surface, window_size, account, page)

                if load_account_rect.collidepoint(mouse_pos):
                    new_account = profile_menu(surface)
                    if new_account is not None:
                        account = new_account
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _  = draw_map_window(display, surface, window_size, account, page)

                if ldmode_rect.collidepoint(mouse_pos):
                    account.dark_mode = not account.dark_mode
                    account.save()
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _  = draw_map_window(display, surface, window_size, account, page)

                if rarrow_rect and rarrow_rect.collidepoint(mouse_pos) or eright:
                    if periodic_arrows:
                        nmaps, npages = get_nmaps_npages()
                        page = page + 1 if page < npages else 1
                    else:
                        page += 1
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect,  _, _  = draw_map_window(display, surface, window_size, account, page)

                if larrow_rect and larrow_rect.collidepoint(mouse_pos) or eleft:
                    if periodic_arrows:
                        nmaps, npages = get_nmaps_npages()
                        page = page - 1 if page > 1 else npages
                    else:
                        page -= 1
                    map_rects, maps, larrow_rect, rarrow_rect, ldmode_rect, _, _  = draw_map_window(display, surface, window_size, account, page)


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

class Map():
    round_joints = False  # draw a circle at each path point (smooths curves made of many short sections)

    def __init__(self):
        self.alternate_paths = False
        self.font_color = (255, 255, 255)
        self.darkpath = False  # True for dark paths - ninja uses a light shuriken

    def paint_features(self, window):
        pass

    def paint_over_path(self, window):
        """Drawn after the path, for markings on it (e.g. road lines)"""
        pass

    def round_path_points(self, spacing=3):
        """Points every few pixels along all paths, for drawing curved paths with circles (worked out once)."""
        if getattr(self, '_round_points', None) is None:
            points = []
            for path in self.paths:
                for (x1, y1), (x2, y2) in zip(path, path[1:]):
                    steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / spacing))
                    points.extend((x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps) for i in range(steps))
                points.append(path[-1])
            self._round_points = points
        return self._round_points

    def can_I_place(self, pos, w, h):
        return True

    def barriers(self):
        """A list of barriers"""
        return []

    def get_removables(self):
        """List of removable objects"""
        return []

    def set_removables(self, removables):
        pass

    def background_mod(self, pos, window):
        pass

    def remove(self, rem, display, window):
        sounds.play('fireball')
        # Need to find a good way to just remove prompt box before showing explosion.
        #sounds.play('pop')  # this is not right either - no better than place sound - need explosion sound
        #expl_img = pygame.transform.scale(explosion_img, (rem.loc[2], rem.loc[3]))
        #explosion_rect = expl_img.get_rect(topleft=(rem.loc[0], rem.loc[1]))
        #window.blit(expl_img, explosion_rect)
        #display.flip()
        #time.sleep(1)
        #pass

    # if a map changes at any point
    def map_update(self, lev, display=None, window=None, towers=None): #, newstart=False):
        pass


class PicnicPlace(Map):
    def __init__(self):
        super().__init__()
        self.name = "Picnic Place"
        self.difficulty = 1
        self.paths = [[(0, 400), (200, 100), (200, 400), (600, 400), (600, 200), (520, 200), (520, 600)]]
        self.background_color = (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (178, 190, 181)


class Staircase(Map):
    def __init__(self):
        super().__init__()
        self.name = "Staircase"
        self.difficulty = 2
        self.paths = [[(50, 100), (200, 100), (200, 300), (400, 300), (400, 500), (650, 500)]]
        self.background_color = (50, 25, 0)
        self.path_thickness = 15
        self.path_color = (0, 211, 211)


class Diamond(Map):
    def __init__(self):
        super().__init__()
        self.name = "Diamond"
        self.difficulty = 2
        #self.paths = [[(0, 100), (300, 250), (400, 250), (700, 100)]]
        self.background_color = (192, 64, 0) #(242, 140, 40) # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (244, 187, 68) # (201, 169, 166)

        path1 = [(100, 0), (360, 360), (600, 0)]
        path2 = [(100, 600), (360, 200), (600, 600)]
        self.paths = [path1, path2]


class Valley(Map):
    def __init__(self):
        super().__init__()
        self.name = "Valley"
        self.difficulty = 3
        #self.paths = [[(0, 100), (300, 250), (400, 250), (700, 100)]]
        self.background_color = (69, 75, 27) # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (96, 130, 182) # (178, 190, 181)

        path1 = [(0, 100), (300, 260), (400, 260), (700, 100)]
        path2 = [(0, 500), (300, 340), (400, 340), (700, 500)]
        self.paths = [path1, path2]

        #tmp for testing
        #self.alternate_paths = True


class Square(Map):
    def __init__(self):
        super().__init__()
        self.name = "Square"
        self.difficulty = 4
        self.background_color = (54, 69, 79) # (0, 71, 171)
        self.font_color = (255, 191, 0)
        self.path_thickness = 20
        self.path_color = (233, 220, 201) #(255, 255, 240) # (255,255,255) # (0, 163, 108)

        # The middle point makes no diff to map,
        # but makes diff when King's explode - blobs converge on next point.
        # Perhaps should have both middle points
        path1 = [(250, 0), (250, 400), (250, 600)]
        path2 = [(450, 0), (450, 400), (450, 600)]
        path3 = [(0, 200), (450, 200), (700, 200)]
        path4 = [(0, 400), (450, 400), (700, 400)]
        self.paths = [path1, path2, path3, path4]


class Spiral(Map):
    def __init__(self):
        super().__init__()
        self.name = "Spiral"
        self.difficulty = 1
        self.background_color = (0, 71, 171)
        self.path_thickness = 20
        self.path_color = (0, 163, 108)
        self.paths = [spiral.spiral_path]

#coe to think of it what happened to that other map I made - I know it wasn't planned to be permanent but hey...

# Initial paths dont look as good as could but actually is quite a good maps from strategic viewpoint.
class Vase(Map):
    def __init__(self):
        super().__init__()
        self.name = "Rubin's Vase"
        self.difficulty = 4
        #self.paths = [[(0, 100), (300, 250), (400, 250), (700, 100)]]
        self.background_color =  (48, 25, 52) # (40, 40, 43) # (69, 75, 27)
        self.path_thickness = 20
        self.path_color = (100, 149, 237) # (25, 25, 112) # (96, 130, 182)

        # Path for the left face
        left_path = [
            (50, 0), (180, 70), (200, 200), (170, 230), (300, 350),
            (200, 360), (200,400), (160, 420), (200, 430), (200, 500), (50, 600)
        ]

        # Path for the right face
        right_path = [
            (650, 0), (520, 70), (500, 200), (530, 230), (400, 350),
            (500, 360), (500,400), (540, 420), (500, 430), (500, 500), (650, 600)
        ]
        self.paths = [left_path, right_path]


# Map for testing
class Eagle(Map):
    def __init__(self):
        super().__init__()
        self.name = "Eagle"
        self.difficulty = 1
        self.paths = [[(50, 100), (100, 100), (500, 300), (300, 300), (200, 450), (650, 500)]]
        self.background_color = (50, 25, 0)
        self.path_thickness = 15
        self.path_color = (0, 211, 211)



class Pentagram(Map):
    def __init__(self):
        super().__init__()
        self.name = "Pentagram"
        self.difficulty = 2
        path1 = [(100,350),(600,350),(200,100),(350,500),(500,100),(100,350)] # star (easy on own)

        path2 = [(100,350),(350,500),(600,350),(500,100),(200,100),(100,350),] #, (150, 500)]
        self.background_color = (145, 56, 49) #(50, 25, 0)
        self.path_thickness = 15
        self.path_color = (196, 180, 84) #(0, 211, 211)
        self.paths = [path1, path2]



# Map for testing
#class Eagles(Map):
    #def __init__(self):
        #self.name = "Eagles"
        #self.difficulty = 1
        #path1 = [(50, 100), (100, 100), (500, 300), (300, 300), (200, 450), (650, 500)]
        #path2 = [(50, 500), (350, 350), (350, 100), (285, 190), (350, 550)] #, (150, 500)]
        #self.background_color = (50, 25, 0)
        #self.path_thickness = 15
        #self.path_color = (0, 211, 211)
        #self.paths = [path1,path2]

class Distortion(Map):
    def __init__(self):
        super().__init__()
        self.name = "Distortion"
        self.difficulty = 3
        self.background_color = (150, 105, 25) #(99, 3, 48) # (0,0,0) #(2, 48, 32) #(50, 25, 0)
        self.path_thickness = 18
        self.path_color = (0, 28, 211)  # blues are near invisible.
        #path1 = [(100, 0), (360, 360), (600, 0)]
        #path2 = [(100, 600), (360, 200), (600, 600)]
        path1 = [(700,300),(500,300),(350,200),(200,300),(0,300)]
        path2 = [(700,300),(500,300),(350,400),(200,300),(0,300)]
        path3 = [(700,300),(600,300),(350,100),(100,300),(0,300)]
        path4 = [(700,300),(600,300),(350,500),(100,300),(0,300)]
        self.paths = [path1,path2,path3,path4]

class Castle(Map):
    def __init__(self):
        super().__init__()
        self.name = "Castle"
        self.difficulty = 2
        self.background_color = (92, 64, 51) # (193, 154, 107) #(184, 115, 51) # (50, 25, 0)
        self.path_thickness = 20
        self.path_color = (0,0,0) # (92, 64, 51)  # (0, 211, 211)
        self.darkpath = True
        self.color_inside = (193, 154, 107)

        self.castle_path = [
            (100, 550), # Bottom left of the castle
            (100, 350), # Left tower start
            (175, 250), # Left tower top
            (250, 350), # Left tower end
            (250, 150), # Middle tower start
            (350, 50),  # Middle tower top
            (450, 150), # Middle tower end
            (450, 350), # Right tower start
            (525, 250), # Right tower top
            (600, 350), # Right tower end
            (600, 550), # Bottom right of the castle
            (400, 550), # Right side of the door
            (400, 450), # Right Top of the door
            (350, 400), # Top of the door
            (300, 450), # Left Top of the door
            (300, 550), # Left side of the door
            (100, 550)  # Back to the start
        ]

        self.paths = [self.castle_path]

        self.door_color = (165, 42, 42) #(0,0,0)
        self.window_color = (0,0,0)

        self.door = [
            (400, 550), # Right side of the door
            (400, 450), # Right Top of the door
            (350, 400), # Top of the door
            (300, 450), # Left Top of the door
            (300, 550), # Left side of the door
            (400, 550), # Right side of the door
        ]
        self.doorbox = (300, 400, 400, 550)

        self.middle_window = [
            (320, 300), # Left tower end
            (320, 150), # Middle tower start
            (350, 100),  # Middle tower top
            (380, 150), # Middle tower end
            (380, 300), # Right tower start
            (320, 300), # Left tower end
        ]
        self.middle_window_box = (320, 125, 380, 300)

        self.left_window = [
            (140, 500), # Bottom left of the castle
            (140, 350), # Left tower start
            (175, 300), # Left tower top
            (210, 350), # Left tower end
            (210, 500), # Middle tower start
            (140, 500), # Bottom left of the castle

        ]
        self.left_window_box = (140, 325, 210, 500)

        self.right_window = [
            (140+350, 500), # Bottom left of the castle
            (140+350, 350), # Left tower start
            (175+350, 300), # Left tower top
            (210+350, 350), # Left tower end
            (210+350, 500), # Middle tower start
            (140+350, 500), # Bottom left of the castle
        ]
        self.right_window_box = (490, 325, 560, 500)


    # May make so can only place on inside of castle - or in dark areas (door and windows)
    def paint_features(self, window):
        #door_color = (165, 42, 42) #(0,0,0)
        pygame.draw.polygon(window, self.color_inside, self.castle_path)

        pygame.draw.polygon(window, self.door_color, self.door)
        pygame.draw.polygon(window, self.window_color, self.middle_window)  # windows prob make black
        pygame.draw.polygon(window, self.window_color, self.left_window)  # windows prob make black
        pygame.draw.polygon(window, self.window_color, self.right_window)  # windows prob make black

    def can_I_place(self, pos, w, h):
        # Bounding box round polygon is too high at peak, so do manually.
        #if (
            #in_shape(pos, self.door)
            #or in_shape(pos, self.left_window)
            #or in_shape(pos, self.right_window)
            #or in_shape(pos, self.middle_window)
        #):
            #return True
        #print(pos)
        if is_rect_in_box(pos[0], pos[1], w, h, self.doorbox):
            return True
        if is_rect_in_box(pos[0], pos[1], w, h, self.left_window_box):
            return True
        if is_rect_in_box(pos[0], pos[1], w, h, self.right_window_box):
            return True
        if is_rect_in_box(pos[0], pos[1], w, h, self.middle_window_box):
            return True
        return False

class Village(Map):
    def __init__(self):
        super().__init__()
        self.name = "Village"
        self.difficulty = 1
        #self.paths = [[(50, 100), (200, 100), (200, 300), (400, 300), (400, 500), (650, 500)]]
        self.paths = [[(0, 280), (100, 280), (100, 100), (300, 100), (300, 280), (400, 280),
                      (400,100),(600,100),(600,500),(400,500),(400,400), (400,320),(300,320),
                      (300,500),(100,500),(100,320),(0,320)]]
        self.background_color = (2, 48, 32) # (53, 94, 59) #(0,0,0) night
        self.path_thickness = 20
        self.path_color = (238, 220, 130)

        self.house1 = (120, 110, 160, 140)
        self.house2 = (420, 110, 160, 140)
        self.house3 = (120, 350, 160, 140)
        self.house4 = (420, 350, 160, 140)
        self.tree1 = (315, 335, 70, 160)
        self.tree2 = (315, 100, 70, 160)

    def paint_features(self, window):
        window.blit(house1_img, self.house1)
        window.blit(house2_img, self.house2)
        window.blit(house2_img, self.house3)
        window.blit(house1_img, self.house4)
        window.blit(tree1_img, self.tree1)
        window.blit(tree1_img, self.tree2)

    def can_I_place(self, pos, w, h):
        if not is_rect_out_box(pos[0], pos[1], w, h, self.house1, wh=True):
            return False
        if not is_rect_out_box(pos[0], pos[1], w, h, self.house2, wh=True):
            return False
        if not is_rect_out_box(pos[0], pos[1], w, h, self.house3, wh=True):
            return False
        if not is_rect_out_box(pos[0], pos[1], w, h, self.house4, wh=True):
            return False
        if not is_rect_out_box(pos[0], pos[1], w, h, self.tree1, wh=True):
            return False
        if not is_rect_out_box(pos[0], pos[1], w, h, self.tree2, wh=True):
            return False
        return True

    def barriers(self):
        """A list of barriers"""
        return [self.house1, self.house2, self.house3, self.house4]

class DarkForest(Map):
    def __init__(self):
        super().__init__()
        self.name = "Dark Forest"
        self.difficulty = 3
        self.alternate_paths = True
        path1 = [(330, 0), (330, 90), (450, 90), (450, 160), (540, 160), (540, 350),
                (430, 350), (430, 300),(330, 300), (330, 450), (200,450), (200,150),
                (110, 150), (110, 300), (0, 300)]
        path2 = [(180, 0), (180, 150), (110, 150), (110, 340), (200, 340), (200, 240),
                 (330, 240), (330, 550), (470, 550), (470, 350), (540, 350),
                 (540, 310), (700, 310)]
        self.paths = [path1, path2]
        self.background_color = (0,0,0) #night
        self.path_thickness = 15
        #self.path_color = (238, 220, 130)  # dev color
        self.path_color = (0,0,0) # Real color
        self.darkpath = True

        self.tree1 = (380, 110, 70, 160)
        self.tree2 = (450, 170, 70, 160)
        self.tree3 = (540, 330, 90, 180)
        self.tree4 = (570, 140, 70, 160)
        self.tree5 = (350, 365, 70, 160)
        self.tree55 = (390, 380, 70, 160)
        self.tree6 = (220, 250, 90, 180)
        self.tree7 = (240, 70, 70, 160)
        self.tree8 = (120, 170, 70, 160)
        self.tree9 = (30, 350, 90, 180)
        self.tree10 = (40, 120, 70, 160)
        self.tree11 = (125, 410, 70, 160)
        #self.moon = (540, 60, 50, 50)

        self.objects = [self.tree1, self.tree2, self.tree3, self.tree4, self.tree5, self.tree55,
                      self.tree6, self.tree7, self.tree8, self.tree9, self.tree10, self.tree11]

    def paint_features(self, window):
        window.blit(tree1_img, self.tree1)
        window.blit(tree1_img, self.tree2)
        window.blit(bigtree_img, self.tree3)
        window.blit(tree1_img, self.tree4)
        window.blit(tree1_img, self.tree5)
        window.blit(tree1_img, self.tree55)
        window.blit(bigtree_img, self.tree6)
        window.blit(tree1_img, self.tree7)
        window.blit(tree1_img, self.tree8)
        window.blit(bigtree_img, self.tree9)
        window.blit(tree1_img, self.tree10)
        window.blit(tree1_img, self.tree11)
        #window.blit(moon_img, self.moon)

    def can_I_place(self, pos, w, h):
        for tree in self.objects:
            if not is_rect_out_box(pos[0], pos[1], w, h, tree, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        return self.objects


class Hermit(Map):
    def __init__(self):
        super().__init__()
        self.name = "Hermit's House"
        self.difficulty = 2
        #self.background_color =  (69, 75, 27) # original
        self.background_color =  (240, 255, 255) # snowy/alpine (kind of like but maybe too bright)
        self.font_color = (0, 0, 0)  # if keep background white then font black (not sure I will cos too bright)
        #self.background_color =  (114, 47, 55) # (Wine) I like this color but maybe not for this map
        #self.background_color =  (99, 3, 48) # again I like but prob not for this map
        #self.background_color = (103, 49, 71) # same again
        #self.background_color = (25, 25, 112) # Again   (128, 70, 27)

         # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (96, 130, 182) # (178, 190, 181)

        path1 = [(350, 0), (350, 100), (200, 100), (200, 300), (130, 300), (130, 450),
                 (270, 450), (270, 300), (130, 300), (130, 450), (80, 450), (80, 600)]

        path2 = [(350, 0), (350, 100), (200, 100), (200, 300), (270, 300), (270, 450),
                 (130, 450), (130, 300), (270, 300),(270, 450), (320, 450), (320, 600)]

        path3 = [(350, 0), (350, 100), (500, 100), (500, 300), (430, 300), (430, 450),
                 (570, 450), (570, 300), (430, 300), (430, 450), (380, 450), (380, 600)]

        path4 = [(350, 0), (350, 100), (500, 100), (500, 300), (570, 300), (570, 450),
                 (430, 450), (430, 300), (570, 300), (570, 450), (620, 450), (620, 600)]

        self.paths = [path1, path2, path3, path4]

        self.tree1 = (215, 110, 90, 180)
        self.tree2 = (400, 110, 90, 180)
        self.house = (270, 300, 160, 140)
        self.obstacles = [self.tree1, self.tree2, self.house]
        self.dark_mode = False
        self.ldmode_rect = None

    def paint_features(self, window):
        window.blit(bigtree_img, self.tree1)
        window.blit(bigtree_img, self.tree2)
        window.blit(house3_img, self.house)

        mpos = (610, 40)
        if not self.dark_mode:
            ldmode_image = lightmode_img
        else:
            ldmode_image = darkmode_img
        self.ldmode_rect = ldmode_image.get_rect(center=mpos)
        window.blit(ldmode_image, self.ldmode_rect.topleft)

    def can_I_place(self, pos, w, h):
        for obstacle in self.obstacles:
            if not is_rect_out_box(pos[0], pos[1], w, h, obstacle, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        return self.obstacles

    def background_mod(self, pos, window):
        if self.ldmode_rect.collidepoint(pos):
            if self.dark_mode:
                self.background_color =  (240, 255, 255)
                self.font_color = (0, 0, 0)
            else:
                self.background_color = (12, 12, 50)
                self.font_color = (255, 255, 255)
            self.dark_mode = not self.dark_mode


# experiment as not really happy with this level. Too easy for its daunting appearance.
class Pentagram2(Map):
    def __init__(self):
        super().__init__()
        self.name = "Pentagram2"
        self.difficulty = 2
        path1 = [(100,350), (600,350), (200,100), (350,500)]

        path2 = [(200,100), (350,500), (500,100), (100,350)]

        path3 = [(100,350),(350,500),(600,350),(500,100),(200,100),(100,350),] #, (150, 500)]
        self.background_color = (145, 56, 49) #(50, 25, 0)
        self.path_thickness = 15
        self.path_color = (196, 180, 84) #(0, 211, 211)
        self.paths = [path1, path2, path3]



class Removable():
    # TODO hmm if store img - will need to remove when pickle - or store image dictionary lookup.
    def __init__(self, location, price, img):
        self.loc = location
        self.price = price
        self.img = img
        self.rect = pygame.Rect(self.loc)


class Hermit2(Map):
    def __init__(self):
        super().__init__()
        self.name = "Hermit's House 2"
        self.difficulty = 2
        #self.background_color =  (69, 75, 27) # original
        #self.background_color =  (240, 255, 255) # snowy/alpine (kind of like but maybe too bright)
        #self.background_color =  (114, 47, 55) # (Wine) I like this color but maybe not for this map
        self.background_color =  (99, 3, 48) # again I like but prob not for this map
        #self.background_color = (103, 49, 71) # same again
        #self.background_color = (25, 25, 112) # Again   (128, 70, 27)

         # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (96, 130, 182) # (178, 190, 181)

        path1 = [(350, 0), (350, 100), (200, 100), (200, 300), (130, 300), (130, 450),
                 (270, 450), (270, 300), (130, 300), (130, 450), (80, 450), (80, 600)]

        path2 = [(350, 0), (350, 100), (200, 100), (200, 300), (270, 300), (270, 450),
                 (130, 450), (130, 300), (270, 300),(270, 450), (320, 450), (320, 600)]

        path3 = [(350, 0), (350, 100), (500, 100), (500, 300), (430, 300), (430, 450),
                 (570, 450), (570, 300), (430, 300), (430, 450), (380, 450), (380, 600)]

        path4 = [(350, 0), (350, 100), (500, 100), (500, 300), (570, 300), (570, 450),
                 (430, 450), (430, 300), (570, 300), (570, 450), (620, 450), (620, 600)]

        self.paths = [path1, path2, path3, path4]

        self.tree1 = Removable((215, 110, 90, 180), 500, "bigtree_img")
        self.tree2 = Removable((400, 110, 90, 180), 500, "bigtree_img")
        self.house = Removable((270, 300, 160, 140), 1000, "house3_img")
        self.removables = [self.tree1, self.tree2, self.house]

        #self.obstacles = [self.tree1.loc, self.tree2.loc, self.house.loc]

    def paint_features(self, window):
        #window.blit(bigtree_img, self.tree1.loc)
        #window.blit(bigtree_img, self.tree2.loc)
        #window.blit(house3_img, self.house.loc)

        # could be obstaclte being a superset of removables but for this test all removable.
        #for ob in self.obstacles:
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)


    def can_I_place(self, pos, w, h):
        #for obstacle in self.obstacles:
        #print(f"{self.removables=}")
        for obstacle in self.removables:
            if not is_rect_out_box(pos[0], pos[1], w, h, obstacle.loc, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        #return self.obstacles
        #return self.removables
        return [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)



class Suburbia(Map):
    def __init__(self):
        super().__init__()
        self.name = "Suburbia"
        self.difficulty = 2
        self.background_color = (184, 115, 51) #(53, 94, 59)
        self.path_thickness = 24
        self.path_color = (70, 70, 75)  # road
        self.darkpath = True  # dark road, so the ninja throws the light shuriken
        self.paths = [[(0, 130), (120, 130),(120, 510),(300, 510),
                       (300, 242),(410, 242),(410, 510),
                       (590, 510),(590, 130), (700, 130)
                       ]]

        self.tree1 = Removable((310, 55, 90, 180), 150, "bigtree_img")
        self.tree2 = Removable((310, 330, 90, 180), 300, "bigtree_img")

        self.tree3 = Removable((15, 150, 90, 180), 300, "bigtree_img")
        self.tree4 = Removable((15, 340, 90, 180), 200, "bigtree_img")
        self.tree5 = Removable((600, 150, 90, 180), 250, "bigtree_img")
        self.tree6 = Removable((600, 340, 90, 180), 200, "bigtree_img")

        self.house4 = Removable((130, 80, 160, 140), 250, "house1_img")
        self.house5 = Removable((130, 220, 160, 140), 300, "house2_img")
        self.house6 = Removable((130, 360, 160, 140), 500, "house3_img")

        self.house7 = Removable((420, 80, 160, 140), 200, "house1_img")
        self.house8 = Removable((420, 220, 160, 140), 300, "house2_img")
        self.house9 = Removable((420, 360, 160, 140), 400, "house3_img")

        self.tree7 = Removable((120, 525, 160, 60), 100, "shortwidetree_img")
        self.tree8 = Removable((420, 525, 160, 60), 100, "shortwidetree_img")
        self.tree9 = Removable((15, 50, 90, 60), 100, "shorttree_img")
        self.tree10 = Removable((595, 50, 90, 60), 50, "shorttree_img")


        # TODO - need to deal with clicking through inset window.
        self.removables = [self.tree1, self.tree2, self.tree3,
                           self.tree4, self.tree5, self.tree6,
                           self.tree7, self.tree8, self.tree9, self.tree10,
                           #self.house1, self.house2, self.house3,
                           self.house4, self.house5, self.house6,
                           self.house7, self.house8, self.house9
                           ]

    # This stuff below might be general enough to be inheritable
    def paint_features(self, window):
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)

    def paint_over_path(self, window):
        """Road: square corners and a dashed centre line"""
        half = self.path_thickness // 2
        for path in self.paths:
            for x, y in path[1:-1]:
                pygame.draw.rect(window, self.path_color, (x - half, y - half, self.path_thickness, self.path_thickness))
        for start, end in self.road_dashes():
            pygame.draw.line(window, (235, 235, 225), start, end, 2)

    def road_dashes(self, dash=12, gap=10):
        """Centre line dashes along each straight piece, kept clear of the corners (worked out once)"""
        if getattr(self, '_dashes', None) is None:
            dashes = []
            margin = self.path_thickness // 2
            for path in self.paths:
                for (x1, y1), (x2, y2) in zip(path, path[1:]):
                    length = math.hypot(x2 - x1, y2 - y1)
                    ux, uy = (x2 - x1) / length, (y2 - y1) / length
                    d = margin
                    while d + dash <= length - margin:
                        dashes.append(((x1 + ux * d, y1 + uy * d), (x1 + ux * (d + dash), y1 + uy * (d + dash))))
                        d += dash + gap
            self._dashes = dashes
        return self._dashes

    def can_I_place(self, pos, w, h):
        for obstacle in self.removables:
            if not is_rect_out_box(pos[0], pos[1], w, h, obstacle.loc, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        return [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)


class Catacombs(Map):
    def __init__(self):
        super().__init__()
        self.name = "Catacombs"
        self.difficulty = 4
        #self.paths = [[(0, 100), (300, 250), (400, 250), (700, 100)]]
        self.background_color = (128, 0, 32) #(69, 75, 27) # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (0, 0, 0) # (178, 190, 181)
        self.darkpath = True
        path1 = [(0, 75), (240, 275), (350, 50), (460, 275), (700, 75)]
        path2 = [(0, 525), (240, 325), (350, 550), (460, 325), (700, 525)]
        self.paths = [path1, path2]
        self.alternate_paths = True

        topmid = [(315, 275), (315, 190), (350, 150), (385, 190), (385, 275)]
        topmidbox = (315, 170, 70, 105)
        botmid = [(315, 325), (315, 410),(350, 450), (385, 410), (385, 325)]
        botmidbox = (315, 325, 70, 105)

        botleft = [(170, 440), (230, 440), (230, 500), (170, 500)]
        blbox = (170, 440, 60, 60)
        topleft = [(170, 100), (230, 100), (230, 160), (170, 160)]
        tlbox = (170, 100, 60, 60)

        botright = [(470, 440), (530, 440), (530, 500), (470, 500)]
        brbox = (470, 440, 60, 60)
        topright = [(470, 100), (530, 100), (530, 160), (470, 160)]
        trbox = (470, 100, 60, 60)

        farleft = [(70, 270), (150, 270), (150, 330), (70, 330)]
        flbox = (70, 270, 80, 60)
        farright = [(540, 270), (620, 270), (620, 330), (540, 330)]
        frbox = (540, 270, 80, 60)


        self.platforms = [topmid, botmid, topleft, botleft,botright,topright,
                          farleft, farright]
        self.boxes = [topmidbox, botmidbox, tlbox, blbox, brbox,trbox,
                      flbox, frbox]

    def paint_features(self, window):
        pcol = (0,0,0)
        for platform in self.platforms:
            pygame.draw.polygon(window, pcol, platform)

    def can_I_place(self, pos, w, h):
        for box in self.boxes:
            if is_rect_in_box(pos[0], pos[1], w, h, box, wh=True):
                return True
        return False

# See if cannon does well getting blobs on both paths
# also again shows raptor too strong (given speed and double damage).
class Creek(Map):
    def __init__(self):
        super().__init__()
        self.name = "Creek"
        self.difficulty = 3
        #self.paths = [[(0, 100), (300, 250), (400, 250), (700, 100)]]
        self.background_color = (0, 163, 108) #(69, 75, 27) # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (20, 52, 164) # (96, 130, 182) # (178, 190, 181)

        #path1 = [(0, 300), (700, 300)]
        #path2 = [(0, 340), (700, 340)]

        path1 = [(5, 100),(176, 191),(362, 97),#(425,195),
                 (561, 214),(541, 419),(695, 560)]
        path2 = [(5, 150),(155, 230),(104, 437),#(240,440),
                 (293, 556),(507, 455),(668, 595)]

        self.paths = [path1, path2]


class Tangle(Map):
    def __init__(self):
        super().__init__()
        self.name = "Tangle"
        self.difficulty = 1
        self.background_color = (250, 213, 165) # (224, 191, 184) #(150, 121, 105) #(69, 75, 27)
        self.path_thickness = 20
        self.path_color = (93, 63, 211) #(48, 25, 52) #(128, 0, 128)

        path1 = [(300, 0),(300, 130),(510, 130),(510, 300),
                 (330, 300),(330, 460),(700, 460)]

        path2 = [(0, 230),(430, 230),(430, 400),(200, 400),(200, 600)]

        self.paths = [path1, path2]


class Isthmus(Map):
    def __init__(self):
        super().__init__()
        self.name = "Isthmus"
        self.difficulty = 3
        self.background_color = (25, 25, 112)
        self.path_thickness = 20
        self.path_color = (178, 190, 181)
        self.color_inside = (225, 219, 88) #  (69, 75, 27)
        self.startpath1 =  [(250, 0), (320, 150), (240, 320), (310, 470), (240, 600)]
        self.startpath2 = [(450, 0), (380, 150), (460, 320), (390, 470), (460, 600)]
        path1 = copy.deepcopy(self.startpath1)
        path2 = copy.deepcopy(self.startpath2)
        path3 = [(2, 303), (180, 249), (357, 335), (543, 252), (698, 370)]
        self.paths = [path1, path2, path3]
        self.alternate_paths = True


    def map_update(self, lev, display=None, window=None, towers=None):
        move = 10
        lev_freq = 9
        num_moves = lev // lev_freq
        total_move = num_moves * move
        steps = 10  # Number of smaller steps for animation

        # Update positions in one go
        # Always doing this helps it work from restarts etc...
        self.paths[0] = [(x - total_move, y) for x, y in self.startpath1]
        self.paths[1] = [(x + total_move, y) for x, y in self.startpath2]

        if lev % lev_freq != 0:
            return

        if display is not None:
            if num_moves > 0:
                # Rewind last one to animate it.
                self.paths[0] = [(x + move, y) for x, y in self.paths[0]]
                self.paths[1] = [(x - move, y) for x, y in self.paths[1]]

            # Update positions incrementally for animation
            sounds.play('unlock')
            for step in range(steps):
                # Calculate the incremental move for this step
                # partial_move = move * (step + 1) / steps
                partial_move = 1

                # Update paths incrementally
                for i, (x, y) in enumerate(self.paths[0]):
                    self.paths[0][i] = (x - partial_move, y)

                for i, (x, y) in enumerate(self.paths[1]):
                    self.paths[1][i] = (x + partial_move, y)

                # Repaint screen and flip the display
                self.paint_features(window)
                for path in self.paths:
                    for i in range(len(path) - 1):
                        pygame.draw.line(window, (self.path_color), path[i], path[i+1], self.path_thickness)
                for tower in towers:
                    tower.draw(window)

                display.flip()

                # Small pause between updates to create animation effect
                time.sleep(0.1)


    def paint_features(self, window):
        inner = self.paths[0]+self.paths[1][::-1]
        pygame.draw.polygon(window, self.color_inside, inner)


    def can_I_place(self, pos, w, h):
        x, y = pos
        inner_coords = self.paths[0] + self.paths[1][::-1]
        num_vertices = len(inner_coords)
        inside = False

        for i in range(num_vertices):
            j = (i + 1) % num_vertices
            xi, yi = inner_coords[i]
            xj, yj = inner_coords[j]

            # Check if the point is on an horizontal boundary
            if yi == yj and y == yi and min(xi, xj) <= x <= max(xi, xj):
                return True  # Point is on the boundary

            # Check if the point is within the y-bounds of the edge
            if ((yi > y) != (yj > y)):
                # Compute the x-coordinate of the intersection of the edge with the horizontal line y
                try:
                    intersect_x = (xj - xi) * (y - yi) / (yj - yi) + xi
                except ZeroDivisionError:
                    intersect_x = xi  # Avoid division by zero if yj == yi

                if x == intersect_x:
                    return True  # Point is on the boundary
                if x < intersect_x:
                    inside = not inside
        return inside


class NKKK(Map):
    def __init__(self):
        super().__init__()
        self.name = "nkkk"
        self.difficulty = 2
        #self.paths = [[(0, 100), (300, 250), (400, 250), (700, 100)]]
        self.background_color = (69, 75, 27) # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (96, 130, 182) # (178, 190, 181)


        #what if paths get further apart as go
        #path1 = [(368, 2),(690, 266),(319, 583), (4, 268), (341, 8)]
        path1 = [(350, 0),(690, 300), (319, 583)]
        path2 = [(14, 12), (450, 300), (6, 588)]
        path3 = [(639, 15), (250, 300), (679, 576)]
        path4 = [(350, 0), (10, 300), (319, 583)]


        self.paths = [path1, path2, path3, path4]
        #self.alternate_paths = True

# still too easy - tempted to add removables - like eyes in the triangles.
# or to make more paths - not so long
class Pentagram3(Map):
    def __init__(self):
        super().__init__()
        self.name = "Pentagram"
        self.difficulty = 2

        # which way round should colors be?
        self.background_color = (145, 56, 49) # (0, 0, 0) #(50, 25, 0)
        self.color_inside =  (0, 0, 0) # (145, 56, 49)
        self.path_thickness = 15
        self.path_color = (196, 180, 84) #(0, 211, 211)

        path1 = [(100,350),(600,350),(200,100),(350,500),(500,100),(100,350)] # star (easy on own)
        path2 = [(100,350),(350,500),(600,350),(500,100),(200,100),(100,350)] #, (150, 500)]

        # alt (could be better with this version to alternate paths on rounds)
        #path1 = [(100,350),(600,350),(200,100),(350,500)]
        #path2 = [(600,350), (100,350), (500,100), (350,500)] # star (easy on own)
        #path3 = [(350,500),(600,350),(500,100),(200,100),(100,350), (350,500)] #, (150, 500)]
        #self.star = [(100,350),(600,350),(200,100),(350,500),(500,100),(100,350)]

        self.paths = [path1, path2] #, path3]

        t1 = (310, 350, 390, 475)
        t2 = (410, 260, 560, 350)
        t3 = (380, 130, 480, 250)
        t4 = (220, 120, 330, 240)
        t5 = (140, 260, 290, 350)
        self.places = [t1, t2, t3, t4, t5]

        c1 = Removable((435, 265, 40, 80), 150, "candle_img")
        c2 = Removable((408, 150, 40, 80), 150, "candle_img")
        c3 = Removable((250, 150, 40, 80), 150, "candle_img")
        c4 = Removable((225, 265, 40, 80), 150, "candle_img")
        c5 = Removable((330, 365, 40, 80), 200, "candle_img")
        #e1 = Removable((190, 260, 90, 90), 100, "eye_img")

        self.removables = [c1, c2, c3, c4, c5]

    def paint_features(self, window):
        pygame.draw.polygon(window, self.color_inside, self.paths[0])
        #pygame.draw.polygon(window, self.color_inside, self.star)

        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)

    #TODO - I need to crop better round the candle - have to place too far away
    # should candles be blockers as well as preventing placement?
    def can_I_place(self, pos, w, h):
        for obstacle in self.removables:
            if not is_rect_out_box(pos[0], pos[1], w, h, obstacle.loc, wh=True):
                return False
        for place in self.places:
            if is_rect_in_box(pos[0], pos[1], w, h, place):
                return True
        return False

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)

    def barriers(self):
        """A list of barriers"""
        return [removable.loc for removable in self.removables]


class AAA(Map):
    def __init__(self):
        super().__init__()
        self.name = "AAA"
        self.difficulty = 3
        #self.paths = [[(0, 100), (300, 250), (400, 250), (700, 100)]]
        self.background_color = (69, 75, 27) # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (96, 130, 182) # (178, 190, 181)
        #self.tree1 = (310, 160, 130, 260)
        #self.trees = [self.tree1]
        tree1 = Removable((305, 160, 130, 260), 300, "gianttree_img")
        self.removables = [tree1]

        path1 = [(520, 0),(520, 250), (450, 250), (450, 180), (700, 180)]
        path2 = [(220, 600), (220, 310), (290, 310), (290, 380), (0, 380)]

        self.paths = [path1, path2]

    def paint_features(self, window):
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)

    def can_I_place(self, pos, w, h):
        for obstacle in self.removables:
            if not is_rect_out_box(pos[0], pos[1], w, h, obstacle.loc, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        return [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)


class BBB(Map):
    def __init__(self):
        super().__init__()
        self.name = "BBB"
        self.difficulty = 3
        #self.paths = [[(0, 100), (300, 250), (400, 250), (700, 100)]]
        self.background_color = (69, 75, 27) # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (96, 130, 182) # (178, 190, 181)
        #self.tree1 = (310, 160, 130, 260)
        #self.trees = [self.tree1]
        tree1 = Removable((305, 160, 130, 260), 300, "gianttree_img")
        self.removables = [tree1]

        path1 = [(520, 0),  (520, 310),  (220, 310), (220, 480), (300, 480), (300, 410), (0, 410)]
        path2 = [(220, 600), (220, 310), (520, 310), (520,100), (450, 100), (450, 180),(690, 180)]


        #(520, 0)]# (290, 310), (290, 380), (0, 380)]

        self.paths = [path1, path2]


class Haunted(Map):
    def __init__(self):
        super().__init__()
        self.name = "Haunted"
        self.difficulty = 2
        self.alternate_paths = True

        path1 = [(0, 300), (110, 300), (110, 150), (207, 156), (201, 265), (330, 265),
                 (330, 375), (432, 368),(426, 369), (434, 45), (526, 50), (533, 302), (700, 310)]

        path2 = [(0, 300), (110, 300), (120, 436), (207, 436), (201, 265), (330, 265),
                 (327, 562), (440, 566),(545, 520),(533, 387),(700, 436)]

            #(330, 0), (330, 90), (450, 90), (450, 160), (540, 160), (540, 350),
                #(430, 350), (430, 300),(330, 300), (330, 450), (200,450), (200,150),
                #, , ]

        self.paths = [path1, path2]
        self.background_color = (0,25,40) #night
        self.path_thickness = 25
        #self.path_color = (238, 220, 130)  # dev color
        self.path_color = (89,100,187) # Real color

        self.tree1 = (345, 190, 70, 160)
        self.tree2 = (450, 170, 70, 160)
        self.tree3 = (220, 70, 90, 180)
        self.tree4 = (570, 140, 70, 160)
        self.tree5 = (11, 100, 70, 160)
        self.tree6 = (220, 290, 90, 180)
        self.tree7 = (11, 320, 70, 160)
        self.gravestone = (130, 250, 50, 80)
        self.more_gravestones = [(55, 478, 50, 80), (165, 478, 50, 80), (600, 472, 50, 80), (355, 95, 50, 80)]

        self.objects = [self.tree1, self.tree2, self.tree3, self.tree4, self.tree5, self.tree6, self.tree7, self.gravestone] + self.more_gravestones

        # Haunted house over the best tower spot (inside the bottom loop) - can be bought out of the way
        self.removables = [Removable((343, 392, 140, 137), 500, "haunted_house_img")]

    def paint_features(self, window):
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)
        window.blit(tree1_img, self.tree1)
        window.blit(tree1_img, self.tree2)
        window.blit(bigtree_img, self.tree3)
        window.blit(tree1_img, self.tree4)
        window.blit(tree1_img, self.tree5)
        window.blit(bigtree_img, self.tree6)
        window.blit(tree1_img, self.tree7)
        window.blit(gravestone_img, self.gravestone)
        for stone in self.more_gravestones:
            window.blit(gravestone_img, stone)

    def can_I_place(self, pos, w, h):
        for obj in self.objects + [removable.loc for removable in self.removables]:
            if not is_rect_out_box(pos[0], pos[1], w, h, obj, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        return self.objects + [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)


def wave_path(x_start, x_end, mid_y, amplitude, wavelength, step=8):
    """Points along a sine wave, worked out once when the map is made."""
    points = []
    x = x_start
    while x < x_end:
        points.append((x, mid_y + amplitude * math.sin(2 * math.pi * x / wavelength)))
        x += step
    points.append((x_end, mid_y + amplitude * math.sin(2 * math.pi * x_end / wavelength)))
    return points


class Serpent(Map):
    def __init__(self):
        super().__init__()
        self.name = "Serpent"
        self.round_joints = True
        self.difficulty = 2
        self.background_color = (60, 90, 40)
        self.path_thickness = 20
        self.path_color = (205, 180, 120)
        self.paths = [wave_path(0, 700, 300, 170, 350)]

        # A tree in each bend, where a tower would cover the most path
        self.objects = [(52, 220, 70, 160), (227, 220, 70, 160), (402, 220, 70, 160), (577, 220, 70, 160)]
        # Water along the bottom and top with wavy shores (blocks placement only - towers shoot over water)
        self.shore = [(x, self.shore_y(x)) for x in range(0, 701, 10)]
        self.lake = self.shore + [(700, 600), (0, 600)]
        self.top_shore = [(x, self.top_shore_y(x)) for x in range(0, 701, 10)]
        self.top_water = [(0, 0), (700, 0)] + self.top_shore[::-1]

    @staticmethod
    def shore_y(x):
        return 507 + 14 * math.sin(x / 47) + 7 * math.sin(x / 19 + 1)

    @staticmethod
    def top_shore_y(x):
        return 93 + 14 * math.sin(x / 43 + 2) + 7 * math.sin(x / 17)

    def paint_features(self, window):
        pygame.draw.polygon(window, (40, 90, 150), self.lake)
        pygame.draw.lines(window, (90, 150, 200), False, self.shore, 4)
        pygame.draw.polygon(window, (40, 90, 150), self.top_water)
        pygame.draw.lines(window, (90, 150, 200), False, self.top_shore, 4)
        for tree in self.objects:
            window.blit(tree1_img, tree)

    def can_I_place(self, pos, w, h):
        for tree in self.objects:
            if not is_rect_out_box(pos[0], pos[1], w, h, tree, wh=True):
                return False
        # Not if any part of the tower is in the water (same 5px leeway as other obstacles)
        bottom = pos[1] + h / 2 - 5
        top = pos[1] - h / 2 + 5
        for x in (pos[0] - w / 2, pos[0], pos[0] + w / 2):
            if bottom > self.shore_y(x) or top < self.top_shore_y(x):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        return self.objects


def rock_blobs(rect, rng, step=8):
    """Overlapping circles filling a rectangle, for a lumpy rock shape."""
    x, y, w, h = rect
    blobs = []
    # Circle centres stay a radius in from the ends, so the rounded ends finish at the rectangle's ends
    if h >= w:
        length = max(h - w, 0)
        for i in range(int(length / step) + 1):
            r = w / 2 + rng.uniform(0, 4)
            blobs.append((x + w / 2 + rng.uniform(-2, 2), y + w / 2 + min(i * step, length), r))
    else:
        length = max(w - h, 0)
        for i in range(int(length / step) + 1):
            r = h / 2 + rng.uniform(0, 4)
            blobs.append((x + h / 2 + min(i * step, length), y + h / 2 + rng.uniform(-2, 2), r))
    return blobs


def smooth_path(points, samples=10):
    """A curve through the points (Catmull-Rom), as many short sections."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(samples):
            t = j / samples
            out.append(tuple(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    out.append(points[-1])
    return out


def make_rock(w, h, seed):
    """A rough, irregular fallen rock filling a w x h space."""
    rng = random.Random(seed)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w / 2, h / 2
    corners = 11
    outline = []
    for i in range(corners):
        a = 2 * math.pi * i / corners + rng.uniform(-0.15, 0.15)
        k = rng.uniform(0.82, 1.0)
        outline.append((cx + math.cos(a) * (w / 2 - 2) * k, cy + math.sin(a) * (h / 2 - 2) * k))
    pygame.draw.polygon(surf, (72, 64, 58), outline)  # shadow side
    # Lit upper left face
    lit = [(cx + (x - cx) * 0.85 - w * 0.06, cy + (y - cy) * 0.85 - h * 0.07) for x, y in outline]
    pygame.draw.polygon(surf, (112, 101, 91), lit)
    top = [(cx + (x - cx) * 0.45 - w * 0.14, cy + (y - cy) * 0.4 - h * 0.18) for x, y in outline]
    pygame.draw.polygon(surf, (134, 122, 110), top)
    for _ in range(3):  # cracks
        x0, y0 = rng.uniform(w * 0.3, w * 0.7), rng.uniform(h * 0.3, h * 0.7)
        pygame.draw.line(surf, (66, 58, 52), (x0, y0), (x0 + rng.uniform(-w, w) * 0.18, y0 + rng.uniform(-h, h) * 0.18), 2)
    pygame.draw.polygon(surf, (40, 35, 32), outline, 2)
    return surf


# Rocks fallen into the cave, in three sizes and three shapes (removables store the key, not the image)
boulder_prices = {50: 150, 60: 200, 75: 250, 90: 300}
for size in boulder_prices:
    for shape in range(3):
        key = f"boulder{size}_{shape}_img"
        img_dict[key] = make_rock(size, int(size * 0.9), seed=size * 10 + shape)
        removable_names[key] = "boulder"


def fallen_boulder(x, y, size, shape):
    return Removable((x, y, size, int(size * 0.9)), boulder_prices[size], f"boulder{size}_{shape}_img")

class Cave(Map):
    """Inside a cave split into four caverns by rock ridges. Towers cannot see through rock.
    Fallen boulders cover most of the floor beside the path until removed."""
    rock_color = (46, 40, 38)
    rock_edge = (78, 68, 60)
    floor_color = (92, 82, 72)

    def __init__(self):
        super().__init__()
        self.name = "Cave"
        self.round_joints = True
        self.difficulty = 3
        self.background_color = self.rock_color  # rock outside the cave floor
        self.path_thickness = 22
        self.path_color = (150, 130, 102)
        self.paths = [smooth_path([
            (0, 200), (80, 215), (160, 170), (130, 95), (220, 70), (290, 115), (350, 110),  # top left cavern
            (420, 105), (500, 75), (610, 105), (625, 195), (560, 230), (560, 300),  # top right
            (600, 380), (590, 480), (480, 520), (420, 440), (350, 470),  # bottom right
            (270, 480), (230, 380), (130, 370), (90, 450), (150, 525), (60, 545), (0, 520)])]  # bottom left

        # Ridges splitting the cave into four caverns, with a gap where the path goes through
        self.ridges = [(330, 0, 40, 75), (325, 145, 50, 175),  # upper middle
                       (325, 320, 50, 115), (330, 505, 40, 95),  # lower middle
                       (0, 275, 325, 45),  # left
                       (375, 275, 145, 45), (600, 275, 100, 45),  # right
                       (280, 225, 140, 145)]  # big block in the middle
        rng = random.Random(7)  # same rock shapes every time
        self.blobs = [blob for rect in self.ridges for blob in rock_blobs(rect, rng)]
        # Boulders fallen from the roof cover most of the floor beside the path
        self.removables = [fallen_boulder(x, y, size, i % 3) for i, (x, y, size) in enumerate([
            (470, 98, 90), (178, 122, 90), (378, 126, 90), (422, 322, 90), (130, 390, 90),
            (38, 50, 75), (42, 118, 75), (142, 206, 75), (462, 406, 75), (166, 474, 75),
            (606, 30, 60), (470, 182, 60), (218, 206, 60), (34, 322, 60), (370, 478, 60), (602, 490, 60), (242, 502, 60),
            (386, 30, 50), (278, 46, 50), (270, 134, 50), (562, 142, 50), (602, 226, 50), (46, 230, 50),
            (514, 342, 50), (262, 370, 50), (538, 398, 50)])]
        # Cave floor inside the rocky edge all round
        top = [(x, self.top_y(x)) for x in range(30, 671, 10)]
        right = [(self.right_x(y), y) for y in range(30, 571, 10)]
        bottom = [(x, self.bottom_y(x)) for x in range(670, 29, -10)]
        left = [(self.left_x(y), y) for y in range(570, 29, -10)]
        self.floor = top + right + bottom + left
        # Darker and lighter patches on the cave floor
        self.patches = [(rng.uniform(40, 660), rng.uniform(40, 560), rng.uniform(6, 22), rng.choice((-1, 1))) for _ in range(70)]

    @staticmethod
    def top_y(x):
        return 34 + 9 * math.sin(x / 37) + 6 * math.sin(x / 13 + 2)

    @staticmethod
    def bottom_y(x):
        return 566 + 9 * math.sin(x / 41 + 1) + 6 * math.sin(x / 11)

    @staticmethod
    def left_x(y):
        return 34 + 9 * math.sin(y / 33 + 1) + 6 * math.sin(y / 12)

    @staticmethod
    def right_x(y):
        return 666 + 9 * math.sin(y / 39) + 6 * math.sin(y / 14 + 3)

    def paint_features(self, window):
        pygame.draw.polygon(window, self.floor_color, self.floor)
        for px, py, r, shade in self.patches:
            colour = (84, 74, 65) if shade < 0 else (100, 90, 79)
            pygame.draw.ellipse(window, colour, (px - r, py - r / 2, 2 * r, r))
        pygame.draw.polygon(window, self.rock_edge, self.floor, 3)
        window.blit(self.rock_layer(window.get_size()), (0, 0))
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)

    def rock_layer(self, size):
        """The ridges, drawn once: lumpy rock with an edge round each piece."""
        if getattr(self, '_rock_layer', None) is None or self._rock_layer.get_size() != size:
            fill = pygame.Surface(size, pygame.SRCALPHA)
            for rect in self.ridges:
                rounding = 8 if min(rect[2], rect[3]) < 100 else 45  # the big middle block is rounder
                pygame.draw.rect(fill, self.rock_color, rect, border_radius=rounding)  # solid core, so pieces join up
            for x, y, r in self.blobs:
                pygame.draw.circle(fill, self.rock_color, (x, y), r)
            layer = pygame.Surface(size, pygame.SRCALPHA)
            for piece in pygame.mask.from_surface(fill).connected_components():
                pygame.draw.polygon(layer, self.rock_edge, piece.outline(), 6)
            layer.blit(fill, (0, 0))
            self._rock_layer = layer
        return self._rock_layer

    def can_I_place(self, pos, w, h):
        for rock in self.barriers():
            if not is_rect_out_box(pos[0], pos[1], w, h, rock, wh=True):
                return False
        # Only on the cave floor (same 5px leeway as other obstacles)
        left, right = pos[0] - w / 2 + 5, pos[0] + w / 2 - 5
        top, bottom = pos[1] - h / 2 + 5, pos[1] + h / 2 - 5
        for x in (left, pos[0], right):
            if top < self.top_y(x) or bottom > self.bottom_y(x):
                return False
        for y in (top, pos[1], bottom):
            if left < self.left_x(y) or right > self.right_x(y):
                return False
        return True

    def barriers(self):
        """Rock and boulders block the towers' line of sight"""
        return self.ridges + [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)

map_classes  = [PicnicPlace, Spiral, Staircase, Diamond, Valley, Square,
                Village, Vase, Castle, Pentagram3, Distortion, DarkForest,
                Tangle, Hermit, Suburbia, Isthmus, Creek, Catacombs, Serpent, Haunted, Cave] #, AAA, BBB]

difficulty  = {1: "Easy", 2: "Medium", 3: "Hard", 4: "Expert"}
