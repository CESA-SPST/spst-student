"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Tabulky dat jsou ``dataio.ContingencyData``, ``dataio.PairedData``
a ``dataio.StrataData``, výsledky vzorců ``spst_lib.core``. Zde jsou souhrny fází.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from spst_lib.core import HypothesisResult, RatioEstimate


@dataclass(frozen=True)
class TwoByTwoSummary:
    """Tabulka 2 × 2 ze dvou nezávislých proměnných: χ² test s korekcí a bez ní
    a Fisherův exaktní test."""

    pearson: HypothesisResult           # χ² bez korekce
    yates: HypothesisResult             # χ² s Yatesovou korekcí
    probability: float                  # pravděpodobnost pozorované tabulky
    fisher_pvalue: float                # oboustranná p-hodnota Fisherova testu


@dataclass(frozen=True)
class McNemarSummary:
    """McNemarův test párových binárních výsledků."""

    table: np.ndarray                   # tabulka 2 × 2 párů
    asymptotic: HypothesisResult        # χ² aproximace (s korekcí podle config.yaml)
    exact: HypothesisResult             # exaktní binomický test


@dataclass(frozen=True)
class StratifiedSummary:
    """Poměry šancí vrstev, souhrnné tabulky a společný Mantelův–Haenszelův odhad."""

    strata: tuple[RatioEstimate, ...]   # poměr šancí a interval pro každou vrstvu
    crude: RatioEstimate                # poměr šancí souhrnné tabulky
    pooled: float                       # Mantelův–Haenszelův společný poměr šancí
