from utils import print_slow

SHOP_ITEMS = [
    {"name": "Health Potion", "cost": 20, "stat": "health", "amount": 20,
     "description": "Restore 20 health", "message": "restored 20 health"},
    {"name": "Attack Boost", "cost": 30, "stat": "attack", "amount": 5,
     "description": "Increase attack by 5", "message": "increased your attack by 5"},
    {"name": "Defense Boost", "cost": 25, "stat": "defense", "amount": 3,
     "description": "Increase defense by 3", "message": "increased your defense by 3"},
]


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
