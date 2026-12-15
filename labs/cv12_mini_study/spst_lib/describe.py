"""Popisné statistiky: průměr, rozptyl a kvantil (spst-lib, modul cvičení 2).

Modul vzniká ve cvičení 2 (funkce ze cvičení 1). Zkopírujte sem své funkce ``mean``,
``var`` a ``quantile`` ze cvičení 2 (``mean`` a ``var`` i z kteréhokoli pozdějšího
cvičení), případně celý svůj soubor ``spst_lib/describe.py`` ze cvičení 2; pozdější
cvičení nesou jen ``mean`` a ``var``. README, sekce *Předpoklad: knihovna spst-lib*. Cvičení 12 z modulu volá jen
funkce ``mean``, ``var`` a ``quantile`` (popis dat a medián ve fázi 3; průměr a rozptyl
volají i testy v ``spst_lib/twosample.py`` a ``spst_lib/onesample.py``), proto modul nese
jen je.
"""

from __future__ import annotations

import math

import numpy as np

from .core import as_sample

QUANTILE_METHODS = ("linear", "weibull")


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


def quantile(x: np.ndarray, q: float, method: str = "linear") -> float:
    """Vrátí výběrový kvantil řádu q zvolenou konvencí, shodně
    s ``numpy.quantile(x, q, method=method)``.

    Pro seřazené hodnoty x₍₁₎ ≤ … ≤ x₍ₙ₎ je poloha h (číslováno od 1)
        linear:  h = (n − 1)·q + 1,
        weibull: h = (n + 1)·q, omezená na interval [1; n],
    a kvantil je lineární interpolace Q = x₍ₖ₎ + (h − k)·(x₍ₖ₊₁₎ − x₍ₖ₎), k = ⌊h⌋.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
        q: řád kvantilu v intervalu [0; 1] (0,5 = medián, 0,25 a 0,75 = kvartily).
        method: konvence "linear" (výchozí v numpy a pandas), nebo "weibull".
    """
    if method not in QUANTILE_METHODS:
        raise ValueError(f"Konvence kvantilu musí být jedna z {QUANTILE_METHODS}, "
                         f"zadáno {method!r}.")
    if not 0.0 <= q <= 1.0:
        raise ValueError(f"Řád kvantilu musí ležet v intervalu [0; 1], zadáno {q!r}.")
    sample = as_sample(x, 1)
    # assert  Ověřte, že quantile(x, 0) == min(x) a quantile(x, 1) == max(x)
    # assert  Ověřte, že pro lichý rozsah je medián prostřední hodnota seřazeného výběru
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/describe.py svou funkci quantile ze cvičení 2 "
        "(README, sekce Předpoklad: knihovna spst-lib).")
