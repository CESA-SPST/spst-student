"""Korelace: Pearsonův a Spearmanův korelační koeficient, test korelace a interval
spolehlivosti přes Fisherovu z (spst-lib, nový modul cvičení 9).

Funkce ``pearsonr`` a ``spearmanr`` mají jména, parametry a výsledky jako ``scipy.stats``
(výsledek korelace je ``CorrelationResult(statistic, pvalue)``). Test korelace
``correlation_test`` a interval ``fisher_ci`` jsou samostatné funkce; ve ``scipy`` počítá
p-hodnotu přímo ``pearsonr`` a interval metoda výsledku
``pearsonr(x, y).confidence_interval(confidence_level)``. Ze ``scipy.stats`` modul nepoužívá
nic přímo: průměr a rozptyl počítá ``describe``, kvantily a p-hodnoty ``tables``, pořadí
``nonparametric.rankdata`` (ze cvičení 7).
"""

from __future__ import annotations

import math
import numbers

import numpy as np

from . import describe, nonparametric, tables
from .core import (ConfidenceInterval, CorrelationResult, HypothesisResult, as_sample,
                   check_alternative, check_probability)


def _pair(x: np.ndarray, y: np.ndarray, min_size: int) -> tuple[np.ndarray, np.ndarray]:
    """Převede dvojici výběrů na pole typu float a ověří, že mají stejnou délku."""
    first, second = as_sample(x, min_size), as_sample(y, min_size)
    if first.size != second.size:
        raise ValueError(f"Výběry x a y musí mít stejnou délku (dvojice hodnot), mají "
                         f"{first.size} a {second.size}.")
    return first, second


def _check_n(n: int, min_size: int) -> None:
    if not (isinstance(n, numbers.Integral) and n >= min_size):
        raise ValueError(f"Počet dvojic n musí být celé číslo aspoň {min_size}, zadáno {n!r}.")


def correlation_test(r: float, n: int, alternative: str = "two-sided") -> HypothesisResult:
    """Vrátí t-test hypotézy H0: ρ = 0 pro korelační koeficient ``r`` z ``n`` dvojic
    (README, sekce 5.2):

        t = r·√(n − 2) / √(1 − r²),   df = n − 2,

    p-hodnota funkcí ``tables.p_value("t", t, alternative, df)``. Vraťte
    ``HypothesisResult(statistic, df, pvalue)``. Pro |r| = 1 (body přesně na přímce) je
    t nekonečné; tento případ je předvyplněný.

    Parametry:
        r: korelační koeficient, −1 ≤ r ≤ 1.
        n: počet dvojic, n ≥ 3.
        alternative: two-sided | less (ρ < 0) | greater (ρ > 0).
    """
    check_alternative(alternative)
    _check_n(n, 3)
    if not -1.0 <= r <= 1.0:
        raise ValueError(f"Korelační koeficient musí ležet v intervalu [-1; 1], zadáno {r!r}.")
    if abs(r) == 1.0:
        statistic = math.copysign(math.inf, r)
        return HypothesisResult(statistic, n - 2,
                                tables.p_value("t", statistic, alternative, n - 2))
    # assert  Ověřte, že statistika t má stejné znaménko jako r
    raise NotImplementedError(
        "Úkol: Doplňte t-test korelace H0: rho = 0 "
        "(spst_lib/correlation.py, funkce correlation_test; README, sekce 5.2).")


def pearsonr(x: np.ndarray, y: np.ndarray, alternative: str = "two-sided") -> CorrelationResult:
    """Vrátí Pearsonův korelační koeficient a p-hodnotu testu H0: ρ = 0, jako
    ``scipy.stats.pearsonr(x, y, alternative=alternative)`` (README, sekce 5.1 a 5.2):

        r = s_xy / (s_x · s_y),   s_xy = Σ (xᵢ − x̄)(yᵢ − ȳ) / (n − 1),

    průměry funkcí ``describe.mean``, rozptyly s_x², s_y² funkcí ``describe.var``
    (ddof = 1), p-hodnota funkcí ``correlation_test``. Zaokrouhlovací chyba může dát
    hodnotu nepatrně mimo interval [−1; 1]; výsledek do něj proto omezte, např.
    ``min(1.0, max(-1.0, r))``. Vraťte ``CorrelationResult(statistic, pvalue)``.

    Parametry:
        x, y: dvojice hodnot (xᵢ, yᵢ) téhož objektu, stejná délka n ≥ 3, žádný výběr
            není konstantní.
        alternative: two-sided | less (ρ < 0) | greater (ρ > 0).
    """
    check_alternative(alternative)
    first, second = _pair(x, y, 3)
    if np.ptp(first) == 0 or np.ptp(second) == 0:
        raise ValueError("Korelační koeficient konstantního výběru není definován "
                         "(směrodatná odchylka je nulová).")
    # assert  Ověřte, že -1 <= r <= 1
    # assert  Ověřte, že pearsonr(x, y) a pearsonr(y, x) dávají stejné r
    raise NotImplementedError(
        "Úkol: Doplňte Pearsonův korelační koeficient a jeho test "
        "(spst_lib/correlation.py, funkce pearsonr; README, sekce 5.1).")


def spearmanr(x: np.ndarray, y: np.ndarray, alternative: str = "two-sided") -> CorrelationResult:
    """Vrátí Spearmanův korelační koeficient r_S a p-hodnotu testu H0: ρ_S = 0, jako
    ``scipy.stats.spearmanr(x, y, alternative=alternative)`` (README, sekce 5.3).

    Spearmanův koeficient je Pearsonův koeficient pořadí: ``pearsonr`` použitý na
    ``nonparametric.rankdata(x)`` a ``nonparametric.rankdata(y)``. p-hodnota je tím také z t-testu se stupni
    volnosti n − 2 (aproximace jako ve ``scipy``).

    Parametry:
        x, y: dvojice hodnot téhož objektu (i pořadové proměnné), stejná délka n ≥ 3.
        alternative: two-sided | less | greater.
    """
    check_alternative(alternative)
    first, second = _pair(x, y, 3)
    # assert  Ověřte, že r_S se nezmění, když y nahradíte rostoucí funkcí y (např. y**3)
    raise NotImplementedError(
        "Úkol: Doplňte Spearmanův korelační koeficient jako Pearsonův koeficient pořadí "
        "(spst_lib/correlation.py, funkce spearmanr; README, sekce 5.3).")


def fisher_ci(r: float, n: int, confidence_level: float = 0.95,
              alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí interval spolehlivosti pro korelační koeficient ρ přes Fisherovu
    transformaci z, jako ``scipy.stats.pearsonr(x, y, alternative=alternative)
    .confidence_interval(confidence_level)`` (README, sekce 5.4):

        z = artanh(r),   SE = 1/√(n − 3),
        two-sided:  (tanh(z − z_{(1+γ)/2}·SE);  tanh(z + z_{(1+γ)/2}·SE)),
        less:       (−1;  tanh(z + z_γ·SE)),
        greater:    (tanh(z − z_γ·SE);  1),

    kde γ = ``confidence_level`` a z_q je kvantil normovaného normálního rozdělení
    (``tables.quantile("norm", q)``). Funkce ``math.atanh`` a ``math.tanh`` počítají
    artanh a tanh.

    Parametry:
        r: korelační koeficient, −1 < r < 1.
        n: počet dvojic, n ≥ 4.
        confidence_level: spolehlivost γ = 1 − α, 0 < γ < 1.
        alternative: two-sided | less | greater (směr jako u testu).
    """
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    _check_n(n, 4)
    if not -1.0 < r < 1.0:
        raise ValueError("Interval přes Fisherovu z vyžaduje -1 < r < 1 (pro |r| = 1 je "
                         f"artanh(r) nekonečné), zadáno {r!r}.")
    # assert  Ověřte, že interval obsahuje r
    raise NotImplementedError(
        "Úkol: Doplňte interval spolehlivosti pro rho přes Fisherovu z "
        "(spst_lib/correlation.py, funkce fisher_ci; README, sekce 5.4).")
