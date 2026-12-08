SHOP_ITEMS = [
    {"name": "Health Potion", "cost": 20, "stat": "health", "amount": 20,
     "description": "Restore 20 health", "message": "restored 20 health"},
    {"name": "Attack Boost", "cost": 30, "stat": "attack", "amount": 5,
     "description": "Increase attack by 5", "message": "increased your attack by 5"},
    {"name": "Defense Boost", "cost": 25, "stat": "defense", "amount": 3,
     "description": "Increase defense by 3", "message": "increased your defense by 3"},
]


def buy_item(player, shop_item):
    """Buy shop_item if the player can afford it. Return the message to show."""
    if player.coins < shop_item["cost"]:
        return "Not enough coins!"

    player.coins -= shop_item["cost"]
    if shop_item["stat"] == "health":
        player.heal(shop_item["amount"])
    else:
        setattr(player, shop_item["stat"], getattr(player, shop_item["stat"]) + shop_item["amount"])
    return f"You bought {article(shop_item['name'])} {shop_item['name']} and {shop_item['message']}."


def article(word):
    return "an" if word[0].lower() in "aeiou" else "a"
