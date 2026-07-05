"""Obsługa zdjęć ubrań: kopiowanie oryginału i generowanie miniatur.

Zdjęcia trzymamy jako pliki w katalogu danych aplikacji; w bazie zapisujemy
tylko ścieżki. Przy zapisie generujemy miniaturę (dłuższy bok ~300px) —
miniatur używamy we wszystkich siatkach/listach ze względu na wydajność.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageOps

from config import PHOTOS_DIR, THUMBNAILS_DIR, THUMBNAIL_SIZE, ensure_dirs


def _unique_name(source: Path, index: int) -> str:
    """Buduje deterministyczną, unikatową nazwę pliku bez losowości.

    index pochodzi z licznika w warstwie wywołującej (np. id ubrania lub
    liczba istniejących plików) — unikamy Date/random, które utrudniałyby testy.
    """
    suffix = source.suffix.lower() or ".jpg"
    return f"item_{index}{suffix}"


def next_photo_index() -> int:
    """Zwraca kolejny wolny indeks zdjęcia na podstawie plików w katalogu.

    Skanuje istniejące pliki `item_<n>.*` i zwraca max+1 (lub 1, gdy brak).
    Dzięki temu nazwy są unikatowe bez użycia losowości/czasu.
    """
    ensure_dirs()
    max_index = 0
    for file in PHOTOS_DIR.glob("item_*"):
        stem = file.stem  # np. "item_12"
        _, _, num = stem.partition("_")
        if num.isdigit():
            max_index = max(max_index, int(num))
    return max_index + 1


def save_photo(source_path: str, index: int) -> tuple[str, str]:
    """Zapisuje oryginał i miniaturę dla wskazanego zdjęcia.

    Zwraca krotkę (photo_path, thumbnail_path) — ścieżki bezwzględne w postaci
    tekstu, gotowe do zapisania w bazie.
    """
    ensure_dirs()
    src = Path(source_path)
    filename = _unique_name(src, index)

    photo_dest = PHOTOS_DIR / filename
    thumb_dest = THUMBNAILS_DIR / filename

    # Kopiujemy oryginał do katalogu aplikacji.
    shutil.copy2(src, photo_dest)

    # Generujemy miniaturę z poszanowaniem orientacji EXIF.
    with Image.open(photo_dest) as img:
        img = ImageOps.exif_transpose(img)
        img.thumbnail((THUMBNAIL_SIZE, THUMBNAIL_SIZE))
        # Konwersja do RGB dla spójnego zapisu (np. PNG z alfą -> JPG).
        if thumb_dest.suffix.lower() in (".jpg", ".jpeg") and img.mode != "RGB":
            img = img.convert("RGB")
        img.save(thumb_dest)

    return str(photo_dest), str(thumb_dest)


def delete_photo(photo_path: str | None, thumbnail_path: str | None) -> None:
    """Usuwa pliki zdjęcia i miniatury (jeśli istnieją)."""
    for p in (photo_path, thumbnail_path):
        if p:
            file = Path(p)
            if file.exists():
                file.unlink()
