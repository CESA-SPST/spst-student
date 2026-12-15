"""Postup dvouvýběrových testů: předpoklady → test → kritický obor → interval
spolehlivosti → míra účinku (látka cvičení 5, předvyplněné).

Vzorce počítá knihovna ``spst_lib``; vstupní skript předá balík ``lib`` (dependency
injection: ``lib.describe``, ``lib.intervals``, ``lib.tables``, ``lib.twosample``).
Záložní výpočet není: nedokončená funkce knihovny vyvolá ``NotImplementedError``
a vstupní skript fázi přeskočí. Míra účinku se počítá zvlášť (``with_effect_size``),
aby nedokončené ``cohen_d`` nezastavilo výpis t-testu. Předpoklady (Shapirův–Wilkův
a Leveneův test) počítá ``scipy.stats``; v knihovně je nemáte.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from scipy import stats

from spst_lib.core import ConfidenceInterval, CriticalRegion, FTestResult, HypothesisResult


@dataclass(frozen=True)
class TTestReport:
    """Jeden t-test (Studentův, Welchův, nebo párový) s kritickým oborem a intervalem."""

    name: str                       # Studentův | Welchův | párový
    result: HypothesisResult
    region: CriticalRegion
    interval: ConfidenceInterval    # pro μ1 − μ2 (μ_d), spolehlivost 1 − α, směr podle H1


@dataclass(frozen=True)
class IndependentReport:
    """Dvouvýběrový t-test dvou nezávislých výběrů a údaje k jeho interpretaci."""

    n: tuple[int, int]
    means: tuple[float, float]
    sds: tuple[float, float]        # výběrové směrodatné odchylky s1, s2
    alternative: str
    alpha: float
    student: TTestReport
    welch: TTestReport
    effect_size: float | None       # Cohenovo d (sdružená s); None, dokud se nespočítá
    normality_pvalues: tuple[float, float]   # Shapiro–Wilk v každé skupině


@dataclass(frozen=True)
class VarianceReport:
    """F-test shody rozptylů a údaje k jeho interpretaci."""

    variances: tuple[float, float]  # s1², s2²
    alternative: str
    alpha: float
    result: FTestResult
    region: CriticalRegion
    levene_pvalue: float            # Leveneův test (scipy, center="median")
    normality_pvalues: tuple[float, float]


@dataclass(frozen=True)
class PairedReport:
    """Párový t-test a srovnání s (chybnou) analýzou jako dvou nezávislých výběrů."""

    n: int                          # počet párů
    mean_difference: float          # d̄
    sd_difference: float            # s_d
    alternative: str
    alpha: float
    paired: TTestReport
    effect_size: float | None       # d_z = d̄ / s_d; None, dokud se nespočítá
    normality_pvalue: float         # Shapiro–Wilk rozdílů
    unpaired: HypothesisResult      # Studentův test na týchž datech (chybná analýza)


def shapiro_pvalue(x: np.ndarray) -> float:
    """p-hodnota Shapirova–Wilkova testu normality (``scipy.stats.shapiro``, cvičení 2);
    pro n < 3 ``nan``. Nezamítnutí normality normalitu nedokazuje."""
    sample = np.asarray(x, dtype=float)
    if sample.size < 3:
        return math.nan
    return float(stats.shapiro(sample).pvalue)


def levene_pvalue(x: np.ndarray, y: np.ndarray) -> float:
    """p-hodnota Leveneova testu shody rozptylů (``scipy.stats.levene``; výchozí
    ``center="median"`` je varianta Brownova–Forsytheova, odolná vůči nenormalitě)."""
    return float(stats.levene(np.asarray(x, dtype=float), np.asarray(y, dtype=float)).pvalue)


def mean_diff_ci(difference: float, statistic: float,
                 region: CriticalRegion) -> ConfidenceInterval:
    """Interval spolehlivosti pro rozdíl středních hodnot μ1 − μ2 inverzí t-testu
    (README, sekce 5.3): obsahuje hodnoty δ, pro které statistika (x̄ − ȳ − δ)/SE neleží
    v kritickém oboru (low; high) testu. Směrodatná chyba je SE = (x̄ − ȳ)/t, proto

        interval = (x̄ − ȳ − high · SE;  x̄ − ȳ − low · SE),

    se spolehlivostí 1 − α a směrem podle alternativy (nekonečná mez oboru dává
    nekonečnou mez intervalu). Pro t = 0 SE takto určit nelze a funkce vyvolá
    ``ValueError``."""
    if statistic == 0:
        raise ValueError("Pro t = 0 nelze směrodatnou chybu odvodit z (x̄ − ȳ)/t.")
    standard_error = difference / statistic
    return ConfidenceInterval(difference - region.high * standard_error,
                              difference - region.low * standard_error)


def run_variance_test(x: np.ndarray, y: np.ndarray, alternative: str, alpha: float,
                      lib) -> VarianceReport:
    """F-test H0: σ1² = σ2² s kritickým oborem, Leveneovým testem a předpokladem
    normality. Volá ``describe.var``, ``twosample.f_test`` a ``tables.critical_value``
    z balíku ``lib``."""
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    test = lib.twosample.f_test(first, second, alternative)
    region = lib.tables.critical_value("f", alpha, alternative, test.df)
    return VarianceReport(
        variances=(lib.describe.var(first, 1), lib.describe.var(second, 1)),
        alternative=alternative, alpha=alpha, result=test, region=region,
        levene_pvalue=levene_pvalue(first, second),
        normality_pvalues=(shapiro_pvalue(first), shapiro_pvalue(second)))


def run_independent_test(x: np.ndarray, y: np.ndarray, alternative: str, alpha: float,
                         lib) -> IndependentReport:
    """Studentův i Welchův t-test H0: μ1 = μ2 s kritickými obory, intervaly pro μ1 − μ2
    a předpokladem normality; míru účinku doplní ``with_effect_size``. Volá
    ``describe.mean``, ``describe.var``, ``twosample.ttest_ind``,
    ``tables.critical_value`` z balíku ``lib``; interval pro μ1 − μ2 inverzí testu
    (``mean_diff_ci``)."""
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    reports = []
    for equal_var, name in ((True, "Studentův"), (False, "Welchův")):
        test = lib.twosample.ttest_ind(first, second, equal_var, alternative)
        region = lib.tables.critical_value("t", alpha, alternative, test.df)
        difference = lib.describe.mean(first) - lib.describe.mean(second)
        interval = mean_diff_ci(difference, test.statistic, region)
        reports.append(TTestReport(name, test, region, interval))
    return IndependentReport(
        n=(int(first.size), int(second.size)),
        means=(lib.describe.mean(first), lib.describe.mean(second)),
        sds=(math.sqrt(lib.describe.var(first, 1)), math.sqrt(lib.describe.var(second, 1))),
        alternative=alternative, alpha=alpha, student=reports[0], welch=reports[1],
        effect_size=None,
        normality_pvalues=(shapiro_pvalue(first), shapiro_pvalue(second)))


def run_paired_test(x: np.ndarray, y: np.ndarray, alternative: str, alpha: float,
                    lib) -> PairedReport:
    """Párový t-test H0: μ_d = 0 (d = x − y) s kritickým oborem, intervalem pro μ_d
    a předpokladem normality rozdílů; pro srovnání Studentův test na týchž datech, jako
    by výběry byly nezávislé. Míru účinku d_z doplní ``with_effect_size``. Volá
    ``describe.mean``, ``describe.var``, ``twosample.ttest_rel``, ``twosample.ttest_ind``,
    ``tables.critical_value`` a ``intervals.mean_ci``."""
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    test = lib.twosample.ttest_rel(first, second, alternative)
    pair_differences = np.subtract(first, second)
    region = lib.tables.critical_value("t", alpha, alternative, test.df)
    interval = lib.intervals.mean_ci(pair_differences, 1.0 - alpha, alternative)
    return PairedReport(
        n=int(pair_differences.size), mean_difference=lib.describe.mean(pair_differences),
        sd_difference=math.sqrt(lib.describe.var(pair_differences, 1)),
        alternative=alternative, alpha=alpha,
        paired=TTestReport("párový", test, region, interval),
        effect_size=None,
        normality_pvalue=shapiro_pvalue(pair_differences),
        unpaired=lib.twosample.ttest_ind(first, second, True, alternative))


def with_effect_size(report: IndependentReport | PairedReport, x: np.ndarray, y: np.ndarray,
                     lib) -> IndependentReport | PairedReport:
    """Vrátí kopii výsledku ``run_independent_test`` (Cohenovo d) nebo ``run_paired_test``
    (d_z) s doplněnou mírou účinku z ``twosample.cohen_d``. Nedokončené ``cohen_d``
    vyvolá ``NotImplementedError``; výsledek t-testu zůstane platný."""
    paired = isinstance(report, PairedReport)
    effect = lib.twosample.cohen_d(np.asarray(x, dtype=float), np.asarray(y, dtype=float),
                                   paired=paired)
    return replace(report, effect_size=effect)


def verdict(pvalue: float, alpha: float) -> str:
    """Slovní závěr testu: „H0 zamítáme“ pro p ≤ α, jinak „H0 nezamítáme“."""
    return "H0 zamítáme" if pvalue <= alpha else "H0 nezamítáme"
