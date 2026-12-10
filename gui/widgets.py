"""Shared colors, text drawing and reusable widgets (buttons, ...)."""
import pygame

# ----- Colors -----
TEXT_COLOR = (230, 232, 240)
MUTED_TEXT_COLOR = (150, 155, 170)
TITLE_COLOR = (235, 200, 90)

BUTTON_COLOR = (52, 58, 82)
BUTTON_HOVER_COLOR = (72, 82, 118)
BUTTON_PRESSED_COLOR = (40, 44, 64)
BUTTON_DISABLED_COLOR = (38, 40, 50)
BUTTON_BORDER_COLOR = (110, 120, 160)

# ----- Fonts -----
FONT_SIZES = {"small": 24, "normal": 32, "large": 48, "title": 96}
_fonts = {}


def get_font(size="normal"):
    """Return the font for a size name from FONT_SIZES. Fonts are created once and reused."""
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, FONT_SIZES[size])
    return _fonts[size]


def draw_text(screen, text, pos, size="normal", color=TEXT_COLOR, anchor="topleft"):
    """Draw text with its anchor point (topleft, center, midtop...) at pos. Return its rect."""
    surface = get_font(size).render(text, True, color)
    rect = surface.get_rect(**{anchor: pos})
    screen.blit(surface, rect)
    return rect


class Button:
    """A clickable rectangle with a label. Calls on_click() when clicked."""

    def __init__(self, rect, text, on_click, size="normal"):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.on_click = on_click
        self.size = size
        self.enabled = True

    def is_hovered(self):
        return self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())

    def handle_event(self, event):
        """Call on_click if this event is a left click released over the button. Return True if so."""
        if (self.enabled and event.type == pygame.MOUSEBUTTONUP and event.button == 1
                and self.rect.collidepoint(event.pos)):
            self.on_click()
            return True
        return False

    def draw(self, screen):
        if not self.enabled:
            color = BUTTON_DISABLED_COLOR
        elif self.is_hovered():
            color = BUTTON_PRESSED_COLOR if pygame.mouse.get_pressed()[0] else BUTTON_HOVER_COLOR
        else:
            color = BUTTON_COLOR

        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, BUTTON_BORDER_COLOR, self.rect, width=2, border_radius=8)
        text_color = TEXT_COLOR if self.enabled else MUTED_TEXT_COLOR
        draw_text(screen, self.text, self.rect.center, self.size, text_color, anchor="center")
