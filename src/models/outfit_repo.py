"""Repozytorium outfitów (zestawów ubrań)."""

from __future__ import annotations

import sqlite3

from models.base_repository import BaseRepository


class OutfitRepository(BaseRepository):
    def list_all(self) -> list[sqlite3.Row]:
        return self.query_all("SELECT * FROM outfits ORDER BY created_at DESC, id DESC")

    def get(self, outfit_id: int) -> sqlite3.Row | None:
        return self.query_one("SELECT * FROM outfits WHERE id = ?", (outfit_id,))

    def create(self, name: str, item_ids: list[int] | None = None) -> int:
        outfit_id = self.insert("INSERT INTO outfits (name) VALUES (?)", (name,))
        if item_ids:
            self.set_items(outfit_id, item_ids)
        return outfit_id

    def rename(self, outfit_id: int, name: str) -> None:
        self.execute("UPDATE outfits SET name = ? WHERE id = ?", (name, outfit_id))

    def delete(self, outfit_id: int) -> None:
        self.execute("DELETE FROM outfits WHERE id = ?", (outfit_id,))

    def set_items(self, outfit_id: int, item_ids: list[int]) -> None:
        """Ustawia dokładny zbiór ubrań w outficie."""
        self.conn.execute("DELETE FROM outfit_items WHERE outfit_id = ?", (outfit_id,))
        self.conn.executemany(
            "INSERT OR IGNORE INTO outfit_items (outfit_id, item_id) VALUES (?, ?)",
            [(outfit_id, item_id) for item_id in item_ids],
        )
        self.conn.commit()

    def items_for_outfit(self, outfit_id: int) -> list[sqlite3.Row]:
        """Ubrania w outficie wraz z typem kontenera (do oceny dostępności)."""
        return self.query_all(
            """
            SELECT i.*, c.type AS container_type
            FROM outfit_items oi
            JOIN clothing_items i ON i.id = oi.item_id
            JOIN containers c ON c.id = i.container_id
            WHERE oi.outfit_id = ?
            """,
            (outfit_id,),
        )

    def outfits_with_item(self, item_id: int) -> list[sqlite3.Row]:
        """Outfity zawierające dane ubranie ("Pokaż outfity z tym ubraniem")."""
        return self.query_all(
            """
            SELECT o.* FROM outfits o
            JOIN outfit_items oi ON oi.outfit_id = o.id
            WHERE oi.item_id = ?
            ORDER BY o.name COLLATE NOCASE
            """,
            (item_id,),
        )
