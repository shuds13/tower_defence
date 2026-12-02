import math
import pygame
from .base import Map, Removable, img_dict, is_rect_out_box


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
