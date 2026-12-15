"""Volba prahu spojitého testu: binární test podle prahu a Youdenův index (látka
cvičení 11, README, sekce 5.4)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from spst_lib.core import RocCurve


@dataclass(frozen=True)
class ThresholdChoice:
    """Práh s největším Youdenovým indexem a vlastnosti testu s tímto prahem."""

    threshold: float            # práh c: test pozitivní, když skóre ≥ c
    sensitivity: float          # Se při prahu c
    specificity: float          # Sp při prahu c
    youden: float               # J = Se + Sp − 1


def classify(scores: np.ndarray, threshold: float) -> np.ndarray:
    """Vrátí výsledek binárního testu: 1 (pozitivní), když skóre ≥ ``threshold``, jinak 0
    (předvyplněné)."""
    return (np.asarray(scores, dtype=float) >= threshold).astype(int)


def youden_threshold(curve: RocCurve) -> ThresholdChoice:
    """Vrátí práh ROC křivky s největším Youdenovým indexem J = Se + Sp − 1 = tpr − fpr
    (README, sekce 5.4).

    Při shodě více prahů v maximu se vybere první z nich, tedy nejvyšší práh (nejmenší
    podíl falešně pozitivních), jako ``numpy.argmax``.

    Parametry:
        curve: body ROC křivky (``spst_lib.diagnostic.roc_curve``).
    """
    fpr = np.asarray(curve.fpr, dtype=float)
    tpr = np.asarray(curve.tpr, dtype=float)
    thresholds = np.asarray(curve.thresholds, dtype=float)
    if not fpr.shape == tpr.shape == thresholds.shape or fpr.ndim != 1 or fpr.size < 2:
        raise ValueError("Body ROC křivky musí být tři jednorozměrná pole stejné délky, "
                         "aspoň dva body.")
    # assert  Ověřte, že Youdenův index zvoleného prahu je aspoň 0
    # assert  Ověřte, že žádný jiný bod křivky nemá větší tpr − fpr
    raise NotImplementedError(
        "Úkol: Doplňte volbu prahu podle Youdenova indexu "
        "(src/threshold.py, funkce youden_threshold; README, sekce 5.4).")
