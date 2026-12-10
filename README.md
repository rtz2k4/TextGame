# Text RPG

A small, turn-based role-playing game played in the terminal. Fight monsters, earn coins and experience, buy upgrades, and use items from your inventory.

## Requirements

- Python 3
- The terminal version needs no third-party packages
- The graphical version (in progress) needs `pygame`. Install it with:

```bash
pip install -r requirements.txt
```

## Run the game

Open a terminal in the project directory and run:

```bash
python main.py
```

On Windows, you can also use:

```powershell
py main.py
```

Keep all `.py` files, the `gui` folder, `enemies.json`, and `battle_items.json` together, and run the command from the project directory.

To start the graphical version (in progress, needs `pygame`), run:

```bash
python main_gui.py
```

## Gameplay

At startup, choose **New Game** or **Load Game**. A new player starts at level 1 with 50 health, 12 attack, 5 defense, and 50 coins. From the main menu:

1. **Battle:** Fight an enemy to earn 20 experience, coins, and a chance to find an item.
2. **Visit Shop:** Buy healing, attack, or defense upgrades with coins.
3. **Inventory / Use Item:** Use a suitable item or view its effect.
4. **Save Game:** Save your current progress to `savegame.json` in the project directory.
5. **Quit:** Exit the game. Save before quitting to keep your progress.

During battle, choose **Attack**, **Defend**, or **Use an item**. Each attack has a 10% chance to be a critical hit that deals double damage. Using an item takes your turn, so the enemy may attack afterward. Temporary combat effects last until that battle ends. Healing Herbs and Scrolls of Wisdom can also be used outside battle; combat buffs must be used during a battle.

## Enemy progression

Enemies are selected from the tiers available at your current level:

- **Easy:** available from level 1
- **Medium:** available from level 2
- **Hard:** available from level 4

Winning battles grants experience. Leveling up increases maximum health, attack, and defense.

## Project files

- `main.py`: entry point with the start menu and main game loop.
- `ui.py`: all printing and keyboard input (menus, battle screen, shop, inventory).
- `player.py`: the `Player` class and leveling.
- `enemy.py`: the `Enemy` class, enemy loading, and enemy selection by level.
- `items.py`: `Item` and `Inventory`, item loading, item effects, and item drops.
- `battle.py`: the `Battle` class with combat turns and rewards.
- `shop.py`: shop items and buying.
- `save.py`: saving and loading the game.
- `utils.py`: JSON loading.
- `main_gui.py`: entry point for the graphical version.
- `gui/app.py`: the pygame window, the main loop, and the `Scene` base class every screen extends.
- `gui/widgets.py`: shared colors, fonts, text drawing, and reusable widgets (`Button`, `TextInput`, `Toast`, `MessageLog`, panels, and health/XP bars).
- `gui/menu_scene.py`: the main menu (New Game, Load Game, Quit) and the screen for entering your name.
- `gui/town_scene.py`: the town screen with your stats and the Battle, Shop, Inventory, Save Game, and Quit buttons.
- `gui/battle_scene.py`: the battle screen with both fighters, health bars, action buttons (or keys 1-3), the message log, and the item menu.
- `gui/game_over_scene.py`: the screen shown when you are defeated.
- `gui/shop_scene.py`: the shop, where you buy upgrades and potions.
- `gui/inventory_scene.py`: the inventory outside battle, with items grouped by name.

Game logic modules never print or read input: they change the game state and return the messages to show. Only `ui.py`, `main.py`, and the `gui` folder talk to the player.
- `enemies.json`: enemy stats, difficulty tiers, and minimum levels.
- `battle_items.json`: item descriptions, effects, values, and drop probabilities.
