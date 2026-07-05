"""Szczegóły ubrania — duże zdjęcie, kategoria, tagi, lokalizacja, metadane.

Główna akcja: "Przenieś do…" (bottom sheet). Dodatkowo: Edytuj, Usuń.
"""

from __future__ import annotations

from pathlib import Path

import flet as ft

from models.category_repo import CategoryRepository
from models.container_repo import ContainerRepository
from models.item_repo import ItemRepository
from models.outfit_repo import OutfitRepository
from models.tag_repo import TagRepository
from services import photo_service
from services.availability_service import item_status_icon
from ui.move_sheet import open_move_sheet


def _info_row(label: str, value: str) -> ft.Control:
    return ft.Row(
        [
            ft.Text(label, weight=ft.FontWeight.BOLD, width=110, color=ft.Colors.OUTLINE),
            ft.Text(value, expand=True),
        ]
    )


def build(ctx, item_id: int) -> ft.Control:
    item_repo = ItemRepository()
    item = item_repo.get(item_id)
    if item is None:
        return ft.Container(
            expand=True,
            alignment=ft.Alignment.CENTER,
            content=ft.Text("Ubranie nie istnieje (mogło zostać usunięte)."),
        )

    category = CategoryRepository().get(item["category_id"])
    container = ContainerRepository().get(item["container_id"])
    tags = TagRepository().tags_for_item(item_id)

    # --- Zdjęcie ------------------------------------------------------------
    photo = item["photo_path"] or item["thumbnail_path"]
    if photo and Path(photo).exists():
        media = ft.Image(src=photo, fit=ft.BoxFit.CONTAIN, height=280)
    else:
        media = ft.Container(
            height=280,
            alignment=ft.Alignment.CENTER,
            content=ft.Icon(ft.Icons.CHECKROOM, size=72, color=ft.Colors.OUTLINE),
        )

    # --- Metadane -----------------------------------------------------------
    location_text = f'{item_status_icon(container["type"])} {container["name"]}' if container else "—"
    info: list[ft.Control] = [
        _info_row("Kategoria", category["name"] if category else "—"),
        _info_row("Lokalizacja", location_text),
    ]
    if item["brand"]:
        info.append(_info_row("Marka", item["brand"]))
    if item["color"]:
        info.append(_info_row("Kolor", item["color"]))
    if item["size"]:
        info.append(_info_row("Rozmiar", item["size"]))
    if item["notes"]:
        info.append(_info_row("Notatki", item["notes"]))

    if tags:
        info.append(
            ft.Row(
                [ft.Chip(label=ft.Text(t["name"])) for t in tags],
                wrap=True,
                spacing=6,
            )
        )

    # --- Akcje --------------------------------------------------------------
    def do_delete(e) -> None:
        photo_service.delete_photo(item["photo_path"], item["thumbnail_path"])
        item_repo.delete(item_id)
        ctx.close_dialog()
        ctx.snack("Usunięto ubranie")
        ctx.pop()

    def confirm_delete(e) -> None:
        ctx.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Usunąć ubranie?"),
                content=ft.Text("Tej operacji nie można cofnąć."),
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda e: ctx.close_dialog()),
                    ft.FilledButton("Usuń", on_click=do_delete),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
        )

    def show_outfits(e) -> None:
        outfits = OutfitRepository().outfits_with_item(item_id)
        if not outfits:
            body: ft.Control = ft.Text("To ubranie nie należy jeszcze do żadnego outfitu.")
        else:
            def go(oid: int) -> None:
                ctx.close_dialog()
                ctx.open_outfit(oid)

            body = ft.Column(
                [
                    ft.ListTile(
                        leading=ft.Icon(ft.Icons.STYLE),
                        title=ft.Text(o["name"]),
                        on_click=lambda e, oid=o["id"]: go(oid),
                    )
                    for o in outfits
                ],
                tight=True,
                spacing=0,
            )
        ctx.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Outfity z tym ubraniem"),
                content=body,
                actions=[ft.TextButton("Zamknij", on_click=lambda e: ctx.close_dialog())],
            )
        )

    actions = ft.Column(
        [
            ft.FilledButton(
                "Przenieś do…",
                icon=ft.Icons.MOVE_UP,
                on_click=lambda e: open_move_sheet(ctx, [item_id], on_moved=ctx.refresh),
                width=10_000,  # rozciągnij na szerokość
            ),
            ft.Row(
                [
                    ft.OutlinedButton("Edytuj", icon=ft.Icons.EDIT, on_click=lambda e: ctx.open_edit_form(item_id), expand=True),
                    ft.OutlinedButton("Usuń", icon=ft.Icons.DELETE, on_click=confirm_delete, expand=True),
                ],
                spacing=12,
            ),
            ft.TextButton(
                "Pokaż outfity z tym ubraniem",
                icon=ft.Icons.STYLE,
                on_click=show_outfits,
            ),
        ],
        spacing=12,
    )

    title = item["name"] or "Bez nazwy"
    return ft.Column(
        [
            ft.Card(content=ft.Container(content=media, alignment=ft.Alignment.CENTER, padding=8)),
            ft.Text(title, size=22, weight=ft.FontWeight.BOLD),
            *info,
            ft.Divider(),
            actions,
        ],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=10,
    )
