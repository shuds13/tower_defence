import pygame
from .base import Map, is_rect_in_box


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
