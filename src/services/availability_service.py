"""Ocena dostępności ubrań i outfitów.

Ubranie jest "dostępne", gdy znajduje się w kontenerze typu wardrobe/storage.
Ubranie w koszu na brudy (laundry) jest niedostępne. Outfit jest dostępny,
gdy wszystkie jego elementy są dostępne.
"""

from __future__ import annotations

import sqlite3

from constants import AVAILABLE_CONTAINER_TYPES


def is_item_available(container_type: str) -> bool:
    """Czy ubranie w kontenerze danego typu jest dostępne do noszenia."""
    return container_type in AVAILABLE_CONTAINER_TYPES


def item_status_icon(container_type: str) -> str:
    """Ikona statusu do wyświetlenia przy elemencie outfitu."""
    return "✅" if is_item_available(container_type) else "🧺"


def is_outfit_available(items: list[sqlite3.Row]) -> bool:
    """Outfit jest dostępny, gdy wszystkie jego elementy są dostępne.

    items: wiersze z kolumną `container_type` (patrz OutfitRepository.items_for_outfit).
    Pusty outfit traktujemy jako niedostępny.
    """
    if not items:
        return False
    return all(is_item_available(row["container_type"]) for row in items)
