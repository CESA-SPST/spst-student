"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Výběr dat je ``dataio.Sample``, odhady a intervaly ``src.EstimationReport``, výsledky
vzorců ``spst_lib.core``. Zde jsou souhrny simulací.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class MeansSummary:
    """Souhrn simulovaných výběrových průměrů pro jeden rozsah n."""

    n: int
    mean: float                 # průměr simulovaných průměrů
    sd: float                   # směrodatná odchylka simulovaných průměrů
    standard_error: float       # teoretická směrodatná chyba σ/√n
    skewness: float             # šikmost simulovaných průměrů


@dataclass(frozen=True)
class CoverageSummary:
    """Souhrn simulace pokrytí jednoho intervalu spolehlivosti.

    Bez přesného pokrytí (intervaly pro μ a σ²) se simulované pokrytí posuzuje proti
    nominální spolehlivosti. Je-li přesné pokrytí známé (interval pro podíl), porovnává
    se s nominální spolehlivostí přímo (``exact_difference``, bez Monte Carlo chyby)
    a simulace se posuzuje proti přesnému pokrytí (kontrola simulace)."""

    label: str
    rate: float                 # podíl replikací, ve kterých interval obsahoval skutečnou hodnotu
    nominal: float              # nominální spolehlivost 1 − α
    repetitions: int            # počet replikací N
    exact: float | None = None  # přesné pokrytí (interval pro podíl), jinak None

    @property
    def target(self) -> float:
        """Hodnota, proti které se posuzuje simulace: přesné pokrytí, jinak nominální."""
        return self.nominal if self.exact is None else self.exact

    @property
    def standard_error(self) -> float:
        """Monte Carlo chyba √(c(1 − c)/N) simulovaného pokrytí při pokrytí c = ``target``."""
        return math.sqrt(self.target * (1 - self.target) / self.repetitions)

    @property
    def deviation(self) -> float:
        """Odchylka simulovaného pokrytí od ``target`` v násobcích Monte Carlo chyby."""
        difference = abs(self.rate - self.target)
        if self.standard_error == 0:
            return 0.0 if difference == 0 else math.inf
        return difference / self.standard_error

    @property
    def exact_difference(self) -> float | None:
        """Přesné pokrytí minus nominální spolehlivost (bez Monte Carlo chyby), jinak None."""
        return None if self.exact is None else self.exact - self.nominal
