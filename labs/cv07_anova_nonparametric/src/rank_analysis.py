"""Kruskalův–Wallisův test a párová porovnání Mannovým–Whitneyovým testem s Bonferroniho
korekcí (látka cvičení 7, předvyplněné; README, sekce 5.6, 5.9 a 5.10).

Pořadí, statistiky a p-hodnoty počítá knihovna (``lib.nonparametric``, ``lib.tables``);
vstupní skript předá balík ``lib``. Volbu mezi přesným rozdělením a normální aproximací
(``choose_method``) dělá tento modul: knihovna počítá jen tu metodu, o kterou se žádá.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from spst_lib.core import HypothesisResult

# Největší počet hodnot (u Wilcoxonova testu nenulových rozdílů, u Mannova–Whitneyova
# testu n1 + n2), pro který volba auto použije přesné rozdělení (jen bez shod).
EXACT_LIMIT = 50


def choose_method(lib, setting: str, values: np.ndarray) -> str:
    """Metoda pořadového testu pro hodnoty ``values``: ``exact`` a ``asymptotic`` se
    vrátí beze změny; ``auto`` dá ``exact``, když hodnoty nemají shody
    (``lib.nonparametric.tie_term`` je 0) a je jich nejvýše ``EXACT_LIMIT``, jinak
    ``asymptotic``."""
    if setting != "auto":
        return setting
    values = np.asarray(values, dtype=float)
    if values.size <= EXACT_LIMIT and lib.nonparametric.tie_term(values) == 0:
        return "exact"
    return "asymptotic"


@dataclass(frozen=True)
class RankReport:
    """Kruskalův–Wallisův test: společná pořadí, součty a průměry pořadí ve skupinách."""

    names: tuple[str, ...]
    ranks: dict[str, np.ndarray]    # pořadí hodnot každé skupiny (ve společném pořadí)
    rank_sums: np.ndarray           # R_j
    mean_ranks: np.ndarray          # R_j / n_j
    ties: float                     # Σ (t³ − t) všech hodnot (0: bez shod)
    result: HypothesisResult        # H (s korekcí na shody), df = k − 1, p-hodnota
    critical: float                 # χ²_{1−α}(k − 1)


@dataclass(frozen=True)
class PairwiseRank:
    """Mannův–Whitneyův test jedné dvojice skupin."""

    first: str
    second: str
    statistic: float                # U₁ první skupiny dvojice
    pvalue: float
    method: str                     # exact | asymptotic
    reject: bool                    # p ≤ α/m (Bonferroni, m = počet dvojic)


def analyze_ranks(lib, groups: Mapping[str, np.ndarray], alpha: float) -> RankReport:
    """Společná pořadí všech hodnot (``lib.nonparametric.rankdata``), součty a průměry
    pořadí ve skupinách, Kruskalův–Wallisův test (``lib.nonparametric.kruskal``)
    a kritická hodnota χ²_{1−α}(k − 1) (``lib.tables.critical_value``)."""
    names = tuple(groups)
    samples = [np.asarray(groups[name], dtype=float) for name in names]
    pooled = np.concatenate(samples)
    ranks = lib.nonparametric.rankdata(pooled)
    bounds = np.cumsum([0] + [sample.size for sample in samples])
    split = {name: ranks[lo:hi] for name, lo, hi in zip(names, bounds[:-1], bounds[1:])}
    rank_sums = np.array([np.sum(split[name]) for name in names])
    mean_ranks = rank_sums / np.array([sample.size for sample in samples])
    result = lib.nonparametric.kruskal(*samples)
    region = lib.tables.critical_value("chi2", alpha, "greater", result.df)
    return RankReport(names, split, rank_sums, mean_ranks, lib.nonparametric.tie_term(pooled),
                      result, region.high)


def pairwise_mannwhitney(lib, groups: Mapping[str, np.ndarray], alpha: float,
                         setting: str) -> tuple[PairwiseRank, ...]:
    """Oboustranný Mannův–Whitneyův test každé dvojice skupin
    (``lib.nonparametric.mannwhitneyu``, metoda podle ``choose_method``); zamítá se při
    p ≤ α/m, m je počet dvojic (Bonferroniho korekce, cvičení 6)."""
    names = tuple(groups)
    pairs = list(combinations(names, 2))
    out = []
    for first, second in pairs:
        x = np.asarray(groups[first], dtype=float)
        y = np.asarray(groups[second], dtype=float)
        method = choose_method(lib, setting, np.concatenate([x, y]))
        result = lib.nonparametric.mannwhitneyu(x, y, "two-sided", method)
        out.append(PairwiseRank(first, second, float(result.statistic), float(result.pvalue),
                                method, bool(result.pvalue <= alpha / len(pairs))))
    return tuple(out)
