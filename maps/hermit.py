from .base import Map, Removable, bigtree_img, darkmode_img, house3_img, img_dict, is_rect_out_box, lightmode_img


class Hermit(Map):
    def __init__(self):
        super().__init__()
        self.name = "Hermit's House"
        self.difficulty = 2
        #self.background_color =  (69, 75, 27) # original
        self.background_color =  (240, 255, 255) # snowy/alpine (kind of like but maybe too bright)
        self.font_color = (0, 0, 0)  # if keep background white then font black (not sure I will cos too bright)
        #self.background_color =  (114, 47, 55) # (Wine) I like this color but maybe not for this map
        #self.background_color =  (99, 3, 48) # again I like but prob not for this map
        #self.background_color = (103, 49, 71) # same again
        #self.background_color = (25, 25, 112) # Again   (128, 70, 27)

         # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (96, 130, 182) # (178, 190, 181)

        path1 = [(350, 0), (350, 100), (200, 100), (200, 300), (130, 300), (130, 450),
                 (270, 450), (270, 300), (130, 300), (130, 450), (80, 450), (80, 600)]

        path2 = [(350, 0), (350, 100), (200, 100), (200, 300), (270, 300), (270, 450),
                 (130, 450), (130, 300), (270, 300),(270, 450), (320, 450), (320, 600)]

        path3 = [(350, 0), (350, 100), (500, 100), (500, 300), (430, 300), (430, 450),
                 (570, 450), (570, 300), (430, 300), (430, 450), (380, 450), (380, 600)]

        path4 = [(350, 0), (350, 100), (500, 100), (500, 300), (570, 300), (570, 450),
                 (430, 450), (430, 300), (570, 300), (570, 450), (620, 450), (620, 600)]

        self.paths = [path1, path2, path3, path4]

        self.tree1 = (215, 110, 90, 180)
        self.tree2 = (400, 110, 90, 180)
        self.house = (270, 300, 160, 140)
        self.obstacles = [self.tree1, self.tree2, self.house]
        self.dark_mode = False
        self.ldmode_rect = None

    def paint_features(self, window):
        window.blit(bigtree_img, self.tree1)
        window.blit(bigtree_img, self.tree2)
        window.blit(house3_img, self.house)

        mpos = (610, 40)
        if not self.dark_mode:
            ldmode_image = lightmode_img
        else:
            ldmode_image = darkmode_img
        self.ldmode_rect = ldmode_image.get_rect(center=mpos)
        window.blit(ldmode_image, self.ldmode_rect.topleft)

    def can_I_place(self, pos, w, h):
        for obstacle in self.obstacles:
            if not is_rect_out_box(pos[0], pos[1], w, h, obstacle, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        return self.obstacles

    def background_mod(self, pos, window):
        if self.ldmode_rect.collidepoint(pos):
            if self.dark_mode:
                self.background_color =  (240, 255, 255)
                self.font_color = (0, 0, 0)
            else:
                self.background_color = (12, 12, 50)
                self.font_color = (255, 255, 255)
            self.dark_mode = not self.dark_mode


class Hermit2(Map):
    def __init__(self):
        super().__init__()
        self.name = "Hermit's House 2"
        self.difficulty = 2
        #self.background_color =  (69, 75, 27) # original
        #self.background_color =  (240, 255, 255) # snowy/alpine (kind of like but maybe too bright)
        #self.background_color =  (114, 47, 55) # (Wine) I like this color but maybe not for this map
        self.background_color =  (99, 3, 48) # again I like but prob not for this map
        #self.background_color = (103, 49, 71) # same again
        #self.background_color = (25, 25, 112) # Again   (128, 70, 27)

         # (53, 94, 59)  # (0, 158, 96)
        self.path_thickness = 20
        self.path_color = (96, 130, 182) # (178, 190, 181)

        path1 = [(350, 0), (350, 100), (200, 100), (200, 300), (130, 300), (130, 450),
                 (270, 450), (270, 300), (130, 300), (130, 450), (80, 450), (80, 600)]

        path2 = [(350, 0), (350, 100), (200, 100), (200, 300), (270, 300), (270, 450),
                 (130, 450), (130, 300), (270, 300),(270, 450), (320, 450), (320, 600)]

        path3 = [(350, 0), (350, 100), (500, 100), (500, 300), (430, 300), (430, 450),
                 (570, 450), (570, 300), (430, 300), (430, 450), (380, 450), (380, 600)]

        path4 = [(350, 0), (350, 100), (500, 100), (500, 300), (570, 300), (570, 450),
                 (430, 450), (430, 300), (570, 300), (570, 450), (620, 450), (620, 600)]

        self.paths = [path1, path2, path3, path4]

        self.tree1 = Removable((215, 110, 90, 180), 500, "bigtree_img")
        self.tree2 = Removable((400, 110, 90, 180), 500, "bigtree_img")
        self.house = Removable((270, 300, 160, 140), 1000, "house3_img")
        self.removables = [self.tree1, self.tree2, self.house]

        #self.obstacles = [self.tree1.loc, self.tree2.loc, self.house.loc]

    def paint_features(self, window):
        #window.blit(bigtree_img, self.tree1.loc)
        #window.blit(bigtree_img, self.tree2.loc)
        #window.blit(house3_img, self.house.loc)

        # could be obstaclte being a superset of removables but for this test all removable.
        #for ob in self.obstacles:
        for ob in self.removables:
            window.blit(img_dict[ob.img], ob.loc)


    def can_I_place(self, pos, w, h):
        #for obstacle in self.obstacles:
        #print(f"{self.removables=}")
        for obstacle in self.removables:
            if not is_rect_out_box(pos[0], pos[1], w, h, obstacle.loc, wh=True):
                return False
        return True

    def barriers(self):
        """A list of barriers"""
        #return self.obstacles
        #return self.removables
        return [removable.loc for removable in self.removables]

    def get_removables(self):
        return self.removables

    def set_removables(self, removables):
        self.removables = removables

    def remove(self, rem, display, window):
        super().remove(rem, display, window)
        self.removables.remove(rem)
