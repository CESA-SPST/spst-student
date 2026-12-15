"""Regrese k průměru simulací opakovaného měření (látka cvičení 9, README, sekce 5.8).

Naměřená hodnota je skutečná hodnota plus chyba měření. Kdo měl v prvním měření
výjimečný výsledek, měl v průměru i chybu „ve svůj prospěch“; ve druhém měření se chyba
vylosuje znovu, a proto je jeho výsledek v průměru blíž střední hodnotě. Generátor
náhodných čísel ``rng`` dostává funkce hotový zvenku (dependency injection).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class GroupShift:
    """Skupina vybraná podle prvního měření a její průměry v obou měřeních."""

    name: str
    count: int
    mean_first: float
    mean_second: float
    predicted: float                # μ + ρ(x̄₁ − μ): očekávaný průměr druhého měření
    standard_error: float           # Monte Carlo chyba průměru druhého měření ve skupině

    @property
    def deviation(self) -> float:
        """Odchylka průměru druhého měření od očekávání v násobcích Monte Carlo chyby."""
        return abs(self.mean_second - self.predicted) / self.standard_error


@dataclass(frozen=True)
class RetestSummary:
    """Souhrn simulace: teoretická a odhadnutá korelace měření a vybrané skupiny."""

    reliability: float              # ρ = σ_T² / (σ_T² + σ_e²), korelace dvou měření
    r: float                        # Pearsonův koeficient obou měření v simulaci
    groups: tuple[GroupShift, GroupShift]   # nejlepší a nejhorší podle prvního měření


def simulate_retest(rng: np.random.Generator, n: int, mean: float, sd_true: float,
                    sd_error: float) -> tuple[np.ndarray, np.ndarray]:
    """Vrátí dvě měření (první, druhé) téže skupiny ``n`` osob (README, sekce 5.8).

    Postup v tomto pořadí (pořadí volání generátoru určuje výsledek):
    1. skutečné hodnoty osob ``rng.normal(mean, sd_true, size=n)``,
    2. chyby prvního měření ``rng.normal(0.0, sd_error, size=n)``,
    3. chyby druhého měření ``rng.normal(0.0, sd_error, size=n)``;
    každé měření je skutečná hodnota plus jeho chyba.

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)`` (vytváří vstupní skript).
        n: počet osob.
        mean: střední hodnota skutečných hodnot μ.
        sd_true: směrodatná odchylka skutečných hodnot σ_T.
        sd_error: směrodatná odchylka chyby měření σ_e.
    """
    # assert  Ověřte, že obě pole mají délku n
    raise NotImplementedError(
        "Úkol: Doplňte simulaci dvou měření téže skupiny osob "
        "(src/regression_to_mean.py, funkce simulate_retest; README, sekce 5.8).")


def reliability(sd_true: float, sd_error: float) -> float:
    """Korelace dvou měření ρ = σ_T² / (σ_T² + σ_e²) (podíl rozptylu skutečných hodnot)."""
    return sd_true**2 / (sd_true**2 + sd_error**2)


def group_shift(name: str, first: np.ndarray, second: np.ndarray, mask: np.ndarray,
                mean: float, sd_true: float, sd_error: float) -> GroupShift:
    """Průměry skupiny ``mask`` v obou měřeních a očekávaný průměr druhého měření
    μ + ρ(x̄₁ − μ). Monte Carlo chyba průměru druhého měření je σ·√(1 − ρ²)/√k, kde
    σ² = σ_T² + σ_e² a k je počet osob ve skupině (podmíněný rozptyl druhého měření
    při daném prvním)."""
    rho = reliability(sd_true, sd_error)
    sigma = math.sqrt(sd_true**2 + sd_error**2)
    count = int(np.count_nonzero(mask))
    mean_first = float(np.mean(first[mask]))
    return GroupShift(name, count, mean_first, float(np.mean(second[mask])),
                      mean + rho * (mean_first - mean),
                      sigma * math.sqrt(1.0 - rho**2) / math.sqrt(count))


def summarize_retest(first: np.ndarray, second: np.ndarray, top_fraction: float,
                     mean: float, sd_true: float, sd_error: float, lib) -> RetestSummary:
    """Vybere podíl ``top_fraction`` osob s nejlepším a s nejhorším prvním měřením
    a porovná jejich průměry v obou měřeních; korelaci měření počítá
    ``correlation.pearsonr``."""
    first, second = np.asarray(first, dtype=float), np.asarray(second, dtype=float)
    count = max(1, int(round(top_fraction * first.size)))
    order = np.argsort(first, kind="stable")
    top, bottom = np.zeros(first.size, bool), np.zeros(first.size, bool)
    top[order[-count:]] = True
    bottom[order[:count]] = True
    return RetestSummary(
        reliability(sd_true, sd_error), lib.correlation.pearsonr(first, second).statistic,
        (group_shift("nejlepší", first, second, top, mean, sd_true, sd_error),
         group_shift("nejhorší", first, second, bottom, mean, sd_true, sd_error)))
