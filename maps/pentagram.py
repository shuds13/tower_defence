import pygame
from .base import Map, Removable, img_dict, is_rect_in_box, is_rect_out_box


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
