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
    return {"name": "", "difficulty": 2, "smooth": True, "theme": 0, "thickness": 18, "alternate": False, "paths": [[]]}


def normalise(data):
    """Fill in anything missing (maps saved before multiple paths have a single "points" list)"""
    data = dict(new_map_data(), **data)
    if "points" in data:
        data["paths"] = [data.pop("points")]
    data["paths"] = [[tuple(p) for p in path] for path in data["paths"]] or [[]]
    return data


def build_path(points, smooth):
    points = [tuple(p) for p in points]
    if smooth and len(points) > 2:
        return smooth_path(points)
    return points


class CustomMap(Map):
    def __init__(self, data):
        super().__init__()
        data = normalise(data)
        self.data = data
        self.name = data["name"]
        self.difficulty = data["difficulty"]
        _, self.background_color, self.path_color, self.font_color = themes[data["theme"] % len(themes)]
        self.path_thickness = data["thickness"]
        self.round_joints = data["smooth"]
        # Alternate: each level uses the next path. Otherwise enemies take turns between the paths.
        self.alternate_paths = data["alternate"]
        self.paths = [build_path(path, self.round_joints) for path in data["paths"] if len(path) >= 2]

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
            data = normalise(data)
            if data["name"] and any(len(path) >= 2 for path in data["paths"]):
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
