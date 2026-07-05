"""Ustawienia — zarządzanie kontenerami, kategoriami, tagami oraz backup.

Menu główne pokazuje sekcje; kliknięcie otwiera ekran zarządzania (odkładany na
stos nawigacji z paskiem "wstecz"). Usuwanie kategorii/kontenera używanego przez
ubrania wymaga wcześniejszego przeniesienia ubrań (zgodnie z briefem).
"""

from __future__ import annotations

import flet as ft

from constants import ContainerType
from models.category_repo import CategoryRepository
from models.container_repo import ContainerRepository
from models.tag_repo import TagRepository
from services import backup_service
from ui.render_utils import safe_update

# Etykiety typów kontenerów po polsku.
CONTAINER_TYPE_LABELS = {
    ContainerType.WARDROBE.value: "Szafa (dostępne)",
    ContainerType.STORAGE.value: "Przechowalnia (dostępne)",
    ContainerType.LAUNDRY.value: "Pranie (niedostępne)",
    ContainerType.OTHER.value: "Inne",
}


# ============================================================================
# Menu główne ustawień
# ============================================================================
def build(ctx) -> ft.Control:
    """Buduje menu ustawień."""
    sections = [
        (ft.Icons.INVENTORY_2, "Kontenery", "Dodawaj i edytuj kontenery", _containers_view),
        (ft.Icons.CATEGORY, "Kategorie", "Zarządzaj kategoriami i kolejnością", _categories_view),
        (ft.Icons.LABEL, "Grupy tagów i tagi", "Twórz grupy tagów i tagi", _tags_view),
        (ft.Icons.BACKUP, "Kopia zapasowa", "Eksport / import (baza + zdjęcia)", _backup_view),
    ]
    tiles = [
        ft.ListTile(
            leading=ft.Icon(icon),
            title=ft.Text(title),
            subtitle=ft.Text(subtitle),
            trailing=ft.Icon(ft.Icons.CHEVRON_RIGHT),
            on_click=lambda e, b=builder, t=title: ctx.push(b, t),
        )
        for icon, title, subtitle, builder in sections
    ]

    return ft.Column(
        [ft.Text("Ustawienia", size=22, weight=ft.FontWeight.BOLD), *tiles],
        expand=True,
        spacing=4,
    )


# ============================================================================
# Kontenery
# ============================================================================
def _containers_view(ctx) -> ft.Control:
    repo = ContainerRepository()
    containers = repo.list_with_counts()

    def edit_dialog(container=None) -> None:
        name_tf = ft.TextField(label="Nazwa", value=container["name"] if container else "", autofocus=True)
        type_dd = ft.Dropdown(
            label="Typ",
            value=container["type"] if container else ContainerType.WARDROBE.value,
            options=[ft.DropdownOption(key=k, text=v) for k, v in CONTAINER_TYPE_LABELS.items()],
        )

        def save(e) -> None:
            name = name_tf.value.strip()
            if not name:
                name_tf.error_text = "Podaj nazwę"
                name_tf.update()
                return
            type_ = type_dd.value or ContainerType.OTHER.value
            if container:
                repo.update(container["id"], name, type_, container["icon"], container["color"])
            else:
                repo.create(name, type_)
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Edytuj kontener" if container else "Nowy kontener"),
                content=ft.Column([name_tf, type_dd], tight=True, spacing=10),
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda e: ctx.close_dialog()),
                    ft.FilledButton("Zapisz", on_click=save),
                ],
            )
        )

    def delete_flow(container) -> None:
        count = repo.count_items(container["id"])
        others = [c for c in containers if c["id"] != container["id"]]

        if count == 0:
            def do_del(e) -> None:
                repo.delete(container["id"])
                ctx.close_dialog()
                ctx.refresh()

            ctx.show_dialog(
                ft.AlertDialog(
                    modal=True,
                    title=ft.Text("Usunąć kontener?"),
                    content=ft.Text(f'Kontener „{container["name"]}” jest pusty.'),
                    actions=[
                        ft.TextButton("Anuluj", on_click=lambda e: ctx.close_dialog()),
                        ft.FilledButton("Usuń", on_click=do_del),
                    ],
                )
            )
            return

        if not others:
            ctx.show_dialog(
                ft.AlertDialog(
                    title=ft.Text("Nie można usunąć"),
                    content=ft.Text("To jedyny kontener, a są w nim ubrania. Najpierw dodaj inny kontener."),
                    actions=[ft.TextButton("OK", on_click=lambda e: ctx.close_dialog())],
                )
            )
            return

        target_dd = ft.Dropdown(
            label="Przenieś ubrania do…",
            value=str(others[0]["id"]),
            options=[ft.DropdownOption(key=str(c["id"]), text=c["name"]) for c in others],
        )

        def do_del(e) -> None:
            repo.reassign_items_to(container["id"], int(target_dd.value))
            repo.delete(container["id"])
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Usunąć kontener?"),
                content=ft.Column(
                    [
                        ft.Text(f'W kontenerze „{container["name"]}” jest {count} ubrań. '
                                "Przenieś je do innego kontenera przed usunięciem."),
                        target_dd,
                    ],
                    tight=True, spacing=10,
                ),
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda e: ctx.close_dialog()),
                    ft.FilledButton("Przenieś i usuń", on_click=do_del),
                ],
            )
        )

    tiles = [
        ft.ListTile(
            leading=ft.Icon(ft.Icons.INVENTORY_2),
            title=ft.Text(c["name"]),
            subtitle=ft.Text(f'{CONTAINER_TYPE_LABELS.get(c["type"], c["type"])} · {c["item_count"]} ubrań'),
            trailing=ft.Row(
                [
                    ft.IconButton(ft.Icons.EDIT, on_click=lambda e, x=c: edit_dialog(x)),
                    ft.IconButton(ft.Icons.DELETE, on_click=lambda e, x=c: delete_flow(x)),
                ],
                tight=True,
            ),
        )
        for c in containers
    ]

    return ft.Column(
        [
            ft.FilledButton("Dodaj kontener", icon=ft.Icons.ADD, on_click=lambda e: edit_dialog()),
            ft.Divider(),
            ft.Column(tiles, scroll=ft.ScrollMode.AUTO, expand=True, spacing=0),
        ],
        expand=True,
        spacing=12,
    )


# ============================================================================
# Kategorie
# ============================================================================
def _categories_view(ctx) -> ft.Control:
    repo = CategoryRepository()
    categories = repo.list_all()
    ordered_ids = [c["id"] for c in categories]

    def add_dialog(e) -> None:
        name_tf = ft.TextField(label="Nazwa kategorii", autofocus=True)

        def save(ev) -> None:
            name = name_tf.value.strip()
            if not name:
                name_tf.error_text = "Podaj nazwę"
                name_tf.update()
                return
            repo.create(name)
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Nowa kategoria"),
                content=name_tf,
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Dodaj", on_click=save),
                ],
            )
        )

    def rename_dialog(cat) -> None:
        name_tf = ft.TextField(label="Nazwa", value=cat["name"], autofocus=True)

        def save(ev) -> None:
            name = name_tf.value.strip()
            if not name:
                name_tf.error_text = "Podaj nazwę"
                name_tf.update()
                return
            repo.rename(cat["id"], name)
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Zmień nazwę kategorii"),
                content=name_tf,
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Zapisz", on_click=save),
                ],
            )
        )

    def move(cat_id: int, delta: int) -> None:
        idx = ordered_ids.index(cat_id)
        new_idx = idx + delta
        if 0 <= new_idx < len(ordered_ids):
            ordered_ids[idx], ordered_ids[new_idx] = ordered_ids[new_idx], ordered_ids[idx]
            repo.set_order(ordered_ids)
            ctx.refresh()

    def delete_flow(cat) -> None:
        count = repo.count_items(cat["id"])
        others = [c for c in categories if c["id"] != cat["id"]]

        if count == 0:
            def do_del(ev) -> None:
                repo.delete(cat["id"])
                ctx.close_dialog()
                ctx.refresh()

            ctx.show_dialog(
                ft.AlertDialog(
                    modal=True,
                    title=ft.Text("Usunąć kategorię?"),
                    content=ft.Text(f'Kategoria „{cat["name"]}” nie jest używana.'),
                    actions=[
                        ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                        ft.FilledButton("Usuń", on_click=do_del),
                    ],
                )
            )
            return

        if not others:
            ctx.show_dialog(
                ft.AlertDialog(
                    title=ft.Text("Nie można usunąć"),
                    content=ft.Text("To jedyna kategoria, a jest używana. Najpierw dodaj inną kategorię."),
                    actions=[ft.TextButton("OK", on_click=lambda ev: ctx.close_dialog())],
                )
            )
            return

        target_dd = ft.Dropdown(
            label="Przenieś ubrania do…",
            value=str(others[0]["id"]),
            options=[ft.DropdownOption(key=str(c["id"]), text=c["name"]) for c in others],
        )

        def do_del(ev) -> None:
            repo.reassign_items_to(cat["id"], int(target_dd.value))
            repo.delete(cat["id"])
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Usunąć kategorię?"),
                content=ft.Column(
                    [
                        ft.Text(f'Kategorię „{cat["name"]}” ma {count} ubrań. '
                                "Przenieś je do innej kategorii przed usunięciem."),
                        target_dd,
                    ],
                    tight=True, spacing=10,
                ),
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Przenieś i usuń", on_click=do_del),
                ],
            )
        )

    tiles = []
    for i, c in enumerate(categories):
        tiles.append(
            ft.ListTile(
                leading=ft.Icon(ft.Icons.CATEGORY),
                title=ft.Text(c["name"]),
                trailing=ft.Row(
                    [
                        ft.IconButton(ft.Icons.ARROW_UPWARD, disabled=i == 0, on_click=lambda e, x=c["id"]: move(x, -1)),
                        ft.IconButton(ft.Icons.ARROW_DOWNWARD, disabled=i == len(categories) - 1, on_click=lambda e, x=c["id"]: move(x, 1)),
                        ft.IconButton(ft.Icons.EDIT, on_click=lambda e, x=c: rename_dialog(x)),
                        ft.IconButton(ft.Icons.DELETE, on_click=lambda e, x=c: delete_flow(x)),
                    ],
                    tight=True,
                    spacing=0,
                ),
            )
        )

    return ft.Column(
        [
            ft.FilledButton("Dodaj kategorię", icon=ft.Icons.ADD, on_click=add_dialog),
            ft.Divider(),
            ft.Column(tiles, scroll=ft.ScrollMode.AUTO, expand=True, spacing=0),
        ],
        expand=True,
        spacing=12,
    )


# ============================================================================
# Grupy tagów i tagi
# ============================================================================
def _tags_view(ctx) -> ft.Control:
    repo = TagRepository()
    grouped = repo.list_grouped()

    def add_group(e) -> None:
        name_tf = ft.TextField(label="Nazwa grupy", autofocus=True)

        def save(ev) -> None:
            name = name_tf.value.strip()
            if not name:
                name_tf.error_text = "Podaj nazwę"
                name_tf.update()
                return
            repo.create_group(name)
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Nowa grupa tagów"),
                content=name_tf,
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Dodaj", on_click=save),
                ],
            )
        )

    def rename_group(group) -> None:
        name_tf = ft.TextField(label="Nazwa grupy", value=group["name"], autofocus=True)

        def save(ev) -> None:
            name = name_tf.value.strip()
            if not name:
                name_tf.error_text = "Podaj nazwę"
                name_tf.update()
                return
            repo.rename_group(group["id"], name)
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Zmień nazwę grupy"),
                content=name_tf,
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Zapisz", on_click=save),
                ],
            )
        )

    def delete_group(group) -> None:
        def do_del(ev) -> None:
            repo.delete_group(group["id"])
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Usunąć grupę tagów?"),
                content=ft.Text(f'Usunięcie grupy „{group["name"]}” usunie też wszystkie jej tagi '
                                "i ich powiązania z ubraniami."),
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Usuń", on_click=do_del),
                ],
            )
        )

    def add_tag(group_id: int) -> None:
        name_tf = ft.TextField(label="Nazwa taga", autofocus=True)

        def save(ev) -> None:
            name = name_tf.value.strip()
            if not name:
                name_tf.error_text = "Podaj nazwę"
                name_tf.update()
                return
            repo.create_tag(name, group_id)
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Nowy tag"),
                content=name_tf,
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Dodaj", on_click=save),
                ],
            )
        )

    def delete_tag(tag) -> None:
        count = repo.count_items(tag["id"])
        msg = (f'Tag „{tag["name"]}” jest przypisany do {count} ubrań. '
               "Zostanie z nich usunięty.") if count else f'Usunąć tag „{tag["name"]}”?'

        def do_del(ev) -> None:
            repo.delete_tag(tag["id"])
            ctx.close_dialog()
            ctx.refresh()

        ctx.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Usunąć tag?"),
                content=ft.Text(msg),
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Usuń", on_click=do_del),
                ],
            )
        )

    sections: list[ft.Control] = []
    for data in grouped:
        group = data["group"]
        tags = data["tags"]
        tag_chips = [
            ft.Chip(
                label=ft.Text(t["name"]),
                delete_icon=ft.Icon(ft.Icons.CLOSE, size=16),
                on_delete=lambda e, x=t: delete_tag(x),
            )
            for t in tags
        ] or [ft.Text("(brak tagów)", color=ft.Colors.OUTLINE, italic=True)]

        sections.append(
            ft.Card(
                content=ft.Container(
                    padding=12,
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text(group["name"], size=16, weight=ft.FontWeight.BOLD, expand=True),
                                    ft.IconButton(ft.Icons.ADD, tooltip="Dodaj tag", on_click=lambda e, gid=group["id"]: add_tag(gid)),
                                    ft.IconButton(ft.Icons.EDIT, tooltip="Zmień nazwę", on_click=lambda e, g=group: rename_group(g)),
                                    ft.IconButton(ft.Icons.DELETE, tooltip="Usuń grupę", on_click=lambda e, g=group: delete_group(g)),
                                ],
                            ),
                            ft.Row(tag_chips, wrap=True, spacing=6, run_spacing=6),
                        ],
                        spacing=8,
                    ),
                )
            )
        )

    return ft.Column(
        [
            ft.FilledButton("Dodaj grupę tagów", icon=ft.Icons.ADD, on_click=add_group),
            ft.Divider(),
            ft.Column(sections, scroll=ft.ScrollMode.AUTO, expand=True, spacing=8),
        ],
        expand=True,
        spacing=12,
    )


# ============================================================================
# Kopia zapasowa
# ============================================================================
def _backup_view(ctx) -> ft.Control:
    status = ft.Text(color=ft.Colors.OUTLINE)

    def _set_status(msg: str) -> None:
        status.value = msg
        safe_update(status)

    async def do_export(e) -> None:
        path = await ctx.file_picker.save_file(
            dialog_title="Zapisz kopię zapasową",
            file_name="eszafa-backup.zip",
            allowed_extensions=["zip"],
        )
        if not path:
            return
        try:
            saved = backup_service.export_backup(path)
            _set_status(f"Wyeksportowano do: {saved}")
            ctx.snack("Utworzono kopię zapasową")
        except Exception as ex:  # noqa: BLE001 - pokazujemy błąd użytkownikowi
            _set_status(f"Błąd eksportu: {ex}")

    async def do_import(e) -> None:
        files = await ctx.file_picker.pick_files(
            dialog_title="Wybierz plik kopii (.zip)",
            allowed_extensions=["zip"],
            allow_multiple=False,
        )
        if not files:
            return

        def confirm(ev) -> None:
            ctx.close_dialog()
            try:
                backup_service.import_backup(files[0].path)
                ctx.snack("Przywrócono kopię zapasową")
                ctx.show_tab(ctx.current_tab)
            except Exception as ex:  # noqa: BLE001
                _set_status(f"Błąd importu: {ex}")

        ctx.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Przywrócić kopię?"),
                content=ft.Text("Import nadpisze bieżącą bazę i zdjęcia danymi z archiwum."),
                actions=[
                    ft.TextButton("Anuluj", on_click=lambda ev: ctx.close_dialog()),
                    ft.FilledButton("Przywróć", on_click=confirm),
                ],
            )
        )

    return ft.Column(
        [
            ft.Text("Kopia zapasowa", size=18, weight=ft.FontWeight.BOLD),
            ft.Text(
                "Kopia zawiera bazę danych oraz wszystkie zdjęcia i miniatury (archiwum ZIP).",
                color=ft.Colors.OUTLINE,
            ),
            ft.FilledButton("Eksportuj kopię", icon=ft.Icons.UPLOAD, on_click=do_export),
            ft.OutlinedButton("Importuj kopię", icon=ft.Icons.DOWNLOAD, on_click=do_import),
            status,
        ],
        expand=True,
        spacing=12,
    )
