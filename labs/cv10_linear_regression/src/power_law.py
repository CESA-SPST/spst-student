"""Mocninný vztah a log–log model: perioda kyvadla (látka cvičení 10, README,
sekce 5.7).

Pro malé výchylky je perioda matematického kyvadla T = 2π·√(L/g), tedy mocninný vztah
T = a·L^b s b = 0,5 a a = 2π/√g. Po zlogaritmování je to přímka
ln T = ln a + b·ln L, kterou odhadne jednoduchá regrese (``lib.regression.linregress``)
na dvojicích (ln L, ln T). Tíhové zrychlení plyne z úseku: g = (2π)²·e^(−2·b₀). Úkolem
v tomto souboru je t-test hypotézy H0: b = b₀ (``slope_test``).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from spst_lib.core import HypothesisResult, LinregressResult


@dataclass(frozen=True)
class PowerLawReport:
    """Log–log regrese kyvadla a odhady tíhového zrychlení."""

    fit: LinregressResult           # ln T = b₀ + b₁·ln L
    g_intercept: float              # g z úseku volně odhadnuté přímky
    g_fixed: float                  # g z úseku přímky s pevnou směrnicí slope0
    test: HypothesisResult | None = None    # H0: b₁ = slope0


def fit_power_law(length: np.ndarray, period: np.ndarray, lib) -> LinregressResult:
    """Log–log regrese ln T = b₀ + b₁·ln L (``regression.linregress`` na logaritmech;
    přirozený logaritmus ``numpy.log``)."""
    first, second = np.asarray(length, dtype=float), np.asarray(period, dtype=float)
    if np.any(first <= 0) or np.any(second <= 0):
        raise ValueError("Délka i perioda musejí být kladné (logaritmus).")
    return lib.regression.linregress(np.log(first), np.log(second))


def g_from_intercept(intercept: float) -> float:
    """Tíhové zrychlení z úseku log–log přímky: e^{b₀} = 2π/√g, tedy
    g = (2π)²·e^(−2·b₀). Platí, jen když je směrnice blízko 0,5."""
    return (2.0 * math.pi) ** 2 * math.exp(-2.0 * intercept)


def fixed_slope_intercept(length: np.ndarray, period: np.ndarray, slope: float, lib) -> float:
    """Úsek přímky ln T = b₀ + slope·ln L s pevnou směrnicí: metodou nejmenších čtverců
    vychází b₀ = průměr (ln Tᵢ − slope·ln Lᵢ) (``describe.mean``)."""
    values = np.log(np.asarray(period, dtype=float)) - slope * np.log(np.asarray(length, dtype=float))
    return lib.describe.mean(values)


def slope_test(fit: LinregressResult, slope0: float, alternative: str, lib) -> HypothesisResult:
    """Vrátí t-test hypotézy H0: β₁ = ``slope0`` o směrnici regresní přímky (README,
    sekce 5.7):

        t = (b₁ − slope0) / SE(b₁),   df = n − 2,

    b₁ = ``fit.slope``, SE(b₁) = ``fit.stderr``, df = ``fit.df``; p-hodnota funkcí
    ``lib.tables.p_value("t", t, alternative, df)``. Pro ``slope0 = 0`` je výsledek test
    z ``fit.pvalue``. Vraťte ``HypothesisResult(statistic, df, pvalue)``.

    Parametry:
        fit: výsledek ``regression.linregress``.
        slope0: hodnota směrnice podle H0 (u kyvadla 0,5).
        alternative: two-sided | less | greater.
        lib: balík ``spst_lib``.
    """
    if not math.isfinite(slope0):
        raise ValueError(f"Hodnota slope0 musí být konečné číslo, zadáno {slope0!r}.")
    # assert  Ověřte, že pro slope0 = fit.slope je t = 0
    raise NotImplementedError(
        "Úkol: Doplňte t-test hypotézy H0: beta1 = slope0 "
        "(src/power_law.py, funkce slope_test; README, sekce 5.7).")


def power_law_report(length: np.ndarray, period: np.ndarray, slope0: float,
                     lib) -> PowerLawReport:
    """Log–log regrese a obě hodnoty g; test směrnice doplní vstupní skript."""
    fit = fit_power_law(length, period, lib)
    fixed = fixed_slope_intercept(length, period, slope0, lib)
    return PowerLawReport(fit, g_from_intercept(fit.intercept), g_from_intercept(fixed))
