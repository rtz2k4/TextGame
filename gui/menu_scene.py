"""Main menu. For now it only shows the title; buttons come in a later step."""
import pygame

from gui.app import HEIGHT, WIDTH, Scene

TITLE_COLOR = (235, 200, 90)
HINT_COLOR = (150, 155, 170)


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.title_font = pygame.font.Font(None, 96)
        self.hint_font = pygame.font.Font(None, 32)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.quit()

    def draw(self, screen):
        title = self.title_font.render("Text RPG", True, TITLE_COLOR)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))

        hint = self.hint_font.render("Press Esc to quit", True, HINT_COLOR)
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))
