"""Skutečná hladina Studentova a Welchova t-testu při platné H0 simulací (látka
cvičení 5, README, sekce 5.8).

Generátor náhodných čísel ``rng`` a funkci testu dostávají funkce hotové zvenku
(dependency injection); žádná funkce si generátor nevytváří sama.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np


def draw_samples(rng: np.random.Generator, n1: int, n2: int, sigma1: float,
                 sigma2: float) -> tuple[np.ndarray, np.ndarray]:
    """Vrátí dva nezávislé výběry rozsahů n1 a n2 z rozdělení N(0; sigma1²)
    a N(0; sigma2²): střední hodnoty jsou shodné, H0: μ1 = μ2 tedy platí."""
    return rng.normal(0.0, sigma1, size=n1), rng.normal(0.0, sigma2, size=n2)


def simulate_pvalues(rng: np.random.Generator, ttest_ind: Callable, n1: int, n2: int,
                     sigma1: float, sigma2: float, repetitions: int,
                     alternative: str) -> np.ndarray:
    """Vrátí p-hodnoty Studentova a Welchova testu z ``repetitions`` dvojic výběrů,
    které vznikly při platné H0 (README, sekce 5.8): pole tvaru (repetitions, 2),
    sloupec 0 Studentův test, sloupec 1 Welchův test.

    V každé replikaci vygenerujte jednu dvojici výběrů funkcí ``draw_samples`` a oba
    testy spočítejte na téže dvojici: ``ttest_ind(x, y, True, alternative).pvalue``
    a ``ttest_ind(x, y, False, alternative).pvalue``. Vstupní skript předá
    ``spst_lib.twosample.ttest_ind``, testy hotový test ze ``scipy.stats``.

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)`` (vytváří vstupní skript).
        ttest_ind: dvouvýběrový t-test se signaturou ``(x, y, equal_var, alternative)``,
            jehož výsledek má atribut ``pvalue``.
        n1, n2: rozsahy výběrů, každý aspoň 2.
        sigma1, sigma2: směrodatné odchylky obou normálních rozdělení.
        repetitions: počet replikací N.
        alternative: two-sided | less | greater.
    """
    # assert  Ověřte, že výsledek má tvar (repetitions, 2) a hodnoty v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte simulaci p-hodnot Studentova a Welchova testu při platné H0 "
        "(src/level_simulation.py, funkce simulate_pvalues; README, sekce 5.8).")


def rejection_rate(pvalues: np.ndarray, alpha: float) -> float:
    """Podíl replikací, v nichž test zamítl H0 (p ≤ α); odhad skutečné hladiny testu."""
    values = np.asarray(pvalues, dtype=float)
    return float(np.count_nonzero(values <= alpha) / values.size)


def mc_standard_error(p: float, repetitions: int) -> float:
    """Monte Carlo chyba odhadu podílu √(p(1 − p)/N)."""
    return math.sqrt(p * (1.0 - p) / repetitions)
