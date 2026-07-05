"""Repozytorium ubrań — CRUD, przenoszenie i filtrowanie.

Filtrowanie (Etap 3) realizuje logikę z briefu:
- kategoria: mocny filtr (dokładnie jedna),
- tagi: OR w ramach jednej grupy, AND między grupami,
- tekst: dopasowanie po nazwie/marce.
"""

from __future__ import annotations

import sqlite3

from models.base_repository import BaseRepository
from models.movement_repo import MovementRepository


class ItemRepository(BaseRepository):
    def __init__(self) -> None:
        self._movements = MovementRepository()

    # --- Odczyt -------------------------------------------------------------

    def get(self, item_id: int) -> sqlite3.Row | None:
        return self.query_one("SELECT * FROM clothing_items WHERE id = ?", (item_id,))

    def list_filtered(
        self,
        container_id: int | None = None,
        category_id: int | None = None,
        tag_ids_by_group: list[list[int]] | None = None,
        search: str | None = None,
    ) -> list[sqlite3.Row]:
        """Zwraca ubrania spełniające wszystkie aktywne filtry.

        tag_ids_by_group: lista grup, w każdej lista id tagów. Ubranie musi mieć
        co najmniej jeden tag z KAŻDEJ grupy (AND między grupami, OR wewnątrz).
        """
        sql = "SELECT DISTINCT i.* FROM clothing_items i"
        where: list[str] = []
        params: list = []

        if container_id is not None:
            where.append("i.container_id = ?")
            params.append(container_id)

        if category_id is not None:
            where.append("i.category_id = ?")
            params.append(category_id)

        if search:
            where.append("(i.name LIKE ? OR i.brand LIKE ?)")
            like = f"%{search}%"
            params.extend([like, like])

        # AND między grupami: dla każdej grupy wymagamy istnienia dopasowanego taga.
        if tag_ids_by_group:
            for group_tag_ids in tag_ids_by_group:
                if not group_tag_ids:
                    continue
                placeholders = ",".join("?" for _ in group_tag_ids)
                where.append(
                    f"EXISTS (SELECT 1 FROM item_tags it WHERE it.item_id = i.id "
                    f"AND it.tag_id IN ({placeholders}))"
                )
                params.extend(group_tag_ids)

        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY i.created_at DESC, i.id DESC"

        return self.query_all(sql, tuple(params))

    # --- Zapis --------------------------------------------------------------

    def create(
        self,
        category_id: int,
        container_id: int,
        name: str | None = None,
        photo_path: str | None = None,
        thumbnail_path: str | None = None,
        color: str | None = None,
        size: str | None = None,
        brand: str | None = None,
        notes: str | None = None,
        tag_ids: list[int] | None = None,
    ) -> int:
        item_id = self.insert(
            """
            INSERT INTO clothing_items
                (name, photo_path, thumbnail_path, category_id, container_id,
                 color, size, brand, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (name, photo_path, thumbnail_path, category_id, container_id,
             color, size, brand, notes),
        )
        if tag_ids:
            from models.tag_repo import TagRepository
            TagRepository().set_item_tags(item_id, tag_ids)
        return item_id

    def update(
        self,
        item_id: int,
        category_id: int,
        container_id: int,
        name: str | None,
        photo_path: str | None,
        thumbnail_path: str | None,
        color: str | None,
        size: str | None,
        brand: str | None,
        notes: str | None,
        tag_ids: list[int] | None = None,
    ) -> None:
        self.execute(
            """
            UPDATE clothing_items SET
                name = ?, photo_path = ?, thumbnail_path = ?,
                category_id = ?, container_id = ?,
                color = ?, size = ?, brand = ?, notes = ?
            WHERE id = ?
            """,
            (name, photo_path, thumbnail_path, category_id, container_id,
             color, size, brand, notes, item_id),
        )
        if tag_ids is not None:
            from models.tag_repo import TagRepository
            TagRepository().set_item_tags(item_id, tag_ids)

    def move(self, item_id: int, to_container_id: int) -> None:
        """Przenosi ubranie do innego kontenera i zapisuje wpis w historii."""
        item = self.get(item_id)
        if item is None:
            return
        from_container_id = item["container_id"]
        if from_container_id == to_container_id:
            return
        self.execute(
            "UPDATE clothing_items SET container_id = ? WHERE id = ?",
            (to_container_id, item_id),
        )
        self._movements.log(item_id, from_container_id, to_container_id)

    def move_many(self, item_ids: list[int], to_container_id: int) -> None:
        """Zbiorcze przeniesienie (np. 8 rzeczy do prania naraz)."""
        for item_id in item_ids:
            self.move(item_id, to_container_id)

    def delete(self, item_id: int) -> None:
        """Usuwa ubranie (powiązania item_tags/outfit_items znikają kaskadowo).

        UWAGA: usuwanie plików zdjęcia/miniatury należy do warstwy serwisów/UI.
        """
        self.execute("DELETE FROM clothing_items WHERE id = ?", (item_id,))
