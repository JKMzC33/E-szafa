from __future__ import annotations

import flet as ft


def tag_selector(
    grouped_tags: list[dict],
    selected_ids: set[int],
    on_change: callable,
    on_add_tag: callable | None = None,
) -> ft.Control:
    """Wyświetla sekcje grup tagów z chipami do wyboru.

    grouped_tags: [{"group": Row, "tags": [Row, ...]}, ...]
    selected_ids: zbiór ID wybranych tagów.
    on_change: callback(tag_id, selected)
    on_add_tag: callback(group_id) - opcjonalny przycisk dodawania nowego taga.
    """
    sections = []
    for data in grouped_tags:
        group = data["group"]
        tags = data["tags"]

        chips = []
        for t in tags:
            tag_id = t["id"]
            # Flet 0.85: brak FilterChip — używamy Chip z on_select (sam przełącza
            # `selected`, więc aktualny stan czytamy z e.control.selected).
            chips.append(
                ft.Chip(
                    label=ft.Text(t["name"]),
                    selected=tag_id in selected_ids,
                    show_checkmark=True,
                    on_select=lambda e, tid=tag_id: on_change(tid, e.control.selected),
                )
            )

        header_controls = [ft.Text(group["name"], weight=ft.FontWeight.BOLD)]
        if on_add_tag:
            header_controls.append(
                ft.IconButton(
                    icon=ft.Icons.ADD_CIRCLE_OUTLINE,
                    icon_size=20,
                    tooltip=f"Dodaj tag do grupy {group['name']}",
                    on_click=lambda e, gid=group["id"]: on_add_tag(gid),
                )
            )

        sections.append(
            ft.Column(
                [
                    ft.Row(header_controls, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Row(chips, wrap=True, spacing=8, run_spacing=8),
                ],
                spacing=4,
            )
        )

    return ft.Column(sections, spacing=16)
