"""Szczegóły outfitu — elementy ze statusem dostępności, edycja, usuwanie."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from models.outfit_repo import OutfitRepository
from services.availability_service import is_item_available, is_outfit_available


def _thumb(path: str | None) -> ft.Control:
    if path and Path(path).exists():
        return ft.Image(
            src=path, width=56, height=56, fit=ft.BoxFit.COVER,
            border_radius=ft.BorderRadius.all(6), cache_width=120,
        )
    return ft.Container(
        width=56, height=56, border_radius=ft.BorderRadius.all(6),
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST, alignment=ft.Alignment.CENTER,
        content=ft.Icon(ft.Icons.CHECKROOM, size=24, color=ft.Colors.OUTLINE),
    )


def build(ctx, outfit_id: int) -> ft.Control:
    repo = OutfitRepository()
    outfit = repo.get(outfit_id)
    if outfit is None:
        return ft.Container(
            expand=True,
            alignment=ft.Alignment.CENTER,
            content=ft.Text("Outfit nie istnieje (mógł zostać usunięty)."),
        )

    items = repo.items_for_outfit(outfit_id)
    available = is_outfit_available(items)

    # --- Nagłówek ze statusem ----------------------------------------------
    status = ft.Container(
        padding=10,
        border_radius=ft.BorderRadius.all(8),
        bgcolor=ft.Colors.GREEN_100 if available else ft.Colors.ORANGE_100,
        content=ft.Text(
            "✅ Wszystkie elementy dostępne" if available
            else "🧺 Część elementów jest w praniu / niedostępna",
            weight=ft.FontWeight.BOLD,
        ),
    )

    # --- Lista elementów ----------------------------------------------------
    rows: list[ft.Control] = []
    for it in items:
        ok = is_item_available(it["container_type"])
        rows.append(
            ft.ListTile(
                leading=_thumb(it["thumbnail_path"]),
                title=ft.Text(it["name"] or "Bez nazwy"),
                subtitle=ft.Text("✅ Dostępne" if ok else "🧺 W praniu / niedostępne"),
                on_click=lambda e, iid=it["id"]: ctx.open_item(iid),
            )
        )
    if not rows:
        rows.append(ft.Text("Ten outfit nie ma jeszcze żadnych elementów.", color=ft.Colors.OUTLINE))

    # --- Akcje --------------------------------------------------------------
    def do_delete(e) -> None:
        repo.delete(outfit_id)
        ctx.close_dialog()
        ctx.snack("Usunięto outfit")
        ctx.pop()

    def confirm_delete(e) -> None:
        ctx.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Usunąć outfit?"),
                content=ft.Text("Ubrania pozostaną — usunięty zostanie tylko zestaw."),
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda e: ctx.close_dialog()),
                    ft.FilledButton("Usuń", on_click=do_delete),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
        )

    return ft.Column(
        [
            ft.Text(outfit["name"], size=22, weight=ft.FontWeight.BOLD),
            status,
            ft.Divider(),
            ft.Text("Elementy", size=16, weight=ft.FontWeight.BOLD),
            *rows,
            ft.Divider(),
            ft.Row(
                [
                    ft.OutlinedButton("Edytuj", icon=ft.Icons.EDIT, on_click=lambda e: ctx.open_outfit_form(outfit_id), expand=True),
                    ft.OutlinedButton("Usuń", icon=ft.Icons.DELETE, on_click=confirm_delete, expand=True),
                ],
                spacing=12,
            ),
        ],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=12,
    )
