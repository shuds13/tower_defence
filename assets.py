import functools
import pygame


def load_image(path):
    """Load an image, converted to the display format when a window exists (much faster to draw)."""
    image = pygame.image.load(path)
    if pygame.display.get_surface() is not None:
        image = image.convert_alpha()
    return image


@functools.lru_cache(maxsize=None)
def sys_font(name, size, bold=False, italic=False):
    """pygame.font.SysFont, created once per name and size instead of every frame."""
    return pygame.font.SysFont(name, size, bold, italic)


card_versions = {}  # in-game sprite: sharp copy of the same size, used for the tower card


def sprite(image, size):
    """Smoothly shrunk image for drawing in the game. A sharp copy is kept for the tower card,
    where the picture is enlarged and smoothing would make it look blurry."""
    smooth = pygame.transform.smoothscale(image, size)
    card_versions[smooth] = pygame.transform.scale(image, size)
    return smooth
