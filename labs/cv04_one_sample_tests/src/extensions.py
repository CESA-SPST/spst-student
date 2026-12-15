"""Rozšiřující úkoly cvičení 4 (nepovinné; README, sekce Rozšiřující úkoly).

Distribuční funkce normovaného normálního rozdělení přes ``math.erf``, kvantil metodou
bisekce a rozdělení t-statistiky simulací. Pipeline tyto funkce nevolá; ověřují je testy
třídy ``TestExtensions`` (dokud nejsou doplněné, skončí ``xfailed``).
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np


def norm_cdf(x: float) -> float:
    """Vrátí distribuční funkci normovaného normálního rozdělení Φ(x) = P(Z ≤ x).

    Vzorec: Φ(x) = (1 + erf(x / √2)) / 2, funkce ``math.erf`` (README, sekce Rozšiřující
    úkoly). Pro x < −5 je 1 + erf(x / √2) rozdílem dvou blízkých čísel a relativní
    přesnost klesá; rozsah statistických tabulek (|x| ≤ 4) to nepostihuje.
    """
    # assert  Ověřte, že výsledek leží v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte distribuční funkci normovaného normálního rozdělení "
        "(src/extensions.py, funkce norm_cdf; README, sekce Rozšiřující úkoly).")


def bisect_quantile(cdf: Callable[[float], float], q: float, low: float, high: float,
                    tol: float = 1e-10) -> float:
    """Vrátí kvantil x, pro který cdf(x) = q, metodou bisekce na intervalu [low, high].

    Interval se v každém kroku rozpůlí a ponechá se polovina, ve které cdf přechází
    přes q; skončí, když je interval kratší než ``tol`` (README, sekce Rozšiřující úkoly).

    Parametry:
        cdf: neklesající distribuční funkce, např. ``tables.distribution("t", 7).cdf``.
        q: pravděpodobnost kvantilu, cdf(low) < q < cdf(high).
        low, high: meze intervalu, ve kterém kvantil leží.
        tol: požadovaná délka výsledného intervalu.
    """
    if not 0.0 < q < 1.0:
        raise ValueError(f"Pravděpodobnost kvantilu musí ležet v intervalu (0; 1), zadáno {q}.")
    if not (low < high and cdf(low) < q < cdf(high)):
        raise ValueError(f"Interval [{low}; {high}] kvantil {q} neobsahuje.")
    # assert  Ověřte, že cdf(výsledek) se od q liší nejvýš o malou hodnotu
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte hledání kvantilu metodou bisekce "
        "(src/extensions.py, funkce bisect_quantile; README, sekce Rozšiřující úkoly).")


def simulate_t_statistics(rng: np.random.Generator, n: int, repetitions: int) -> np.ndarray:
    """Vrátí ``repetitions`` hodnot statistiky T = x̄ / (s / √n) z výběrů rozsahu n
    z rozdělení N(0, 1), tj. při platné H0: μ = 0 (README, sekce Rozšiřující úkoly).

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)``.
        n: rozsah jednoho výběru, n ≥ 2.
        repetitions: počet replikací N.
    """
    if n < 2 or repetitions < 1:
        raise ValueError("Simulace potřebuje n ≥ 2 a aspoň jednu replikaci.")
    # assert  Ověřte, že výsledek má tvar (repetitions,)
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte simulaci t-statistiky "
        "(src/extensions.py, funkce simulate_t_statistics; README, sekce Rozšiřující úkoly).")
