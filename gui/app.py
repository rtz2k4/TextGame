"""The window, the main loop and switching between scenes."""
import pygame

WIDTH, HEIGHT = 960, 640
FPS = 60
TITLE = "Text RPG"
BACKGROUND = (24, 26, 36)


class Scene:
    """One screen of the game (menu, battle, shop...). Subclasses override these methods."""

    def __init__(self, app):
        self.app = app

    def handle_event(self, event):
        """React to one pygame event (click, key press...)."""

    def update(self, dt):
        """Advance animations. dt is the time since the last frame, in seconds."""

    def draw(self, screen):
        """Draw the scene. The screen is already cleared."""


class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.scene = None
        self.running = False
        # Game data shared by all scenes, loaded once by main_gui.py
        self.enemies = []
        self.items = []

    def change_scene(self, scene):
        self.scene = scene

    def quit(self):
        self.running = False

    def run(self, first_scene):
        self.scene = first_scene
        self.running = True
        while self.running:
            dt = self.clock.tick(FPS) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit()
                else:
                    self.scene.handle_event(event)

            self.scene.update(dt)
            self.screen.fill(BACKGROUND)
            self.scene.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
