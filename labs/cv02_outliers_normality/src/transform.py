"""Transformace dat: logaritmus a Box-Coxova transformace (látka cvičení 2, README,
sekce 5.8).

Parametr λ Box-Coxovy transformace se volí tak, aby transformovaná data měla co
největší věrohodnost za předpokladu normálního rozdělení. Funkci ``boxcox_llf``
maximalizuje předvyplněná funkce ``boxcox_lambda``; pipeline výsledek porovná
s ``scipy.stats.boxcox``.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
from scipy import optimize

LAMBDA_BOUNDS = (-20.0, 20.0)   # interval, ve kterém se λ hledá


def _positive_sample(x: np.ndarray) -> np.ndarray:
    sample = np.asarray(x, dtype=float)
    if sample.ndim != 1 or sample.size < 2 or not np.all(np.isfinite(sample)):
        raise ValueError("Transformace potřebuje jednorozměrný výběr aspoň dvou konečných "
                         "hodnot.")
    if np.any(sample <= 0):
        raise ValueError("Box-Coxova transformace je definovaná jen pro kladná data.")
    return sample


def boxcox(x: np.ndarray, lmbda: float) -> np.ndarray:
    """Vrátí Box-Coxovu transformaci kladných dat (README, sekce 5.8):

        y = (x^λ − 1)/λ   pro λ ≠ 0,
        y = ln x          pro λ = 0.

    Parametry:
        x: jednorozměrný výběr kladných hodnot.
        lmbda: parametr λ.
    """
    sample = _positive_sample(x)
    # assert  Ověřte, že pro λ = 1 je výsledek x − 1
    raise NotImplementedError(
        "Úkol: Doplňte Box-Coxovu transformaci "
        "(src/transform.py, funkce boxcox; README, sekce 5.8).")


def boxcox_llf(x: np.ndarray, lmbda: float) -> float:
    """Vrátí logaritmickou věrohodnostní funkci Box-Coxovy transformace (README,
    sekce 5.8):

        ℓ(λ) = −(n/2)·ln σ̂²(λ) + (λ − 1)·Σ ln xᵢ,

    kde σ̂²(λ) je rozptyl transformovaných dat ``boxcox(x, lmbda)`` s dělitelem n.
    Stejnou veličinu počítá ``scipy.stats.boxcox_llf``.

    Parametry:
        x: jednorozměrný výběr kladných hodnot.
        lmbda: parametr λ.
    """
    sample = _positive_sample(x)
    # assert  Ověřte, že ℓ(λ) je konečné číslo
    raise NotImplementedError(
        "Úkol: Doplňte logaritmickou věrohodnost Box-Coxovy transformace "
        "(src/transform.py, funkce boxcox_llf; README, sekce 5.8).")


def boxcox_lambda(x: np.ndarray, llf: Callable[[np.ndarray, float], float] = boxcox_llf,
                  bounds: tuple[float, float] = LAMBDA_BOUNDS) -> float:
    """Vrátí λ, které maximalizuje ``llf(x, λ)`` na intervalu ``bounds`` (Brentova metoda
    ``scipy.optimize.minimize_scalar`` s tolerancí 1e-10)."""
    sample = _positive_sample(x)
    result = optimize.minimize_scalar(lambda lam: -llf(sample, lam), bounds=bounds,
                                      method="bounded", options={"xatol": 1e-10})
    return float(result.x)
