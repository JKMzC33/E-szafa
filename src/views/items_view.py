"""Widok wszystkich ubrań / zawartości kontenera — siatka miniatur.

Szkielet Etapu 1: pokazuje stan pusty. Etap 2 doda siatkę miniatur (item_card),
chipy kategorii i przycisk dodawania; Etap 3 — filtry tagów i multi-select.
"""

from __future__ import annotations

import flet as ft

from models.item_repo import ItemRepository
from ui.empty_state import empty_state


def build(page: ft.Page) -> ft.Control:
    """Buduje widok listy ubrań."""
    items = ItemRepository().list_filtered()

    if not items:
        return empty_state(
            icon=ft.Icons.CHECKROOM,
            title="Brak ubrań",
            hint="Dodaj pierwsze ubranie ze zdjęciem, aby zacząć katalogować szafę.",
        )

    # TODO(Etap 2): siatka miniatur z ui.item_card + chipy kategorii + filtry.
    return ft.Column(
        [ft.Text(f"Ubrania: {len(items)}", size=22, weight=ft.FontWeight.BOLD)],
        expand=True,
    )
