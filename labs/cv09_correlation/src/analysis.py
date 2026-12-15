"""Postup korelační analýzy: koeficient → test → kritický obor → interval spolehlivosti
→ pořadové koeficienty; korelace ve skupinách (Simpsonův paradox) a parciální korelace
(látka cvičení 9).

Vzorce počítá knihovna ``spst_lib``; vstupní skript předá balík ``lib`` (dependency
injection: ``lib.correlation``, ``lib.tables``). Záložní výpočet není: nedokončená funkce
knihovny vyvolá ``NotImplementedError`` a vstupní skript fázi přeskočí. Interval
spolehlivosti a Spearmanův koeficient se doplňují zvlášť (``with_interval``,
``with_spearman``), aby nedokončená funkce nezastavila výpis testu. Kendallovo τ
a Shapirův–Wilkův test počítá ``scipy.stats``; v knihovně je nemáte. Úkolem v tomto
souboru je parciální korelace (``partial_correlation``).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from scipy import stats

from spst_lib.core import (ConfidenceInterval, CorrelationResult, CriticalRegion,
                           HypothesisResult)


@dataclass(frozen=True)
class CorrelationReport:
    """Korelace dvou proměnných: Pearsonův koeficient s testem, kritickým oborem
    a intervalem, pořadové koeficienty a předpoklady."""

    n: int
    alternative: str
    alpha: float
    pearson: CorrelationResult
    test: HypothesisResult          # t-test H0: ρ = 0 (statistika t, df = n − 2)
    region: CriticalRegion          # kritický obor statistiky t na hladině α
    kendall: CorrelationResult      # Kendallovo τ_b (scipy.stats.kendalltau), pro srovnání
    normality_pvalues: tuple[float, float]  # Shapirův–Wilkův test x a y
    interval: ConfidenceInterval | None = None  # IS pro ρ přes Fisherovu z, 1 − α
    spearman: CorrelationResult | None = None   # Spearmanův koeficient


@dataclass(frozen=True)
class GroupCorrelation:
    """Pearsonův koeficient v jedné skupině (nebo ve všech datech dohromady)."""

    name: str
    n: int
    result: CorrelationResult


@dataclass(frozen=True)
class PartialReport:
    """Parciální korelace r_xy·z a údaje k její interpretaci."""

    n: int
    r_xy: float
    r_xz: float
    r_yz: float
    partial: float                  # r_xy·z
    test: HypothesisResult          # t-test H0: ρ_xy·z = 0, df = n − 3


def shapiro_pvalue(x: np.ndarray) -> float:
    """p-hodnota Shapirova–Wilkova testu normality (``scipy.stats.shapiro``, cvičení 2);
    pro n < 3 ``nan``. Nezamítnutí normality normalitu nedokazuje."""
    sample = np.asarray(x, dtype=float)
    if sample.size < 3:
        return math.nan
    return float(stats.shapiro(sample).pvalue)


def kendall_tau(x: np.ndarray, y: np.ndarray, alternative: str) -> CorrelationResult:
    """Kendallovo τ_b a p-hodnota testu H0: τ = 0 (``scipy.stats.kendalltau``; varianta
    τ_b se shodami, p-hodnota přesná pro malé n bez shod, jinak normální aproximace).
    Vlastní výpočet τ_b je rozšiřující úkol R1."""
    result = stats.kendalltau(np.asarray(x, dtype=float), np.asarray(y, dtype=float),
                              alternative=alternative)
    return CorrelationResult(float(result.statistic), float(result.pvalue))


def run_correlation(x: np.ndarray, y: np.ndarray, alternative: str, alpha: float,
                    lib) -> CorrelationReport:
    """Pearsonův koeficient, t-test H0: ρ = 0 s kritickým oborem, Kendallovo τ
    a předpoklad normality; interval a Spearmanův koeficient doplní ``with_interval``
    a ``with_spearman``. Volá ``correlation.pearsonr``, ``correlation.correlation_test``
    a ``tables.critical_value`` z balíku ``lib``."""
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    pearson = lib.correlation.pearsonr(first, second, alternative)
    test = lib.correlation.correlation_test(pearson.statistic, int(first.size), alternative)
    region = lib.tables.critical_value("t", alpha, alternative, test.df)
    return CorrelationReport(
        n=int(first.size), alternative=alternative, alpha=alpha, pearson=pearson, test=test,
        region=region, kendall=kendall_tau(first, second, alternative),
        normality_pvalues=(shapiro_pvalue(first), shapiro_pvalue(second)))


def with_interval(report: CorrelationReport, lib) -> CorrelationReport:
    """Doplní interval spolehlivosti pro ρ se spolehlivostí 1 − α a směrem podle
    alternativy (``correlation.fisher_ci``)."""
    interval = lib.correlation.fisher_ci(report.pearson.statistic, report.n,
                                         1.0 - report.alpha, report.alternative)
    return replace(report, interval=interval)


def with_spearman(report: CorrelationReport, x: np.ndarray, y: np.ndarray,
                  lib) -> CorrelationReport:
    """Doplní Spearmanův koeficient s p-hodnotou (``correlation.spearmanr``)."""
    result = lib.correlation.spearmanr(np.asarray(x, dtype=float), np.asarray(y, dtype=float),
                                       report.alternative)
    return replace(report, spearman=result)


def critical_r(region: CriticalRegion, n: int) -> float:
    """Kladná kritická hodnota |r| odpovídající kritické hodnotě t (README, sekce 5.2):
    r_krit = t_krit / √(n − 2 + t_krit²), kde t_krit je konečná mez kritického oboru."""
    t = region.high if math.isfinite(region.high) else -region.low
    return t / math.sqrt(n - 2 + t * t)


def by_group(x: np.ndarray, y: np.ndarray, groups: np.ndarray, alternative: str,
             lib) -> list[GroupCorrelation]:
    """Pearsonův koeficient ve všech datech a v každé skupině zvlášť (skupiny v abecedním
    pořadí; README, sekce 5.6). Volá ``correlation.pearsonr``."""
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    labels = np.asarray(groups)
    out = [GroupCorrelation("všechna data", int(first.size),
                            lib.correlation.pearsonr(first, second, alternative))]
    for name in sorted(set(labels.tolist())):
        mask = labels == name
        out.append(GroupCorrelation(str(name), int(mask.sum()),
                                    lib.correlation.pearsonr(first[mask], second[mask],
                                                             alternative)))
    return out


def partial_correlation(r_xy: float, r_xz: float, r_yz: float) -> float:
    """Vrátí parciální korelační koeficient x a y při pevné hodnotě z (README,
    sekce 5.7):

        r_xy·z = (r_xy − r_xz · r_yz) / √((1 − r_xz²)(1 − r_yz²)).

    Je to korelace zbytků x a y po odečtení lineární závislosti na z.

    Parametry:
        r_xy, r_xz, r_yz: Pearsonovy koeficienty dvojic proměnných, |r_xz| < 1, |r_yz| < 1.
    """
    if abs(r_xz) >= 1.0 or abs(r_yz) >= 1.0:
        raise ValueError("Parciální korelace vyžaduje |r_xz| < 1 a |r_yz| < 1.")
    # assert  Ověřte, že pro r_xz = r_yz = 0 je výsledek r_xy
    raise NotImplementedError(
        "Úkol: Doplňte parciální korelační koeficient "
        "(src/analysis.py, funkce partial_correlation; README, sekce 5.7).")


def run_partial(x: np.ndarray, y: np.ndarray, z: np.ndarray, alternative: str,
                lib) -> PartialReport:
    """Parciální korelace x a y při pevném z a její t-test. Tři koeficienty počítá
    ``correlation.pearsonr``, test ``correlation.correlation_test`` s počtem dvojic
    n − 1: parciální korelace má o jeden stupeň volnosti méně (df = n − 3, README,
    sekce 5.7)."""
    first, second, third = (np.asarray(v, dtype=float) for v in (x, y, z))
    r_xy = lib.correlation.pearsonr(first, second).statistic
    r_xz = lib.correlation.pearsonr(first, third).statistic
    r_yz = lib.correlation.pearsonr(second, third).statistic
    partial = partial_correlation(r_xy, r_xz, r_yz)
    test = lib.correlation.correlation_test(partial, int(first.size) - 1, alternative)
    return PartialReport(int(first.size), r_xy, r_xz, r_yz, partial, test)


def verdict(pvalue: float, alpha: float) -> str:
    """Slovní závěr testu: „H0 zamítáme“ pro p ≤ α, jinak „H0 nezamítáme“."""
    return "H0 zamítáme" if pvalue <= alpha else "H0 nezamítáme"
