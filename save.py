import json

from items import Item
from player import Player

SAVE_FILE = "savegame.json"


class SaveError(Exception):
    """Raised when a save file cannot be read or is invalid."""


def save_game(player, filename=SAVE_FILE):
    save_data = {
        "name": player.name,
        "level": player.level,
        "experience": player.experience,
        "max_health": player.max_health,
        "health": player.health,
        "attack": player.attack,
        "defense": player.defense,
        "coins": player.coins,
        "inventory": [item.__dict__ for item in player.inventory.items],
    }
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(save_data, file, indent=2)


def load_game(filename=SAVE_FILE):
    """Load a player from filename. Raise SaveError if that fails."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)

        player = Player(
            name=data["name"],
            level=data["level"],
            experience=data["experience"],
            max_health=data["max_health"],
            attack=data["attack"],
            defense=data["defense"],
            coins=data["coins"],
        )
        player.health = data["health"]
        player.inventory.items = [Item(**item) for item in data["inventory"]]
        if (not isinstance(player.name, str) or not player.name.strip()
                or any(type(value) is not int or value < 0 for value in (
                    player.level, player.experience, player.max_health,
                    player.health, player.attack, player.defense, player.coins
                )) or player.level < 1 or player.max_health < 1
                or player.health > player.max_health):
            raise ValueError("Invalid save data")
        return player
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        raise SaveError(error) from error
