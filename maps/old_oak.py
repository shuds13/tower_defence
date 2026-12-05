from .base import Map, smooth_path


class OldOak(Map):
    """Four branches of an old oak, joining into a trunk that runs down to the exit."""
    def __init__(self):
        super().__init__()
        self.name = "Old Oak"
        self.difficulty = 2
        self.round_joints = True
        self.background_color = (60, 20, 15)
        self.path_color = (230, 110, 30)
        self.path_thickness = 18
        # Enemies take turns between the branches
        self.paths = [smooth_path(points) for points in [
            [(0, 163), (165, 178), (160, 306), (282, 453), (345, 470), (345, 600)],
            [(0, 368), (141, 315), (283, 474), (328, 473), (329, 600)],
            [(700, 192), (515, 182), (527, 310), (404, 456), (354, 468), (358, 600)],
            [(700, 364), (542, 325), (413, 470), (367, 475), (373, 600)]]]
