import copy
import json
import random
import time

# ----- Game settings -----
PRINT_DELAY = 0.05
XP_PER_LEVEL = 100
XP_BY_TIER = {"Easy": 20, "Medium": 35, "Hard": 60}
DEFAULT_XP = 20

LEVEL_UP_HEALTH = 10
LEVEL_UP_ATTACK = 5
LEVEL_UP_DEFENSE = 2

SHOP_ITEMS = [
    {"name": "Health Potion", "cost": 20, "stat": "health", "amount": 20,
     "description": "Restore 20 health", "message": "restored 20 health"},
    {"name": "Attack Boost", "cost": 30, "stat": "attack", "amount": 5,
     "description": "Increase attack by 5", "message": "increased your attack by 5"},
    {"name": "Defense Boost", "cost": 25, "stat": "defense", "amount": 3,
     "description": "Increase defense by 3", "message": "increased your defense by 3"},
]

# Items that only work in battle: effect -> (battle_effects key, message)
BATTLE_ONLY_EFFECTS = {
    "attack_boost": ("attack_bonus", "Your attack is increased by {value} for this battle."),
    "damage_reduction": ("damage_reduction", "Incoming damage is reduced by {value} for this battle."),
    "bonus_coins": ("bonus_coins", "You will earn {value} extra coins if you win."),
}


SAVE_FILE = "savegame.json"

class Player:
    def __init__(self, name, level, experience, max_health, attack, defense, coins):
        self.name = name
        self.level = level
        self.experience = experience
        self.max_health = max_health
        self.health = max_health
        self.attack = attack
        self.defense = defense
        self.coins = coins
        self.inventory = Inventory()

    def is_alive(self):
        return self.health > 0

    def heal(self, amount):
        """Heal up to max_health and return how much health was restored."""
        restored = min(amount, self.max_health - self.health)
        self.health += restored
        return restored

    def gain_experience(self, amount):
        self.experience += amount
        self.check_level_up()

    def check_level_up(self):
        levels_gained = 0
        while self.experience >= self.level * XP_PER_LEVEL:
            self.level += 1
            self.max_health += LEVEL_UP_HEALTH
            self.attack += LEVEL_UP_ATTACK
            self.defense += LEVEL_UP_DEFENSE
            self.health = self.max_health
            levels_gained += 1
        if levels_gained:
            print_slow(
                f"\nLevel Up! {self.name} gained {levels_gained} level(s) "
                f"and is now level {self.level}."
            )

    def display_stats(self):
        print(f"\n----- {self.name}'s Stats -----")
        print(f"Level: {self.level}")
        print(f"Experience: {self.experience}/{self.level * XP_PER_LEVEL}")
        print(f"Health: {self.health}/{self.max_health}")
        print(f"Attack: {self.attack}")
        print(f"Defense: {self.defense}")
        print(f"Coins: {self.coins}")
        print("-----------------------------")


class Enemy:
    def __init__(self, name, health, attack, defense, coins, tier, min_level):
        self.name = name
        self.health = health
        self.attack = attack
        self.defense = defense
        self.coins = coins
        self.tier = tier
        self.min_level = min_level

    def is_alive(self):
        return self.health > 0

    def xp_reward(self):
        return XP_BY_TIER.get(self.tier, DEFAULT_XP)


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


# ----- Helpers -----
def print_slow(text):
    for letter in text:
        print(letter, end='', flush=True)
        time.sleep(PRINT_DELAY)
    print()


def load_json(filename):
    with open(filename, 'r') as file:
        return json.load(file)


def load_enemies(filename):
    return [Enemy(**enemy_data) for enemy_data in load_json(filename)['enemies']]


def load_items(filename):
    return [Item(**item_data) for item_data in load_json(filename)]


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
        print_slow(f"Could not load save game: {error}")
        return None


# ----- Items -----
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


# ----- Battle -----
def enemy_attack(player, enemy, battle_effects, defending=False):
    damage = max(0, enemy.attack - player.defense - battle_effects["damage_reduction"])
    if defending:
        damage //= 2
        print_slow(f"{enemy.name} attacks, but {player.name} defends and takes only {damage} damage.")
    else:
        print_slow(f"{enemy.name} attacks and deals {damage} damage to {player.name}!")
    player.health -= damage


def player_attack(player, enemy, battle_effects):
    damage = max(0, player.attack + battle_effects["attack_bonus"] - enemy.defense)
    enemy.health -= damage
    print_slow(f"{player.name} attacks {enemy.name} and deals {damage} damage!")


def reward_player(player, enemy, items, battle_effects):
    xp_earned = enemy.xp_reward()
    coins_earned = enemy.coins + battle_effects["bonus_coins"]
    player.experience += xp_earned
    player.coins += coins_earned
    print_slow(f"\nCongratulations! You defeated {enemy.name} and gained {xp_earned} experience and {coins_earned} coins.")

    won_item = win_item(items)
    if won_item:
        player.inventory.add_item(won_item)
        print_slow(f"You also found a {won_item.rarity} item: {won_item.name} - {won_item.description}")

    player.check_level_up()


def battle(player, enemy, items):
    print_slow(f"A wild {enemy.name} appears!")
    battle_effects = {"attack_bonus": 0, "damage_reduction": 0, "bonus_coins": 0}

    while player.is_alive() and enemy.is_alive():
        print(f"\n{player.name}'s HP: {player.health}")
        print(f"{enemy.name}'s HP: {enemy.health}\n")

        print("1. Attack")
        print("2. Defend")
        print("3. Use an item")
        choice = input("Choose your action: ")

        if choice == "1":
            player_attack(player, enemy, battle_effects)
            if enemy.is_alive():
                enemy_attack(player, enemy, battle_effects)

        elif choice == "2":
            enemy_attack(player, enemy, battle_effects, defending=True)

        elif choice == "3":
            if use_item(player, battle_effects) and enemy.is_alive():
                enemy_attack(player, enemy, battle_effects)

        else:
            print_slow("Invalid choice! Try again.")

    if player.is_alive():
        reward_player(player, enemy, items, battle_effects)
    else:
        print_slow(f"\n{player.name} has been defeated. Game over.")


def pick_enemy(enemies, player):
    available_enemies = [enemy for enemy in enemies if enemy.min_level <= player.level]
    # Copy the template so the battle does not change the original enemy's health
    return copy.copy(random.choice(available_enemies))


# ----- Shop -----
def visit_shop(player):
    print_slow("\nWelcome to the Shop!")
    for number, shop_item in enumerate(SHOP_ITEMS, start=1):
        print(f"{number}. {shop_item['name']} ({shop_item['cost']} coins) - {shop_item['description']}")
    exit_option = len(SHOP_ITEMS) + 1
    print(f"{exit_option}. Exit Shop")

    choice = input("Choose an option: ")

    if choice == str(exit_option):
        print_slow("Thanks for visiting the Shop!")
        return

    if not (choice.isdigit() and 1 <= int(choice) <= len(SHOP_ITEMS)):
        print_slow("Invalid choice! Try again.")
        return

    buy_item(player, SHOP_ITEMS[int(choice) - 1])


def buy_item(player, shop_item):
    if player.coins < shop_item["cost"]:
        print_slow("Not enough coins!")
        return

    player.coins -= shop_item["cost"]
    if shop_item["stat"] == "health":
        player.heal(shop_item["amount"])
    else:
        setattr(player, shop_item["stat"], getattr(player, shop_item["stat"]) + shop_item["amount"])
    print_slow(f"You bought {article(shop_item['name'])} {shop_item['name']} and {shop_item['message']}.")


def article(word):
    return "an" if word[0].lower() in "aeiou" else "a"


# ----- Main loop -----
def main():
    print_slow("Welcome to the Text RPG Game!\n")

    enemies = load_enemies('enemies.json')
    items = load_items('battle_items.json')

    player = None
    while player is None:
        print("\n1. New Game")
        print("2. Load Game")
        choice = input("Choose an option: ")
        if choice == "1":
            player_name = input("Enter your name: ")
            player = Player(name=player_name, level=1, experience=0, max_health=50, attack=12, defense=5, coins=50)
        elif choice == "2":
            player = load_game()
        else:
            print_slow("Invalid choice! Try again.")

    while player.is_alive():
        player.display_stats()
        print("\n1. Battle")
        print("2. Visit Shop")
        print("3. Inventory / Use Item")
        print("4. Save Game")
        print("5. Quit")
        choice = input("Choose an option: ")

        if choice == "1":
            enemy = pick_enemy(enemies, player)
            print(f"Chosen Enemy: {enemy.name} ({enemy.tier})")
            battle(player, enemy, items)

        elif choice == "2":
            visit_shop(player)

        elif choice == "3":
            use_item(player)

        elif choice == "4":
            try:
                save_game(player)
                print_slow(f"Game saved to {SAVE_FILE}.")
            except OSError as error:
                print_slow(f"Could not save game: {error}")

        elif choice == "5":
            print_slow("Thanks for playing! Goodbye.")
            break

        else:
            print_slow("Invalid choice! Try again.")


if __name__ == "__main__":
    main()
