"""Zarządzanie pojedynczym połączeniem SQLite.

Cała aplikacja korzysta z jednego połączenia (aplikacja jednowątkowa UI Flet).
Włączamy klucze obce (PRAGMA foreign_keys) oraz Row jako fabrykę wierszy,
żeby dostęp do kolumn był po nazwie.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from config import DB_PATH, ensure_dirs

_connection: sqlite3.Connection | None = None


def get_connection() -> sqlite3.Connection:
    """Zwraca współdzielone połączenie SQLite (tworzy je przy pierwszym użyciu)."""
    global _connection
    if _connection is None:
        ensure_dirs()
        _connection = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        _connection.row_factory = sqlite3.Row
        # Klucze obce muszą być włączane per połączenie.
        _connection.execute("PRAGMA foreign_keys = ON")
        # Lepsza współbieżność zapisu/odczytu.
        _connection.execute("PRAGMA journal_mode = WAL")
    return _connection


def close_connection() -> None:
    """Zamyka połączenie (np. przy zamknięciu aplikacji)."""
    global _connection
    if _connection is not None:
        _connection.close()
        _connection = None


def reset_connection_for_path(path: Path) -> sqlite3.Connection:
    """Zamyka bieżące i otwiera nowe połączenie do wskazanego pliku.

    Przydatne po imporcie backupu, gdy plik bazy został podmieniony.
    """
    global _connection
    close_connection()
    _connection = sqlite3.connect(str(path), check_same_thread=False)
    _connection.row_factory = sqlite3.Row
    _connection.execute("PRAGMA foreign_keys = ON")
    _connection.execute("PRAGMA journal_mode = WAL")
    return _connection
