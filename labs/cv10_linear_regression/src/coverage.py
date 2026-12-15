"""Simulace pokrytí intervalu spolehlivosti a predikčního intervalu (látka cvičení 10,
README, sekce 5.3).

Model yᵢ = β₀ + β₁·xᵢ + εᵢ, εᵢ ~ N(0; σ²), s řízenými hodnotami x (např. délka rozběhu
0, 2, …, 8 m, na každé úrovni několik skoků). V každém opakování se nasimuluje celé
měření a jedno nové pozorování v bodě x₀, proloží se přímka (``regression.linregress``)
a spočítají se oba intervaly (``regression.mean_interval``,
``regression.prediction_interval``). Interval spolehlivosti má pokrývat střední hodnotu
β₀ + β₁·x₀, predikční interval nové pozorování; interval spolehlivosti nové pozorování
pokrývá zřetelně méně často. Generátor ``rng`` dostává funkce hotový zvenku
(dependency injection).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Coverage:
    """Podíl opakování, ve kterých interval obsahoval cíl."""

    name: str
    fraction: float
    nominal: float | None           # očekávaný podíl (spolehlivost), nebo None
    standard_error: float           # Monte Carlo chyba √(γ(1 − γ)/R)

    @property
    def deviation(self) -> float:
        """Odchylka od spolehlivosti v násobcích Monte Carlo chyby."""
        return abs(self.fraction - self.nominal) / self.standard_error


@dataclass(frozen=True)
class CoverageSummary:
    """Výsledek simulace pokrytí."""

    reps: int
    n: int                          # počet měření v jednom opakování
    mean_target: float              # β₀ + β₁·x₀
    rows: tuple[Coverage, ...]


def simulate_coverage(rng: np.random.Generator, levels: tuple[float, ...], repeats: int,
                      intercept: float, slope: float, sigma: float, x0: float, reps: int,
                      confidence_level: float, lib) -> CoverageSummary:
    """Pokrytí oboustranných intervalů se spolehlivostí ``confidence_level`` v bodě x₀.

    Pořadí volání generátoru v každém opakování: chyby všech měření
    ``rng.normal(0, sigma, n)``, potom chyba nového pozorování ``rng.normal(0, sigma)``."""
    x = np.repeat(np.asarray(levels, dtype=float), repeats)
    mean_target = intercept + slope * x0
    hits = np.zeros(3, dtype=int)
    for _ in range(reps):
        y = intercept + slope * x + rng.normal(0.0, sigma, x.size)
        new = mean_target + rng.normal(0.0, sigma)
        fit = lib.regression.linregress(x, y)
        mean = lib.regression.mean_interval(fit, x0, confidence_level)
        observation = lib.regression.prediction_interval(fit, x0, confidence_level)
        hits += (mean.low <= mean_target <= mean.high, observation.low <= new <= observation.high,
                 mean.low <= new <= mean.high)
    error = math.sqrt(confidence_level * (1.0 - confidence_level) / reps)
    fractions = hits / reps
    rows = (Coverage("IS pro střední hodnotu obsahuje β₀ + β₁·x₀", float(fractions[0]),
                     confidence_level, error),
            Coverage("predikční interval obsahuje nové pozorování", float(fractions[1]),
                     confidence_level, error),
            Coverage("IS pro střední hodnotu obsahuje nové pozorování", float(fractions[2]),
                     None, error))
    return CoverageSummary(reps, int(x.size), mean_target, rows)
