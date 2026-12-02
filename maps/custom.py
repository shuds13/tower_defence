"""Maps made in the map maker, stored as JSON in custom_maps/."""
import json
import os
import re
from .base import Map, smooth_path

CUSTOM_DIR = 'custom_maps'
AREA = (700, 600)  # map area (the side panel is to the right)

# name, background, path, text colour (lives/money)
themes = [
    ("Meadow", (60, 140, 60), (196, 180, 84), (255, 255, 255)),
    ("Desert", (222, 196, 140), (160, 110, 60), (0, 0, 0)),
    ("Ocean", (0, 71, 171), (0, 163, 108), (255, 255, 255)),
    ("Night", (25, 25, 50), (120, 120, 160), (255, 255, 255)),
    ("Snow", (235, 240, 245), (140, 170, 200), (0, 0, 0)),
    ("Lava", (60, 20, 15), (230, 110, 30), (255, 255, 255)),
    ("Cave", (46, 40, 38), (150, 130, 102), (255, 255, 255)),
]

thickness_range = (10, 30)


def new_map_data():
    return {"name": "", "difficulty": 2, "smooth": True, "theme": 0, "thickness": 18, "points": []}


def build_path(points, smooth):
    points = [tuple(p) for p in points]
    if smooth and len(points) > 2:
        return smooth_path(points)
    return points


class CustomMap(Map):
    def __init__(self, data):
        super().__init__()
        self.data = data
        self.name = data["name"]
        self.difficulty = data.get("difficulty", 2)
        _, self.background_color, self.path_color, self.font_color = themes[data.get("theme", 0) % len(themes)]
        self.path_thickness = data.get("thickness", 18)
        self.round_joints = data.get("smooth", True)
        self.paths = [build_path(data["points"], self.round_joints)]

    def progress_key(self):
        # One class for every custom map, so crowns are recorded by name
        return "custom:" + self.name

    def fresh(self):
        return CustomMap(self.data)


def file_name(name):
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "map"
    return os.path.join(CUSTOM_DIR, slug + ".json")


def load_custom_maps():
    """The saved custom maps' data, sorted by name (files that cannot be read are skipped)"""
    if not os.path.isdir(CUSTOM_DIR):
        return []
    maps = []
    for fname in sorted(os.listdir(CUSTOM_DIR)):
        if not fname.endswith(".json"):
            continue
        try:
            with open(os.path.join(CUSTOM_DIR, fname)) as f:
                data = json.load(f)
            if data.get("name") and len(data.get("points", [])) >= 2:
                maps.append(data)
        except (OSError, ValueError, AttributeError):
            print(f"Could not load custom map {fname}")
    return sorted(maps, key=lambda d: d["name"].lower())


def save_custom_map(data, old_name=None):
    os.makedirs(CUSTOM_DIR, exist_ok=True)
    if old_name and file_name(old_name) != file_name(data["name"]):
        delete_custom_map(old_name)
    with open(file_name(data["name"]), "w") as f:
        json.dump(data, f, indent=1)


def delete_custom_map(name):
    path = file_name(name)
    if os.path.exists(path):
        os.remove(path)
