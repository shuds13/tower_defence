from .base import Map, house1_img, house2_img, is_rect_out_box, tree1_img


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
