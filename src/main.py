"""Wirtualna Szafa — punkt wejścia aplikacji Flet.

Odpowiada za: inicjalizację bazy (schemat + seed), motyw, dolną nawigację
i przełączanie zawartości między czterema głównymi ekranami.
"""

from __future__ import annotations

import flet as ft

from db.connection import get_connection
from db.schema import init_db
from ui.navigation import (
    NAV_KONTENERY,
    NAV_OUTFITY,
    NAV_UBRANIA,
    NAV_USTAWIENIA,
    build_navigation_bar,
)
from views import (
    containers_view,
    items_view,
    outfits_view,
    settings_view,
)


def main(page: ft.Page) -> None:
    page.title = "Wirtualna Szafa"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.DEEP_PURPLE)
    page.padding = 16

    # Inicjalizacja bazy przy starcie (idempotentna — schemat + seed).
    init_db(get_connection())

    # Kontener na aktualnie wyświetlany ekran.
    content = ft.Container(expand=True)

    def render(index: int) -> None:
        """Przełącza zawartość zgodnie z wybraną zakładką nawigacji."""
        builders = {
            NAV_KONTENERY: containers_view.build,
            NAV_UBRANIA: items_view.build,
            NAV_OUTFITY: outfits_view.build,
            NAV_USTAWIENIA: settings_view.build,
        }
        content.content = builders[index](page)
        page.update()

    page.navigation_bar = build_navigation_bar(on_change=render)
    page.add(content)

    # Ekran startowy: Kontenery.
    render(NAV_KONTENERY)


if __name__ == "__main__":
    ft.app(target=main)
