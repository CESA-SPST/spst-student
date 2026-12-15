"""Síla z-testu a rozsah výběru pro zadaný účinek, křivky síly a přesná síla t-testu
(látka cvičení 6, předvyplněné; README, sekce 5.1 až 5.4).

Vzorce síly a rozsahu výběru počítá knihovna ``spst_lib`` (``lib.power``); vstupní
skript předá balík ``lib`` (dependency injection). Přesnou sílu t-testu
(necentrální rozdělení t) počítá ``scipy.stats``; v knihovně ji nemáte, slouží jako
přesná hodnota, se kterou se porovnává simulace.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from scipy import stats

from spst_lib.core import CriticalRegion


@dataclass(frozen=True)
class PowerReport:
    """Síla z-testu a potřebný rozsah výběru pro jeden scénář (sekce power v config.yaml)."""

    effect_size: float              # d = δ/σ
    region: CriticalRegion          # kritický obor z-statistiky
    power_one: float                # síla jednovýběrového testu při rozsahu n
    power_two: float                # síla dvouvýběrového testu při n v každé skupině
    nobs_one: float | None = None   # rozsah jednoho výběru pro požadovanou sílu (reálné číslo)
    nobs_two: float | None = None   # rozsah každé ze dvou skupin pro požadovanou sílu

    @property
    def beta_one(self) -> float:
        """Pravděpodobnost chyby II. druhu jednovýběrového testu β = 1 − síla."""
        return 1.0 - self.power_one

    @property
    def needed(self) -> tuple[int, int]:
        """Potřebný počet měření: rozsahy zaokrouhlené nahoru na celé číslo."""
        return math.ceil(self.nobs_one), math.ceil(self.nobs_two)


def analyze_power(lib, delta: float, sigma: float, nobs: int, alpha: float,
                  alternative: str) -> PowerReport:
    """Síla z-testu pro rozdíl ``delta`` při směrodatné odchylce ``sigma`` a rozsahu
    ``nobs`` (jeden výběr; dva výběry po ``nobs``). Rozsahy výběru doplní zvlášť
    ``with_sample_sizes``, aby nedokončené ``z_sample_size`` nezastavilo výpis síly."""
    effect = delta / sigma
    critical = lib.tables.critical_value("norm", alpha, alternative)
    return PowerReport(effect, critical,
                       lib.power.z_power(effect, nobs, alpha, 0.0, alternative),
                       lib.power.z_power(effect, nobs, alpha, 1.0, alternative))


def with_sample_sizes(report: PowerReport, lib, target_power: float, alpha: float,
                      alternative: str) -> PowerReport:
    """Doplní k výsledku rozsahy výběru (jeden výběr; každá ze dvou skupin), při kterých
    má z-test sílu ``target_power``."""
    d = report.effect_size
    return replace(report,
                   nobs_one=lib.power.z_sample_size(d, target_power, alpha, 0.0, alternative),
                   nobs_two=lib.power.z_sample_size(d, target_power, alpha, 1.0, alternative))


def power_curve(z_power, deltas: np.ndarray, sigma: float, nobs: float, alpha: float,
                ratio: float, alternative: str) -> np.ndarray:
    """Síla z-testu pro každý rozdíl ve ``deltas`` (funkci ``z_power`` předá vstupní
    skript, testy hotovou funkci)."""
    return np.array([z_power(delta / sigma, nobs, alpha, ratio, alternative)
                     for delta in deltas])


def exact_t_power(delta: float, sigma: float, nobs: int, alpha: float,
                  alternative: str) -> float:
    """Přesná síla jednovýběrového t-testu H0: μ = 0, má-li výběr rozsahu ``nobs``
    rozdělení N(δ; σ²): statistika t má necentrální rozdělení t s n − 1 stupni volnosti
    a parametrem necentrality δ·√n/σ (``scipy.stats.nct``); kritické hodnoty jsou
    kvantily centrálního rozdělení t."""
    df = nobs - 1
    shifted = stats.nct(df, delta * math.sqrt(nobs) / sigma)
    upper = stats.t.isf(alpha / 2.0 if alternative == "two-sided" else alpha, df)
    right = shifted.sf(upper) if alternative != "less" else 0.0
    left = shifted.cdf(-upper) if alternative != "greater" else 0.0
    return float(right + left)
