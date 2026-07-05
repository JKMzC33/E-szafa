"""Konfiguracja ścieżek aplikacji.

Wszystkie dane (baza, zdjęcia, miniatury) trzymamy w katalogu danych aplikacji,
tak aby na Androidzie zapisywać w prywatnym, trwałym storage aplikacji.
Na desktopie (development) używamy katalogu roboczego / katalogu domowego.
"""

from __future__ import annotations

import os
from pathlib import Path

# Nazwa aplikacji — używana do budowy ścieżki katalogu danych.
APP_NAME = "eszafa"


def _resolve_data_dir() -> Path:
    """Zwraca katalog danych aplikacji.

    Flet ustawia zmienną FLET_APP_STORAGE_DATA na trwały, prywatny katalog
    danych na urządzeniu. Jeśli jej nie ma (np. `flet run` na desktopie),
    używamy lokalnego katalogu `.eszafa_data` w katalogu domowym użytkownika.
    """
    flet_storage = os.environ.get("FLET_APP_STORAGE_DATA")
    if flet_storage:
        return Path(flet_storage)
    return Path.home() / f".{APP_NAME}_data"


# Bazowy katalog danych.
DATA_DIR: Path = _resolve_data_dir()

# Podkatalogi na zdjęcia i miniatury.
PHOTOS_DIR: Path = DATA_DIR / "photos"
THUMBNAILS_DIR: Path = DATA_DIR / "thumbnails"

# Plik bazy danych SQLite.
DB_PATH: Path = DATA_DIR / "eszafa.db"

# Rozmiar dłuższego boku miniatury (px).
THUMBNAIL_SIZE: int = 300


def ensure_dirs() -> None:
    """Tworzy wszystkie wymagane katalogi danych, jeśli nie istnieją."""
    for directory in (DATA_DIR, PHOTOS_DIR, THUMBNAILS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
