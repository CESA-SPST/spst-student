"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Výběr dat je ``dataio.Sample``, krok Grubbsova testu ``src.GrubbsStep``, výsledky vzorců
``spst_lib.core``. Zde je počet hodnot za mezemi pravidla na simulovaných datech
a souhrn simulace testu normality.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class RuleCount:
    """Počet hodnot za mezemi pravidla a jeho teoretické očekávání."""

    label: str                  # popis pravidla do výpisu
    count: int                  # počet hodnot za mezemi
    expected: float             # očekávaný počet n·p
    sd: float                   # směrodatná odchylka počtu √(n·p·(1 − p))


@dataclass(frozen=True)
class RejectionSummary:
    """Podíl zamítnutí testu normality pro několik rozsahů výběru."""

    sizes: tuple[int, ...]
    rates: np.ndarray           # podíl p ≤ α pro každé n
    errors: np.ndarray          # Monte Carlo chyba √(r(1 − r)/N) odhadu podílu r
    alpha: float
