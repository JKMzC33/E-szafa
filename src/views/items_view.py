"""Widok wszystkich ubrań / zawartości kontenera — siatka miniatur.

Etap 3: poziome chipy kategorii (mocny filtr — jedna), przycisk "Filtry"
(tagi pogrupowane: OR w grupie, AND między grupami + wyszukiwanie), oraz tryb
multi-select (długie przytrzymanie) z akcją zbiorczą "Przenieś do…".
"""

from __future__ import annotations

import flet as ft

from models.category_repo import CategoryRepository
from models.item_repo import ItemRepository
from models.tag_repo import TagRepository
from ui.empty_state import empty_state
from ui.filter_sheet import open_filter_sheet
from ui.item_card import item_card
from ui.move_sheet import open_move_sheet
from ui.render_utils import safe_update


def build(ctx, container_id: int | None = None) -> ft.Control:
    """Buduje siatkę ubrań. Gdy podano container_id — tylko z tego kontenera."""
    item_repo = ItemRepository()
    categories = CategoryRepository().list_all()
    tag_repo = TagRepository()
    grouped_tags = tag_repo.list_grouped()

    state = {
        "category_id": None,   # mocny filtr (jedna kategoria lub None = wszystkie)
        "tag_ids": set(),      # zaznaczone tagi (z filtrów)
        "search": "",          # fraza wyszukiwania
        "select_mode": False,
        "selected": set(),     # zaznaczone id ubrań w trybie multi-select
    }

    root = ft.Column(expand=True, spacing=12)

    # --- Zapytanie z uwzględnieniem filtrów --------------------------------
    def _tag_ids_by_group() -> list[list[int]] | None:
        groups: list[list[int]] = []
        for data in grouped_tags:
            ids = [t["id"] for t in data["tags"] if t["id"] in state["tag_ids"]]
            if ids:
                groups.append(ids)
        return groups or None

    def _query() -> list:
        return item_repo.list_filtered(
            container_id=container_id,
            category_id=state["category_id"],
            tag_ids_by_group=_tag_ids_by_group(),
            search=state["search"] or None,
        )

    def _has_filters() -> bool:
        return bool(state["category_id"] or state["tag_ids"] or state["search"])

    # --- Pasek kategorii ----------------------------------------------------
    def _select_category(cid: int | None) -> None:
        state["category_id"] = cid
        rebuild()

    def _category_bar() -> ft.Control:
        chips: list[ft.Control] = [
            ft.Chip(
                label=ft.Text("Wszystkie"),
                selected=state["category_id"] is None,
                show_checkmark=False,
                on_select=lambda e: _select_category(None),
            )
        ]
        for c in categories:
            cid = c["id"]
            chips.append(
                ft.Chip(
                    label=ft.Text(c["name"]),
                    selected=state["category_id"] == cid,
                    show_checkmark=False,
                    on_select=lambda e, x=cid: _select_category(x),
                )
            )
        return ft.Row(chips, scroll=ft.ScrollMode.AUTO, spacing=8)

    # --- Filtry (bottom sheet) ---------------------------------------------
    def _open_filters(e) -> None:
        def on_apply(tag_ids: set[int], search: str) -> None:
            state["tag_ids"] = tag_ids
            state["search"] = search
            rebuild()

        open_filter_sheet(ctx, grouped_tags, state["tag_ids"], state["search"], on_apply)

    # --- Tryb multi-select --------------------------------------------------
    def _enter_select(item_id: int) -> None:
        state["select_mode"] = True
        state["selected"] = {item_id}
        rebuild()

    def _toggle_select(item_id: int) -> None:
        if item_id in state["selected"]:
            state["selected"].discard(item_id)
        else:
            state["selected"].add(item_id)
        rebuild()

    def _exit_select() -> None:
        state["select_mode"] = False
        state["selected"] = set()
        rebuild()

    def _select_all(visible_ids: list[int]) -> None:
        state["selected"] = set(visible_ids)
        rebuild()

    def _move_selected(e) -> None:
        if not state["selected"]:
            return

        def after_move() -> None:
            _exit_select()

        open_move_sheet(ctx, list(state["selected"]), on_moved=after_move)

    # --- Pasek narzędzi -----------------------------------------------------
    def _toolbar(items: list) -> ft.Control:
        if state["select_mode"]:
            visible_ids = [it["id"] for it in items]
            return ft.Row(
                [
                    ft.IconButton(ft.Icons.CLOSE, tooltip="Anuluj", on_click=lambda e: _exit_select()),
                    ft.Text(f"Zaznaczono: {len(state['selected'])}", weight=ft.FontWeight.BOLD, expand=True),
                    ft.IconButton(
                        ft.Icons.SELECT_ALL,
                        tooltip="Zaznacz wszystko",
                        on_click=lambda e: _select_all(visible_ids),
                    ),
                    ft.FilledButton(
                        "Przenieś do…",
                        icon=ft.Icons.MOVE_UP,
                        on_click=_move_selected,
                        disabled=not state["selected"],
                    ),
                ],
                spacing=8,
            )

        filter_count = len(state["tag_ids"]) + (1 if state["search"] else 0)
        filter_label = "Filtry" if not filter_count else f"Filtry ({filter_count})"
        return ft.Row(
            [
                ft.Text(f"Ubrania ({len(items)})", size=18, weight=ft.FontWeight.BOLD, expand=True),
                ft.OutlinedButton(filter_label, icon=ft.Icons.FILTER_LIST, on_click=_open_filters),
            ],
            spacing=8,
        )

    # --- Przebudowa widoku --------------------------------------------------
    def rebuild() -> None:
        items = _query()

        # Pełny stan pusty tylko gdy naprawdę brak ubrań i brak filtrów.
        if not items and not _has_filters():
            root.controls = [
                empty_state(
                    icon=ft.Icons.CHECKROOM,
                    title="Brak ubrań",
                    hint="Dodaj pierwsze ubranie ze zdjęciem, aby zacząć katalogować szafę.",
                    action_label="Dodaj ubranie",
                    on_action=lambda e: ctx.open_add_form(),
                )
            ]
            safe_update(root)
            return

        controls: list[ft.Control] = [_category_bar(), _toolbar(items)]

        if not items:
            controls.append(
                ft.Container(
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        [
                            ft.Icon(ft.Icons.SEARCH_OFF, size=56, color=ft.Colors.OUTLINE),
                            ft.Text("Brak wyników dla wybranych filtrów", color=ft.Colors.OUTLINE),
                            ft.TextButton("Wyczyść filtry", on_click=lambda e: _clear_filters()),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=8,
                    ),
                )
            )
        else:
            cards = [
                item_card(
                    ctx,
                    it,
                    select_mode=state["select_mode"],
                    selected=it["id"] in state["selected"],
                    on_tap=(lambda x=it["id"]: _toggle_select(x)) if state["select_mode"] else None,
                    on_long_press=(lambda x=it["id"]: _enter_select(x)),
                )
                for it in items
            ]
            controls.append(
                ft.GridView(
                    controls=cards,
                    max_extent=180,
                    child_aspect_ratio=0.72,
                    spacing=10,
                    run_spacing=10,
                    expand=True,
                )
            )

        root.controls = controls
        safe_update(root)

    def _clear_filters() -> None:
        state["category_id"] = None
        state["tag_ids"] = set()
        state["search"] = ""
        rebuild()

    rebuild()
    return root
