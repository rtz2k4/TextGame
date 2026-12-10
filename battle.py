import random

from items import use_inventory_item, win_item

CRIT_CHANCE = 0.10
CRIT_MULTIPLIER = 2


class Battle:
    """One fight between the player and an enemy. Each action returns the messages to show."""

    def __init__(self, player, enemy, items):
        self.player = player
        self.enemy = enemy
        self.items = items
        self.effects = {"attack_bonus": 0, "damage_reduction": 0, "bonus_coins": 0}

    def is_over(self):
        return not (self.player.is_alive() and self.enemy.is_alive())

    def attack(self):
        damage = max(0, self.player.attack + self.effects["attack_bonus"] - self.enemy.defense)
        if random.random() < CRIT_CHANCE:
            damage *= CRIT_MULTIPLIER
            messages = [f"Critical hit! {self.player.name} attacks {self.enemy.name} "
                        f"and deals {damage} damage!"]
        else:
            messages = [f"{self.player.name} attacks {self.enemy.name} and deals {damage} damage!"]
        self.enemy.health -= damage
        return messages + self.enemy_turn()

    def defend(self):
        return self.enemy_turn(defending=True)

    def use_item(self, index):
        used, messages = use_inventory_item(self.player, index, self.effects)
        if used:
            messages += self.enemy_turn()
        return messages

    def enemy_turn(self, defending=False):
        if not self.enemy.is_alive():
            return []
        damage = max(0, self.enemy.attack - self.player.defense - self.effects["damage_reduction"])
        if defending:
            damage //= 2
            message = (f"{self.enemy.name} attacks, but {self.player.name} defends "
                       f"and takes only {damage} damage.")
        else:
            message = f"{self.enemy.name} attacks and deals {damage} damage to {self.player.name}!"
        self.player.health -= damage
        return [message]

    def finish(self):
        """Hand out rewards (or end the game) once the battle is over."""
        if not self.player.is_alive():
            return [f"\n{self.player.name} has been defeated. Game over."]

        xp_earned = self.enemy.xp_reward()
        coins_earned = self.enemy.coins + self.effects["bonus_coins"]
        self.player.coins += coins_earned
        messages = [f"\nCongratulations! You defeated {self.enemy.name} and gained "
                    f"{xp_earned} experience and {coins_earned} coins."]

        won_item = win_item(self.items)
        if won_item:
            self.player.inventory.add_item(won_item)
            messages.append(f"You also found a {won_item.rarity} item: "
                            f"{won_item.name} - {won_item.description}")

        levels_gained = self.player.gain_experience(xp_earned)
        return messages + self.player.level_up_messages(levels_gained)
