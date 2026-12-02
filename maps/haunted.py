from .base import Map, Removable, bigtree_img, gravestone_img, img_dict, is_rect_out_box, tree1_img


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
