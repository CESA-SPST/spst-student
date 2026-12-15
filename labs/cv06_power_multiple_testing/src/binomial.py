"""Binomický test každé osoby ve skupině, kritický obor a skutečná hladina testu
(látka cvičení 6, předvyplněné; README, sekce 5.5 a 5.6).

Binomický test počítá knihovna (``lib.power.binomtest``); vstupní skript předá balík
``lib`` (dependency injection). Záložní výpočet není: nedokončená funkce knihovny
vyvolá ``NotImplementedError`` a vstupní skript fázi přeskočí.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np


def rejection_set(binomtest: Callable, trials: int, p0: float, alpha: float,
                  alternative: str) -> np.ndarray:
    """Kritický obor binomického testu: všechny počty úspěchů k = 0, …, n, pro které
    test H0: π = p0 dává p ≤ α."""
    return np.array([k for k in range(trials + 1)
                     if binomtest(k, trials, p0, alternative).pvalue <= alpha], dtype=int)


def actual_level(pmf: np.ndarray, region: np.ndarray) -> float:
    """Skutečná hladina testu: pravděpodobnost kritického oboru při platné H0, součet
    P(X = k) přes k z kritického oboru. U diskrétního rozdělení bývá menší než α."""
    return float(np.sum(np.asarray(pmf)[np.asarray(region, dtype=int)]))


@dataclass(frozen=True)
class GroupReport:
    """Binomické testy všech osob ve skupině."""

    counts: np.ndarray              # počet úspěchů každé osoby
    pvalues: np.ndarray             # p-hodnota binomického testu každé osoby
    region: np.ndarray              # kritický obor (hodnoty k)
    pmf: np.ndarray                 # P(X = k) při platné H0, k = 0, …, n
    level: float                    # skutečná hladina jednoho testu

    @property
    def rejections(self) -> int:
        """Počet osob, u kterých se H0 zamítá (k v kritickém oboru)."""
        return int(np.count_nonzero(np.isin(self.counts, self.region)))


def analyze_group(lib, counts: np.ndarray, trials: int, p0: float, alpha: float,
                  alternative: str) -> GroupReport:
    """Binomický test H0: π = p0 pro každou osobu, kritický obor a skutečná hladina."""
    pvalues = np.array([lib.power.binomtest(int(k), trials, p0, alternative).pvalue
                        for k in counts])
    region = rejection_set(lib.power.binomtest, trials, p0, alpha, alternative)
    pmf = lib.power.binom_pmf(trials, p0)
    return GroupReport(np.asarray(counts, dtype=int), pvalues, region, pmf,
                       actual_level(pmf, region))
