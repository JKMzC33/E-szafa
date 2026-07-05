"""Bazowa warstwa dostępu do danych.

Wszystkie repozytoria dziedziczą po BaseRepository i korzystają z jednego
połączenia SQLite. Zapytania są parametryzowane (ochrona przed SQL injection).
"""

from __future__ import annotations

import sqlite3

from db.connection import get_connection


class BaseRepository:
    """Wspólne metody wykonujące zapytania na współdzielonym połączeniu."""

    @property
    def conn(self) -> sqlite3.Connection:
        # Pobieramy połączenie dynamicznie — po imporcie backupu może się zmienić.
        return get_connection()

    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        """Wykonuje zapytanie modyfikujące i zatwierdza transakcję."""
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur

    def query_all(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        """Zwraca wszystkie wiersze wyniku zapytania."""
        return self.conn.execute(sql, params).fetchall()

    def query_one(self, sql: str, params: tuple = ()) -> sqlite3.Row | None:
        """Zwraca pierwszy wiersz wyniku lub None."""
        return self.conn.execute(sql, params).fetchone()

    def insert(self, sql: str, params: tuple = ()) -> int:
        """Wykonuje INSERT i zwraca id nowego wiersza."""
        cur = self.execute(sql, params)
        return int(cur.lastrowid)
