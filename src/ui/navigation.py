"""Dolna nawigacja aplikacji (4 zakładki)."""

from __future__ import annotations

import flet as ft

# Kolejność zakładek zgodna z briefem.
NAV_KONTENERY = 0
NAV_UBRANIA = 1
NAV_OUTFITY = 2
NAV_USTAWIENIA = 3


def build_navigation_bar(on_change) -> ft.NavigationBar:
    """Buduje dolny pasek nawigacji. on_change(index) przełącza zawartość."""
    return ft.NavigationBar(
        selected_index=NAV_KONTENERY,
        on_change=lambda e: on_change(e.control.selected_index),
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.INVENTORY_2, label="Kontenery"),
            ft.NavigationBarDestination(icon=ft.Icons.CHECKROOM, label="Ubrania"),
            ft.NavigationBarDestination(icon=ft.Icons.STYLE, label="Outfity"),
            ft.NavigationBarDestination(icon=ft.Icons.SETTINGS, label="Ustawienia"),
        ],
    )
