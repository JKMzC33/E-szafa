"""Przyjazny widok stanu pustego (brak ubrań, outfitów itd.)."""

from __future__ import annotations

import flet as ft


def empty_state(
    icon: str,
    title: str,
    hint: str,
    action_label: str | None = None,
    on_action=None,
) -> ft.Control:
    """Buduje wyśrodkowany komunikat stanu pustego z opcjonalnym przyciskiem akcji."""
    controls: list[ft.Control] = [
        ft.Icon(icon, size=64, color=ft.Colors.OUTLINE),
        ft.Text(title, size=18, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
        ft.Text(hint, color=ft.Colors.OUTLINE, text_align=ft.TextAlign.CENTER),
    ]
    if action_label and on_action:
        controls.append(ft.FilledButton(action_label, on_click=on_action))

    return ft.Container(
        expand=True,
        alignment=ft.alignment.center,
        content=ft.Column(
            controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
        ),
    )
