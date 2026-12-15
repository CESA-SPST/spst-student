"""Rozdělení p-hodnot při platné H0 simulací (látka cvičení 4, README, sekce 5.8).

Generátor náhodných čísel ``rng`` a funkci testu dostávají funkce hotové zvenku
(dependency injection); žádná funkce si generátor nevytváří sama.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np

DISTRIBUTIONS = ("normal", "exponential")


def draw_sample(rng: np.random.Generator, distribution: str, n: int, mu0: float,
                sigma: float) -> np.ndarray:
    """Vrátí jeden výběr rozsahu n z rozdělení se střední hodnotou mu0, tj. při platné
    H0: μ = mu0. ``normal``: N(mu0, sigma²); ``exponential``: exponenciální rozdělení
    se střední hodnotou mu0 (zešikmené, sigma se nepoužije)."""
    if distribution == "normal":
        return rng.normal(mu0, sigma, size=n)
    if distribution == "exponential":
        return rng.exponential(mu0, size=n)
    raise ValueError(f"Rozdělení musí být jedno z {DISTRIBUTIONS}, zadáno {distribution!r}.")


def simulate_pvalues(rng: np.random.Generator, ttest: Callable, distribution: str, n: int,
                     repetitions: int, mu0: float, sigma: float,
                     alternative: str) -> np.ndarray:
    """Vrátí p-hodnoty jednovýběrového t-testu H0: μ = mu0 z ``repetitions``
    výběrů, které vznikly při platné H0 (README, sekce 5.8).

    V každé replikaci vygenerujte výběr funkcí ``draw_sample`` a otestujte ho funkcí
    ``ttest``: ``ttest(x, mu0, alternative).pvalue``. Vstupní skript předá
    ``spst_lib.onesample.ttest_1samp``, testy hotový t-test ze ``scipy.stats``.

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)`` (vytváří vstupní skript).
        ttest: jednovýběrový t-test se signaturou ``(x, popmean, alternative)``, jehož
            výsledek má atribut ``pvalue``.
        distribution: normal | exponential.
        n: rozsah jednoho výběru, n ≥ 2.
        repetitions: počet replikací N.
        mu0: střední hodnota rozdělení = hodnota z H0.
        sigma: směrodatná odchylka normálního rozdělení.
        alternative: two-sided | less | greater.
    """
    # assert  Ověřte, že výsledek má tvar (repetitions,) a hodnoty v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte simulaci p-hodnot při platné H0 "
        "(src/pvalue_simulation.py, funkce simulate_pvalues; README, sekce 5.8).")


def rejection_rate(pvalues: np.ndarray, alpha: float) -> float:
    """Podíl replikací, v nichž test zamítl H0 (p ≤ α); odhad skutečné hladiny testu."""
    values = np.asarray(pvalues, dtype=float)
    return float(np.count_nonzero(values <= alpha) / values.size)


def mc_standard_error(p: float, repetitions: int) -> float:
    """Monte Carlo chyba odhadu podílu √(p(1 − p)/N)."""
    return math.sqrt(p * (1.0 - p) / repetitions)
