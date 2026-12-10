"""Shown when the player is defeated."""
from gui.app import HEIGHT, WIDTH, Scene
from gui.widgets import ERROR_COLOR, MUTED_TEXT_COLOR, Button, draw_text

BUTTON_WIDTH, BUTTON_HEIGHT = 240, 56


class GameOverScene(Scene):
    def __init__(self, app, player, enemy):
        super().__init__(app)
        self.player = player
        self.enemy = enemy
        left = WIDTH // 2 - BUTTON_WIDTH // 2
        self.buttons = [
            Button((left, 360, BUTTON_WIDTH, BUTTON_HEIGHT), "Main Menu", self.main_menu),
            Button((left, 430, BUTTON_WIDTH, BUTTON_HEIGHT), "Quit", self.app.quit),
        ]

    def main_menu(self):
        # Imported here because menu_scene (through town and battle) imports this module
        from gui.menu_scene import MenuScene
        self.app.change_scene(MenuScene(self.app))

    def handle_event(self, event):
        for button in self.buttons:
            button.handle_event(event)

    def draw(self, screen):
        draw_text(screen, "Game Over", (WIDTH // 2, 190), "title", ERROR_COLOR, anchor="center")
        draw_text(screen, f"{self.player.name} was defeated by the {self.enemy.name} "
                          f"at level {self.player.level}.",
                  (WIDTH // 2, 280), anchor="center")
        draw_text(screen, "Progress since your last save is lost.", (WIDTH // 2, HEIGHT - 40),
                  "small", MUTED_TEXT_COLOR, anchor="center")
        for button in self.buttons:
            button.draw(screen)
