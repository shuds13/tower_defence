import functools
import pygame
import touch


def load_image(path):
    """Load an image, converted to the display format when a window exists (much faster to draw)."""
    image = pygame.image.load(path)
    if pygame.display.get_surface() is not None:
        image = image.convert_alpha()
    return image


@functools.lru_cache(maxsize=None)
def sys_font(name, size, bold=False, italic=False):
    """pygame.font.SysFont, created once per name and size instead of every frame."""
    if touch.on:  # Android has no list of system fonts: use pygame's own, about as wide as the named ones
        return pygame.font.Font(None, round(size * 1.35) if name else size)
    return pygame.font.SysFont(name, size, bold, italic)


card_versions = {}  # in-game sprite: the full picture it was shrunk from, used for the tower card


def sprite(image, size):
    """Smoothly shrunk image for drawing in the game. The full picture, stretched to the same shape,
    is kept for the tower card, so the card is made from it rather than by enlarging the small one."""
    smooth = pygame.transform.smoothscale(image, size)
    width, height = image.get_size()
    card_versions[smooth] = pygame.transform.smoothscale(image, (round(height * size[0] / size[1]), height))
    return smooth
