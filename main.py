import time
import random
import json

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

    def display_stats(self):
        print(f"\n----- {self.name}'s Stats -----")
        print(f"Level: {self.level}")
        print(f"Experience: {self.experience}/{self.level * 100}")
        print(f"Health: {self.health}/{self.max_health}")
        print(f"Attack: {self.attack}")
        print(f"Defense: {self.defense}")
        print(f"Coins: {self.coins}")
        print("-----------------------------")
    
    def display_inventory(self):
        self.inventory.display_inventory()


class Enemy:
    def __init__(self, name, health, attack, defense, coins, tier, min_level):
        self.name = name
        self.health = health
        self.attack = attack
        self.defense = defense
        self.coins = coins
        self.tier = tier
        self.min_level = min_level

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


def load_enemies(filename):
    with open(filename, 'r') as file:
        data = json.load(file)
    return [Enemy(**enemy_data) for enemy_data in data['enemies']]

def load_items(filename):
    with open(filename, 'r') as file:
        data = json.load(file)
    return [Item(**item_data) for item_data in data]


def print_slow(str):
    for letter in str:
        print(letter, end='', flush=True)
        time.sleep(0.05)
    print()

def use_item(player, battle_effects=None):
    if not player.inventory.items:
        print_slow("Your inventory is empty.")
        return False

    player.inventory.display_inventory()
    choice = input("Choose an item to use (0 to cancel): ")
    if choice == "0":
        return False

    try:
        item_index = int(choice) - 1
        if item_index < 0 or item_index >= len(player.inventory.items):
            raise IndexError
        item = player.inventory.items[item_index]
    except (ValueError, IndexError):
        print_slow("Invalid item choice.")
        return False

    if item.effect == "heal":
        restored_health = min(item.value, player.max_health - player.health)
        if restored_health <= 0:
            print_slow("Your health is already full. The item was not used.")
            return False
        player.health += restored_health
        print_slow(f"You used {item.name} and restored {restored_health} health.")
    elif item.effect == "experience":
        player.experience += item.value
        print_slow(f"You used {item.name} and gained {item.value} experience.")
        check_level_up(player)
    elif battle_effects is None:
        print_slow(f"{item.name} can only be used during a battle.")
        return False
    elif item.effect == "attack_boost":
        battle_effects["attack_bonus"] += item.value
        print_slow(f"You used {item.name}. Your attack is increased by {item.value} for this battle.")
    elif item.effect == "damage_reduction":
        battle_effects["damage_reduction"] += item.value
        print_slow(f"You used {item.name}. Incoming damage is reduced by {item.value} for this battle.")
    elif item.effect == "bonus_coins":
        battle_effects["bonus_coins"] += item.value
        print_slow(f"You used {item.name}. You will earn {item.value} extra coins if you win.")
    else:
        print_slow(f"{item.name} has an unknown effect and was not used.")
        return False

    player.inventory.remove_item(item_index)
    return True


def enemy_attack(player, enemy, battle_effects, defending=False):
    damage = max(0, enemy.attack - player.defense - battle_effects["damage_reduction"])
    if defending:
        damage //= 2
        print_slow(f"{enemy.name} attacks, but {player.name} defends and takes only {damage} damage.")
    else:
        print_slow(f"{enemy.name} attacks and deals {damage} damage to {player.name}!")
    player.health -= damage


def battle(player, enemy, items):
    print_slow(f"A wild {enemy.name} appears!")
    battle_effects = {"attack_bonus": 0, "damage_reduction": 0, "bonus_coins": 0}

    while player.health > 0 and enemy.health > 0:
        print(f"\n{player.name}'s HP: {player.health}")
        print(f"{enemy.name}'s HP: {enemy.health}\n")

        print("1. Attack")
        print("2. Defend")
        print("3. Use an item")
        choice = input("Choose your action: ")

        if choice == "1":
            damage = player.attack + battle_effects["attack_bonus"] - enemy.defense
            enemy.health -= max(0, damage)
            print_slow(f"{player.name} attacks {enemy.name} and deals {max(0, damage)} damage!")

            if enemy.health > 0:
                enemy_attack(player, enemy, battle_effects)

        elif choice == "2":
            enemy_attack(player, enemy, battle_effects, defending=True)

        elif choice == "3":
            if use_item(player, battle_effects) and enemy.health > 0:
                enemy_attack(player, enemy, battle_effects)

        else:
            print_slow("Invalid choice! Try again.")

    if player.health <= 0:
        print_slow(f"\n{player.name} has been defeated. Game over.")
    else:
        xp_by_tier = {"Easy": 20, "Medium": 35, "Hard": 60}
        xp_earned = xp_by_tier.get(enemy.tier, 20) 
        player.experience += xp_earned
        coins_earned = enemy.coins + battle_effects["bonus_coins"]
        player.coins += coins_earned
        print_slow(f"\nCongratulations! You defeated {enemy.name} and gained {xp_earned} experience and {coins_earned} coins.")

        won_item = win_item(items)
        if won_item:
            player.inventory.add_item(won_item)
            print_slow(f"You also found a {won_item.rarity} item: {won_item.name} - {won_item.description}")

        check_level_up(player)

def check_level_up(player):
    if player.experience >= player.level * 100:
        player.level += 1
        player.max_health += 10
        player.attack += 5
        player.defense += 2
        player.health = player.max_health
        print_slow(f"\nLevel Up! {player.name} is now level {player.level}.")

def visit_shop(player):
    print_slow("\nWelcome to the Shop!")
    print("1. Health Potion (20 coins) - Restore 20 health")
    print("2. Attack Boost (30 coins) - Increase attack by 5")
    print("3. Defense Boost (25 coins) - Increase defense by 3")
    print("4. Exit Shop")

    choice = input("Choose an option: ")

    if choice == "1":
        if player.coins >= 20:
            player.coins -= 20
            player.health = min(player.max_health, player.health + 20)
            print_slow("You bought a Health Potion and restored 20 health.")
        else:
            print_slow("Not enough coins!")

    elif choice == "2":
        if player.coins >= 30:
            player.coins -= 30
            player.attack += 5
            print_slow("You bought an Attack Boost and increased your attack by 5.")
        else:
            print_slow("Not enough coins!")

    elif choice == "3":
        if player.coins >= 25:
            player.coins -= 25
            player.defense += 3
            print_slow("You bought a Defense Boost and increased your defense by 3.")
        else:
            print_slow("Not enough coins!")

    elif choice == "4":
        print_slow("Thanks for visiting the Shop!")

    else:
        print_slow("Invalid choice! Try again.")

def win_item(items):
    rand_num = random.random()
    cumulative_probability = 0

    for item in items:
        cumulative_probability += item.probability
        if rand_num < cumulative_probability:
            return item
    return None


def visit_inventory(player):
    use_item(player)


def main():
    print_slow("Welcome to the Text RPG Game!\n")

    enemies = load_enemies('enemies.json')
    items = load_items('battle_items.json')

    player_name = input("Enter your name: ")
    player = Player(name=player_name, level=1, experience=0, max_health=50, attack=12, defense=5, coins=50)

    while player.health > 0:
        player.display_stats()
        print("\n1. Battle")
        print("2. Visit Shop")
        print("3. Inventory / Use Item")
        print("4. Quit")
        choice = input("Choose an option: ")

        if choice == "1":
            available_enemies = [enemy for enemy in enemies if enemy.min_level <= player.level]
            enemy_template = random.choice(available_enemies)
            enemy = Enemy(
                name=enemy_template.name,
                health=enemy_template.health,
                attack=enemy_template.attack,
                defense=enemy_template.defense,
                coins=enemy_template.coins,
                tier=enemy_template.tier,
                min_level=enemy_template.min_level,
            )
            print(f"Chosen Enemy: {enemy.name} ({enemy.tier})")
            battle(player, enemy, items)

        elif choice == "2":
            visit_shop(player)

        elif choice == "3":
            visit_inventory(player)

        elif choice == "4":
            print_slow("Thanks for playing! Goodbye.")
            break

        else:
            print_slow("Invalid choice! Try again.")

if __name__ == "__main__":
    main()
