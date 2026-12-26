import glob
import pygame
import maps
import touch
import pickle
from pathlib import Path
import os

def new_profile(screen):
    if touch.on:
        return touch.ask_text(screen, "New profile name", "", save_profile)
    screen_width, screen_height = 600, 150
    pygame.display.set_caption("Create New Profile")
    font = pygame.font.Font(None, 40)
    clock = pygame.time.Clock()

    input_active = True
    user_text = ''
    base_prompt = 'Enter Profile Name: '
    error_message = ''

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            elif event.type == pygame.KEYDOWN:
                if input_active:
                    if event.key == pygame.K_RETURN:
                        # Attempt to save profile
                        if not user_text:
                            return  # Do nothing if user_text is empty
                        account, message = save_profile(user_text)
                        if account is not None:
                            return account
                        else:
                            error_message = message
                            user_text = ''  # Clear input for new entry
                    elif event.key == pygame.K_BACKSPACE:
                        user_text = user_text[:-1]
                    else:
                        user_text += event.unicode

        screen.fill((255, 255, 255))
        text_surface = font.render(base_prompt + user_text, True, (0, 0, 0))
        error_surface = font.render(error_message, True, (255, 0, 0))
        screen.blit(text_surface, (50, 50))
        screen.blit(error_surface, (50, 100))
        pygame.display.flip()
        clock.tick(60)


def save_profile(profile_name):
    if not os.path.exists('profiles'):
        os.makedirs('profiles')
    file_path = f'profiles/{profile_name}.pkl'
    if os.path.exists(file_path):
        # Return False with an error message if the file already exists
        return None, "Profile already exists. Please enter a different name."
    account = Account(name=profile_name)
    account.save()
    return account, ''


# Function to load a selected profile
def load_profile(filename):
    with open(f'profiles/{filename}', 'rb') as file:
        return pickle.load(file)


def load_most_recent_profile():
    filename = max(glob.iglob('profiles/*.pkl'), key=os.path.getmtime)
    with open(f'{filename}', 'rb') as file:
        # To do following need to make a change - maybe save datetime
        account = pickle.load(file)
        #account.save()  # To be most recent even if no changes are made.
        return account


def profile_menu(screen):
    # Window settings
    screen_width, screen_height = 600, 400
    pygame.display.set_caption("Profile Loader")
    font = pygame.font.Font(None, 36)

    # TODO: Fow now I'm making profiles dir but will make if does not exist

    # Load profile names from the 'profiles' directory
    profile_files = [f for f in os.listdir('profiles') if f.endswith('.pkl')]
    profiles = []

    # Main loop
    running = True
    selected_profile = None
    back_rect = None
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif touch.on and touch.is_back(event):
                return None
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                if back_rect and back_rect.collidepoint(event.pos):
                    return None
                for i, profile in enumerate(profiles):
                    if profile['rect'].collidepoint(mouse_x, mouse_y):
                        selected_profile = load_profile(profile_files[i])
                        #print(f"Loaded profile: {selected_profile}")
                        break
        if selected_profile is not None:
            break

        screen.fill((255, 255, 255))

        # Display profile names
        profiles = []
        y = 20
        for filename in profile_files:
            text_surface = font.render(os.path.splitext(filename)[0], True, (0, 0, 0))
            text_rect = text_surface.get_rect(topleft=(20, y))
            screen.blit(text_surface, text_rect)
            if touch.on:  # the whole row can be tapped
                text_rect = pygame.Rect(10, y - 8, 600, 40)
            profiles.append({'filename': filename, 'rect': text_rect})
            y += 40
        if touch.on:
            back_rect = pygame.draw.rect(screen, (90, 90, 110), (700, 510, 170, 60), border_radius=8)
            back_text = font.render("Back", True, (255, 255, 255))
            screen.blit(back_text, back_text.get_rect(center=back_rect.center))
        pygame.display.flip()
    return selected_profile


class Account():
    """Class to handle user profiles"""
    def __init__(self, name='Guest'):
        self.name = name
        self.maps_complete = []
        self.maps_aced = []
        self.maps_complete_extended = []  # maps where all levels (beyond the first crown) are done
        self.maps_in_progress = {}

    def failed_map(self, gmap):
        self.maps_in_progress.pop(gmap.name, None)

    # map is keyword, use gmap (game map)
    # Crowns are recorded by gmap.progress_key(): the class for built-in maps, the name for custom maps
    def complete_map(self, gmap, aced=False):
        key = gmap.progress_key()
        if not key in self.maps_complete:
            self.maps_complete.append(key)
        if aced:
            if not key in self.maps_aced:
                self.maps_aced.append(key)
        self.maps_in_progress.pop(gmap.name, None)

    def has_crown(self, gmap):
        return gmap.progress_key() in self.maps_complete

    def has_ace(self, gmap):
        return gmap.progress_key() in self.maps_aced

    def has_extended_crown(self, gmap):
        return gmap.progress_key() in getattr(self, 'maps_complete_extended', [])  # older profiles lack this

    def complete_map_extended(self, gmap):
        if not hasattr(self, 'maps_complete_extended'):
            self.maps_complete_extended = []
        if not gmap.progress_key() in self.maps_complete_extended:
            self.maps_complete_extended.append(gmap.progress_key())
        self.maps_in_progress.pop(gmap.name, None)

    def save_map(self, gmap, game):
        #print(f"Saving map {gmap} as level {game.level}")
        self.maps_in_progress[gmap] = game

    def save(self):
        #print(f'saving game {self.name}')
        path=Path.cwd() / Path("profiles")
        with Path(path / Path(self.name + ".pkl")).open("wb") as f:
            pickle.dump(self, f)
