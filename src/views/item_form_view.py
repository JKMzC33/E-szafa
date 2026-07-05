"""Dodawanie / edycja ubrania.

Przepływ: zdjęcie (galeria/pliki) → kategoria (obowiązkowa) → kontener
(domyślnie ostatnio używany) → pola opcjonalne. Przy dodawaniu dostępny przycisk
"Zapisz i dodaj następne" (szybkie katalogowanie całej szafy jednym ciągiem).

Uwaga: pełne robienie zdjęcia aparatem na Androidzie wymaga dodatkowej integracji
— tu obsługujemy wybór z galerii/plików (FilePicker), co jest wspólnym elementem.
"""

from __future__ import annotations

from pathlib import Path

import flet as ft

from models.category_repo import CategoryRepository
from models.container_repo import ContainerRepository
from models.item_repo import ItemRepository
from models.tag_repo import TagRepository
from services import photo_service
from ui.render_utils import safe_update
from ui.tag_chips import tag_selector


def build(ctx, item_id: int | None = None) -> ft.Control:
    page = ctx.page
    item_repo = ItemRepository()
    category_repo = CategoryRepository()
    container_repo = ContainerRepository()
    tag_repo = TagRepository()

    categories = category_repo.list_all()
    containers = container_repo.list_all()
    grouped_tags = tag_repo.list_grouped()

    existing = item_repo.get(item_id) if item_id else None
    is_edit = existing is not None

    selected_tag_ids = set()
    if is_edit:
        selected_tag_ids = {t["id"] for t in tag_repo.tags_for_item(item_id)}

    # Stan zdjęcia: nowo wybrana ścieżka źródłowa oraz dotychczasowe ścieżki.
    state = {
        "photo_src": None,  # świeżo wybrany plik (jeszcze niezapisany)
        "photo_path": existing["photo_path"] if existing else None,
        "thumb_path": existing["thumbnail_path"] if existing else None,
    }

    # --- Podgląd zdjęcia ----------------------------------------------------
    def _preview_content() -> ft.Control:
        src = state["photo_src"] or state["thumb_path"] or state["photo_path"]
        if src and Path(src).exists():
            return ft.Image(src=src, fit=ft.BoxFit.CONTAIN, expand=True)
        return ft.Column(
            [
                ft.Icon(ft.Icons.ADD_A_PHOTO, size=48, color=ft.Colors.OUTLINE),
                ft.Text("Dotknij, aby wybrać zdjęcie", color=ft.Colors.OUTLINE),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

    preview = ft.Container(
        height=240,
        alignment=ft.Alignment.CENTER,
        content=_preview_content(),
    )

    def refresh_preview() -> None:
        preview.content = _preview_content()
        preview.update()

    async def pick_photo(e) -> None:
        files = await ctx.file_picker.pick_files(
            dialog_title="Wybierz zdjęcie ubrania",
            file_type=ft.FilePickerFileType.IMAGE,
            allow_multiple=False,
        )
        if files:
            state["photo_src"] = files[0].path
            refresh_preview()

    preview.on_click = pick_photo

    # --- Pola formularza ----------------------------------------------------
    category_dd = ft.Dropdown(
        label="Kategoria *",
        value=str(existing["category_id"]) if existing else None,
        options=[ft.DropdownOption(key=str(c["id"]), text=c["name"]) for c in categories],
    )

    default_container = (
        str(existing["container_id"]) if existing
        else str(ctx.last_container_id) if ctx.last_container_id
        else (str(containers[0]["id"]) if containers else None)
    )
    container_dd = ft.Dropdown(
        label="Kontener *",
        value=default_container,
        options=[ft.DropdownOption(key=str(c["id"]), text=c["name"]) for c in containers],
    )

    name_tf = ft.TextField(label="Nazwa (opcjonalnie)", value=(existing["name"] or "") if existing else "")
    brand_tf = ft.TextField(label="Marka", value=(existing["brand"] or "") if existing else "")
    color_tf = ft.TextField(label="Kolor", value=(existing["color"] or "") if existing else "")
    size_tf = ft.TextField(label="Rozmiar", value=(existing["size"] or "") if existing else "")
    notes_tf = ft.TextField(
        label="Notatki",
        value=(existing["notes"] or "") if existing else "",
        multiline=True,
        min_lines=2,
        max_lines=4,
    )

    # --- Tagi ---------------------------------------------------------------
    tags_container = ft.Container()

    def on_tag_change(tag_id: int, selected: bool) -> None:
        if selected:
            selected_tag_ids.add(tag_id)
        else:
            selected_tag_ids.discard(tag_id)
        render_tags()

    def on_add_tag(group_id: int) -> None:
        name_tf = ft.TextField(label="Nazwa nowego taga", autofocus=True)

        def save_tag(e):
            name = name_tf.value.strip()
            if name:
                new_id = tag_repo.create_tag(name, group_id)
                selected_tag_ids.add(new_id)
                nonlocal grouped_tags
                grouped_tags = tag_repo.list_grouped()
                render_tags()
            ctx.close_dialog()

        ctx.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Nowy tag"),
                content=name_tf,
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda _: ctx.close_dialog()),
                    ft.TextButton("Dodaj", on_click=save_tag),
                ],
            )
        )

    def render_tags() -> None:
        tags_container.content = tag_selector(
            grouped_tags, selected_tag_ids, on_tag_change, on_add_tag
        )
        safe_update(tags_container)

    render_tags()

    # --- Walidacja i zapis --------------------------------------------------
    def _validate() -> bool:
        ok = True
        category_dd.error_text = None
        container_dd.error_text = None
        if not category_dd.value:
            category_dd.error_text = "Wybierz kategorię"
            ok = False
        if not container_dd.value:
            container_dd.error_text = "Wybierz kontener"
            ok = False
        if not ok:
            category_dd.update()
            container_dd.update()
        return ok

    def _save() -> bool:
        if not _validate():
            return False

        # Jeśli wybrano nowe zdjęcie — zapisz oryginał + miniaturę.
        if state["photo_src"]:
            state["photo_path"], state["thumb_path"] = photo_service.save_photo(
                state["photo_src"], photo_service.next_photo_index()
            )
            state["photo_src"] = None

        category_id = int(category_dd.value)
        container_id = int(container_dd.value)
        name = name_tf.value.strip() or None
        brand = brand_tf.value.strip() or None
        color = color_tf.value.strip() or None
        size = size_tf.value.strip() or None
        notes = notes_tf.value.strip() or None
        tag_ids = list(selected_tag_ids)

        if is_edit:
            item_repo.update(
                item_id, category_id, container_id, name,
                state["photo_path"], state["thumb_path"],
                color, size, brand, notes,
                tag_ids=tag_ids,
            )
        else:
            item_repo.create(
                category_id=category_id, container_id=container_id, name=name,
                photo_path=state["photo_path"], thumbnail_path=state["thumb_path"],
                color=color, size=size, brand=brand, notes=notes,
                tag_ids=tag_ids,
            )

        ctx.last_container_id = container_id
        return True

    def on_save(e) -> None:
        if _save():
            ctx.snack("Zapisano ubranie")
            ctx.pop()

    def on_save_next(e) -> None:
        if _save():
            ctx.snack("Zapisano — dodaj następne")
            # Wyczyść zdjęcie i pola specyficzne; zachowaj kategorię i kontener.
            state["photo_path"] = None
            state["thumb_path"] = None
            for tf in (name_tf, brand_tf, color_tf, size_tf, notes_tf):
                tf.value = ""
                tf.update()
            refresh_preview()

    # --- Układ --------------------------------------------------------------
    buttons: list[ft.Control] = [
        ft.FilledButton("Zapisz", icon=ft.Icons.SAVE, on_click=on_save),
    ]
    if not is_edit:
        buttons.append(
            ft.OutlinedButton("Zapisz i dodaj następne", icon=ft.Icons.ADD, on_click=on_save_next)
        )

    return ft.Column(
        [
            ft.Card(content=preview),
            ft.FilledTonalButton("Wybierz zdjęcie", icon=ft.Icons.PHOTO_LIBRARY, on_click=pick_photo),
            category_dd,
            container_dd,
            ft.Text("Tagi", size=16, weight=ft.FontWeight.BOLD),
            tags_container,
            name_tf,
            brand_tf,
            color_tf,
            size_tf,
            notes_tf,
            ft.Row(buttons, spacing=12),
        ],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=12,
    )
