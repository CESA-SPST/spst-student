"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Data jsou ``dataio.GroupedData``, výsledky látky ``src.AnovaReport`` a ``src.RankReport``,
výsledky vzorců ``spst_lib.core``. Zde je porovnání podílu ze simulace s přesnou hodnotou.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class RateCheck:
    """Podíl replikací ze simulace a přesná hodnota, se kterou se porovnává."""

    label: str                      # co se odhaduje (pro výpis)
    rate: float                     # podíl ze simulace
    exact: float                    # přesná hodnota (nan, když ji neznáme)
    standard_error: float           # Monte Carlo chyba odhadu (směrodatná chyba průměru replikací)

    @property
    def deviation(self) -> float:
        """Odchylka podílu od přesné hodnoty v násobcích Monte Carlo chyby (nan, když
        přesná hodnota není známá; nekonečno, když je chyba nulová a podíl se liší)."""
        if math.isnan(self.exact):
            return math.nan
        gap = abs(self.rate - self.exact)
        if self.standard_error == 0:
            return 0.0 if gap == 0 else math.inf
        return gap / self.standard_error
