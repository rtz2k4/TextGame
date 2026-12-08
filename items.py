import random

from utils import load_json, print_slow

# Items that only work in battle: effect -> (battle_effects key, message)
BATTLE_ONLY_EFFECTS = {
    "attack_boost": ("attack_bonus", "Your attack is increased by {value} for this battle."),
    "damage_reduction": ("damage_reduction", "Incoming damage is reduced by {value} for this battle."),
    "bonus_coins": ("bonus_coins", "You will earn {value} extra coins if you win."),
}


class Item:
    def __init__(self, name, description, rarity, probability, effect, value):
        self.name = name
        self.description = description
        self.rarity = rarity
        self.probability = probability
        self.effect = effect
        self.value = value


class Inventory:
    def __init__(self):
        self.items = []

    def add_item(self, item):
        self.items.append(item)

    def remove_item(self, index):
        return self.items.pop(index)

    def display_inventory(self):
        if not self.items:
            print_slow("Your inventory is empty.")
        else:
            print_slow("\n----Inventory----")
            for index, item in enumerate(self.items, start=1):
                print(f"{index}. {item.name}: {item.description}")
            print("------------------------")


def load_items(filename):
    return [Item(**item_data) for item_data in load_json(filename)]


def apply_item(player, item, battle_effects):
    """Apply an item's effect. Return True if the item was used up."""
    if item.effect == "heal":
        restored_health = player.heal(item.value)
        if restored_health <= 0:
            print_slow("Your health is already full. The item was not used.")
            return False
        print_slow(f"You used {item.name} and restored {restored_health} health.")
        return True

    if item.effect == "experience":
        print_slow(f"You used {item.name} and gained {item.value} experience.")
        player.gain_experience(item.value)
        return True

    if battle_effects is None:
        print_slow(f"{item.name} can only be used during a battle.")
        return False

    if item.effect in BATTLE_ONLY_EFFECTS:
        effect_key, message = BATTLE_ONLY_EFFECTS[item.effect]
        battle_effects[effect_key] += item.value
        print_slow(f"You used {item.name}. " + message.format(value=item.value))
        return True

    print_slow(f"{item.name} has an unknown effect and was not used.")
    return False


def use_item(player, battle_effects=None):
    """Let the player pick an item. Return True if an item was used."""
    if not player.inventory.items:
        print_slow("Your inventory is empty.")
        return False

    player.inventory.display_inventory()
    choice = input("Choose an item to use (0 to cancel): ")
    if choice == "0":
        return False

    count = len(player.inventory.items)
    if not (choice.isdigit() and 1 <= int(choice) <= count):
        print_slow("Invalid item choice.")
        return False

    item_index = int(choice) - 1
    if not apply_item(player, player.inventory.items[item_index], battle_effects):
        return False

    player.inventory.remove_item(item_index)
    return True


def win_item(items):
    rand_num = random.random()
    cumulative_probability = 0

    for item in items:
        cumulative_probability += item.probability
        if rand_num < cumulative_probability:
            return item
    return None
