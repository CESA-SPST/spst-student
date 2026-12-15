"""Postup jednovýběrového testu: předpoklad → test → kritický obor → interval
spolehlivosti → míra účinku (látka cvičení 4, předvyplněné).

Vzorce počítá knihovna ``spst_lib``; vstupní skript předá balík ``lib`` (dependency
injection: ``lib.describe``, ``lib.intervals``, ``lib.tables``, ``lib.onesample``).
Záložní výpočet není: nedokončená funkce knihovny vyvolá ``NotImplementedError``
a vstupní skript fázi přeskočí.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import stats

from spst_lib.core import ConfidenceInterval, CriticalRegion, HypothesisResult


@dataclass(frozen=True)
class HypothesisReport:
    """Výsledek jednoho jednovýběrového testu a údaje k jeho interpretaci."""

    parameter: str                  # mu (střední hodnota) | sigma2 (rozptyl)
    n: int
    estimate: float                 # x̄, nebo s²
    sd: float                       # výběrová směrodatná odchylka s
    value0: float                   # μ0, nebo σ0² z H0
    alternative: str
    alpha: float
    result: HypothesisResult
    region: CriticalRegion
    interval: ConfidenceInterval    # spolehlivost 1 − α, směr podle alternativy
    effect_size: float              # d = (x̄ − μ0)/s, nebo poměr s²/σ0²
    normality_pvalue: float         # Shapiro–Wilk (předpoklad normality), nan pro n < 3


def shapiro_pvalue(x: np.ndarray) -> float:
    """p-hodnota Shapirova–Wilkova testu normality (``scipy.stats.shapiro``, cvičení 2);
    pro n < 3 ``nan``. Nezamítnutí normality normalitu nedokazuje."""
    sample = np.asarray(x, dtype=float)
    if sample.size < 3:
        return math.nan
    return float(stats.shapiro(sample).pvalue)


def run_mean_test(x: np.ndarray, mu0: float, alternative: str, alpha: float,
                  lib) -> HypothesisReport:
    """Jednovýběrový t-test H0: μ = mu0 se vším, co patří k výsledku:
    odhad, kritický obor, interval spolehlivosti, míra účinku d a předpoklad normality.
    Volá ``describe.mean``, ``describe.var``, ``onesample.ttest_1samp``,
    ``tables.critical_value`` a ``intervals.mean_ci`` z balíku ``lib``."""
    values = np.asarray(x, dtype=float)
    mean, variance = lib.describe.mean(values), lib.describe.var(values, 1)
    test = lib.onesample.ttest_1samp(values, mu0, alternative)
    region = lib.tables.critical_value("t", alpha, alternative, test.df)
    interval = lib.intervals.mean_ci(values, 1.0 - alpha, alternative)
    sd = math.sqrt(variance)
    return HypothesisReport(
        parameter="mu", n=int(values.size), estimate=mean, sd=sd, value0=mu0,
        alternative=alternative, alpha=alpha, result=test, region=region,
        interval=interval, effect_size=(mean - mu0) / sd,
        normality_pvalue=shapiro_pvalue(values))


def run_variance_test(x: np.ndarray, var0: float, alternative: str, alpha: float,
                      lib) -> HypothesisReport:
    """χ² test rozptylu H0: σ² = var0 se vším, co patří k výsledku: odhad s², kritický
    obor, interval spolehlivosti pro σ², míra účinku s²/σ0² a předpoklad normality.
    Volá ``describe.var``, ``onesample.chi2_var_test``, ``tables.critical_value``
    a ``intervals.var_ci`` z balíku ``lib``."""
    values = np.asarray(x, dtype=float)
    variance = lib.describe.var(values, 1)
    test = lib.onesample.chi2_var_test(values, var0, alternative)
    region = lib.tables.critical_value("chi2", alpha, alternative, test.df)
    interval = lib.intervals.var_ci(values, 1.0 - alpha, alternative)
    return HypothesisReport(
        parameter="sigma2", n=int(values.size), estimate=variance,
        sd=math.sqrt(variance), value0=var0, alternative=alternative, alpha=alpha,
        result=test, region=region, interval=interval,
        effect_size=variance / var0, normality_pvalue=shapiro_pvalue(values))
