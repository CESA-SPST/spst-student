"""Robustní míry polohy a winsorizace hlavního výběru (látka cvičení 2, README, sekce
5.7; předvyplněné).

Funkce knihovny ``lib.outliers.winsorize`` nahradí m nejmenších a m největších hodnot
hraničními hodnotami. Zde se počet m určí ze zadaného podílu a winsorizovaný průměr
a směrodatná odchylka se postaví vedle průměru, směrodatné odchylky, mediánu
a useknutého průměru téhož výběru.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np


@dataclass(frozen=True)
class RobustSummary:
    """Míry polohy a variability výběru před winsorizací a po ní."""

    n: int                      # rozsah výběru (winsorizace ho nemění)
    m: int                      # počet nahrazených hodnot na každé straně
    low: float                  # x₍ₘ₊₁₎: nahrazuje m nejmenších hodnot
    high: float                 # x₍ₙ₋ₘ₎: nahrazuje m největších hodnot
    mean: float                 # průměr původních dat
    sd: float                   # výběrová směrodatná odchylka původních dat
    median: float               # medián
    trimmed_mean: float         # useknutý průměr: bez m nejmenších a m největších hodnot
    winsorized_mean: float      # průměr winsorizovaných dat
    winsorized_sd: float        # směrodatná odchylka winsorizovaných dat (ddof = 1)


def winsor_count(n: int, proportion: float) -> int:
    """Vrátí počet m = ⌊γ·n⌋ hodnot nahrazených na každé straně pro podíl γ
    (``proportion``), stejně jako počet vynechaných hodnot u useknutého průměru.
    Součin se počítá přesně z desetinného zápisu podílu (0,29 · 100 = 29), ne
    v plovoucí čárce, kde vychází 28,999…"""
    if not 0.0 <= proportion < 0.5:
        raise ValueError(f"Podíl musí ležet v intervalu [0; 0,5), zadáno {proportion!r}.")
    return math.floor(Fraction(repr(float(proportion))) * int(n))


def robust_summary(x: np.ndarray, m: int, lib) -> RobustSummary:
    """Průměr, směrodatná odchylka, medián, useknutý průměr a winsorizovaný průměr
    a směrodatná odchylka výběru; počítá je knihovna ``lib`` (``describe``
    a ``outliers.winsorize``)."""
    values = np.asarray(x, dtype=float)
    winsorized = lib.outliers.winsorize(values, m)
    kept = np.sort(values)[m:values.size - m]          # useknutí: zbývá n − 2m hodnot
    return RobustSummary(
        n=values.size, m=m, low=float(np.min(winsorized)), high=float(np.max(winsorized)),
        mean=lib.describe.mean(values), sd=math.sqrt(lib.describe.var(values, 1)),
        median=lib.describe.quantile(values, 0.5), trimmed_mean=lib.describe.mean(kept),
        winsorized_mean=lib.describe.mean(winsorized),
        winsorized_sd=math.sqrt(lib.describe.var(winsorized, 1)))
