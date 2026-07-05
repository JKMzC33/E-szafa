"""Stałe domenowe i dane domyślne (seed) tworzone przy pierwszym uruchomieniu."""

from __future__ import annotations

from enum import Enum


class ContainerType(str, Enum):
    """Typy kontenerów.

    Typy `WARDROBE` i `STORAGE` oznaczają, że ubranie jest "dostępne" do noszenia.
    Typ `LAUNDRY` (kosz na brudy) oznacza niedostępność (pranie).
    """

    WARDROBE = "wardrobe"
    LAUNDRY = "laundry"
    STORAGE = "storage"
    OTHER = "other"


# Typy kontenerów, w których ubranie liczy się jako "dostępne" dla outfitu.
AVAILABLE_CONTAINER_TYPES: frozenset[str] = frozenset(
    {ContainerType.WARDROBE.value, ContainerType.STORAGE.value}
)


# --- Dane domyślne (seed) ---------------------------------------------------

# Kontenery tworzone przy pierwszym uruchomieniu.
DEFAULT_CONTAINERS: list[dict] = [
    {"name": "Szafa", "type": ContainerType.WARDROBE.value, "icon": "checkroom", "color": "#7E57C2"},
    {"name": "Kosz na brudy", "type": ContainerType.LAUNDRY.value, "icon": "local_laundry_service", "color": "#EF5350"},
]

# Kategorie ("mocne" — każde ubranie ma dokładnie jedną).
DEFAULT_CATEGORIES: list[str] = [
    "Sukienki",
    "Bluzki",
    "Spodnie",
    "Spódnice",
    "Swetry",
    "Kurtki",
    "Buty",
    "Akcesoria",
    "Bielizna",
]

# Grupy tagów wraz z domyślnymi tagami ("lekkie" — opcjonalne, wiele-do-wielu).
DEFAULT_TAG_GROUPS: dict[str, list[str]] = {
    "Styl": ["boho", "baggy", "elegancki", "sportowy", "casual"],
    "Sezon": ["letni", "zimowy", "wiosenny", "jesienny", "całoroczny"],
    "Okazja": ["praca", "randka", "impreza", "dom"],
}
