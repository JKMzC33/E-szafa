"""Kontekst aplikacji — powłoka nawigacji i współdzielone zasoby UI.

Flet 0.85 nie udostępnia klasycznego stosu `page.views`, więc nawigację
budujemy samodzielnie:
- 4 główne zakładki (dolna nawigacja) tworzą "bazę",
- ekrany szczegółowe (detale, formularz) odkładamy na własny stos i pokazujemy
  z górnym paskiem (AppBar) z przyciskiem "wstecz".

Widoki otrzymują `AppContext` (zamiast samego `page`) i przez niego nawigują.
"""

from __future__ import annotations

from typing import Callable

import flet as ft

from ui.navigation import (
    NAV_KONTENERY,
    NAV_OUTFITY,
    NAV_UBRANIA,
    NAV_USTAWIENIA,
    build_navigation_bar,
)

# Typ funkcji budującej widok: przyjmuje kontekst, zwraca kontrolkę.
ViewBuilder = Callable[["AppContext"], ft.Control]


class AppContext:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        # Główny obszar treści (podmieniamy jego zawartość przy nawigacji).
        self.body = ft.Container(expand=True)
        self.current_tab = NAV_KONTENERY
        # Stos ekranów szczegółowych nad bieżącą zakładką: (builder, tytuł).
        self._stack: list[tuple[ViewBuilder, str]] = []
        # Domyślny kontener dla nowego ubrania (ostatnio użyty).
        self.last_container_id: int | None = None
        # Współdzielony wybór plików (Service — dodawany raz do page.services).
        self.file_picker = ft.FilePicker()
        self.page.services.append(self.file_picker)

    # --- Budowa powłoki -----------------------------------------------------

    def mount(self) -> None:
        """Montuje dolną nawigację i obszar treści; pokazuje pierwszą zakładkę."""
        self.page.navigation_bar = build_navigation_bar(on_change=self.show_tab)
        self.page.add(self.body)
        self.show_tab(NAV_KONTENERY)

    # --- Nawigacja między zakładkami ---------------------------------------

    def show_tab(self, index: int) -> None:
        """Przełącza główną zakładkę i czyści stos ekranów szczegółowych."""
        self.current_tab = index
        self._stack.clear()
        self._render_tab()

    def _render_tab(self) -> None:
        # Import lokalny, by uniknąć cykli importów przy starcie.
        from views import (
            containers_view,
            items_view,
            outfits_view,
            settings_view,
        )

        builders: dict[int, ViewBuilder] = {
            NAV_KONTENERY: containers_view.build,
            NAV_UBRANIA: items_view.build,
            NAV_OUTFITY: outfits_view.build,
            NAV_USTAWIENIA: settings_view.build,
        }
        self.body.content = builders[self.current_tab](self)
        self.page.appbar = None
        self.page.navigation_bar.selected_index = self.current_tab
        self.page.floating_action_button = self._fab_for_tab()
        self.page.update()

    def _fab_for_tab(self) -> ft.Control | None:
        """FAB dodawania: ubranie (Kontenery/Ubrania) lub outfit (Outfity)."""
        if self.current_tab in (NAV_KONTENERY, NAV_UBRANIA):
            return ft.FloatingActionButton(
                icon=ft.Icons.ADD,
                tooltip="Dodaj ubranie",
                on_click=lambda e: self.open_add_form(),
            )
        if self.current_tab == NAV_OUTFITY:
            return ft.FloatingActionButton(
                icon=ft.Icons.ADD,
                tooltip="Nowy outfit",
                on_click=lambda e: self.open_outfit_form(),
            )
        return None

    # --- Nawigacja po stosie ekranów szczegółowych -------------------------

    def push(self, builder: ViewBuilder, title: str) -> None:
        """Odkłada ekran szczegółowy na stos i renderuje go z paskiem wstecz."""
        self._stack.append((builder, title))
        self._render_top()

    def pop(self) -> None:
        """Wraca do poprzedniego ekranu (lub do bieżącej zakładki)."""
        if self._stack:
            self._stack.pop()
        if self._stack:
            self._render_top()
        else:
            self._render_tab()

    def refresh(self) -> None:
        """Przerysowuje bieżący ekran (po zmianach danych)."""
        if self._stack:
            self._render_top()
        else:
            self._render_tab()

    def _render_top(self) -> None:
        builder, title = self._stack[-1]
        self.body.content = builder(self)
        self.page.appbar = ft.AppBar(
            leading=ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda e: self.pop()),
            title=ft.Text(title),
        )
        self.page.floating_action_button = None
        self.page.update()

    # --- Skróty otwierania konkretnych ekranów -----------------------------

    def open_item(self, item_id: int) -> None:
        from views import item_detail_view

        self.push(lambda ctx: item_detail_view.build(ctx, item_id), "Szczegóły ubrania")

    def open_add_form(self) -> None:
        from views import item_form_view

        self.push(lambda ctx: item_form_view.build(ctx, None), "Dodaj ubranie")

    def open_edit_form(self, item_id: int) -> None:
        from views import item_form_view

        self.push(lambda ctx: item_form_view.build(ctx, item_id), "Edytuj ubranie")

    def open_container(self, container_id: int, name: str) -> None:
        from views import items_view

        self.push(lambda ctx: items_view.build(ctx, container_id=container_id), name)

    def open_outfit(self, outfit_id: int) -> None:
        from views import outfit_detail_view

        self.push(lambda ctx: outfit_detail_view.build(ctx, outfit_id), "Szczegóły outfitu")

    def open_outfit_form(self, outfit_id: int | None = None) -> None:
        from views import outfit_form_view

        title = "Edytuj outfit" if outfit_id else "Nowy outfit"
        self.push(lambda ctx: outfit_form_view.build(ctx, outfit_id), title)

    # --- Dialogi i powiadomienia -------------------------------------------

    def show_dialog(self, dialog: ft.Control) -> None:
        """Pokazuje dialog/bottom sheet (Flet 0.85: przez stos dialogów strony)."""
        self.page.show_dialog(dialog)

    def close_dialog(self) -> None:
        """Zamyka najświeższy otwarty dialog/bottom sheet."""
        self.page.pop_dialog()

    def snack(self, message: str) -> None:
        """Krótki komunikat na dole ekranu."""
        self.page.show_dialog(ft.SnackBar(content=ft.Text(message)))
