"""Main menu. For now it shows the title and two test buttons; the real menu comes in step 3."""
import pygame

from gui.app import HEIGHT, WIDTH, Scene
from gui.widgets import MUTED_TEXT_COLOR, TITLE_COLOR, Button, draw_text

BUTTON_WIDTH, BUTTON_HEIGHT = 240, 56


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.clicks = 0

        left = WIDTH // 2 - BUTTON_WIDTH // 2
        self.buttons = [
            Button((left, 340, BUTTON_WIDTH, BUTTON_HEIGHT), "Click me", self.on_test_click),
            Button((left, 410, BUTTON_WIDTH, BUTTON_HEIGHT), "Quit", self.app.quit),
        ]

    def on_test_click(self):
        self.clicks += 1
        print(f"Button clicked! ({self.clicks})")

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.quit()
        for button in self.buttons:
            button.handle_event(event)

    def draw(self, screen):
        draw_text(screen, "Text RPG", (WIDTH // 2, 180), "title", TITLE_COLOR, anchor="center")
        draw_text(screen, f"Clicks: {self.clicks}", (WIDTH // 2, 280), "normal",
                  MUTED_TEXT_COLOR, anchor="center")
        for button in self.buttons:
            button.draw(screen)
        draw_text(screen, "Press Esc to quit", (WIDTH // 2, HEIGHT - 40), "small",
                  MUTED_TEXT_COLOR, anchor="center")
