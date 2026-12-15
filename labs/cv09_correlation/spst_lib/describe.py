"""Popisné statistiky: výběrový průměr a výběrový rozptyl (spst-lib, modul cvičení 2).

Modul vzniká ve cvičení 2 (funkce ze cvičení 1). Zkopírujte sem svůj soubor
``spst_lib/describe.py`` ze cvičení 2 (nebo z kteréhokoli pozdějšího cvičení, kde ho máte
hotový); README, sekce *Předpoklad: knihovna spst-lib*. Cvičení 9 z modulu volá jen funkce
``mean`` a ``var`` (ve výpočtu Pearsonova korelačního koeficientu v
``spst_lib/correlation.py`` a v souhrnu Anscombeho kvarteta).
"""

from __future__ import annotations

import numpy as np

from .core import as_sample


def mean(x: np.ndarray) -> float:
    """Vrátí výběrový průměr x̄ = (1/n)·Σ xᵢ.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
    """
    sample = as_sample(x, 1)
    # assert  Ověřte, že průměr leží mezi nejmenší a největší hodnotou výběru
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/describe.py svou funkci mean ze cvičení 2 "
        "(README, sekce Předpoklad: knihovna spst-lib).")


def var(x: np.ndarray, ddof: int = 1) -> float:
    """Vrátí výběrový rozptyl s² = Σ (xᵢ − x̄)² / (n − ddof).

    Výchozí ``ddof = 1`` dává výběrový rozptyl (nestranný odhad rozptylu σ²); pozor,
    ``numpy.var`` má výchozí ``ddof = 0``.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n > ddof.
        ddof: počet stupňů volnosti odečtený od n (0 nebo 1).
    """
    if ddof not in (0, 1):
        raise ValueError("Parametr ddof musí být 0, nebo 1.")
    sample = as_sample(x, ddof + 1)
    # assert  Ověřte, že rozptyl konstantního výběru je nulový
    # assert  Ověřte, že rozptyl s ddof = 1 je větší než s ddof = 0 (pro nekonstantní výběr)
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/describe.py svou funkci var ze cvičení 2 "
        "(README, sekce Předpoklad: knihovna spst-lib).")
