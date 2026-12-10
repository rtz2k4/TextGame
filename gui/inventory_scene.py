"""The inventory outside battle: see your items and use the ones that work here."""
import pygame

from gui.app import HEIGHT, WIDTH, Scene
from gui.widgets import (MUTED_TEXT_COLOR, RARITY_COLORS, TEXT_COLOR, TITLE_COLOR, Button,
                         MessageLog, draw_panel, draw_player_summary, draw_text)
from items import group_items, use_inventory_item

SUMMARY_RECT = (60, 95, 840, 60)
ROWS_TOP, ROW_HEIGHT, ROW_GAP = 175, 56, 8
LOG_RECT = (60, 510, 600, 110)


class InventoryScene(Scene):
    def __init__(self, app, player, town):
        super().__init__(app)
        self.player = player
        self.town = town
        self.log = MessageLog(LOG_RECT)
        self.log.add("Choose an item to use. Battle items only work during a battle.",
                     MUTED_TEXT_COLOR)
        self.back_button = Button((700, 537, 200, 56), "Back to Town", self.back)
        self.build_rows()

    def build_rows(self):
        """Create one row per kind of item. Called again whenever the inventory changes."""
        self.rows = []
        for row, (index, item, count) in enumerate(group_items(self.player.inventory.items)):
            rect = pygame.Rect(60, ROWS_TOP + row * (ROW_HEIGHT + ROW_GAP), 840, ROW_HEIGHT)
            button = Button((rect.right - 130, rect.centery - 21, 110, 42), "Use",
                            lambda index=index: self.use(index), "small")
            self.rows.append((rect, item, count, button))

    def use(self, index):
        _, messages = use_inventory_item(self.player, index)
        self.log.new_turn()
        for message in messages:
            color = TITLE_COLOR if "Level Up" in message else TEXT_COLOR
            self.log.add(message, color)
        self.build_rows()

    def back(self):
        self.app.change_scene(self.town)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.back()
            return
        for row in self.rows:
            if row[3].handle_event(event):
                break  # the rows were rebuilt, stop using the old list
        self.back_button.handle_event(event)

    def update(self, dt):
        self.log.update(dt)

    def draw(self, screen):
        draw_text(screen, "Inventory", (WIDTH // 2, 50), "large", TITLE_COLOR, anchor="center")
        draw_player_summary(screen, self.player, SUMMARY_RECT)

        if not self.rows:
            draw_text(screen, "Your inventory is empty.", (WIDTH // 2, 300), color=MUTED_TEXT_COLOR,
                      anchor="center")

        for rect, item, count, button in self.rows:
            draw_panel(screen, rect)
            name = item.name if count == 1 else f"{item.name} x{count}"
            draw_text(screen, name, (rect.x + 20, rect.y + 8), "small")
            draw_text(screen, item.rarity, (rect.x + 20, rect.y + 31), "small",
                      RARITY_COLORS.get(item.rarity, MUTED_TEXT_COLOR))
            draw_text(screen, item.description, (rect.x + 290, rect.centery), "small",
                      MUTED_TEXT_COLOR, anchor="midleft")
            button.draw(screen)

        self.log.draw(screen)
        self.back_button.draw(screen)
