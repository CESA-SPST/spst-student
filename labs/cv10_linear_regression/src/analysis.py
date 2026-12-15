"""Postup jednoduché lineární regrese: přímka → testy koeficientů → kritický obor →
interval spolehlivosti pro střední hodnotu a predikční interval v bodech x₀ (látka
cvičení 10, README, sekce 5.1 až 5.3).

Vzorce počítá knihovna ``spst_lib``; vstupní skript předá balík ``lib`` (dependency
injection: ``lib.regression``, ``lib.tables``). Záložní výpočet není: nedokončená funkce
knihovny vyvolá ``NotImplementedError`` a vstupní skript fázi přeskočí. Predikční interval
a kritický obor se doplňují zvlášť (``with_prediction``, ``with_region``), aby
nedokončená funkce nezastavila zbytek výpisu. Pás v grafu je vždy oboustranný.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from spst_lib.core import ConfidenceInterval, CriticalRegion, LinregressResult


@dataclass(frozen=True)
class RegressionReport:
    """Jednoduchá lineární regrese s testy koeficientů a kritickým oborem."""

    n: int
    alternative: str
    alpha: float
    fit: LinregressResult
    x_range: tuple[float, float]    # nejmenší a největší naměřené x
    region: CriticalRegion | None = None    # kritický obor statistiky t (df = n − 2), α


@dataclass(frozen=True)
class IntervalRow:
    """Odhad a intervaly v jednom bodě x₀."""

    x0: float
    estimate: float                         # ŷ₀ = b₀ + b₁·x₀
    mean: ConfidenceInterval                # IS pro střední hodnotu β₀ + β₁·x₀
    extrapolation: bool                     # x₀ leží mimo naměřený rozsah x
    observation: ConfidenceInterval | None = None   # predikční interval nového pozorování


def run_regression(x: np.ndarray, y: np.ndarray, alternative: str, alpha: float,
                   lib) -> RegressionReport:
    """Regresní přímka s testy H0: β₁ = 0 a H0: β₀ = 0 (``regression.linregress``);
    kritický obor doplní ``with_region``."""
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    fit = lib.regression.linregress(first, second, alternative)
    return RegressionReport(int(first.size), alternative, alpha, fit,
                            (float(first.min()), float(first.max())))


def with_region(report: RegressionReport, lib) -> RegressionReport:
    """Doplní kritický obor statistiky t na hladině α (``tables.critical_value``)."""
    region = lib.tables.critical_value("t", report.alpha, report.alternative, report.fit.df)
    return replace(report, region=region)


def residuals(x: np.ndarray, y: np.ndarray, fit: LinregressResult) -> np.ndarray:
    """Rezidua eᵢ = yᵢ − ŷᵢ, kde ŷᵢ = b₀ + b₁·xᵢ (``fit.predict``)."""
    return np.asarray(y, dtype=float) - fit.predict(np.asarray(x, dtype=float))


def interval_rows(report: RegressionReport, points: tuple[float, ...],
                  confidence_level: float, alternative: str, lib) -> list[IntervalRow]:
    """Odhad ŷ₀ a interval spolehlivosti pro střední hodnotu v každém bodě x₀
    (``regression.mean_interval``); predikční interval doplní ``with_prediction``."""
    low, high = report.x_range
    return [IntervalRow(float(x0), float(report.fit.predict(x0)),
                        lib.regression.mean_interval(report.fit, float(x0), confidence_level,
                                                     alternative),
                        not low <= x0 <= high)
            for x0 in points]


def with_prediction(rows: list[IntervalRow], report: RegressionReport,
                    confidence_level: float, alternative: str, lib) -> list[IntervalRow]:
    """Doplní predikční interval nového pozorování (``regression.prediction_interval``)."""
    return [replace(row, observation=lib.regression.prediction_interval(
        report.fit, row.x0, confidence_level, alternative)) for row in rows]


def band(fit: LinregressResult, grid: np.ndarray, confidence_level: float,
         interval) -> tuple[np.ndarray, np.ndarray]:
    """Dolní a horní meze oboustranného intervalu ``interval`` (``mean_interval`` nebo
    ``prediction_interval``) v každém bodě mřížky ``grid`` (pás v grafu)."""
    bounds = [interval(fit, float(x0), confidence_level, "two-sided") for x0 in grid]
    return (np.array([b.low for b in bounds]), np.array([b.high for b in bounds]))


def verdict(pvalue: float, alpha: float) -> str:
    """Slovní závěr testu: „H0 zamítáme“ pro p ≤ α, jinak „H0 nezamítáme“."""
    return "H0 zamítáme" if pvalue <= alpha else "H0 nezamítáme"
