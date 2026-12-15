"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Data jsou ``dataio.TwoSamples``, výsledky testů ``src.IndependentReport``,
``src.VarianceReport`` a ``src.PairedReport``, výsledky vzorců ``spst_lib.core``. Zde je
souhrn simulace hladiny Studentova a Welchova testu.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SimulationSummary:
    """Souhrn simulace p-hodnot Studentova a Welchova testu při platné H0."""

    pvalues: np.ndarray             # tvar (N, 2): sloupec 0 Student, sloupec 1 Welch
    alpha: float
    rates: tuple[float, float]      # podíl p ≤ α: Student, Welch
    standard_error: float           # Monte Carlo chyba √(α(1 − α)/N) při skutečné hladině α

    @property
    def deviations(self) -> tuple[float, float]:
        """Odchylky podílů zamítnutí od α v násobcích Monte Carlo chyby."""
        return tuple(abs(rate - self.alpha) / self.standard_error for rate in self.rates)
