"""Kreator / edycja outfitu — nazwa + wybór ubrań z siatki (multi-select).

Ubrania prezentujemy pogrupowane po kategoriach; każdy kafelek działa jak
przełącznik przynależności do zestawu. Zapis wymaga nazwy i min. jednego elementu.
"""

from __future__ import annotations

import flet as ft

from models.category_repo import CategoryRepository
from models.item_repo import ItemRepository
from models.outfit_repo import OutfitRepository
from ui.item_card import item_card
from ui.render_utils import safe_update


def build(ctx, outfit_id: int | None = None) -> ft.Control:
    repo = OutfitRepository()
    item_repo = ItemRepository()
    categories = CategoryRepository().list_all()

    existing = repo.get(outfit_id) if outfit_id else None
    is_edit = existing is not None

    selected: set[int] = set()
    if is_edit:
        selected = {it["id"] for it in repo.items_for_outfit(outfit_id)}

    name_tf = ft.TextField(
        label="Nazwa outfitu *",
        value=existing["name"] if existing else "",
    )

    counter = ft.Text()
    grid_holder = ft.Column(spacing=16)

    def _refresh_counter() -> None:
        counter.value = f"Wybrano: {len(selected)}"
        safe_update(counter)

    def _toggle(item_id: int) -> None:
        if item_id in selected:
            selected.discard(item_id)
        else:
            selected.add(item_id)
        _render_grid()
        _refresh_counter()

    def _render_grid() -> None:
        sections: list[ft.Control] = []
        for cat in categories:
            items = item_repo.list_filtered(category_id=cat["id"])
            if not items:
                continue
            cards = [
                item_card(
                    ctx, it,
                    select_mode=True,
                    selected=it["id"] in selected,
                    on_tap=(lambda x=it["id"]: _toggle(x)),
                    on_long_press=(lambda x=it["id"]: _toggle(x)),
                )
                for it in items
            ]
            sections.append(
                ft.Column(
                    [
                        ft.Text(cat["name"], weight=ft.FontWeight.BOLD),
                        ft.GridView(
                            controls=cards,
                            max_extent=150,
                            child_aspect_ratio=0.72,
                            spacing=8,
                            run_spacing=8,
                            height=max(1, (len(cards) + 2) // 3) * 170,
                        ),
                    ],
                    spacing=6,
                )
            )
        if not sections:
            sections.append(
                ft.Text("Brak ubrań w katalogu — najpierw dodaj ubrania.", color=ft.Colors.OUTLINE)
            )
        grid_holder.controls = sections
        safe_update(grid_holder)

    _render_grid()
    _refresh_counter()

    def _save(e) -> None:
        name = name_tf.value.strip()
        name_tf.error_text = None
        if not name:
            name_tf.error_text = "Podaj nazwę outfitu"
            name_tf.update()
            return
        if not selected:
            ctx.snack("Wybierz przynajmniej jedno ubranie")
            return

        item_ids = list(selected)
        if is_edit:
            repo.rename(outfit_id, name)
            repo.set_items(outfit_id, item_ids)
        else:
            repo.create(name, item_ids)
        ctx.snack("Zapisano outfit")
        ctx.pop()

    return ft.Column(
        [
            name_tf,
            ft.Row([counter], alignment=ft.MainAxisAlignment.END),
            ft.Text("Wybierz ubrania", size=16, weight=ft.FontWeight.BOLD),
            grid_holder,
            ft.FilledButton("Zapisz outfit", icon=ft.Icons.SAVE, on_click=_save),
        ],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=12,
    )
