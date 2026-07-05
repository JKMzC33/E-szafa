"""Ustawienia — zarządzanie kontenerami, kategoriami, tagami oraz backup.

Szkielet Etapu 1: pokazuje statyczną listę sekcji. Poszczególne sekcje
zyskują funkcjonalność w kolejnych etapach (kategorie/tagi — Etap 3,
backup/eksport — Etap 5).
"""

from __future__ import annotations

import flet as ft


def build(page: ft.Page) -> ft.Control:
    """Buduje widok ustawień."""
    sections = [
        (ft.Icons.INVENTORY_2, "Kontenery", "Dodawaj i edytuj kontenery"),
        (ft.Icons.CATEGORY, "Kategorie", "Zarządzaj kategoriami i kolejnością"),
        (ft.Icons.LABEL, "Grupy tagów i tagi", "Twórz grupy tagów i tagi"),
        (ft.Icons.BACKUP, "Kopia zapasowa", "Eksport / import (baza + zdjęcia)"),
    ]
    tiles = [
        ft.ListTile(
            leading=ft.Icon(icon),
            title=ft.Text(title),
            subtitle=ft.Text(subtitle),
            trailing=ft.Icon(ft.Icons.CHEVRON_RIGHT),
        )
        for icon, title, subtitle in sections
    ]

    return ft.Column(
        [ft.Text("Ustawienia", size=22, weight=ft.FontWeight.BOLD), *tiles],
        expand=True,
        spacing=4,
    )
