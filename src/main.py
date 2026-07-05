"""Wirtualna Szafa — punkt wejścia aplikacji Flet.

Inicjalizuje bazę (schemat + seed), ustawia motyw i montuje powłokę nawigacji
(AppContext), która zarządza zakładkami i ekranami szczegółowymi.
"""

from __future__ import annotations

import flet as ft

from app_context import AppContext
from db.connection import get_connection
from db.schema import init_db


def main(page: ft.Page) -> None:
    page.title = "Wirtualna Szafa"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.DEEP_PURPLE)
    page.padding = 16

    # Inicjalizacja bazy przy starcie (idempotentna — schemat + seed).
    init_db(get_connection())

    # Powłoka nawigacji zarządza całą resztą UI.
    AppContext(page).mount()


if __name__ == "__main__":
    ft.run(main)
