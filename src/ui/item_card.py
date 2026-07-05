"""Kafelek ubrania z miniaturą — używany w siatkach.

Wyświetla miniaturę (thumbnail_path) i nazwę. Domyślnie tap otwiera szczegóły;
w trybie multi-select tap zaznacza/odznacza, a długie przytrzymanie włącza tryb.
Miniatury renderujemy z ograniczeniem cache_width dla płynności przy 300+ ubraniach.
"""

from __future__ import annotations

from pathlib import Path

import flet as ft


def item_card(
    ctx,
    item,
    *,
    select_mode: bool = False,
    selected: bool = False,
    on_tap=None,
    on_long_press=None,
) -> ft.Control:
    """Buduje kafelek dla jednego ubrania. `item` to wiersz z clothing_items.

    on_tap/on_long_press: callbacki (bez argumentów) nadpisujące domyślne akcje.
    W trybie select_mode zaznaczone kafelki dostają obwódkę i znacznik wyboru.
    """
    thumb = item["thumbnail_path"]
    has_thumb = bool(thumb) and Path(thumb).exists()

    if has_thumb:
        media = ft.Image(
            src=thumb,
            fit=ft.BoxFit.COVER,
            expand=True,
            cache_width=300,
            border_radius=ft.BorderRadius.all(8),
        )
    else:
        media = ft.Icon(ft.Icons.CHECKROOM, size=48, color=ft.Colors.OUTLINE)

    name = item["name"] or "Bez nazwy"
    item_id = item["id"]

    def handle_tap(e) -> None:
        if on_tap is not None:
            on_tap()
        else:
            ctx.open_item(item_id)

    def handle_long_press(e) -> None:
        if on_long_press is not None:
            on_long_press()

    column = ft.Column(
        [
            ft.Container(content=media, expand=True, alignment=ft.Alignment.CENTER),
            ft.Text(name, size=12, max_lines=1, text_align=ft.TextAlign.CENTER),
        ],
        spacing=4,
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    # Nakładka znacznika wyboru (tylko w trybie multi-select).
    stack_controls: list[ft.Control] = [column]
    if select_mode:
        stack_controls.append(
            ft.Container(
                alignment=ft.Alignment.TOP_RIGHT,
                content=ft.Icon(
                    ft.Icons.CHECK_CIRCLE if selected else ft.Icons.RADIO_BUTTON_UNCHECKED,
                    color=ft.Colors.PRIMARY if selected else ft.Colors.OUTLINE,
                    size=22,
                ),
            )
        )

    inner = ft.Container(
        on_click=handle_tap,
        on_long_press=handle_long_press,
        border_radius=ft.BorderRadius.all(12),
        padding=6,
        border=(
            ft.Border.all(2, ft.Colors.PRIMARY)
            if (select_mode and selected)
            else None
        ),
        content=ft.Stack(stack_controls, expand=True) if len(stack_controls) > 1 else column,
    )

    return ft.Card(content=inner)
