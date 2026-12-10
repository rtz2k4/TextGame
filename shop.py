SHOP_ITEMS = [
    {"name": "Health Potion", "cost": 20, "stat": "health", "amount": 20,
     "description": "Restore 20 health", "message": "restored {amount} health"},
    {"name": "Attack Boost", "cost": 30, "stat": "attack", "amount": 5,
     "description": "Increase attack by 5", "message": "increased your attack by {amount}"},
    {"name": "Defense Boost", "cost": 25, "stat": "defense", "amount": 3,
     "description": "Increase defense by 3", "message": "increased your defense by {amount}"},
]


def buy_item(player, shop_item):
    """Buy shop_item if the player can afford it. Return the message to show."""
    if player.coins < shop_item["cost"]:
        return "Not enough coins!"

    if shop_item["stat"] == "health" and player.health >= player.max_health:
        return "Your health is already full. You did not buy anything."

    player.coins -= shop_item["cost"]
    if shop_item["stat"] == "health":
        amount = player.heal(shop_item["amount"])
    else:
        amount = shop_item["amount"]
        setattr(player, shop_item["stat"], getattr(player, shop_item["stat"]) + amount)
    message = shop_item["message"].format(amount=amount)
    return f"You bought {article(shop_item['name'])} {shop_item['name']} and {message}."


def article(word):
    return "an" if word[0].lower() in "aeiou" else "a"
