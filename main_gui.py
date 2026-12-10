from gui.app import App
from gui.menu_scene import MenuScene


def main():
    app = App()
    app.run(MenuScene(app))


if __name__ == "__main__":
    main()
