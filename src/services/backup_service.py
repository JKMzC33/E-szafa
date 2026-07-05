"""Eksport i import backupu (zip = baza + zdjęcia).

Zakres:
- export_backup(dest_zip): spakuj plik bazy + katalogi photos/ i thumbnails/,
- import_backup(src_zip): zwaliduj archiwum, rozpakuj do katalogu danych
  i przełącz połączenie na odtworzony plik bazy.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

from config import DATA_DIR, DB_PATH, PHOTOS_DIR, THUMBNAILS_DIR, ensure_dirs
from db.connection import close_connection, get_connection, reset_connection_for_path


def _wal_sidecars() -> tuple[Path, Path]:
    """Ścieżki plików pomocniczych WAL (-wal, -shm) obok pliku bazy."""
    return (
        DB_PATH.with_name(DB_PATH.name + "-wal"),
        DB_PATH.with_name(DB_PATH.name + "-shm"),
    )


def export_backup(dest_zip: str) -> str:
    """Pakuje bazę i zdjęcia do archiwum ZIP. Zwraca ścieżkę archiwum."""
    dest = Path(dest_zip)
    if dest.suffix.lower() != ".zip":
        dest = dest.with_suffix(".zip")

    # W trybie WAL świeże zmiany mogą być tylko w pliku -wal. Wymuszamy zapis do
    # głównego pliku bazy, by kopia była kompletna.
    try:
        get_connection().execute("PRAGMA wal_checkpoint(TRUNCATE)")
    except Exception:  # noqa: BLE001 - checkpoint nie może zablokować eksportu
        pass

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
    """Waliduje i rozpakowuje archiwum do katalogu danych, po czym przełącza
    połączenie na odtworzony plik bazy.

    Waliduje, że archiwum zawiera plik bazy o oczekiwanej nazwie, i chroni przed
    wyjściem poza katalog danych (path traversal) przy rozpakowywaniu.
    """
    ensure_dirs()
    with zipfile.ZipFile(src_zip, "r") as zf:
        names = zf.namelist()
        if DB_PATH.name not in names:
            raise ValueError(
                f"Nieprawidłowy backup — brak pliku bazy '{DB_PATH.name}' w archiwum."
            )

        data_root = DATA_DIR.resolve()
        for member in names:
            target = (DATA_DIR / member).resolve()
            if not str(target).startswith(str(data_root)):
                raise ValueError(f"Podejrzana ścieżka w archiwum: {member}")

        # Zamykamy połączenie (Windows blokuje nadpisanie otwartego pliku bazy)
        # i usuwamy pozostałości WAL, by nie zostały nałożone na przywróconą bazę.
        close_connection()
        for sidecar in _wal_sidecars():
            if sidecar.exists():
                sidecar.unlink()

        zf.extractall(DATA_DIR)

    # Po podmianie pliku bazy odtwarzamy połączenie.
    reset_connection_for_path(DB_PATH)
