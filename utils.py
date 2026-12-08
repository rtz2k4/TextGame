import json
import time

PRINT_DELAY = 0.05


def print_slow(text):
    for letter in text:
        print(letter, end='', flush=True)
        time.sleep(PRINT_DELAY)
    print()


def load_json(filename):
    with open(filename, 'r') as file:
        return json.load(file)
