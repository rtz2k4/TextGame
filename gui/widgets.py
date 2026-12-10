"""Shared colors, text drawing and reusable widgets (buttons, ...)."""
import pygame

# ----- Colors -----
TEXT_COLOR = (230, 232, 240)
MUTED_TEXT_COLOR = (150, 155, 170)
TITLE_COLOR = (235, 200, 90)
ERROR_COLOR = (235, 110, 110)
SUCCESS_COLOR = (120, 210, 140)

PANEL_COLOR = (34, 37, 52)
PANEL_BORDER_COLOR = (70, 76, 104)
BAR_BACKGROUND_COLOR = (20, 22, 30)
HEALTH_HIGH_COLOR = (90, 190, 110)
HEALTH_MID_COLOR = (225, 185, 70)
HEALTH_LOW_COLOR = (215, 85, 85)
XP_COLOR = (90, 140, 230)
COIN_COLOR = (235, 200, 90)

RARITY_COLORS = {
    "Common": (170, 175, 185),
    "Rare": (90, 150, 240),
    "Epic": (175, 110, 230),
    "Legendary": (240, 170, 60),
}

BUTTON_COLOR = (52, 58, 82)
BUTTON_HOVER_COLOR = (72, 82, 118)
BUTTON_PRESSED_COLOR = (40, 44, 64)
BUTTON_DISABLED_COLOR = (38, 40, 50)
BUTTON_BORDER_COLOR = (110, 120, 160)

INPUT_COLOR = (34, 37, 52)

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


def wrap_text(text, size, max_width):
    """Split text into lines that each fit in max_width pixels."""
    font = get_font(size)
    lines = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}" if current else word
        if current and font.size(candidate)[0] > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    lines.append(current)
    return lines


def draw_panel(screen, rect):
    """Draw a rounded background box that groups related things."""
    pygame.draw.rect(screen, PANEL_COLOR, rect, border_radius=12)
    pygame.draw.rect(screen, PANEL_BORDER_COLOR, rect, width=2, border_radius=12)


def health_color(value, max_value):
    """Green when healthy, yellow below half, red below a quarter."""
    ratio = value / max_value if max_value else 0
    if ratio > 0.5:
        return HEALTH_HIGH_COLOR
    if ratio > 0.25:
        return HEALTH_MID_COLOR
    return HEALTH_LOW_COLOR


def draw_bar(screen, rect, value, max_value, color, label=""):
    """Draw a bar filled in proportion to value / max_value, with an optional label inside."""
    rect = pygame.Rect(rect)
    pygame.draw.rect(screen, BAR_BACKGROUND_COLOR, rect, border_radius=6)

    ratio = max(0, min(1, value / max_value)) if max_value else 0
    if ratio > 0:
        filled = pygame.Rect(rect.x, rect.y, max(1, int(rect.width * ratio)), rect.height)
        pygame.draw.rect(screen, color, filled, border_radius=6)

    pygame.draw.rect(screen, PANEL_BORDER_COLOR, rect, width=2, border_radius=6)
    if label:
        draw_text(screen, label, rect.center, "small", anchor="center")


def draw_player_summary(screen, player, rect):
    """A one-line panel with the player's coins, attack, defense and health."""
    rect = pygame.Rect(rect)
    draw_panel(screen, rect)
    y = rect.centery
    draw_text(screen, f"Coins {player.coins}", (rect.x + 24, y), color=COIN_COLOR, anchor="midleft")
    draw_text(screen, f"Attack {player.attack}", (rect.x + 200, y), "small", anchor="midleft")
    draw_text(screen, f"Defense {player.defense}", (rect.x + 330, y), "small", anchor="midleft")
    draw_text(screen, "HP", (rect.right - 340, y), "small", MUTED_TEXT_COLOR, anchor="midleft")
    draw_bar(screen, (rect.right - 300, y - 13, 276, 26), player.health, player.max_health,
             health_color(player.health, player.max_health),
             f"{player.health} / {player.max_health}")


class Toast:
    """A short message that appears for a few seconds and then fades out."""

    DURATION = 2.5  # seconds
    FADE = 0.5      # the last seconds of DURATION are spent fading out

    def __init__(self):
        self.text = ""
        self.color = TEXT_COLOR
        self.time_left = 0

    def show(self, text, color=TEXT_COLOR):
        self.text = text
        self.color = color
        self.time_left = self.DURATION

    def update(self, dt):
        self.time_left = max(0, self.time_left - dt)

    def draw(self, screen, center):
        if self.time_left <= 0:
            return
        surface = get_font("normal").render(self.text, True, self.color)
        surface.set_alpha(int(255 * min(1, self.time_left / self.FADE)))
        screen.blit(surface, surface.get_rect(center=center))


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


class TextInput:
    """A box the player can type into. Calls on_submit(text) when Enter is pressed."""

    CURSOR_BLINK = 1.0  # seconds for one on/off cycle of the cursor

    def __init__(self, rect, on_submit, max_length=20, size="normal"):
        self.rect = pygame.Rect(rect)
        self.on_submit = on_submit
        self.max_length = max_length
        self.size = size
        self.text = ""
        self.cursor_timer = 0

    def handle_event(self, event):
        if event.type == pygame.TEXTINPUT:
            if len(self.text) + len(event.text) <= self.max_length:
                self.text += event.text
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.on_submit(self.text)

    def update(self, dt):
        self.cursor_timer = (self.cursor_timer + dt) % self.CURSOR_BLINK

    def draw(self, screen):
        pygame.draw.rect(screen, INPUT_COLOR, self.rect, border_radius=8)
        pygame.draw.rect(screen, BUTTON_BORDER_COLOR, self.rect, width=2, border_radius=8)

        text_pos = (self.rect.x + 14, self.rect.centery)
        text_rect = draw_text(screen, self.text, text_pos, self.size, anchor="midleft")

        if self.cursor_timer < self.CURSOR_BLINK / 2:
            cursor_x = text_rect.right + 2 if self.text else text_pos[0]
            half_height = get_font(self.size).get_height() // 2
            pygame.draw.line(screen, TEXT_COLOR, (cursor_x, self.rect.centery - half_height),
                             (cursor_x, self.rect.centery + half_height), 2)


class MessageLog:
    """A panel of messages that appear letter by letter, like print_slow in the terminal.

    Messages from earlier turns are drawn dimmer so the latest turn stands out.
    """

    CHARS_PER_SECOND = 60
    PADDING = 18
    LINE_SPACING = 6

    def __init__(self, rect, size="small"):
        self.rect = pygame.Rect(rect)
        self.size = size
        self.lines = []          # (text, color, turn)
        self.turn = 0
        self.revealed_lines = 0  # lines shown completely
        self.revealed_chars = 0  # characters shown of the line being typed

    def new_turn(self):
        self.turn += 1

    def add(self, text, color=TEXT_COLOR):
        width = self.rect.width - 2 * self.PADDING
        for line in wrap_text(text.strip(), self.size, width):
            self.lines.append((line, color, self.turn))

    @property
    def busy(self):
        """True while some text is still being typed out."""
        return self.revealed_lines < len(self.lines)

    def skip(self):
        """Show all waiting text at once."""
        self.revealed_lines = len(self.lines)
        self.revealed_chars = 0

    def update(self, dt):
        if not self.busy:
            self.revealed_chars = 0
            return
        self.revealed_chars += dt * self.CHARS_PER_SECOND
        while self.busy and self.revealed_chars >= len(self.lines[self.revealed_lines][0]):
            self.revealed_chars -= len(self.lines[self.revealed_lines][0])
            self.revealed_lines += 1

    def draw(self, screen):
        draw_panel(screen, self.rect)

        visible = self.lines[:self.revealed_lines]
        if self.busy:
            text, color, turn = self.lines[self.revealed_lines]
            visible = visible + [(text[:int(self.revealed_chars)], color, turn)]

        line_height = get_font(self.size).get_height() + self.LINE_SPACING
        max_lines = (self.rect.height - 2 * self.PADDING) // line_height
        for i, (text, color, turn) in enumerate(visible[-max_lines:]):
            if turn < self.turn:
                color = MUTED_TEXT_COLOR
            pos = (self.rect.x + self.PADDING, self.rect.y + self.PADDING + i * line_height)
            draw_text(screen, text, pos, self.size, color)
