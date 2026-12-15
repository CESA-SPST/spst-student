"""Popis dat, předpoklady a provedení zvoleného testu (předvyplněné).

Výpočty dělá knihovna ``lib`` (vstupní skript předá balík ``spst_lib``): průměr,
rozptyl a kvantily z ``describe``, testy z ``twosample`` a ``nonparametric``, interval
z ``intervals`` a ``tables``. Shapirův–Wilkův test normality je ze ``scipy.stats``
(knihovna ho nemá; cvičení 2).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import stats

from spst_lib.core import ConfidenceInterval

EXACT_LIMIT = 50            # přesné rozdělení pořadové statistiky jen bez shod a do 50 hodnot
STATISTIC_LABELS = {"paired-t": "t", "welch": "t", "wilcoxon": "T", "mann-whitney": "U"}


@dataclass(frozen=True)
class Summary:
    """Popisné statistiky jednoho souboru hodnot."""

    label: str
    n: int
    mean: float
    sd: float           # výběrová směrodatná odchylka (ddof = 1)
    median: float
    q1: float           # dolní kvartil (lineární interpolace)
    q3: float           # horní kvartil


@dataclass(frozen=True)
class TestReport:
    """Výsledek jednoho testu studie s odhadem, intervalem a mírou účinku."""

    test: str                           # klíč testu (src/choice.py, TEST_NAMES)
    statistic_label: str                # t, T nebo U
    statistic: float
    df: float                           # stupně volnosti (pořadové testy: nan)
    pvalue: float
    method: str                         # t-rozdělení, přesné rozdělení, normální aproximace
    estimate_label: str
    estimate: float
    ci: ConfidenceInterval | None       # interval pro odhad (pořadové testy: None)
    effect_label: str
    effect: float
    alpha: float

    @property
    def reject(self) -> bool:
        """True, když p-hodnota nepřekročí hladinu (H0 zamítáme)."""
        return self.pvalue <= self.alpha


def summarize(lib, values: np.ndarray, label: str) -> Summary:
    """Souhrn hodnot: n, průměr, směrodatná odchylka, medián a kvartily (``lib.describe``)."""
    values = np.asarray(values, dtype=float)
    return Summary(label, int(values.size), lib.describe.mean(values),
                   math.sqrt(lib.describe.var(values, 1)),
                   lib.describe.quantile(values, 0.5), lib.describe.quantile(values, 0.25),
                   lib.describe.quantile(values, 0.75))


def describe_study(lib, data) -> list[Summary]:
    """Souhrny obou podmínek; u párového designu navíc souhrn rozdílů párů."""
    summaries = [summarize(lib, data.x, data.conditions[0]),
                 summarize(lib, data.y, data.conditions[1])]
    if data.design == "paired":
        summaries.append(summarize(lib, data.differences,
                                   f"rozdíl {data.conditions[0]} − {data.conditions[1]}"))
    return summaries


def shapiro_pvalue(values: np.ndarray) -> float:
    """p-hodnota Shapirova–Wilkova testu (``scipy.stats.shapiro``); pro méně než 3 hodnoty
    nebo nulový rozptyl ``nan`` (test nelze provést)."""
    values = np.asarray(values, dtype=float)
    if values.size < 3 or np.ptp(values) == 0:
        return math.nan
    return float(stats.shapiro(values).pvalue)


def normality_pvalues(data) -> tuple[float, ...]:
    """p-hodnoty normality pro pravidlo volby testu: u párového designu rozdílů párů,
    u nezávislých skupin každé skupiny zvlášť (README, sekce 5.3)."""
    if data.design == "paired":
        return (shapiro_pvalue(data.differences),)
    return (shapiro_pvalue(data.x), shapiro_pvalue(data.y))


def sizes(data) -> tuple[int, ...]:
    """Rozsahy pro plán a pravidlo volby: (počet párů,), nebo (n1, n2)."""
    if data.design == "paired":
        return (int(data.x.size),)
    return (int(data.x.size), int(data.y.size))


def rank_method(lib, values: np.ndarray) -> str:
    """Metoda pořadového testu: ``exact`` bez shod a pro nejvýše ``EXACT_LIMIT`` hodnot,
    jinak ``asymptotic`` (``lib.nonparametric.tie_term``)."""
    values = np.asarray(values, dtype=float)
    if values.size <= EXACT_LIMIT and lib.nonparametric.tie_term(values) == 0:
        return "exact"
    return "asymptotic"


def _welch(lib, x: np.ndarray, y: np.ndarray, alternative: str, alpha: float) -> TestReport:
    result = lib.twosample.ttest_ind(x, y, False, alternative)
    diff = lib.describe.mean(x) - lib.describe.mean(y)
    se = math.sqrt(lib.describe.var(x, 1) / x.size + lib.describe.var(y, 1) / y.size)
    region = lib.tables.critical_value("t", alpha, alternative, result.df)
    ci = ConfidenceInterval(diff - region.high * se, diff - region.low * se)
    return TestReport("welch", "t", result.statistic, result.df, result.pvalue,
                      "t-rozdělení, Welchova aproximace df", "rozdíl průměrů", diff, ci,
                      "Cohenovo d", lib.twosample.cohen_d(x, y, False), alpha)


def _paired_t(lib, x: np.ndarray, y: np.ndarray, alternative: str,
              alpha: float) -> TestReport:
    result = lib.twosample.ttest_rel(x, y, alternative)
    d = x - y
    ci = lib.intervals.mean_ci(d, 1.0 - alpha, alternative)
    return TestReport("paired-t", "t", result.statistic, result.df, result.pvalue,
                      "t-rozdělení", "průměr rozdílů", lib.describe.mean(d), ci,
                      "Cohenovo d_z", lib.twosample.cohen_d(x, y, True), alpha)


def _wilcoxon(lib, x: np.ndarray, y: np.ndarray, alternative: str,
              alpha: float) -> TestReport:
    d = x - y
    nonzero = np.abs(d[d != 0])
    method = rank_method(lib, nonzero)
    result = lib.nonparametric.wilcoxon(x, y, alternative, method)
    label = "přesné rozdělení" if method == "exact" else "normální aproximace"
    label += f", nenulových rozdílů {nonzero.size} z {d.size}"
    return TestReport("wilcoxon", "T", result.statistic, math.nan, result.pvalue, label,
                      "medián rozdílů", lib.describe.quantile(d, 0.5), None,
                      "Cohenovo d_z, orientačně", lib.twosample.cohen_d(x, y, True), alpha)


def _mann_whitney(lib, x: np.ndarray, y: np.ndarray, alternative: str,
                  alpha: float) -> TestReport:
    method = rank_method(lib, np.concatenate([x, y]))
    result = lib.nonparametric.mannwhitneyu(x, y, alternative, method)
    label = "přesné rozdělení" if method == "exact" else "normální aproximace"
    estimate = lib.describe.quantile(x, 0.5) - lib.describe.quantile(y, 0.5)
    share = result.statistic / (x.size * y.size)      # U1 = počet dvojic s x > y
    return TestReport("mann-whitney", "U", result.statistic, math.nan, result.pvalue, label,
                      "rozdíl mediánů", estimate, None, "podíl dvojic s x > y, U/(n1·n2)",
                      share, alpha)


RUNNERS = {"welch": _welch, "paired-t": _paired_t, "wilcoxon": _wilcoxon,
           "mann-whitney": _mann_whitney}


def run_test(lib, test: str, data, alternative: str, alpha: float) -> TestReport:
    """Provede test ``test`` na datech studie (podmínka 1 proti podmínce 2) a vrátí
    statistiku, p-hodnotu, odhad, interval spolehlivosti a míru účinku (README,
    sekce 5.4)."""
    if test not in RUNNERS:
        raise ValueError(f"Neznámý test {test!r}, povolené {tuple(RUNNERS)}.")
    paired = test in ("paired-t", "wilcoxon")
    if paired != (data.design == "paired"):
        raise ValueError(f"Test {test!r} neodpovídá designu {data.design!r}.")
    return RUNNERS[test](lib, np.asarray(data.x, dtype=float), np.asarray(data.y, dtype=float),
                         alternative, alpha)
