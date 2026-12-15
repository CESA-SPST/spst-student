"""Intervaly spolehlivosti pro střední hodnotu a rozptyl (spst-lib, modul cvičení 3).

Modul vzniká ve cvičení 3. Zkopírujte sem svůj soubor ``spst_lib/intervals.py`` ze
cvičení 3 (nebo z kteréhokoli pozdějšího cvičení, kde ho máte hotový); README, sekce
*Předpoklad: knihovna spst-lib*. Cvičení 4 z modulu volá jen funkce ``mean_ci``
a ``var_ci`` (interval spolehlivosti jako druhá cesta k rozhodnutí testu).

Směr ``alternative`` odpovídá směru alternativy testu: ``two-sided`` dává oboustranný
interval, ``greater`` dolní mez (horní je ``inf``), ``less`` horní mez (dolní je ``-inf``,
u rozptylu ``0``).
"""

from __future__ import annotations

import math

import numpy as np
from scipy import stats

from . import describe
from .core import ConfidenceInterval, as_sample, check_alternative, check_probability


def mean_ci(x: np.ndarray, confidence_level: float = 0.95,
            alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí interval spolehlivosti pro střední hodnotu μ při neznámém rozptylu.

    S α = 1 − confidence_level, směrodatnou chybou SE = s/√n a kvantilem
    t-rozdělení s n − 1 stupni volnosti (``stats.t.ppf``):

        two-sided:  (x̄ − t_{1−α/2}·SE;  x̄ + t_{1−α/2}·SE)
        greater:    (x̄ − t_{1−α}·SE;    ∞)
        less:       (−∞;                x̄ + t_{1−α}·SE)

    Předpoklad: nezávislá pozorování z normálního rozdělení (nebo dost velké n).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2.
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
        alternative: two-sided | less | greater.
    """
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    sample = as_sample(x, 2)
    # assert  Ověřte, že interval obsahuje výběrový průměr
    # assert  Ověřte, že s vyšší spolehlivostí je interval širší
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/intervals.py svou funkci mean_ci ze cvičení 3 "
        "(README, sekce Předpoklad: knihovna spst-lib).")


def var_ci(x: np.ndarray, confidence_level: float = 0.95,
           alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí interval spolehlivosti pro rozptyl σ² normálního rozdělení.

    S α = 1 − confidence_level, k = n − 1 a kvantily χ²_p(k) rozdělení χ² s k stupni
    volnosti (``stats.chi2.ppf``):

        two-sided:  (k·s² / χ²_{1−α/2}(k);  k·s² / χ²_{α/2}(k))
        greater:    (k·s² / χ²_{1−α}(k);    ∞)
        less:       (0;                     k·s² / χ²_{α}(k))

    Předpoklad: nezávislá pozorování z normálního rozdělení; na porušení normality je
    interval citlivý i při velkém n.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2.
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
        alternative: two-sided | less | greater.
    """
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    sample = as_sample(x, 2)
    # assert  Ověřte, že interval obsahuje výběrový rozptyl
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/intervals.py svou funkci var_ci ze cvičení 3 "
        "(README, sekce Předpoklad: knihovna spst-lib).")
