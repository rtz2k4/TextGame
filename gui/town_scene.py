"""The town: the player's stats and the main game menu."""
from enemy import pick_enemy
from gui.app import HEIGHT, WIDTH, Scene
from gui.battle_scene import BattleScene
from gui.inventory_scene import InventoryScene
from gui.shop_scene import ShopScene
from gui.widgets import (ERROR_COLOR, MUTED_TEXT_COLOR, SUCCESS_COLOR, TITLE_COLOR, XP_COLOR,
                         Button, Toast, draw_bar, draw_panel, draw_text, health_color)
from save import SAVE_FILE, save_game

PANEL_RECT = (60, 120, 440, 420)
BAR_WIDTH, BAR_HEIGHT = 360, 28

BUTTON_LEFT, BUTTON_TOP = 580, 140
BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_GAP = 300, 56, 16


class TownScene(Scene):
    def __init__(self, app, player):
        super().__init__(app)
        self.player = player
        self.toast = Toast()

        actions = [
            ("Battle", self.battle),
            ("Shop", self.shop),
            ("Inventory", self.inventory),
            ("Save Game", self.save),
            ("Quit", self.app.quit),
        ]
        self.buttons = [
            Button((BUTTON_LEFT, BUTTON_TOP + i * (BUTTON_HEIGHT + BUTTON_GAP),
                    BUTTON_WIDTH, BUTTON_HEIGHT), label, on_click)
            for i, (label, on_click) in enumerate(actions)
        ]

    # ----- Button actions -----
    def battle(self):
        enemy = pick_enemy(self.app.enemies, self.player)
        self.app.change_scene(BattleScene(self.app, self.player, enemy, town=self))

    def shop(self):
        self.app.change_scene(ShopScene(self.app, self.player, town=self))

    def inventory(self):
        self.app.change_scene(InventoryScene(self.app, self.player, town=self))

    def save(self):
        try:
            save_game(self.player)
        except OSError as error:
            self.toast.show(f"Could not save game: {error}", ERROR_COLOR)
            return
        self.toast.show(f"Game saved to {SAVE_FILE}.", SUCCESS_COLOR)

    # ----- Scene methods -----
    def handle_event(self, event):
        for button in self.buttons:
            button.handle_event(event)

    def update(self, dt):
        self.toast.update(dt)

    def draw(self, screen):
        draw_text(screen, "Town", (WIDTH // 2, 60), "large", TITLE_COLOR, anchor="center")
        self.draw_stats(screen)
        for button in self.buttons:
            button.draw(screen)
        self.toast.draw(screen, (WIDTH // 2, HEIGHT - 40))

    def draw_stats(self, screen):
        player = self.player
        draw_panel(screen, PANEL_RECT)
        left, top = PANEL_RECT[0] + 40, PANEL_RECT[1] + 30

        draw_text(screen, player.name, (left, top), "large", TITLE_COLOR)
        draw_text(screen, f"Level {player.level}", (left, top + 55), color=MUTED_TEXT_COLOR)

        draw_text(screen, "Health", (left, top + 105), "small", MUTED_TEXT_COLOR)
        draw_bar(screen, (left, top + 128, BAR_WIDTH, BAR_HEIGHT), player.health, player.max_health,
                 health_color(player.health, player.max_health),
                 f"{player.health} / {player.max_health}")

        next_level = player.xp_to_next_level()
        draw_text(screen, "Experience", (left, top + 175), "small", MUTED_TEXT_COLOR)
        draw_bar(screen, (left, top + 198, BAR_WIDTH, BAR_HEIGHT), player.experience, next_level,
                 XP_COLOR, f"{player.experience} / {next_level}")

        stats = [
            ("Attack", player.attack),
            ("Defense", player.defense),
            ("Coins", player.coins),
            ("Items", len(player.inventory.items)),
        ]
        for i, (label, value) in enumerate(stats):
            x = left + (i % 2) * 190
            y = top + 255 + (i // 2) * 50
            draw_text(screen, label, (x, y), "small", MUTED_TEXT_COLOR)
            draw_text(screen, str(value), (x + 90, y - 4))
