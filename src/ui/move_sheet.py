"""Bottom sheet "Przenieś do…" — najczęstsza akcja aplikacji.

Pokazuje listę kontenerów; wybór przenosi wskazane ubranie(a) do kontenera.
Obsługuje pojedyncze i zbiorcze przenoszenie (lista item_ids).
"""

from __future__ import annotations

import flet as ft

from models.container_repo import ContainerRepository
from models.item_repo import ItemRepository

_ICONS = {
    "checkroom": ft.Icons.CHECKROOM,
    "local_laundry_service": ft.Icons.LOCAL_LAUNDRY_SERVICE,
    "inventory_2": ft.Icons.INVENTORY_2,
}


def open_move_sheet(ctx, item_ids: list[int], on_moved=None) -> None:
    """Otwiera bottom sheet z listą kontenerów. on_moved wywoływane po przeniesieniu."""
    containers = ContainerRepository().list_all()

    def choose(container_id: int) -> None:
        ItemRepository().move_many(item_ids, container_id)
        ctx.last_container_id = container_id
        ctx.close_dialog()
        if on_moved:
            on_moved()
        count = len(item_ids)
        ctx.snack("Przeniesiono ubranie" if count == 1 else f"Przeniesiono {count} ubrań")

    tiles = [
        ft.ListTile(
            leading=ft.Icon(_ICONS.get(c["icon"] or "", ft.Icons.INVENTORY_2)),
            title=ft.Text(c["name"]),
            on_click=lambda e, cid=c["id"]: choose(cid),
        )
        for c in containers
    ]

    sheet = ft.BottomSheet(
        content=ft.Container(
            padding=16,
            content=ft.Column(
                [ft.Text("Przenieś do…", size=18, weight=ft.FontWeight.BOLD), *tiles],
                tight=True,
                spacing=4,
            ),
        ),
    )
    ctx.show_dialog(sheet)
