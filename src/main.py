"""Point d'entrée unique : iPhone, navigateur et ordinateur."""

import flet as ft

from megagame.ui.app import main

if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
