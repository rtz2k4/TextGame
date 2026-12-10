from enemy import load_enemies, pick_enemy
from items import load_items
from player import create_player
from save import SAVE_FILE, SaveError, load_game, save_game
from ui import inventory_menu, print_slow, run_battle, show_stats, visit_shop


def start_menu():
    """Ask for a new game or a saved one until we have a player."""
    while True:
        print("\n1. New Game")
        print("2. Load Game")
        choice = input("Choose an option: ")
        if choice == "1":
            while True:
                try:
                    return create_player(input("Enter your name: "))
                except ValueError as error:
                    print_slow(str(error))
        if choice == "2":
            try:
                return load_game()
            except SaveError as error:
                print_slow(f"Could not load save game: {error}")
        else:
            print_slow("Invalid choice! Try again.")


def main():
    print_slow("Welcome to the Text RPG Game!\n")

    enemies = load_enemies('enemies.json')
    items = load_items('battle_items.json')

    player = start_menu()

    while player.is_alive():
        show_stats(player)
        print("\n1. Battle")
        print("2. Visit Shop")
        print("3. Inventory / Use Item")
        print("4. Save Game")
        print("5. Quit")
        choice = input("Choose an option: ")

        if choice == "1":
            enemy = pick_enemy(enemies, player)
            print(f"Chosen Enemy: {enemy.name} ({enemy.tier})")
            run_battle(player, enemy, items)

        elif choice == "2":
            visit_shop(player)

        elif choice == "3":
            inventory_menu(player)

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
