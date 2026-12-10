"""The shop: buy permanent upgrades and health potions with coins."""
import pygame

from gui.app import HEIGHT, WIDTH, Scene
from gui.widgets import (COIN_COLOR, ERROR_COLOR, MUTED_TEXT_COLOR, SUCCESS_COLOR, TITLE_COLOR,
                         Button, Toast, draw_panel, draw_player_summary, draw_text)
from shop import SHOP_ITEMS, buy_item

SUMMARY_RECT = (60, 95, 840, 60)
ROWS_TOP, ROW_HEIGHT, ROW_GAP = 180, 76, 14


class ShopScene(Scene):
    def __init__(self, app, player, town):
        super().__init__(app)
        self.player = player
        self.town = town
        self.toast = Toast()

        self.rows = []
        for i, shop_item in enumerate(SHOP_ITEMS):
            rect = pygame.Rect(60, ROWS_TOP + i * (ROW_HEIGHT + ROW_GAP), 840, ROW_HEIGHT)
            button = Button((rect.right - 160, rect.centery - 25, 140, 50), "Buy",
                            lambda item=shop_item: self.buy(item))
            self.rows.append((rect, shop_item, button))

        self.back_button = Button((WIDTH // 2 - 120, 480, 240, 56), "Back to Town", self.back)

    def buy(self, shop_item):
        coins_before = self.player.coins
        message = buy_item(self.player, shop_item)
        bought = self.player.coins < coins_before
        self.toast.show(message, SUCCESS_COLOR if bought else ERROR_COLOR)

    def back(self):
        self.app.change_scene(self.town)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.back()
            return
        for _, _, button in self.rows:
            button.handle_event(event)
        self.back_button.handle_event(event)

    def update(self, dt):
        self.toast.update(dt)

    def draw(self, screen):
        draw_text(screen, "Shop", (WIDTH // 2, 50), "large", TITLE_COLOR, anchor="center")
        draw_player_summary(screen, self.player, SUMMARY_RECT)

        for rect, shop_item, button in self.rows:
            draw_panel(screen, rect)
            draw_text(screen, shop_item["name"], (rect.x + 24, rect.y + 14))
            draw_text(screen, shop_item["description"], (rect.x + 24, rect.y + 46), "small",
                      MUTED_TEXT_COLOR)
            affordable = self.player.coins >= shop_item["cost"]
            draw_text(screen, f"{shop_item['cost']} coins", (rect.right - 190, rect.centery),
                      color=COIN_COLOR if affordable else ERROR_COLOR, anchor="midright")
            button.draw(screen)

        self.back_button.draw(screen)
        self.toast.draw(screen, (WIDTH // 2, HEIGHT - 50))
