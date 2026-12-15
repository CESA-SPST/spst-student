"""Pokrytí intervalu spolehlivosti simulací (látka cvičení 3, README, sekce 5.8).

Generátor ``rng``, způsob generování dat ``draw`` a funkci intervalu ``interval``
dostávají funkce hotové zvenku (dependency injection): vstupní skript předá funkce
knihovny ``spst_lib.intervals``, testy hotové funkce ``scipy.stats``.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np

from spst_lib.core import ConfidenceInterval

from .sampling import draw_sample


def sample_drawer(distribution: str, n: int, mean: float,
                  sd: float) -> Callable[[np.random.Generator], np.ndarray]:
    """Vrátí funkci ``draw(rng)``, která vygeneruje jeden výběr rozsahu ``n``
    (``draw_sample``)."""
    return lambda rng: draw_sample(rng, distribution, mean, sd, n)


def count_drawer(nobs: int, p: float) -> Callable[[np.random.Generator], int]:
    """Vrátí funkci ``draw(rng)``, která vygeneruje počet úspěchů v ``nobs`` nezávislých
    pokusech s pravděpodobností úspěchu ``p`` (binomické rozdělení)."""
    return lambda rng: int(rng.binomial(nobs, p))


def simulate_intervals(rng: np.random.Generator, draw: Callable[[np.random.Generator], object],
                       interval: Callable[[object], ConfidenceInterval],
                       repetitions: int) -> tuple[np.ndarray, np.ndarray]:
    """Vrátí dolní a horní meze intervalů spolehlivosti z ``repetitions`` replikací
    (README, sekce 5.8).

    V každé replikaci vygenerujte data funkcí ``draw(rng)`` a spočítejte z nich interval
    funkcí ``interval(data)``; uložte jeho meze ``low`` a ``high``.

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)`` (vytváří vstupní skript).
        draw: funkce, která z generátoru vytvoří data jedné replikace (výběr nebo počet
            úspěchů; ``sample_drawer``, ``count_drawer``).
        interval: funkce, která z dat jedné replikace vrátí ``ConfidenceInterval``.
        repetitions: počet replikací N ≥ 1.

    Vrací:
        Dvojici polí dolních a horních mezí, obě tvaru ``(repetitions,)``.
    """
    if repetitions < 1:
        raise ValueError("Simulace potřebuje aspoň jednu replikaci.")
    # assert  Ověřte, že obě pole mají tvar (repetitions,)
    raise NotImplementedError(
        "Úkol: Doplňte simulaci intervalů spolehlivosti "
        "(src/coverage.py, funkce simulate_intervals; README, sekce 5.8).")


def covers(low, high, value: float):
    """Vrátí, zda interval [low; high] obsahuje hodnotu ``value``; meze se počítají do
    intervalu (README, sekce 5.8).

    Funguje pro jeden interval (čísla ``low``, ``high`` → ``bool``) i pro pole mezí
    stejného tvaru (→ pole ``bool`` po prvcích).
    """
    # assert  Ověřte, že interval (1; 2) obsahuje hodnotu 2 a neobsahuje hodnotu 3
    raise NotImplementedError(
        "Úkol: Doplňte, zda interval obsahuje danou hodnotu "
        "(src/coverage.py, funkce covers; README, sekce 5.8).")


def coverage_rate(covered: np.ndarray) -> float:
    """Podíl replikací, ve kterých interval obsahoval skutečnou hodnotu (odhad pokrytí)."""
    values = np.asarray(covered, dtype=bool)
    if values.size == 0:
        raise ValueError("Odhad pokrytí potřebuje aspoň jednu replikaci.")
    return float(np.count_nonzero(values) / values.size)


def mc_standard_error(p: float, repetitions: int) -> float:
    """Monte Carlo chyba odhadu podílu √(p(1 − p)/N)."""
    return math.sqrt(p * (1.0 - p) / repetitions)


def exact_proportion_coverage(interval: Callable[[int], ConfidenceInterval], nobs: int,
                              p: float) -> float:
    """Přesné pokrytí intervalu pro podíl: součet binomických pravděpodobností
    P(X = k) = C(n, k)·pᵏ·(1 − p)ⁿ⁻ᵏ přes ta k = 0, …, n, pro která interval
    ``interval(k)`` obsahuje p (funkce ``covers``)."""
    bounds = np.array([[ci.low, ci.high] for ci in map(interval, range(nobs + 1))])
    inside = covers(bounds[:, 0], bounds[:, 1], p)
    weights = [math.comb(nobs, k) * p**k * (1.0 - p) ** (nobs - k) for k in range(nobs + 1)]
    return float(sum(w for w, hit in zip(weights, inside) if hit))
