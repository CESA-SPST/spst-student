"""Diagnostika reziduí jednoduché regrese (látka cvičení 10, README, sekce 5.4).

Předpoklady modelu yᵢ = β₀ + β₁·xᵢ + εᵢ se ověřují na reziduích eᵢ = yᵢ − ŷᵢ: graf
reziduí proti vyrovnaným hodnotám ŷ (tvar závislosti, homoskedasticita), Q-Q graf
(normalita) a dva testy. Shapirův–Wilkův test normality počítá ``scipy.stats.shapiro``
(cvičení 2), Breuschův–Paganův test homoskedasticity
``statsmodels.stats.diagnostic.het_breuschpagan``; v knihovně je nemáte (vlastní
Breuschův–Paganův test je rozšiřující úkol R3). Nezamítnutí H0 předpoklad nedokazuje.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan


@dataclass(frozen=True)
class ResidualDiagnostics:
    """Souhrn reziduí a testy předpokladů."""

    n: int
    mean: float                     # průměr reziduí (u přímky s úsekem nulový)
    shapiro_pvalue: float           # H0: rezidua pocházejí z normálního rozdělení
    bp_statistic: float             # Breuschův–Paganův test (Koenkerova varianta, n·R²)
    bp_pvalue: float                # H0: rozptyl reziduí nezávisí na x
    outside_two: int                # počet reziduí s |eᵢ| > 2s


def diagnose(x: np.ndarray, residuals: np.ndarray, residual_sd: float) -> ResidualDiagnostics:
    """Testy předpokladů na reziduích jednoduché regrese.

    Breuschův–Paganův test: rezidua na druhou se regresují na x; statistika n·R² má při
    H0 přibližně rozdělení χ² s 1 stupněm volnosti (``het_breuschpagan`` s výchozím
    ``robust=True``, varianta podle Koenkera)."""
    first, errors = np.asarray(x, dtype=float), np.asarray(residuals, dtype=float)
    exog = np.column_stack([np.ones_like(first), first])
    lm, lm_pvalue, _f, _f_pvalue = het_breuschpagan(errors, exog)
    shapiro = float(stats.shapiro(errors).pvalue) if errors.size >= 3 else math.nan
    return ResidualDiagnostics(int(errors.size), float(np.mean(errors)), shapiro, float(lm),
                               float(lm_pvalue), int(np.sum(np.abs(errors) > 2 * residual_sd)))
