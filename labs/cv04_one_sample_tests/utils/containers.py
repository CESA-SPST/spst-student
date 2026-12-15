"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Výběr dat je ``dataio.Sample``, výsledek testu ``src.HypothesisReport``, výsledky vzorců
``spst_lib.core``. Zde je souhrn simulace p-hodnot.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SimulationSummary:
    """Souhrn simulace p-hodnot při platné H0."""

    pvalues: np.ndarray
    alpha: float
    rate: float                 # podíl p ≤ α
    standard_error: float       # Monte Carlo chyba √(α(1 − α)/N) při skutečné hladině α

    @property
    def deviation(self) -> float:
        """Odchylka podílu zamítnutí od α v násobcích Monte Carlo chyby."""
        return abs(self.rate - self.alpha) / self.standard_error
