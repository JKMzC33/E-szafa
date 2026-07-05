"""Pomocnicze funkcje renderowania kontrolek Flet.

W Flet 0.85 odczyt `control.page` dla niezamontowanej kontrolki rzuca
RuntimeError (a nie zwraca None). Aby bezpiecznie odświeżać kontrolki, które
mogą jeszcze nie być na stronie (np. podczas pierwszego `build()`), sprawdzamy
`control.parent` — jest `None`, dopóki kontrolka nie zostanie dodana do drzewa.
"""

from __future__ import annotations


def is_mounted(control) -> bool:
    """Czy kontrolka jest już dodana do drzewa strony (można ją aktualizować)."""
    return getattr(control, "parent", None) is not None


def safe_update(control) -> None:
    """Wywołuje control.update() tylko gdy kontrolka jest zamontowana."""
    if is_mounted(control):
        control.update()
