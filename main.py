from battle import battle
from enemy import load_enemies, pick_enemy
from items import load_items, use_item
from player import Player
from save import SAVE_FILE, load_game, save_game
from shop import visit_shop
from utils import print_slow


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
