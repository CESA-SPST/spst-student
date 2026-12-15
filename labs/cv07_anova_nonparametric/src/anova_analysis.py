"""Popis skupin, předpoklady analýzy rozptylu, tabulka ANOVA a Tukeyho metoda
(látka cvičení 7, předvyplněné; README, sekce 5.1 až 5.5).

Výpočty vzorců dělá knihovna (``lib.describe``, ``lib.anova``, ``lib.tables``); vstupní
skript předá balík ``lib`` (dependency injection). Záložní výpočet není: nedokončená
funkce knihovny vyvolá ``NotImplementedError`` a vstupní skript fázi přeskočí.

Testy předpokladů (Shapirův–Wilkův test normality, Leveneův test shody rozptylů)
a Tukeyho metoda mnohonásobného porovnání se berou hotové ze ``scipy.stats``: cvičení je
jen počítá a vykládá, knihovna spst-lib je nemá (README, sekce 5.4 a 5.5).
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from itertools import combinations

import numpy as np
from scipy import stats

from spst_lib.core import AnovaTable

# Shapirův–Wilkův test potřebuje aspoň 3 hodnoty.
SHAPIRO_MIN = 3


@dataclass(frozen=True)
class GroupSummary:
    """Souhrny skupin: rozsah, průměr a výběrová směrodatná odchylka."""

    names: tuple[str, ...]
    nobs: np.ndarray                # n_j
    means: np.ndarray               # x̄_j
    sds: np.ndarray                 # s_j (ddof = 1)


@dataclass(frozen=True)
class AssumptionReport:
    """Kontrola předpokladů analýzy rozptylu (scipy; jen kontrola, ne úkol)."""

    shapiro_groups: np.ndarray      # p-hodnota Shapirova–Wilkova testu v každé skupině (nan: n < 3)
    shapiro_residuals: float        # p-hodnota Shapirova–Wilkova testu reziduí
    levene_statistic: float         # Leveneův test (center = median, Brownova–Forsytheova varianta)
    levene_pvalue: float
    sd_ratio: float                 # největší / nejmenší směrodatná odchylka skupin


@dataclass(frozen=True)
class PairComparison:
    """Tukeyho porovnání dvojice skupin: rozdíl průměrů x̄_i − x̄_j, simultánní interval
    spolehlivosti a upravená p-hodnota."""

    first: str
    second: str
    difference: float
    low: float
    high: float
    pvalue: float


@dataclass(frozen=True)
class AnovaReport:
    """Tabulka analýzy rozptylu, míra účinku, kritická hodnota a Tukeyho porovnání."""

    table: AnovaTable
    eta_squared: float
    critical: float                 # F_{1−α}(df_A; df_E)
    pairs: tuple[PairComparison, ...]


def summarize_groups(lib, groups: Mapping[str, np.ndarray]) -> GroupSummary:
    """Rozsah, průměr (``lib.describe.mean``) a směrodatná odchylka
    (``lib.describe.var``, ``ddof = 1``) každé skupiny."""
    names = tuple(groups)
    nobs = np.array([np.asarray(groups[name]).size for name in names])
    means = np.array([lib.describe.mean(groups[name]) for name in names])
    sds = np.array([math.sqrt(lib.describe.var(groups[name], 1)) for name in names])
    return GroupSummary(names, nobs, means, sds)


def residuals(lib, groups: Mapping[str, np.ndarray]) -> np.ndarray:
    """Rezidua e_ij = x_ij − x̄_j všech skupin za sebou (průměr ``lib.describe.mean``)."""
    return np.concatenate([np.asarray(values, dtype=float) - lib.describe.mean(values)
                           for values in groups.values()])


def check_assumptions(lib, groups: Mapping[str, np.ndarray],
                      summary: GroupSummary) -> AssumptionReport:
    """Shapirův–Wilkův test v každé skupině a na reziduích a Leveneův test shody rozptylů
    (``scipy.stats``, Leveneův test s ``center="median"``)."""
    shapiro_groups = np.array([float(stats.shapiro(values).pvalue)
                               if np.asarray(values).size >= SHAPIRO_MIN else math.nan
                               for values in groups.values()])
    shapiro_residuals = float(stats.shapiro(residuals(lib, groups)).pvalue)
    levene = stats.levene(*groups.values(), center="median")
    return AssumptionReport(shapiro_groups, shapiro_residuals, float(levene.statistic),
                            float(levene.pvalue), float(np.max(summary.sds) / np.min(summary.sds)))


def tukey_comparisons(groups: Mapping[str, np.ndarray],
                      confidence: float) -> tuple[PairComparison, ...]:
    """Tukeyho metoda (``scipy.stats.tukey_hsd``): pro každou dvojici skupin rozdíl
    průměrů, simultánní interval spolehlivosti a upravená p-hodnota."""
    names = tuple(groups)
    result = stats.tukey_hsd(*groups.values())
    interval = result.confidence_interval(confidence_level=confidence)
    pairs = []
    for i, j in combinations(range(len(names)), 2):
        pairs.append(PairComparison(names[i], names[j], float(result.statistic[i, j]),
                                    float(interval.low[i, j]), float(interval.high[i, j]),
                                    float(result.pvalue[i, j])))
    return tuple(pairs)


def analyze_anova(lib, groups: Mapping[str, np.ndarray], alpha: float) -> AnovaReport:
    """Tabulka analýzy rozptylu (``lib.anova.f_oneway``), η² (``lib.anova.eta_squared``),
    kritická hodnota F_{1−α}(df_A; df_E) (``lib.tables.critical_value``) a Tukeyho
    porovnání se spolehlivostí 1 − α."""
    table = lib.anova.f_oneway(*groups.values())
    eta = lib.anova.eta_squared(table.ss_between, table.ss_within)
    region = lib.tables.critical_value("f", alpha, "greater",
                                       (table.df_between, table.df_within))
    return AnovaReport(table, eta, region.high, tukey_comparisons(groups, 1.0 - alpha))
