"""Widok outfitów — lista zestawów ze statusem dostępności.

Szkielet Etapu 1: stan pusty. Etap 4 doda listę (kolaż miniatur + status)
oraz kreator zestawów.
"""

from __future__ import annotations

import flet as ft

from models.outfit_repo import OutfitRepository
from ui.empty_state import empty_state


def build(page: ft.Page) -> ft.Control:
    """Buduje widok listy outfitów."""
    outfits = OutfitRepository().list_all()

    if not outfits:
        return empty_state(
            icon=ft.Icons.STYLE,
            title="Brak outfitów",
            hint="Złóż pierwszy zestaw z ubrań, które masz w szafie.",
        )

    # TODO(Etap 4): lista outfitów z kolażem miniatur i statusem dostępności.
    return ft.Column(
        [ft.Text(f"Outfity: {len(outfits)}", size=22, weight=ft.FontWeight.BOLD)],
        expand=True,
    )
