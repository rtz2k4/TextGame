from items import Inventory

XP_PER_LEVEL = 100

LEVEL_UP_HEALTH = 10
LEVEL_UP_ATTACK = 5
LEVEL_UP_DEFENSE = 2

# Stats every new player starts with
STARTING_STATS = {
    "level": 1,
    "experience": 0,
    "max_health": 50,
    "attack": 12,
    "defense": 5,
    "coins": 50,
}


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

    def xp_to_next_level(self):
        return self.level * XP_PER_LEVEL

    def gain_experience(self, amount):
        """Add experience and return how many levels were gained."""
        self.experience += amount
        return self.check_level_up()

    def check_level_up(self):
        """Apply every level up the player has earned and return how many there were."""
        levels_gained = 0
        while self.experience >= self.xp_to_next_level():
            self.level += 1
            self.max_health += LEVEL_UP_HEALTH
            self.attack += LEVEL_UP_ATTACK
            self.defense += LEVEL_UP_DEFENSE
            self.health = self.max_health
            levels_gained += 1
        return levels_gained

    def level_up_messages(self, levels_gained):
        if not levels_gained:
            return []
        return [f"\nLevel Up! {self.name} gained {levels_gained} level(s) "
                f"and is now level {self.level}."]


def create_player(name):
    """Create a new level 1 player. Raise ValueError if the name is empty."""
    name = name.strip()
    if not name:
        raise ValueError("Your name cannot be empty.")
    return Player(name=name, **STARTING_STATS)
