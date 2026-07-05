"""Repozytorium grup tagów i tagów ("lekkich")."""

from __future__ import annotations

import sqlite3

from models.base_repository import BaseRepository


class TagRepository(BaseRepository):
    # --- Grupy tagów --------------------------------------------------------

    def list_groups(self) -> list[sqlite3.Row]:
        return self.query_all("SELECT * FROM tag_groups ORDER BY id")

    def create_group(self, name: str) -> int:
        return self.insert("INSERT INTO tag_groups (name) VALUES (?)", (name,))

    def rename_group(self, group_id: int, name: str) -> None:
        self.execute("UPDATE tag_groups SET name = ? WHERE id = ?", (name, group_id))

    def delete_group(self, group_id: int) -> None:
        """Usuwa grupę i kaskadowo jej tagi (oraz powiązania item_tags)."""
        self.execute("DELETE FROM tag_groups WHERE id = ?", (group_id,))

    # --- Tagi ---------------------------------------------------------------

    def list_tags(self) -> list[sqlite3.Row]:
        return self.query_all("SELECT * FROM tags ORDER BY name COLLATE NOCASE")

    def list_grouped(self) -> list[dict]:
        """Zwraca listę grup, każda z zagnieżdżoną listą swoich tagów.

        Struktura pod chipy w UI: [{"group": Row, "tags": [Row, ...]}, ...].
        """
        groups = self.list_groups()
        result: list[dict] = []
        for group in groups:
            tags = self.query_all(
                "SELECT * FROM tags WHERE tag_group_id = ? ORDER BY name COLLATE NOCASE",
                (group["id"],),
            )
            result.append({"group": group, "tags": tags})
        return result

    def create_tag(self, name: str, tag_group_id: int, color: str | None = None) -> int:
        return self.insert(
            "INSERT INTO tags (name, tag_group_id, color) VALUES (?, ?, ?)",
            (name, tag_group_id, color),
        )

    def rename_tag(self, tag_id: int, name: str) -> None:
        self.execute("UPDATE tags SET name = ? WHERE id = ?", (name, tag_id))

    def count_items(self, tag_id: int) -> int:
        row = self.query_one(
            "SELECT COUNT(*) AS n FROM item_tags WHERE tag_id = ?", (tag_id,)
        )
        return int(row["n"]) if row else 0

    def delete_tag(self, tag_id: int) -> None:
        """Usuwa tag (powiązania item_tags znikają kaskadowo)."""
        self.execute("DELETE FROM tags WHERE id = ?", (tag_id,))

    # --- Powiązania ubranie <-> tag ----------------------------------------

    def set_item_tags(self, item_id: int, tag_ids: list[int]) -> None:
        """Ustawia dokładny zbiór tagów danego ubrania (nadpisuje poprzedni)."""
        self.conn.execute("DELETE FROM item_tags WHERE item_id = ?", (item_id,))
        self.conn.executemany(
            "INSERT OR IGNORE INTO item_tags (item_id, tag_id) VALUES (?, ?)",
            [(item_id, tag_id) for tag_id in tag_ids],
        )
        self.conn.commit()

    def tags_for_item(self, item_id: int) -> list[sqlite3.Row]:
        return self.query_all(
            """
            SELECT t.* FROM tags t
            JOIN item_tags it ON it.tag_id = t.id
            WHERE it.item_id = ?
            ORDER BY t.name COLLATE NOCASE
            """,
            (item_id,),
        )
