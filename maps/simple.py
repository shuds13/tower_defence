from .base import Map, Removable, img_dict, is_rect_out_box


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
        self.darkpath = True  # dark water, so the ninja throws the light shuriken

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
