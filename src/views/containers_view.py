"""Ekran główny — lista kontenerów jako kafelki z licznikiem ubrań."""

from __future__ import annotations

import flet as ft

from models.container_repo import ContainerRepository
from ui.empty_state import empty_state

# Mapowanie nazw ikon z bazy (Material) na ikony Flet z bezpiecznym domyślnym.
_ICONS = {
    "checkroom": ft.Icons.CHECKROOM,
    "local_laundry_service": ft.Icons.LOCAL_LAUNDRY_SERVICE,
    "inventory_2": ft.Icons.INVENTORY_2,
}


def _icon_for(name: str | None) -> str:
    return _ICONS.get(name or "", ft.Icons.INVENTORY_2)


def build(page: ft.Page) -> ft.Control:
    """Buduje widok listy kontenerów."""
    repo = ContainerRepository()
    containers = repo.list_with_counts()

    if not containers:
        return empty_state(
            icon=ft.Icons.INVENTORY_2,
            title="Brak kontenerów",
            hint="Dodaj pierwszy kontener, np. „Szafa” albo „Kosz na brudy”.",
        )

    tiles: list[ft.Control] = []
    for c in containers:
        tiles.append(
            ft.Card(
                content=ft.Container(
                    padding=16,
                    content=ft.Row(
                        [
                            ft.Icon(_icon_for(c["icon"]), size=32),
                            ft.Column(
                                [
                                    ft.Text(c["name"], size=16, weight=ft.FontWeight.BOLD),
                                    ft.Text(f'{c["item_count"]} ubrań', color=ft.Colors.OUTLINE),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                        ],
                        spacing=16,
                    ),
                )
            )
        )

    return ft.Column(
        [
            ft.Text("Kontenery", size=22, weight=ft.FontWeight.BOLD),
            ft.Column(tiles, scroll=ft.ScrollMode.AUTO, expand=True),
        ],
        expand=True,
        spacing=12,
    )
