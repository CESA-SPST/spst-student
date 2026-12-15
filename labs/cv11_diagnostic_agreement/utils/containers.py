"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Data jsou ``dataio.ScoreData``, ``dataio.RatingData`` a ``dataio.MethodsData``, výsledky
vzorců ``spst_lib.core`` a ``src``. Zde jsou souhrny fází.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from spst_lib.core import AgreementLimits, KappaResult, RocCurve
from src import ProportionalBias, ThresholdChoice


@dataclass(frozen=True)
class BinaryTestSummary:
    """Binární test proti skutečnosti: tabulka 2 × 2, senzitivita a specificita."""

    table: np.ndarray                   # [[TP, FN], [FP, TN]]
    sensitivity: float
    specificity: float
    prevalence: float                   # podíl nemocných ve výběru


@dataclass(frozen=True)
class RocSummary:
    """ROC křivka, plocha pod ní a práh s největším Youdenovým indexem."""

    curve: RocCurve
    auc: float
    choice: ThresholdChoice


@dataclass(frozen=True)
class KappaSummary:
    """Tabulka shody dvou hodnotitelů a Cohenova kappa."""

    table: np.ndarray                   # řádky hodnotitel 1 (1, 0), sloupce hodnotitel 2
    kappa: KappaResult


@dataclass(frozen=True)
class AgreementSummary:
    """Meze shody dvou metod, přímka rozdílů proti průměrům a závěr, zda obě meze leží
    v přijatelném rozdílu ±max_difference."""

    limits: AgreementLimits
    trend: ProportionalBias
    acceptable: bool
