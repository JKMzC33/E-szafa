"""Widok outfitów — lista zestawów z kolażem miniatur i statusem dostępności.

Outfit jest "dostępny" (✅), gdy wszystkie jego elementy znajdują się w kontenerach
typu wardrobe/storage; jeśli którykolwiek jest w praniu — niedostępny (🧺).
FAB (w AppContext) otwiera kreator nowego outfitu.
"""

from __future__ import annotations

from pathlib import Path

import flet as ft

from models.outfit_repo import OutfitRepository
from services.availability_service import is_outfit_available
from ui.empty_state import empty_state


def _thumb(path: str | None) -> ft.Control:
    """Mała miniatura do kolażu; awaryjnie ikona ubrania."""
    if path and Path(path).exists():
        return ft.Image(
            src=path,
            width=52,
            height=52,
            fit=ft.BoxFit.COVER,
            border_radius=ft.BorderRadius.all(6),
            cache_width=120,
        )
    return ft.Container(
        width=52,
        height=52,
        border_radius=ft.BorderRadius.all(6),
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        alignment=ft.Alignment.CENTER,
        content=ft.Icon(ft.Icons.CHECKROOM, size=24, color=ft.Colors.OUTLINE),
    )


def build(ctx) -> ft.Control:
    """Buduje widok listy outfitów."""
    repo = OutfitRepository()
    outfits = repo.list_all()

    if not outfits:
        return empty_state(
            icon=ft.Icons.STYLE,
            title="Brak outfitów",
            hint="Złóż pierwszy zestaw z ubrań, które masz w szafie.",
            action_label="Nowy outfit",
            on_action=lambda e: ctx.open_outfit_form(),
        )

    cards: list[ft.Control] = []
    for o in outfits:
        items = repo.items_for_outfit(o["id"])
        available = is_outfit_available(items)
        status = "✅ Dostępny" if available else "🧺 Niekompletny"
        status_color = ft.Colors.GREEN if available else ft.Colors.ORANGE

        collage = ft.Row(
            [_thumb(it["thumbnail_path"]) for it in items[:4]] or [_thumb(None)],
            spacing=6,
        )
        if len(items) > 4:
            collage.controls.append(
                ft.Container(
                    width=52,
                    height=52,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(f"+{len(items) - 4}", weight=ft.FontWeight.BOLD),
                )
            )

        cards.append(
            ft.Card(
                content=ft.Container(
                    padding=12,
                    on_click=lambda e, oid=o["id"]: ctx.open_outfit(oid),
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text(o["name"], size=16, weight=ft.FontWeight.BOLD, expand=True),
                                    ft.Text(status, color=status_color, size=12),
                                ],
                            ),
                            collage,
                            ft.Text(f"{len(items)} elementów", color=ft.Colors.OUTLINE, size=12),
                        ],
                        spacing=8,
                    ),
                )
            )
        )

    return ft.Column(
        [
            ft.Text(f"Outfity ({len(outfits)})", size=22, weight=ft.FontWeight.BOLD),
            ft.Column(cards, scroll=ft.ScrollMode.AUTO, expand=True, spacing=4),
        ],
        expand=True,
        spacing=12,
    )
