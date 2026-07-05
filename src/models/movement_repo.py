"""Repozytorium historii przenosin ubrań (etap późniejszy).

Wypełniane przy każdym przeniesieniu ubrania między kontenerami.
"""

from __future__ import annotations

import sqlite3

from models.base_repository import BaseRepository


class MovementRepository(BaseRepository):
    def log(self, item_id: int, from_container_id: int | None, to_container_id: int) -> int:
        return self.insert(
            """
            INSERT INTO movement_log (item_id, from_container_id, to_container_id)
            VALUES (?, ?, ?)
            """,
            (item_id, from_container_id, to_container_id),
        )

    def history_for_item(self, item_id: int) -> list[sqlite3.Row]:
        return self.query_all(
            "SELECT * FROM movement_log WHERE item_id = ? ORDER BY timestamp DESC",
            (item_id,),
        )
