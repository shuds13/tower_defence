from .base import Map, bigtree_img, is_rect_out_box, tree1_img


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
