"""Rozšiřující úkoly cvičení 10 (nepovinné; README, sekce Rozšiřující úkoly).

Simultánní pás spolehlivosti podle Workinga a Hotellinga, Cookova vzdálenost (vliv
jednotlivých bodů na přímku) a vlastní Breuschův–Paganův test homoskedasticity. Pipeline
tyto funkce nevolá; ověřují je testy třídy ``TestExtensions`` (dokud nejsou doplněné,
skončí ``xfailed``).
"""

from __future__ import annotations

import math

import numpy as np

from spst_lib import regression, tables
from spst_lib.core import ConfidenceInterval, LinregressResult, check_probability


def working_hotelling(fit: LinregressResult, x0: float,
                      confidence_level: float = 0.95) -> ConfidenceInterval:
    """Vrátí interval v bodě x₀ ze simultánního pásu spolehlivosti podle Workinga
    a Hotellinga (README, sekce Rozšiřující úkoly):

        ŷ₀ ± W·s·√(1/n + (x₀ − x̄)²/S_xx),   W = √(2·F_γ(2, n − 2)),

    kde F_γ(2, n − 2) je kvantil rozdělení F (``tables.quantile("f", γ, (2, n − 2))``).
    Pás pokrývá se spolehlivostí γ celou přímku β₀ + β₁·x najednou, proto je širší než
    bodový interval ``regression.mean_interval``.

    Parametry:
        fit: výsledek ``regression.linregress``.
        x0: bod, ve kterém se mez pásu počítá.
        confidence_level: spolehlivost γ, 0 < γ < 1.
    """
    check_probability(confidence_level, "Spolehlivost")
    # assert  Ověřte, že interval obsahuje interval regression.mean_interval
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte simultánní pás spolehlivosti podle Workinga a Hotellinga "
        "(src/extensions.py, funkce working_hotelling; README, sekce Rozšiřující úkoly).")


def cooks_distance(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Vrátí Cookovu vzdálenost každého bodu jednoduché regrese (README, sekce
    Rozšiřující úkoly), jako ``statsmodels`` ``OLSInfluence(...).cooks_distance[0]``:

        Dᵢ = eᵢ² / (2·s²) · hᵢ / (1 − hᵢ)²,   hᵢ = 1/n + (xᵢ − x̄)²/S_xx,

    kde eᵢ jsou rezidua a s, x̄, S_xx z ``regression.linregress(x, y)``; hᵢ je páka
    (leverage) bodu. Body s Dᵢ blízko 1 a více výrazně mění přímku.

    Parametry:
        x, y: dvojice hodnot, n ≥ 3.
    """
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    # assert  Ověřte, že součet pák hᵢ je 2 (počet parametrů přímky)
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Cookovu vzdálenost "
        "(src/extensions.py, funkce cooks_distance; README, sekce Rozšiřující úkoly).")


def breusch_pagan(x: np.ndarray, residuals: np.ndarray) -> tuple[float, float]:
    """Vrátí statistiku a p-hodnotu Breuschova–Paganova testu homoskedasticity
    v Koenkerově variantě (README, sekce Rozšiřující úkoly), jako
    ``statsmodels.stats.diagnostic.het_breuschpagan(e, [1, x])`` (první dvě hodnoty):

        LM = n·R²,   R² = r² pomocné regrese eᵢ² na xᵢ (``regression.linregress``),

    při H0 (rozptyl nezávisí na x) přibližně χ² s 1 stupněm volnosti; p-hodnota
    ``tables.p_value("chi2", LM, "greater", 1)``.

    Parametry:
        x: vysvětlující proměnná, n ≥ 3.
        residuals: rezidua regrese y na x (nejsou všechna stejně velká).
    """
    first, errors = np.asarray(x, dtype=float), np.asarray(residuals, dtype=float)
    # assert  Ověřte, že LM leží v intervalu [0, n]
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Breuschův–Paganův test "
        "(src/extensions.py, funkce breusch_pagan; README, sekce Rozšiřující úkoly).")
