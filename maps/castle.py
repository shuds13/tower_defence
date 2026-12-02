import pygame
from .base import Map, is_rect_in_box


class Castle(Map):
    def __init__(self):
        super().__init__()
        self.name = "Castle"
        self.difficulty = 2
        self.background_color = (92, 64, 51) # (193, 154, 107) #(184, 115, 51) # (50, 25, 0)
        self.path_thickness = 20
        self.path_color = (0,0,0) # (92, 64, 51)  # (0, 211, 211)
        self.darkpath = True
        self.color_inside = (193, 154, 107)

        self.castle_path = [
            (100, 550), # Bottom left of the castle
            (100, 350), # Left tower start
            (175, 250), # Left tower top
            (250, 350), # Left tower end
            (250, 150), # Middle tower start
            (350, 50),  # Middle tower top
            (450, 150), # Middle tower end
            (450, 350), # Right tower start
            (525, 250), # Right tower top
            (600, 350), # Right tower end
            (600, 550), # Bottom right of the castle
            (400, 550), # Right side of the door
            (400, 450), # Right Top of the door
            (350, 400), # Top of the door
            (300, 450), # Left Top of the door
            (300, 550), # Left side of the door
            (100, 550)  # Back to the start
        ]

        self.paths = [self.castle_path]

        self.door_color = (165, 42, 42) #(0,0,0)
        self.window_color = (0,0,0)

        self.door = [
            (400, 550), # Right side of the door
            (400, 450), # Right Top of the door
            (350, 400), # Top of the door
            (300, 450), # Left Top of the door
            (300, 550), # Left side of the door
            (400, 550), # Right side of the door
        ]
        self.doorbox = (300, 400, 400, 550)

        self.middle_window = [
            (320, 300), # Left tower end
            (320, 150), # Middle tower start
            (350, 100),  # Middle tower top
            (380, 150), # Middle tower end
            (380, 300), # Right tower start
            (320, 300), # Left tower end
        ]
        self.middle_window_box = (320, 125, 380, 300)

        self.left_window = [
            (140, 500), # Bottom left of the castle
            (140, 350), # Left tower start
            (175, 300), # Left tower top
            (210, 350), # Left tower end
            (210, 500), # Middle tower start
            (140, 500), # Bottom left of the castle

        ]
        self.left_window_box = (140, 325, 210, 500)

        self.right_window = [
            (140+350, 500), # Bottom left of the castle
            (140+350, 350), # Left tower start
            (175+350, 300), # Left tower top
            (210+350, 350), # Left tower end
            (210+350, 500), # Middle tower start
            (140+350, 500), # Bottom left of the castle
        ]
        self.right_window_box = (490, 325, 560, 500)


    # May make so can only place on inside of castle - or in dark areas (door and windows)
    def paint_features(self, window):
        #door_color = (165, 42, 42) #(0,0,0)
        pygame.draw.polygon(window, self.color_inside, self.castle_path)

        pygame.draw.polygon(window, self.door_color, self.door)
        pygame.draw.polygon(window, self.window_color, self.middle_window)  # windows prob make black
        pygame.draw.polygon(window, self.window_color, self.left_window)  # windows prob make black
        pygame.draw.polygon(window, self.window_color, self.right_window)  # windows prob make black

    def can_I_place(self, pos, w, h):
        # Bounding box round polygon is too high at peak, so do manually.
        #if (
            #in_shape(pos, self.door)
            #or in_shape(pos, self.left_window)
            #or in_shape(pos, self.right_window)
            #or in_shape(pos, self.middle_window)
        #):
            #return True
        #print(pos)
        if is_rect_in_box(pos[0], pos[1], w, h, self.doorbox):
            return True
        if is_rect_in_box(pos[0], pos[1], w, h, self.left_window_box):
            return True
        if is_rect_in_box(pos[0], pos[1], w, h, self.right_window_box):
            return True
        if is_rect_in_box(pos[0], pos[1], w, h, self.middle_window_box):
            return True
        return False
