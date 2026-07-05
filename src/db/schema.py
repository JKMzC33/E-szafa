"""Pełny schemat bazy danych oraz seed danych domyślnych.

Wszystkie tabele tworzone są od razu (Etap 1). Reguły integralności:
- ClothingItem.category_id oraz container_id są OBOWIĄZKOWE (NOT NULL).
- Usuwanie kategorii/kontenera/taga używanego przez ubrania NIE jest kaskadowe
  — na poziomie FK stosujemy ON DELETE RESTRICT, a przeniesienie ubrań
  obsługuje warstwa repository (pytając użytkownika). Tabele łączące
  (ItemTag, OutfitItem) czyszczą się kaskadowo, bo to tylko relacje.
"""

from __future__ import annotations

import sqlite3

from constants import DEFAULT_CATEGORIES, DEFAULT_CONTAINERS, DEFAULT_TAG_GROUPS

SCHEMA_SQL = """
-- Kontenery: "wszystko jest kontenerem"
CREATE TABLE IF NOT EXISTS containers (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL,
    type       TEXT    NOT NULL DEFAULT 'other',
    icon       TEXT,
    color      TEXT,
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Kategorie ("mocne") — każde ubranie ma dokładnie jedną.
CREATE TABLE IF NOT EXISTS categories (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0
);

-- Grupy tagów, np. Styl, Sezon, Okazja.
CREATE TABLE IF NOT EXISTS tag_groups (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT    NOT NULL
);

-- Tagi ("lekkie") należące do grupy.
CREATE TABLE IF NOT EXISTS tags (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL,
    tag_group_id INTEGER NOT NULL,
    color        TEXT,
    FOREIGN KEY (tag_group_id) REFERENCES tag_groups (id) ON DELETE CASCADE
);

-- Ubrania.
CREATE TABLE IF NOT EXISTS clothing_items (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT,
    photo_path     TEXT,
    thumbnail_path TEXT,
    category_id    INTEGER NOT NULL,
    container_id   INTEGER NOT NULL,
    color          TEXT,
    size           TEXT,
    brand          TEXT,
    notes          TEXT,
    created_at     TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (category_id)  REFERENCES categories (id) ON DELETE RESTRICT,
    FOREIGN KEY (container_id) REFERENCES containers (id) ON DELETE RESTRICT
);

-- Relacja wiele-do-wielu ubranie <-> tag.
CREATE TABLE IF NOT EXISTS item_tags (
    item_id INTEGER NOT NULL,
    tag_id  INTEGER NOT NULL,
    PRIMARY KEY (item_id, tag_id),
    FOREIGN KEY (item_id) REFERENCES clothing_items (id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id)  REFERENCES tags (id)           ON DELETE CASCADE
);

-- Outfity (zestawy).
CREATE TABLE IF NOT EXISTS outfits (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL,
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Relacja wiele-do-wielu outfit <-> ubranie.
CREATE TABLE IF NOT EXISTS outfit_items (
    outfit_id INTEGER NOT NULL,
    item_id   INTEGER NOT NULL,
    PRIMARY KEY (outfit_id, item_id),
    FOREIGN KEY (outfit_id) REFERENCES outfits (id)        ON DELETE CASCADE,
    FOREIGN KEY (item_id)   REFERENCES clothing_items (id) ON DELETE CASCADE
);

-- Relacja wiele-do-wielu outfit <-> tag (te same grupy tagów co ubrania).
CREATE TABLE IF NOT EXISTS outfit_tags (
    outfit_id INTEGER NOT NULL,
    tag_id    INTEGER NOT NULL,
    PRIMARY KEY (outfit_id, tag_id),
    FOREIGN KEY (outfit_id) REFERENCES outfits (id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id)    REFERENCES tags (id)    ON DELETE CASCADE
);

-- Historia przenosin (etap późniejszy).
CREATE TABLE IF NOT EXISTS movement_log (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id           INTEGER NOT NULL,
    from_container_id INTEGER,
    to_container_id   INTEGER NOT NULL,
    timestamp         TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (item_id)           REFERENCES clothing_items (id) ON DELETE CASCADE,
    FOREIGN KEY (from_container_id) REFERENCES containers (id)     ON DELETE SET NULL,
    FOREIGN KEY (to_container_id)   REFERENCES containers (id)     ON DELETE CASCADE
);

-- Indeksy pod najczęstsze zapytania (siatki filtrowane po kontenerze/kategorii).
CREATE INDEX IF NOT EXISTS idx_items_container ON clothing_items (container_id);
CREATE INDEX IF NOT EXISTS idx_items_category  ON clothing_items (category_id);
CREATE INDEX IF NOT EXISTS idx_item_tags_tag   ON item_tags (tag_id);
CREATE INDEX IF NOT EXISTS idx_outfit_items    ON outfit_items (item_id);
"""


def init_db(conn: sqlite3.Connection) -> None:
    """Tworzy schemat (jeśli nie istnieje) i wypełnia danymi domyślnymi."""
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    _seed_defaults(conn)


def _seed_defaults(conn: sqlite3.Connection) -> None:
    """Wstawia dane domyślne tylko przy pierwszym uruchomieniu (puste tabele)."""
    cur = conn.cursor()

    # Kontenery domyślne.
    if _is_empty(cur, "containers"):
        cur.executemany(
            "INSERT INTO containers (name, type, icon, color) VALUES (?, ?, ?, ?)",
            [(c["name"], c["type"], c["icon"], c["color"]) for c in DEFAULT_CONTAINERS],
        )

    # Kategorie domyślne (sort_order rosnąco).
    if _is_empty(cur, "categories"):
        cur.executemany(
            "INSERT INTO categories (name, sort_order) VALUES (?, ?)",
            [(name, i) for i, name in enumerate(DEFAULT_CATEGORIES)],
        )

    # Grupy tagów + tagi domyślne.
    if _is_empty(cur, "tag_groups"):
        for group_name, tag_names in DEFAULT_TAG_GROUPS.items():
            cur.execute("INSERT INTO tag_groups (name) VALUES (?)", (group_name,))
            group_id = cur.lastrowid
            cur.executemany(
                "INSERT INTO tags (name, tag_group_id) VALUES (?, ?)",
                [(tag_name, group_id) for tag_name in tag_names],
            )

    conn.commit()


def _is_empty(cur: sqlite3.Cursor, table: str) -> bool:
    """Zwraca True, jeśli tabela nie zawiera żadnych wierszy."""
    cur.execute(f"SELECT 1 FROM {table} LIMIT 1")
    return cur.fetchone() is None
