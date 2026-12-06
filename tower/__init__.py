from .base import Tower, line_intersects_rect, draw_sight
from .fighter import Fighter
from .burger import Burger, burger5_img
from .wizard import Wizard, wizard5_img
from .glue_gunner import GlueGunner
from .totem import Totem
from .cannon import Cannon, CannonBall
from .ninja import Ninja, Shuriken, RedShuriken

#tower_types = [Fighter, Burger, GlueGunner, Wizard, Cannon, Totem, Ninja]
tower_types = [Fighter, Burger, GlueGunner, Ninja, Wizard, Cannon, Totem]


def _all_subclasses(cls):
    for sub in cls.__subclasses__():
        yield sub
        yield from _all_subclasses(sub)


# Saved games pickle towers as tower.<Name>, so keep that name whichever file in this package defines them.
for _cls in [Tower, *_all_subclasses(Tower)]:
    _cls.__module__ = __name__
