"""Map maker: place the path's points, then save the map to play it."""
import copy
import math
import pygame
import navigation as nav
from assets import sys_font
from .custom import CustomMap, AREA, themes, thickness_range, new_map_data, save_custom_map, delete_custom_map, load_custom_maps

SNAP = 15  # points this close to an edge snap onto it
GRAB = 10  # how close a click must be to grab a point
difficulty_names = {1: "Easy", 2: "Medium", 3: "Hard", 4: "Expert"}


def snap(pos):
    x = min(max(pos[0], 0), AREA[0])
    y = min(max(pos[1], 0), AREA[1])
    if x < SNAP: x = 0
    elif x > AREA[0] - SNAP: x = AREA[0]
    if y < SNAP: y = 0
    elif y > AREA[1] - SNAP: y = AREA[1]
    return (x, y)


def on_edge(p):
    return p[0] in (0, AREA[0]) or p[1] in (0, AREA[1])


def dist_to_segment(p, a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    if dx == dy == 0:
        return math.dist(p, a)
    t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def draw_path(surface, data):
    """The path as the game draws it"""
    points = data["points"]
    if len(points) < 2:
        return
    gmap = CustomMap(dict(data, name=data["name"] or "-"))
    if gmap.round_joints:
        for point in gmap.round_path_points():
            pygame.draw.circle(surface, gmap.path_color, point, gmap.path_thickness / 2)
    else:
        path = gmap.paths[0]
        for i in range(len(path) - 1):
            pygame.draw.line(surface, gmap.path_color, path[i], path[i + 1], gmap.path_thickness)


def ask_name(display, surface, name, taken):
    """Text box for the map name. Returns the name, or None if cancelled."""
    font = sys_font(None, 36)
    small = sys_font(None, 26)
    error = ""
    background = surface.copy()
    box = pygame.Rect(0, 0, 520, 170)
    box.center = (surface.get_width() // 2, surface.get_height() // 2)
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.event.post(event)
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key == pygame.K_RETURN:
                    clean = name.strip()
                    if not clean:
                        error = "Enter a name"
                    elif clean.lower() in taken:
                        error = "That name is already used"
                    else:
                        return clean
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.unicode and event.unicode.isprintable() and len(name) < 20:
                    name += event.unicode
        surface.blit(background, (0, 0))
        pygame.draw.rect(surface, (0, 0, 0), box.inflate(6, 6))
        pygame.draw.rect(surface, (235, 235, 225), box)
        surface.blit(small.render("Map name (Enter to save, Esc to cancel)", True, (0, 0, 0)), (box.x + 20, box.y + 20))
        field = pygame.Rect(box.x + 20, box.y + 60, box.width - 40, 44)
        pygame.draw.rect(surface, (255, 255, 255), field)
        pygame.draw.rect(surface, (0, 0, 0), field, 2)
        surface.blit(font.render(name + "|", True, (0, 0, 0)), (field.x + 10, field.y + 10))
        if error:
            surface.blit(small.render(error, True, (200, 0, 0)), (box.x + 20, box.y + 120))
        display.flip()
        pygame.time.wait(15)


def pick_map(display, surface):
    """List of saved custom maps over the map area. Returns the chosen map's data, or None."""
    saved = load_custom_maps()
    font = sys_font(None, 26)
    per_page, page = 24, 0
    background = surface.copy()
    while True:
        surface.blit(background, (0, 0))
        panel = pygame.Rect(20, 20, AREA[0] - 40, AREA[1] - 40)
        pygame.draw.rect(surface, (0, 0, 0), panel.inflate(6, 6))
        pygame.draw.rect(surface, (235, 235, 225), panel)
        surface.blit(font.render("Load a map (Esc to cancel)", True, (0, 0, 0)), (panel.x + 20, panel.y + 15))
        if not saved:
            surface.blit(font.render("No saved maps yet", True, (0, 0, 0)), (panel.x + 20, panel.y + 60))
        rects = []
        for k, d in enumerate(saved[page * per_page:(page + 1) * per_page]):
            pos = (panel.x + 20 + (k // 8) * 215, panel.y + 55 + (k % 8) * 50)
            rects.append((nav.draw_button(surface, d["name"], pos, (200, 40), fontsize=24), d))
        npages = max(1, -(-len(saved) // per_page))
        more = None
        if npages > 1:
            more = nav.draw_button(surface, f"More ({page + 1}/{npages})", (panel.right - 220, panel.bottom - 55), (200, 40), (90, 90, 110), fontsize=24)
        display.flip()
        pygame.time.wait(15)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.event.post(event)
                return None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if more and more.collidepoint(event.pos):
                    page = (page + 1) % npages
                for rect, d in rects:
                    if rect.collidepoint(event.pos):
                        return d


def map_maker(display, surface, window_size, data=None, taken_names=()):
    """Edit a map (a new one if data is None). Returns the last map saved, or None."""
    all_names = {n.lower() for n in taken_names}
    dragging = None
    confirm = None  # an action (delete, or leaving with unsaved changes) waiting for a second click
    message, message_timer = "", 0

    def open_map(new_data):
        """Start editing a saved map, or a new one if new_data is None"""
        nonlocal editing, old_name, data, points, history, snapshot
        editing = new_data is not None
        old_name = new_data["name"] if editing else None
        data = copy.deepcopy(new_data) if editing else new_map_data()
        points = data["points"] = [tuple(p) for p in data["points"]]
        history = []  # earlier point lists, for undo
        snapshot = copy.deepcopy(data)  # to tell if there are unsaved changes

    editing = old_name = points = history = snapshot = None
    last_saved = None  # the menu shows this map's page afterwards
    open_map(data)
    font = sys_font(None, 24)
    title_font = sys_font('Arial', 24, bold=True)
    clock = pygame.time.Clock()
    pygame.display.set_caption("Map Maker")

    def remember():
        history.append(list(points))
        del history[:-100]

    def point_at(pos):
        for i, p in enumerate(points):
            if math.dist(p, pos) <= GRAB:
                return i
        return None

    while True:
        # Side panel buttons
        surface.fill((60, 60, 70))
        panel_x = AREA[0] + 10
        buttons = {}

        def button(key, text, y, w=180, x=panel_x, color=(0, 0, 255)):
            buttons[key] = nav.draw_button(surface, text, (x, y), (w, 38), color, fontsize=26)

        surface.blit(title_font.render("Map Maker", True, (255, 255, 255)), (panel_x + 30, 12))
        button("smooth", "Curvy" if data["smooth"] else "Straight", 50)
        button("theme", "Theme: " + themes[data["theme"]][0], 98)
        button("thin", "Width -", 146, w=86)
        button("thick", "Width +", 146, w=86, x=panel_x + 94)
        button("difficulty", difficulty_names[data["difficulty"]], 194)
        button("undo", "Undo", 262)
        button("clear", "Clear", 310)
        button("save", "Save", 378, color=(0, 140, 60))
        button("new", "New", 426, w=86)
        button("load", "Load", 426, w=86, x=panel_x + 94)
        if editing:
            button("delete", "Delete", 474, color=(170, 30, 30))
        button("back", "Back", 540, color=(90, 90, 110))

        # Map area
        area = surface.subsurface(pygame.Rect((0, 0), AREA))
        area.fill(themes[data["theme"]][1])
        draw_path(area, data)
        if data["smooth"] and len(points) > 2:
            pygame.draw.lines(area, (255, 255, 255), False, points, 1)  # the points the curve goes through
        for i, p in enumerate(points):
            color = (0, 200, 0) if i == 0 else (220, 0, 0) if i == len(points) - 1 else (255, 255, 255)
            pygame.draw.circle(area, (0, 0, 0), p, 7)
            pygame.draw.circle(area, color, p, 5)
        text_color = themes[data["theme"]][3]
        if len(points) < 2:
            for k, line in enumerate(["Click to add points, from the start of the path to the end.",
                                      "Drag a point to move it. Click on the path to add a point there.",
                                      "Right-click a point to remove it. Start and end at an edge."]):
                area.blit(font.render(line, True, text_color), (20, 20 + 24 * k))
        if message_timer > 0:
            message_timer -= 1
            area.blit(font.render(message, True, text_color), (20, AREA[1] - 34))

        display.flip()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.event.post(event)
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_z and event.mod & pygame.KMOD_CTRL and history:
                    points[:] = history.pop()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                in_area = pos[0] < AREA[0]
                if event.button == 3 and in_area:
                    i = point_at(pos)
                    if i is not None:
                        remember()
                        points.pop(i)
                elif event.button == 1 and in_area:
                    remember()
                    i = point_at(pos)
                    if i is None:
                        # On the line between two points: add a point there, otherwise add one at the end
                        for j in range(len(points) - 1):
                            if dist_to_segment(pos, points[j], points[j + 1]) <= GRAB:
                                i = j + 1
                                points.insert(i, snap(pos))
                                break
                        else:
                            points.append(snap(pos))
                            i = len(points) - 1
                    dragging = i
                elif event.button == 1:
                    clicked = next((k for k, r in buttons.items() if r.collidepoint(pos)), None)
                    unsaved = dict(data, points=[tuple(p) for p in points]) != snapshot
                    if clicked in ("back", "load", "new", "delete") and (clicked == "delete" or unsaved) and confirm != clicked:
                        # Ask for a second click before deleting, or losing unsaved changes
                        confirm = clicked
                        message = {"delete": "Click Delete again to delete this map",
                                   "back": "Unsaved changes: click Back again to leave without saving",
                                   "load": "Unsaved changes: click Load again to discard them",
                                   "new": "Unsaved changes: click New again to discard them"}[clicked]
                        message_timer = 240
                        continue
                    if clicked is not None:
                        confirm = None
                    if clicked == "smooth":
                        data["smooth"] = not data["smooth"]
                    elif clicked == "theme":
                        data["theme"] = (data["theme"] + 1) % len(themes)
                    elif clicked == "thin":
                        data["thickness"] = max(thickness_range[0], data["thickness"] - 2)
                    elif clicked == "thick":
                        data["thickness"] = min(thickness_range[1], data["thickness"] + 2)
                    elif clicked == "difficulty":
                        data["difficulty"] = data["difficulty"] % 4 + 1
                    elif clicked == "undo" and history:
                        points[:] = history.pop()
                    elif clicked == "clear" and points:
                        remember()
                        points.clear()
                    elif clicked == "back":
                        return last_saved
                    elif clicked == "delete":
                        delete_custom_map(old_name)
                        if last_saved and last_saved["name"] == old_name:
                            last_saved = None
                        open_map(None)
                        message, message_timer = "Map deleted", 240
                    elif clicked == "new":
                        open_map(None)
                    elif clicked == "load":
                        chosen = pick_map(display, surface)
                        if chosen is not None:
                            open_map(chosen)
                            message, message_timer = "Loaded " + chosen["name"], 240
                    elif clicked == "save":
                        if len(points) < 2:
                            message = "The path needs at least two points"
                        elif not (on_edge(points[0]) and on_edge(points[-1])):
                            message = "The path must start and end at an edge of the map"
                        else:
                            taken = all_names | {d["name"].lower() for d in load_custom_maps()}
                            taken -= {old_name.lower()} if old_name else set()
                            name = ask_name(display, surface, data["name"], taken)
                            if name is not None:
                                data["name"] = name
                                save_custom_map(data, old_name)
                                last_saved = copy.deepcopy(data)
                                open_map(last_saved)
                                message = "Saved " + name
                            else:
                                message = ""
                        message_timer = 240
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = None
            elif event.type == pygame.MOUSEMOTION and dragging is not None:
                points[dragging] = snap(event.pos)
