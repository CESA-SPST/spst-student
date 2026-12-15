"""Rozšiřující úkoly cvičení 6 (nepovinné; README, sekce Rozšiřující úkoly).

Přesná síla binomického testu, Šidákova korekce a nejmenší účinek, který z-test
odhalí se zadanou silou. Pipeline tyto funkce nevolá; ověřují je testy třídy
``TestExtensions`` (dokud nejsou doplněné, skončí ``xfailed``).
"""

from __future__ import annotations

import math

import numpy as np

from spst_lib import power, tables
from spst_lib.core import as_pvalues, check_alternative, check_probability


def binom_power(n: int, p0: float, p1: float, alpha: float = 0.05,
                alternative: str = "two-sided") -> float:
    """Vrátí přesnou sílu binomického testu H0: π = p0, je-li skutečná pravděpodobnost
    úspěchu p1 (README, sekce Rozšiřující úkoly):

        síla = Σ P(X = k | π = p1) přes k z kritického oboru,

    kde kritický obor tvoří všechna k = 0, …, n, pro která ``power.binomtest(k, n, p0,
    alternative)`` dává p ≤ α, a pravděpodobnosti dává ``power.binom_pmf(n, p1)``. Pro
    p1 = p0 vyjde skutečná hladina testu.

    Parametry:
        n: počet pokusů, n ≥ 1.
        p0: pravděpodobnost úspěchu z H0, 0 < p0 < 1.
        p1: skutečná pravděpodobnost úspěchu, 0 < p1 < 1.
        alpha: hladina významnosti, 0 < alpha < 1.
        alternative: two-sided | less | greater.
    """
    check_probability(p1, "Skutečná pravděpodobnost úspěchu p1")
    check_probability(alpha, "Hladina významnosti")
    check_alternative(alternative)
    # assert  Ověřte, že síla leží v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte přesnou sílu binomického testu "
        "(src/extensions.py, funkce binom_power; README, sekce Rozšiřující úkoly).")


def sidak(pvals: np.ndarray) -> np.ndarray:
    """Vrátí upravené p-hodnoty Šidákovy korekce (README, sekce Rozšiřující úkoly):

        p̃ᵢ = 1 − (1 − pᵢ)^m.

    Zamítnutí p̃ᵢ ≤ α je totéž jako pᵢ ≤ 1 − (1 − α)^(1/m): pro nezávislé testy je to
    přesně hladina, při které je FWER rovna α (o něco méně přísná než α/m).

    Parametry:
        pvals: p-hodnoty m testů v intervalu [0; 1].
    """
    values = as_pvalues(pvals)
    # assert  Ověřte, že upravené p-hodnoty nejsou větší než Bonferroniho
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Šidákovu korekci "
        "(src/extensions.py, funkce sidak; README, sekce Rozšiřující úkoly).")


def z_min_effect(nobs1: float, target_power: float, alpha: float = 0.05,
                 ratio: float = 1.0, alternative: str = "greater") -> float:
    """Vrátí nejmenší standardizovaný účinek d > 0, který z-test při rozsahu ``nobs1``
    odhalí se silou ``target_power`` (README, sekce Rozšiřující úkoly). Jednostranně:

        d = (z_{1−α} + z_{síla}) / √n_ef,

    n_ef podle ``power.effective_nobs(nobs1, ratio)``. Oboustranně se použije z_{1−α/2}
    a druhý chvost se zahrne opakováním jako ve funkci ``power.z_sample_size``. U
    levostranné alternativy (less) je výsledek záporný.

    Parametry:
        nobs1: rozsah (prvního) výběru, kladné číslo.
        target_power: požadovaná síla, alpha < target_power < 1.
        alpha: hladina významnosti, 0 < alpha < 1.
        ratio: 0 pro jednovýběrový test, jinak n2/n1.
        alternative: two-sided | less | greater.
    """
    check_probability(alpha, "Hladina významnosti")
    check_probability(target_power, "Síla")
    check_alternative(alternative)
    if not target_power > alpha:
        raise ValueError("Síla musí být větší než hladina významnosti.")
    n_ef = power.effective_nobs(nobs1, ratio)
    # assert  Ověřte, že power.z_power(výsledek, nobs1, alpha, ratio, alternative) == target_power
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte nejmenší odhalitelný účinek "
        "(src/extensions.py, funkce z_min_effect; README, sekce Rozšiřující úkoly).")
