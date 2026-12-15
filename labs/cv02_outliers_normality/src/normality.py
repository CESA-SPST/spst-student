"""Testy normality a jejich slovní závěr (látka cvičení 2, README, sekce 5.5 a 5.6;
předvyplněné).

Testy počítá ``scipy.stats`` a ``statsmodels``; každá funkce vrací p-hodnotu testu
H0: výběr pochází z normálního rozdělení (s neznámou střední hodnotou a rozptylem).
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from scipy import stats
from statsmodels.stats.diagnostic import lilliefors as _lilliefors


def shapiro_pvalue(x: np.ndarray) -> float:
    """Shapirův-Wilkův test (``scipy.stats.shapiro``)."""
    return float(stats.shapiro(x).pvalue)


def lilliefors_pvalue(x: np.ndarray) -> float:
    """Lillieforsův test: Kolmogorovova-Smirnovova statistika s parametry odhadnutými
    z výběru a s rozdělením, které odhad parametrů zohledňuje
    (``statsmodels.stats.diagnostic.lilliefors``, tabulkové p-hodnoty)."""
    return float(_lilliefors(np.asarray(x, dtype=float), dist="norm", pvalmethod="table")[1])


def anderson_pvalue(x: np.ndarray) -> float:
    """Andersonův-Darlingův test s parametry odhadnutými z výběru
    (``scipy.stats.anderson(x, dist="norm", method="interpolate")``: p-hodnota
    interpolovaná z tabulky, mimo tabulku její krajní hodnota)."""
    return float(stats.anderson(np.asarray(x, dtype=float), dist="norm",
                                method="interpolate").pvalue)


def ks_estimated_pvalue(x: np.ndarray) -> float:
    """NESPRÁVNÉ POUŽITÍ, jen pro simulaci (README, sekce 5.6): Kolmogorovův-Smirnovův
    test proti N(x̄; s²) s parametry odhadnutými ze stejného výběru a s p-hodnotou, která
    předpokládá parametry známé předem (``scipy.stats.kstest``)."""
    sample = np.asarray(x, dtype=float)
    fitted = stats.norm(sample.mean(), sample.std(ddof=1))
    return float(stats.kstest(sample, fitted.cdf).pvalue)


TESTS: dict[str, tuple[str, Callable[[np.ndarray], float]]] = {
    "shapiro": ("Shapirův-Wilkův test", shapiro_pvalue),
    "lilliefors": ("Lillieforsův test", lilliefors_pvalue),
    "anderson": ("Andersonův-Darlingův test", anderson_pvalue),
    "ks_estimated": ("K-S test s odhadnutými parametry (nesprávné použití)",
                     ks_estimated_pvalue),
}
CORRECT_TESTS = ("shapiro", "lilliefors", "anderson")
# Tabulkové p-hodnoty leží jen v rozsahu tabulky; mimo něj vrací knihovna krajní hodnotu.
PVALUE_RANGE = {"lilliefors": (0.001, 0.99), "anderson": (0.01, 0.15)}


def normality_pvalues(x: np.ndarray) -> dict[str, float]:
    """p-hodnoty tří správně použitých testů normality (Shapiro-Wilk, Lilliefors,
    Anderson-Darling)."""
    return {name: TESTS[name][1](x) for name in CORRECT_TESTS}


def format_pvalue(name: str, pvalue: float) -> str:
    """p-hodnota do výpisu (4 platné číslice); krajní hodnota tabulky jako nerovnost,
    např. ``p <= 0.001 (mez tabulky)``."""
    low, high = PVALUE_RANGE.get(name, (0.0, 1.0))
    if name in PVALUE_RANGE and pvalue <= low * (1 + 1e-9):
        return f"p <= {low:g} (mez tabulky)"
    if name in PVALUE_RANGE and pvalue >= high * (1 - 1e-9):
        return f"p >= {high:g} (mez tabulky)"
    text = f"{pvalue:.3e}" if 0 < pvalue < 1e-4 else f"{pvalue:#.4g}".rstrip(".")
    return f"p = {text}"


def normality_verdict(pvalue: float, alpha: float) -> str:
    """Slovní závěr testu normality: při p ≤ α „normalitu zamítáme“, jinak „normalitu
    nelze zamítnout“ (ne „data jsou normální“; README, sekce 5.5)."""
    return "normalitu zamítáme" if pvalue <= alpha else "normalitu nelze zamítnout"
