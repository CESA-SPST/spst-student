"""Mnohonásobné testování: FWER a korekce Bonferroni, Holm a Benjamini–Hochberg
(spst-lib, nový modul cvičení 6).

Korekce vracejí upravené (korigované) p-hodnoty ve stejném pořadí jako vstup: H0
i-tého testu se zamítá, když je jeho upravená p-hodnota ≤ α. Jména metod a výsledky
odpovídají ``statsmodels.stats.multitest.multipletests`` (``method="bonferroni" |
"holm" | "fdr_bh"``); upravené p-hodnoty Benjaminiho–Hochbergovy metody vrací i
``scipy.stats.false_discovery_control``.

Korekci vybírá funkce ``correction`` podle jména metody (Strategy + Factory): všechny
korekce mají stejné rozhraní (p-hodnoty → upravené p-hodnoty), takže se dají zaměnit
v ``config.yaml`` bez zásahu do kódu.
"""

from __future__ import annotations

import numbers
from collections.abc import Callable

import numpy as np

from .core import MultipleTestResult, as_pvalues, check_probability

METHODS = ("bonferroni", "holm", "fdr_bh")


def fwer(alpha: float, m: int) -> float:
    """Vrátí pravděpodobnost aspoň jednoho chybného zamítnutí (FWER) při m nezávislých
    testech na hladině α, platí-li všechny nulové hypotézy (README, sekce 5.6):

        FWER = 1 − (1 − α)^m.

    Parametry:
        alpha: hladina jednoho testu, 0 < alpha < 1.
        m: počet testů, celé číslo m ≥ 1.
    """
    check_probability(alpha, "Hladina významnosti")
    if not isinstance(m, numbers.Integral) or isinstance(m, bool) or m < 1:
        raise ValueError(f"Počet testů m musí být celé číslo m ≥ 1, zadáno {m!r}.")
    # assert  Ověřte, že pro m = 1 vyjde alpha
    raise NotImplementedError(
        "Úkol: Doplňte FWER m nezávislých testů "
        "(spst_lib/multiple.py, funkce fwer; README, sekce 5.6).")


def bonferroni(pvals: np.ndarray) -> np.ndarray:
    """Vrátí upravené p-hodnoty Bonferroniho korekce (README, sekce 5.7):

        p̃ᵢ = min(1, m · pᵢ).

    Zamítnutí p̃ᵢ ≤ α je totéž jako pᵢ ≤ α/m.

    Parametry:
        pvals: p-hodnoty m testů v intervalu [0; 1].
    """
    values = as_pvalues(pvals)
    # assert  Ověřte, že upravené p-hodnoty nejsou menší než původní
    raise NotImplementedError(
        "Úkol: Doplňte Bonferroniho korekci "
        "(spst_lib/multiple.py, funkce bonferroni; README, sekce 5.7).")


def holm(pvals: np.ndarray) -> np.ndarray:
    """Vrátí upravené p-hodnoty Holmovy (sestupné) korekce (README, sekce 5.7).

    Seřaďte p-hodnoty vzestupně, p₍₁₎ ≤ … ≤ p₍ₘ₎ (``numpy.argsort``). Upravená
    p-hodnota j-té nejmenší je

        p̃₍ⱼ₎ = min(1, max_{i ≤ j} (m − i + 1) · p₍ᵢ₎),

    tedy průběžné maximum (``numpy.maximum.accumulate``) součinů (m − i + 1)·p₍ᵢ₎.
    Výsledek vraťte v původním pořadí testů.

    Parametry:
        pvals: p-hodnoty m testů v intervalu [0; 1].
    """
    values = as_pvalues(pvals)
    # assert  Ověřte, že upravené p-hodnoty nejsou větší než Bonferroniho
    raise NotImplementedError(
        "Úkol: Doplňte Holmovu korekci "
        "(spst_lib/multiple.py, funkce holm; README, sekce 5.7).")


def fdr_bh(pvals: np.ndarray) -> np.ndarray:
    """Vrátí upravené p-hodnoty Benjaminiho–Hochbergovy metody, která řídí FDR
    (README, sekce 5.8).

    Seřaďte p-hodnoty vzestupně, p₍₁₎ ≤ … ≤ p₍ₘ₎. Upravená p-hodnota j-té nejmenší je

        p̃₍ⱼ₎ = min(1, min_{i ≥ j} m · p₍ᵢ₎ / i),

    tedy průběžné minimum odzadu (``numpy.minimum.accumulate`` obráceného pole) podílů
    m·p₍ᵢ₎/i. Výsledek vraťte v původním pořadí testů.

    Parametry:
        pvals: p-hodnoty m testů v intervalu [0; 1].
    """
    values = as_pvalues(pvals)
    # assert  Ověřte, že upravené p-hodnoty nejsou větší než Holmovy
    raise NotImplementedError(
        "Úkol: Doplňte Benjaminiho–Hochbergovu metodu "
        "(spst_lib/multiple.py, funkce fdr_bh; README, sekce 5.8).")


def correction(method: str) -> Callable[[np.ndarray], np.ndarray]:
    """Vrátí funkci korekce podle jména metody (Factory); neznámé jméno vyvolá
    ``ValueError``."""
    corrections = {"bonferroni": bonferroni, "holm": holm, "fdr_bh": fdr_bh}
    if method not in corrections:
        raise ValueError(f"Metoda korekce musí být jedna z {METHODS}, zadáno {method!r}.")
    return corrections[method]


def multipletests(pvals: np.ndarray, alpha: float = 0.05,
                  method: str = "holm") -> MultipleTestResult:
    """Vrátí rozhodnutí a upravené p-hodnoty korekce ``method`` (jako první dvě položky
    ``statsmodels.stats.multitest.multipletests``): H0 se zamítá, když je upravená
    p-hodnota ≤ α. U Bonferroniho a Holmovy korekce je α nejvyšší přípustná FWER,
    u Benjaminiho–Hochbergovy metody nejvyšší přípustná FDR.

    Parametry:
        pvals: p-hodnoty m testů v intervalu [0; 1].
        alpha: FWER, nebo FDR, 0 < alpha < 1.
        method: bonferroni | holm | fdr_bh.
    """
    check_probability(alpha, "Hladina významnosti")
    adjust = correction(method)
    corrected = np.asarray(adjust(as_pvalues(pvals)), dtype=float)
    return MultipleTestResult(corrected <= alpha, corrected)
