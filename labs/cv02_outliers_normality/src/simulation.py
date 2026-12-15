"""Podíl zamítnutí testu normality simulací (látka cvičení 2, README, sekce 5.9).

Generátor náhodných čísel ``rng`` a funkci testu dostávají funkce hotové zvenku
(dependency injection); žádná funkce si generátor nevytváří sama.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np

DISTRIBUTIONS = ("normal", "t5", "lognormal", "exponential")


def draw_sample(rng: np.random.Generator, distribution: str, n: int) -> np.ndarray:
    """Vrátí jeden výběr rozsahu n: ``normal`` N(0; 1), ``t5`` Studentovo t(5) (symetrické,
    těžší chvosty), ``lognormal`` exp(Z) se Z ~ N(0; 0,5²) a ``exponential`` Exp(1)
    (zešikmená). Testy normality nezávisí na poloze a měřítku, proto stačí jedna volba
    parametrů."""
    if distribution == "normal":
        return rng.standard_normal(n)
    if distribution == "t5":
        return rng.standard_t(5, size=n)
    if distribution == "lognormal":
        return rng.lognormal(0.0, 0.5, size=n)
    if distribution == "exponential":
        return rng.exponential(1.0, size=n)
    raise ValueError(f"Rozdělení musí být jedno z {DISTRIBUTIONS}, zadáno {distribution!r}.")


def simulate_pvalues(rng: np.random.Generator, test: Callable[[np.ndarray], float],
                     distribution: str, n: int, repetitions: int) -> np.ndarray:
    """Vrátí p-hodnoty testu normality z ``repetitions`` výběrů rozsahu n
    (README, sekce 5.9).

    V každé replikaci vygenerujte výběr funkcí ``draw_sample`` a spočítejte jeho
    p-hodnotu funkcí ``test`` (vrací p-hodnotu jako číslo).

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)`` (vytváří vstupní skript).
        test: funkce výběr → p-hodnota, např. ``src.normality.shapiro_pvalue``.
        distribution: normal | t5 | lognormal | exponential.
        n: rozsah jednoho výběru.
        repetitions: počet replikací N.
    """
    # assert  Ověřte, že výsledek má tvar (repetitions,) a hodnoty v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte simulaci p-hodnot testu normality "
        "(src/simulation.py, funkce simulate_pvalues; README, sekce 5.9).")


def rejection_rate(pvalues: np.ndarray, alpha: float) -> float:
    """Podíl replikací, v nichž test zamítl H0 (p ≤ α)."""
    values = np.asarray(pvalues, dtype=float)
    return float(np.count_nonzero(values <= alpha) / values.size)


def mc_standard_error(p: float, repetitions: int) -> float:
    """Monte Carlo chyba odhadu podílu √(p(1 − p)/N)."""
    return math.sqrt(p * (1.0 - p) / repetitions)
