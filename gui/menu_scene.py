"""Main menu and the new game screen where the player types a name."""
import pygame

from gui.app import HEIGHT, WIDTH, Scene
from gui.town_scene import TownScene
from gui.widgets import ERROR_COLOR, MUTED_TEXT_COLOR, TITLE_COLOR, Button, TextInput, draw_text
from player import create_player
from save import SaveError, load_game

BUTTON_WIDTH, BUTTON_HEIGHT = 240, 56
BUTTON_LEFT = WIDTH // 2 - BUTTON_WIDTH // 2


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.error = ""
        self.buttons = [
            Button((BUTTON_LEFT, 300, BUTTON_WIDTH, BUTTON_HEIGHT), "New Game", self.new_game),
            Button((BUTTON_LEFT, 370, BUTTON_WIDTH, BUTTON_HEIGHT), "Load Game", self.load_game),
            Button((BUTTON_LEFT, 440, BUTTON_WIDTH, BUTTON_HEIGHT), "Quit", self.app.quit),
        ]

    def new_game(self):
        self.app.change_scene(NewGameScene(self.app))

    def load_game(self):
        try:
            player = load_game()
        except SaveError as error:
            if isinstance(error.__cause__, FileNotFoundError):
                self.error = "No saved game found."
            else:
                self.error = f"Could not load save game: {error}"
            return
        self.app.change_scene(TownScene(self.app, player))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.quit()
        for button in self.buttons:
            button.handle_event(event)

    def draw(self, screen):
        draw_text(screen, "Text RPG", (WIDTH // 2, 170), "title", TITLE_COLOR, anchor="center")
        for button in self.buttons:
            button.draw(screen)
        if self.error:
            draw_text(screen, self.error, (WIDTH // 2, 540), "small", ERROR_COLOR, anchor="center")


class NewGameScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.error = ""
        self.name_input = TextInput((WIDTH // 2 - 200, 270, 400, 56), self.start)
        self.buttons = [
            Button((WIDTH // 2 - 250, 370, 240, BUTTON_HEIGHT), "Start", self.on_start_click),
            Button((WIDTH // 2 + 10, 370, 240, BUTTON_HEIGHT), "Back", self.back),
        ]

    def on_start_click(self):
        self.start(self.name_input.text)

    def start(self, name):
        try:
            player = create_player(name)
        except ValueError as error:
            self.error = str(error)
            return
        self.app.change_scene(TownScene(self.app, player))

    def back(self):
        self.app.change_scene(MenuScene(self.app))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.back()
            return
        self.name_input.handle_event(event)
        for button in self.buttons:
            button.handle_event(event)

    def update(self, dt):
        self.name_input.update(dt)

    def draw(self, screen):
        draw_text(screen, "New Game", (WIDTH // 2, 150), "large", TITLE_COLOR, anchor="center")
        draw_text(screen, "Enter your name:", (WIDTH // 2, 240), "normal",
                  MUTED_TEXT_COLOR, anchor="center")
        self.name_input.draw(screen)
        for button in self.buttons:
            button.draw(screen)
        if self.error:
            draw_text(screen, self.error, (WIDTH // 2, 460), "small", ERROR_COLOR, anchor="center")
        draw_text(screen, "Press Enter to start, Esc to go back", (WIDTH // 2, HEIGHT - 40),
                  "small", MUTED_TEXT_COLOR, anchor="center")
