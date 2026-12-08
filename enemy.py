import copy
import random

from utils import load_json

XP_BY_TIER = {"Easy": 20, "Medium": 35, "Hard": 60}
DEFAULT_XP = 20


class Enemy:
    def __init__(self, name, health, attack, defense, coins, tier, min_level):
        self.name = name
        self.health = health
        self.attack = attack
        self.defense = defense
        self.coins = coins
        self.tier = tier
        self.min_level = min_level

    def is_alive(self):
        return self.health > 0

    def xp_reward(self):
        return XP_BY_TIER.get(self.tier, DEFAULT_XP)


def load_enemies(filename):
    return [Enemy(**enemy_data) for enemy_data in load_json(filename)['enemies']]


def pick_enemy(enemies, player):
    available_enemies = [enemy for enemy in enemies if enemy.min_level <= player.level]
    # Copy the template so the battle does not change the original enemy's health
    return copy.copy(random.choice(available_enemies))
