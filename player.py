from items import Inventory
from utils import print_slow

XP_PER_LEVEL = 100

LEVEL_UP_HEALTH = 10
LEVEL_UP_ATTACK = 5
LEVEL_UP_DEFENSE = 2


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
