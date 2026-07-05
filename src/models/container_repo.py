"""Repozytorium kontenerów."""

from __future__ import annotations

import sqlite3

from models.base_repository import BaseRepository


class ContainerRepository(BaseRepository):
    def list_all(self) -> list[sqlite3.Row]:
        """Wszystkie kontenery, alfabetycznie."""
        return self.query_all("SELECT * FROM containers ORDER BY name COLLATE NOCASE")

    def list_with_counts(self) -> list[sqlite3.Row]:
        """Kontenery wraz z licznikiem znajdujących się w nich ubrań."""
        return self.query_all(
            """
            SELECT c.*, COUNT(i.id) AS item_count
            FROM containers c
            LEFT JOIN clothing_items i ON i.container_id = c.id
            GROUP BY c.id
            ORDER BY c.name COLLATE NOCASE
            """
        )

    def get(self, container_id: int) -> sqlite3.Row | None:
        return self.query_one("SELECT * FROM containers WHERE id = ?", (container_id,))

    def create(self, name: str, type_: str, icon: str | None = None, color: str | None = None) -> int:
        return self.insert(
            "INSERT INTO containers (name, type, icon, color) VALUES (?, ?, ?, ?)",
            (name, type_, icon, color),
        )

    def update(self, container_id: int, name: str, type_: str, icon: str | None, color: str | None) -> None:
        self.execute(
            "UPDATE containers SET name = ?, type = ?, icon = ?, color = ? WHERE id = ?",
            (name, type_, icon, color, container_id),
        )

    def count_items(self, container_id: int) -> int:
        row = self.query_one(
            "SELECT COUNT(*) AS n FROM clothing_items WHERE container_id = ?", (container_id,)
        )
        return int(row["n"]) if row else 0

    def delete(self, container_id: int) -> None:
        """Usuwa kontener.

        UWAGA: FK ma ON DELETE RESTRICT — SQLite zgłosi błąd, jeśli w kontenerze
        są ubrania. Warstwa UI musi najpierw zaproponować przeniesienie ubrań
        (patrz reassign_items_to).
        """
        self.execute("DELETE FROM containers WHERE id = ?", (container_id,))

    def reassign_items_to(self, from_container_id: int, to_container_id: int) -> None:
        """Przenosi wszystkie ubrania z jednego kontenera do drugiego."""
        self.execute(
            "UPDATE clothing_items SET container_id = ? WHERE container_id = ?",
            (to_container_id, from_container_id),
        )
