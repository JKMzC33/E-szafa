"""Eksport i import backupu (zip = baza + zdjęcia).

Szkielet Etapu 1 — pełna implementacja w Etapie 5 (Szlif).
Zakres docelowy:
- export_backup(dest_zip): spakuj plik bazy + katalogi photos/ i thumbnails/,
- import_backup(src_zip): rozpakuj do katalogu danych i przełącz połączenie
  (patrz db.connection.reset_connection_for_path).
"""

from __future__ import annotations

import zipfile
from pathlib import Path

from config import DATA_DIR, DB_PATH, PHOTOS_DIR, THUMBNAILS_DIR


def export_backup(dest_zip: str) -> str:
    """Pakuje bazę i zdjęcia do archiwum ZIP. Zwraca ścieżkę archiwum."""
    dest = Path(dest_zip)
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
        if DB_PATH.exists():
            zf.write(DB_PATH, arcname=DB_PATH.name)
        for folder in (PHOTOS_DIR, THUMBNAILS_DIR):
            if folder.exists():
                for file in folder.rglob("*"):
                    if file.is_file():
                        zf.write(file, arcname=str(file.relative_to(DATA_DIR)))
    return str(dest)


def import_backup(src_zip: str) -> None:
    """Rozpakowuje archiwum do katalogu danych aplikacji.

    TODO(Etap 5): walidacja zawartości archiwum oraz przełączenie połączenia
    przez db.connection.reset_connection_for_path(DB_PATH) po rozpakowaniu.
    """
    with zipfile.ZipFile(src_zip, "r") as zf:
        zf.extractall(DATA_DIR)
