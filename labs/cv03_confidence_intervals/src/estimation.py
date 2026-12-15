"""Odhad střední hodnoty a rozptylu s intervaly spolehlivosti, podíl a bootstrap
(látka cvičení 3, README, sekce 5.2–5.7).

Funkce dostávají knihovnu ``spst_lib`` jako argument ``lib`` (vstupní skript předá
balík ``spst_lib``); intervaly počítá vždy knihovna.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from spst_lib.core import ConfidenceInterval

STATISTICS = {"mean": np.mean, "median": np.median}


@dataclass(frozen=True)
class EstimationReport:
    """Bodové odhady a intervaly spolehlivosti z jednoho výběru."""

    n: int
    mean: float                         # výběrový průměr x̄
    sd: float                           # výběrová směrodatná odchylka s (ddof = 1)
    standard_error: float               # směrodatná chyba průměru s/√n
    confidence_level: float
    alternative: str
    mean_interval: ConfidenceInterval   # interval pro μ
    var_interval: ConfidenceInterval    # interval pro σ²
    sd_interval: ConfidenceInterval     # interval pro σ (odmocniny mezí intervalu pro σ²)


def estimate(x: np.ndarray, confidence_level: float, alternative: str,
             lib) -> EstimationReport:
    """Odhady x̄, s, s/√n a intervaly spolehlivosti pro μ, σ² a σ funkcemi knihovny
    (``describe.mean``, ``describe.var``, ``intervals.mean_ci``, ``intervals.var_ci``)."""
    sample = np.asarray(x, dtype=float)
    mean = lib.describe.mean(sample)
    sd = math.sqrt(lib.describe.var(sample, 1))
    var_interval = lib.intervals.var_ci(sample, confidence_level, alternative)
    return EstimationReport(
        n=sample.size, mean=mean, sd=sd, standard_error=sd / math.sqrt(sample.size),
        confidence_level=confidence_level, alternative=alternative,
        mean_interval=lib.intervals.mean_ci(sample, confidence_level, alternative),
        var_interval=var_interval,
        sd_interval=ConfidenceInterval(math.sqrt(var_interval.low),
                                       math.sqrt(var_interval.high)))


def count_below(x: np.ndarray, threshold: float) -> int:
    """Počet hodnot výběru ostře menších než ``threshold``."""
    return int(np.count_nonzero(np.asarray(x, dtype=float) < threshold))


def statistic_function(name: str):
    """Funkce statistiky pro bootstrap podle jména z konfigurace (mean, median)."""
    if name not in STATISTICS:
        raise ValueError(f"Statistika musí být jedna z {tuple(STATISTICS)}, zadáno {name!r}.")
    return STATISTICS[name]
