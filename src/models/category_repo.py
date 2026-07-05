"""Repozytorium kategorii ("mocnych")."""

from __future__ import annotations

import sqlite3

from models.base_repository import BaseRepository


class CategoryRepository(BaseRepository):
    def list_all(self) -> list[sqlite3.Row]:
        """Kategorie w kolejności ustalonej przez użytkownika."""
        return self.query_all("SELECT * FROM categories ORDER BY sort_order, name COLLATE NOCASE")

    def get(self, category_id: int) -> sqlite3.Row | None:
        return self.query_one("SELECT * FROM categories WHERE id = ?", (category_id,))

    def create(self, name: str) -> int:
        # Nowa kategoria trafia na koniec listy.
        row = self.query_one("SELECT COALESCE(MAX(sort_order), -1) + 1 AS next FROM categories")
        sort_order = int(row["next"]) if row else 0
        return self.insert(
            "INSERT INTO categories (name, sort_order) VALUES (?, ?)", (name, sort_order)
        )

    def rename(self, category_id: int, name: str) -> None:
        self.execute("UPDATE categories SET name = ? WHERE id = ?", (name, category_id))

    def set_order(self, ordered_ids: list[int]) -> None:
        """Ustawia kolejność kategorii wg podanej listy id."""
        for order, category_id in enumerate(ordered_ids):
            self.conn.execute(
                "UPDATE categories SET sort_order = ? WHERE id = ?", (order, category_id)
            )
        self.conn.commit()

    def count_items(self, category_id: int) -> int:
        row = self.query_one(
            "SELECT COUNT(*) AS n FROM clothing_items WHERE category_id = ?", (category_id,)
        )
        return int(row["n"]) if row else 0

    def delete(self, category_id: int) -> None:
        """Usuwa kategorię (FK RESTRICT — najpierw przenieś ubrania)."""
        self.execute("DELETE FROM categories WHERE id = ?", (category_id,))

    def reassign_items_to(self, from_category_id: int, to_category_id: int) -> None:
        """Przenosi ubrania z jednej kategorii do innej (przed usunięciem)."""
        self.execute(
            "UPDATE clothing_items SET category_id = ? WHERE category_id = ?",
            (to_category_id, from_category_id),
        )
