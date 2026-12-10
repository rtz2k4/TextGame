from enemy import load_enemies
from gui.app import App
from gui.menu_scene import MenuScene
from items import load_items


def main():
    app = App()
    app.enemies = load_enemies('enemies.json')
    app.items = load_items('battle_items.json')
    app.run(MenuScene(app))


if __name__ == "__main__":
    main()
