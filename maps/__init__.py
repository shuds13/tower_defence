from .base import Map, MoneyBag, Removable, img_dict, removable_names
from .simple import PicnicPlace, Staircase, Diamond, Valley, Square, Vase, Eagle, Distortion, Creek, Tangle, NKKK, AAA, BBB
from .spiral import Spiral
from .pentagram import Pentagram, Pentagram2, Pentagram3
from .castle import Castle
from .village import Village
from .dark_forest import DarkForest
from .hermit import Hermit, Hermit2
from .suburbia import Suburbia
from .catacombs import Catacombs
from .isthmus import Isthmus
from .haunted import Haunted
from .serpent import Serpent
from .cave import Cave
from .old_oak import OldOak
from .cloisters import Cloisters
from .stronghold import Stronghold, Drawbridge
from .deep_space import DeepSpace
from .custom import CustomMap

map_classes  = [PicnicPlace, Spiral, Staircase, Diamond, Valley, Square,
                Village, Vase, Castle, Pentagram3, Distortion, DarkForest,
                Tangle, Hermit, Suburbia, Isthmus, Creek, Catacombs, Serpent, Haunted, Cave, OldOak, Cloisters, DeepSpace, Stronghold] #, AAA, BBB]

difficulty  = {1: "Easy", 2: "Medium", 3: "Hard", 4: "Expert"}

# The menu imports map_classes and difficulty, so it must come after them
from .menu import map_window, draw_map_window, map_select


def _all_subclasses(cls):
    for sub in cls.__subclasses__():
        yield sub
        yield from _all_subclasses(sub)


# Saved profiles pickle map classes and removables as maps.<Name>, so keep that name
# whichever file in this package defines them.
for _cls in [Map, Removable, MoneyBag, Drawbridge, *_all_subclasses(Map)]:
    _cls.__module__ = __name__
