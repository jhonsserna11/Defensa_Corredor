"""
Application entry point.

Creates and runs the main Pygame application.
"""

from src.gui.pygame_app import PygameApp


def main():
    aplicacion = PygameApp()
    aplicacion.ejecutar()


if __name__ == "__main__":
    main()

