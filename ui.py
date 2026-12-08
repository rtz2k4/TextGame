"""Everything the player sees or types: printing, menus and input."""
import time

from battle import Battle
from items import use_inventory_item
from shop import SHOP_ITEMS, buy_item

PRINT_DELAY = 0.05


def print_slow(text):
    for letter in text:
        print(letter, end='', flush=True)
        time.sleep(PRINT_DELAY)
    print()


def print_messages(messages):
    for message in messages:
        print_slow(message)


def show_stats(player):
    print(f"\n----- {player.name}'s Stats -----")
    print(f"Level: {player.level}")
    print(f"Experience: {player.experience}/{player.xp_to_next_level()}")
    print(f"Health: {player.health}/{player.max_health}")
    print(f"Attack: {player.attack}")
    print(f"Defense: {player.defense}")
    print(f"Coins: {player.coins}")
    print("-----------------------------")


def show_inventory(inventory):
    print_slow("\n----Inventory----")
    for index, item in enumerate(inventory.items, start=1):
        print(f"{index}. {item.name}: {item.description}")
    print("------------------------")


def choose_item(player):
    """Ask the player to pick an inventory item. Return its index, or None."""
    if not player.inventory.items:
        print_slow("Your inventory is empty.")
        return None

    show_inventory(player.inventory)
    choice = input("Choose an item to use (0 to cancel): ")
    if choice == "0":
        return None

    if not (choice.isdigit() and 1 <= int(choice) <= len(player.inventory.items)):
        print_slow("Invalid item choice.")
        return None
    return int(choice) - 1


def inventory_menu(player):
    index = choose_item(player)
    if index is not None:
        _, messages = use_inventory_item(player, index)
        print_messages(messages)


# ----- Battle -----
def item_turn(battle):
    index = choose_item(battle.player)
    return [] if index is None else battle.use_item(index)


BATTLE_MENU = {
    "1": ("Attack", Battle.attack),
    "2": ("Defend", Battle.defend),
    "3": ("Use an item", item_turn),
}


def run_battle(player, enemy, items):
    battle = Battle(player, enemy, items)
    print_slow(f"A wild {enemy.name} appears!")

    while not battle.is_over():
        print(f"\n{player.name}'s HP: {player.health}")
        print(f"{enemy.name}'s HP: {enemy.health}\n")

        for key, (label, _) in BATTLE_MENU.items():
            print(f"{key}. {label}")
        choice = input("Choose your action: ")

        if choice not in BATTLE_MENU:
            print_slow("Invalid choice! Try again.")
            continue

        _, turn = BATTLE_MENU[choice]
        print_messages(turn(battle))

    print_messages(battle.finish())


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

    print_slow(buy_item(player, SHOP_ITEMS[int(choice) - 1]))
