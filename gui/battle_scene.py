"""The battle screen: both fighters, the action buttons and the message log."""
import pygame

from battle import Battle
from gui.app import HEIGHT, WIDTH, Scene
from gui.game_over_scene import GameOverScene
from gui.widgets import (ERROR_COLOR, MUTED_TEXT_COLOR, SUCCESS_COLOR, TEXT_COLOR, TITLE_COLOR,
                         Button, MessageLog, draw_bar, draw_panel, draw_text, health_color)

PLAYER_PANEL = pygame.Rect(40, 30, 420, 210)
ENEMY_PANEL = pygame.Rect(500, 30, 420, 210)
LOG_RECT = (40, 270, 600, 340)

BUTTON_LEFT, BUTTON_TOP = 670, 290
BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_GAP = 250, 56, 16

PLAYER_COLOR = (90, 140, 230)
ENEMY_COLOR = (215, 85, 85)
OVERLAY_COLOR = (0, 0, 0, 170)

# How fast the health bars slide to their new value (fraction of the gap closed per second)
BAR_SPEED = 6


def message_color(message):
    """Pick a color for a battle message so important ones stand out."""
    if "Critical hit" in message or "Level Up" in message:
        return TITLE_COLOR
    if "Congratulations" in message or "found a" in message:
        return SUCCESS_COLOR
    if "Game over" in message:
        return ERROR_COLOR
    return TEXT_COLOR


class BattleScene(Scene):
    def __init__(self, app, player, enemy, town):
        super().__init__(app)
        self.player = player
        self.enemy = enemy
        self.town = town
        self.battle = Battle(player, enemy, app.items)
        self.finished = False
        self.item_menu = None  # ItemMenu while the player is choosing an item

        # The bars show these values and slide towards the real health
        self.shown_player_health = player.health
        self.shown_enemy_health = enemy.health
        self.enemy_max_health = enemy.health

        self.log = MessageLog(LOG_RECT)
        self.log.add(f"A wild {enemy.name} appears!", TITLE_COLOR)

        actions = [("Attack", self.attack), ("Defend", self.defend), ("Use Item", self.open_items)]
        self.action_buttons = [
            Button((BUTTON_LEFT, BUTTON_TOP + i * (BUTTON_HEIGHT + BUTTON_GAP),
                    BUTTON_WIDTH, BUTTON_HEIGHT), f"{i + 1}. {label}", on_click)
            for i, (label, on_click) in enumerate(actions)
        ]
        self.continue_button = Button((BUTTON_LEFT, BUTTON_TOP + 2 * (BUTTON_HEIGHT + BUTTON_GAP),
                                       BUTTON_WIDTH, BUTTON_HEIGHT), "Continue", self.leave)

    # ----- Actions -----
    def show_messages(self, messages, new_turn=True):
        if new_turn:
            self.log.new_turn()
        for message in messages:
            self.log.add(message, message_color(message))

    def attack(self):
        self.show_messages(self.battle.attack())

    def defend(self):
        self.show_messages(self.battle.defend())

    def open_items(self):
        if not self.player.inventory.items:
            self.show_messages(["Your inventory is empty."])
            return
        self.item_menu = ItemMenu(self)

    def use_item(self, index):
        self.item_menu = None
        self.show_messages(self.battle.use_item(index))

    def leave(self):
        if self.player.is_alive():
            self.app.change_scene(self.town)
        else:
            self.app.change_scene(GameOverScene(self.app, self.player, self.enemy))

    def can_act(self):
        return not self.log.busy and not self.battle.is_over()

    # ----- Scene methods -----
    def handle_event(self, event):
        if self.item_menu:
            self.item_menu.handle_event(event)
            return

        # While text is being typed, a click or a key shows it all at once
        if self.log.busy:
            if event.type == pygame.MOUSEBUTTONUP or event.type == pygame.KEYDOWN:
                self.log.skip()
            return

        if self.finished:
            self.continue_button.handle_event(event)
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.leave()
            return

        if not self.can_act():
            return
        if event.type == pygame.KEYDOWN and event.unicode in ("1", "2", "3"):
            self.action_buttons[int(event.unicode) - 1].on_click()
            return
        for button in self.action_buttons:
            button.handle_event(event)

    def update(self, dt):
        self.log.update(dt)

        step = min(1, BAR_SPEED * dt)
        self.shown_player_health += (self.player.health - self.shown_player_health) * step
        self.shown_enemy_health += (self.enemy.health - self.shown_enemy_health) * step

        # Once the last blow has been shown, hand out the rewards (only once)
        if self.battle.is_over() and not self.finished and not self.log.busy:
            self.finished = True
            # Same turn as the last blow, so it stays highlighted next to the result
            self.show_messages(self.battle.finish(), new_turn=False)
            self.continue_button.text = "Continue" if self.player.is_alive() else "Game Over"

        for button in self.action_buttons:
            button.enabled = self.can_act()

    def draw(self, screen):
        self.draw_fighter(screen, PLAYER_PANEL, self.player.name, f"Level {self.player.level}",
                          self.shown_player_health, self.player.health, self.player.max_health,
                          PLAYER_COLOR, circle=True)
        self.draw_fighter(screen, ENEMY_PANEL, self.enemy.name, f"{self.enemy.tier} enemy",
                          self.shown_enemy_health, self.enemy.health, self.enemy_max_health,
                          ENEMY_COLOR, circle=False)
        self.log.draw(screen)

        if self.finished and not self.log.busy:
            self.continue_button.draw(screen)
        else:
            for button in self.action_buttons:
                button.draw(screen)
            if self.log.busy:
                draw_text(screen, "Click to skip", (BUTTON_LEFT + BUTTON_WIDTH // 2, HEIGHT - 40),
                          "small", MUTED_TEXT_COLOR, anchor="center")

        if self.item_menu:
            self.item_menu.draw(screen)

    def draw_fighter(self, screen, panel, name, subtitle, shown_health, health, max_health,
                     color, circle):
        draw_panel(screen, panel)

        # Placeholder picture: a circle for the player, a square for the enemy
        center = (panel.x + 85, panel.centery)
        if circle:
            pygame.draw.circle(screen, color, center, 55)
        else:
            pygame.draw.rect(screen, color, pygame.Rect(0, 0, 110, 110).move(
                center[0] - 55, center[1] - 55), border_radius=10)

        left = panel.x + 170
        draw_text(screen, name, (left, panel.y + 40), "large", TITLE_COLOR)
        draw_text(screen, subtitle, (left, panel.y + 90), "small", MUTED_TEXT_COLOR)

        shown = max(0, shown_health)
        draw_bar(screen, (left, panel.y + 130, 220, 28), shown, max_health,
                 health_color(shown, max_health), f"{max(0, health)} / {max_health}")


class ItemMenu:
    """A box over the battle screen listing the inventory. Items with the same name are grouped."""

    ROW_HEIGHT = 64

    def __init__(self, scene):
        self.scene = scene

        # Group items by name and remember where the first one of each is in the inventory
        groups = {}
        for index, item in enumerate(scene.player.inventory.items):
            if item.name not in groups:
                groups[item.name] = {"index": index, "item": item, "count": 0}
            groups[item.name]["count"] += 1
        self.groups = list(groups.values())

        height = 120 + len(self.groups) * self.ROW_HEIGHT + 70
        self.rect = pygame.Rect(0, 0, 680, height)
        self.rect.center = (WIDTH // 2, HEIGHT // 2)

        self.buttons = []
        for row, group in enumerate(self.groups):
            label = group["item"].name
            if group["count"] > 1:
                label += f" x{group['count']}"
            top = self.rect.y + 90 + row * self.ROW_HEIGHT
            self.buttons.append(Button((self.rect.x + 30, top, 270, 50), label,
                                       lambda index=group["index"]: scene.use_item(index), "small"))

        self.cancel_button = Button((self.rect.centerx - 100, self.rect.bottom - 70, 200, 50),
                                    "Cancel", self.close, "small")

    def close(self):
        self.scene.item_menu = None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.close()
            return
        for button in self.buttons + [self.cancel_button]:
            if button.handle_event(event):
                return

    def draw(self, screen):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(OVERLAY_COLOR)
        screen.blit(overlay, (0, 0))

        draw_panel(screen, self.rect)
        draw_text(screen, "Choose an item", (self.rect.centerx, self.rect.y + 45), "large",
                  TITLE_COLOR, anchor="center")
        for button, group in zip(self.buttons, self.groups):
            button.draw(screen)
            draw_text(screen, group["item"].description,
                      (button.rect.right + 20, button.rect.centery), "small",
                      MUTED_TEXT_COLOR, anchor="midleft")
        self.cancel_button.draw(screen)
