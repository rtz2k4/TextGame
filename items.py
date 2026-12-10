import random

from utils import load_json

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


def load_items(filename):
    return [Item(**item_data) for item_data in load_json(filename)]


def apply_item(player, item, battle_effects):
    """Apply an item's effect. Return (used_up, messages)."""
    if item.effect == "heal":
        restored_health = player.heal(item.value)
        if restored_health <= 0:
            return False, ["Your health is already full. The item was not used."]
        return True, [f"You used {item.name} and restored {restored_health} health."]

    if item.effect == "experience":
        levels_gained = player.gain_experience(item.value)
        messages = [f"You used {item.name} and gained {item.value} experience."]
        return True, messages + player.level_up_messages(levels_gained)

    if battle_effects is None:
        return False, [f"{item.name} can only be used during a battle."]

    if item.effect in BATTLE_ONLY_EFFECTS:
        effect_key, message = BATTLE_ONLY_EFFECTS[item.effect]
        battle_effects[effect_key] += item.value
        return True, [f"You used {item.name}. " + message.format(value=item.value)]

    return False, [f"{item.name} has an unknown effect and was not used."]


def use_inventory_item(player, index, battle_effects=None):
    """Use the item at index; remove it if it was used up. Return (used_up, messages)."""
    used, messages = apply_item(player, player.inventory.items[index], battle_effects)
    if used:
        player.inventory.remove_item(index)
    return used, messages


def group_items(items):
    """Group items with the same name. Return a list of (index, item, count).

    Groups keep the order in which each name first appears. index points to the last item
    of the group, so using it does not change that order.
    """
    groups = {}
    for index, item in enumerate(items):
        if item.name not in groups:
            groups[item.name] = [index, item, 0]
        groups[item.name][0] = index
        groups[item.name][2] += 1
    return [tuple(group) for group in groups.values()]


def win_item(items):
    rand_num = random.random()
    cumulative_probability = 0

    for item in items:
        cumulative_probability += item.probability
        if rand_num < cumulative_probability:
            return item
    return None
