"""Playing on a touch screen: set-up for Android, aiming towers with a finger, and an on-screen keyboard.

Switched on by itself on Android. To try the touch controls on a computer: TD_TOUCH=1 python play.py
"""
import os
import sys
import pygame

android = hasattr(sys, 'getandroidapilevel') or 'ANDROID_ARGUMENT' in os.environ or 'ANDROID_ROOT' in os.environ
on = android or os.environ.get('TD_TOUCH') == '1'

if android:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))  # pictures, sounds and profiles are found from here
    os.environ.setdefault('SDL_IOS_ORIENTATIONS', 'LandscapeLeft LandscapeRight')  # SDL uses this one on Android too
    os.environ.setdefault('SDL_ANDROID_TRAP_BACK_BUTTON', '1')  # the back button arrives as a key

AIM_HEIGHT = 40  # how far above the finger a tower is held, so it can be seen
AIM_DELAY, AIM_RISE = 150, 150  # ms before it rises, so a quick tap places right where tapped, and ms to rise


def open_window(size):
    """The game window. On Android it fills the screen, and touches are converted to game positions."""
    if not android:
        return pygame.display.set_mode(size)
    window = pygame.display.set_mode(size, pygame.FULLSCREEN | pygame.SCALED)
    pygame.key.stop_text_input()  # keep the system keyboard away: ask_text draws its own
    return window


def is_back(event):
    """Escape, or Android's back button"""
    return event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_AC_BACK)


def aim(pos, pressed_at):
    """Where a tower is held for a finger at pos, pressed at that time (ms)"""
    x, y = pos
    rise = min(1, max(0, (pygame.time.get_ticks() - pressed_at - AIM_DELAY) / AIM_RISE))
    # Less near the bottom, so the bottom edge can be reached
    height = min(AIM_HEIGHT, max(0, pygame.display.get_surface().get_height() - y))
    return round(x), round(y - height * rise)


class Pacer:
    """Keeps the game to its speed: when it falls behind, some frames are not drawn"""
    most_skipped = 4  # in a row

    def __init__(self):
        self.due = pygame.time.get_ticks()  # when this frame should have started
        self.step = 0  # ms
        self.skipped = 0

    def show(self, can_skip):
        """Whether to draw this frame"""
        behind = pygame.time.get_ticks() - self.due > self.step
        if can_skip and behind and self.skipped < self.most_skipped:
            self.skipped += 1
            return False
        self.skipped = 0
        return True

    def wait(self, frames_per_second):
        """Wait until the next frame is due"""
        self.step = 1000 / frames_per_second
        self.due += self.step
        now = pygame.time.get_ticks()
        if now < self.due:
            pygame.time.wait(int(self.due - now))
        elif now - self.due > 250:  # far behind, or back from a menu: do not rush to catch up
            self.due = now


def ask_text(surface, title, text, submit, max_length=20):
    """Type a name on a keyboard drawn on the screen. submit(text) returns (result, error message).
    Returns the result once there is no error, or None if cancelled."""
    rows = ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm"]
    font, small = pygame.font.Font(None, 40), pygame.font.Font(None, 30)
    key_w, key_h, gap = 78, 66, 8
    shift, error = not text, ""
    clock = pygame.time.Clock()

    keys = []  # (rect, what it types or does)
    for r, row in enumerate(rows):
        x = (surface.get_width() - len(row) * (key_w + gap) + gap) // 2
        for i, letter in enumerate(row):
            keys.append((pygame.Rect(x + i * (key_w + gap), 190 + r * (key_h + gap), key_w, key_h), letter))
    y = 190 + 3 * (key_h + gap)
    keys.append((pygame.Rect(24, y, 110, key_h), "Shift"))
    keys.append((pygame.Rect(766, y, 110, key_h), "Delete"))
    y += key_h + gap
    keys += [(pygame.Rect(60, y, 170, key_h), "Cancel"), (pygame.Rect(250, y, 400, key_h), " "),
             (pygame.Rect(670, y, 170, key_h), "OK")]
    colors = {"Cancel": (90, 90, 110), "OK": (0, 140, 60), "Delete": (150, 60, 50)}

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.event.post(event)
                return None
            if is_back(event):
                return None
            if event.type != pygame.MOUSEBUTTONDOWN:
                continue
            key = next((k for rect, k in keys if rect.inflate(gap, gap).collidepoint(event.pos)), None)
            if key == "Cancel":
                return None
            if key == "OK":
                if not text.strip():
                    error = "Enter a name"
                    continue
                result, error = submit(text.strip())
                if result is not None:
                    return result
            elif key == "Shift":
                shift = not shift
            elif key == "Delete":
                text = text[:-1]
            elif key is not None and len(text) < max_length:
                text += key.upper() if shift else key
                shift = False

        surface.fill((54, 69, 79))
        surface.blit(small.render(title, True, (250, 249, 246)), (60, 30))
        field = pygame.Rect(60, 62, 780, 56)
        pygame.draw.rect(surface, (255, 255, 255), field, border_radius=6)
        surface.blit(font.render(text + "|", True, (0, 0, 0)), (field.x + 14, field.y + 15))
        surface.blit(small.render(error, True, (255, 150, 140)), (60, 134))
        for rect, key in keys:
            color = (214, 158, 46) if key == "Shift" and shift else colors.get(key, (30, 40, 48))
            pygame.draw.rect(surface, color, rect, border_radius=8)
            label = key.upper() if shift and len(key) == 1 else {" ": "Space"}.get(key, key)
            image = (font if len(label) == 1 else small).render(label, True, (255, 255, 255))
            surface.blit(image, image.get_rect(center=rect.center))
        pygame.display.flip()
        clock.tick(60)
