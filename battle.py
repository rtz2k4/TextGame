from items import use_item, win_item
from utils import print_slow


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
