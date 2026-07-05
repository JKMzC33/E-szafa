"""Bottom sheet filtrów — tagi pogrupowane + wyszukiwanie tekstowe.

Logika filtrowania (realizowana w ItemRepository.list_filtered):
OR w ramach jednej grupy tagów, AND między grupami; dodatkowo tekst po nazwie/marce.
Ten komponent tylko zbiera wybór użytkownika i przekazuje go przez on_apply.
"""

from __future__ import annotations

import flet as ft

from ui.render_utils import safe_update
from ui.tag_chips import tag_selector


def open_filter_sheet(
    ctx,
    grouped_tags: list[dict],
    selected_tag_ids: set[int],
    search: str,
    on_apply,
) -> None:
    """Otwiera bottom sheet filtrów.

    grouped_tags: [{"group": Row, "tags": [Row, ...]}, ...]
    selected_tag_ids: aktualnie zaznaczone tagi (kopiujemy, by nie mutować oryginału).
    search: aktualna fraza wyszukiwania.
    on_apply(new_selected_tag_ids: set[int], new_search: str) — wywoływane po zatwierdzeniu.
    """
    working_ids = set(selected_tag_ids)

    search_tf = ft.TextField(
        label="Szukaj po nazwie lub marce",
        value=search or "",
        prefix_icon=ft.Icons.SEARCH,
    )

    tags_holder = ft.Container()

    def on_tag_change(tag_id: int, is_selected: bool) -> None:
        if is_selected:
            working_ids.add(tag_id)
        else:
            working_ids.discard(tag_id)
        render_tags()

    def render_tags() -> None:
        tags_holder.content = tag_selector(grouped_tags, working_ids, on_tag_change)
        safe_update(tags_holder)

    render_tags()

    def apply(e) -> None:
        ctx.close_dialog()
        on_apply(set(working_ids), search_tf.value.strip())

    def clear(e) -> None:
        ctx.close_dialog()
        on_apply(set(), "")

    body = ft.Column(
        [
            ft.Row(
                [
                    ft.Text("Filtry", size=18, weight=ft.FontWeight.BOLD),
                    ft.IconButton(ft.Icons.CLOSE, on_click=lambda e: ctx.close_dialog()),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            search_tf,
            ft.Divider(),
            tags_holder,
            ft.Row(
                [
                    ft.OutlinedButton("Wyczyść", icon=ft.Icons.CLEAR_ALL, on_click=clear, expand=True),
                    ft.FilledButton("Zastosuj", icon=ft.Icons.CHECK, on_click=apply, expand=True),
                ],
                spacing=12,
            ),
        ],
        tight=True,
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
    )

    sheet = ft.BottomSheet(
        content=ft.Container(padding=16, content=body),
        scrollable=True,
    )
    ctx.show_dialog(sheet)
