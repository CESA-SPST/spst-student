"""Rozšiřující úkoly cvičení 2 (nepovinné; README, sekce Rozšiřující úkoly).

Zobecněný ESD test (opakovaný Grubbsův test odolný vůči maskování), Jarqueův-Beraův test
normality a Kolmogorovova-Smirnovova statistika s odhadnutými parametry. Pipeline tyto
funkce nevolá; ověřují je testy třídy ``TestExtensions`` (dokud nejsou doplněné, skončí
``xfailed``).
"""

from __future__ import annotations

import math

import numpy as np
from scipy import stats


def generalized_esd(x: np.ndarray, max_outliers: int,
                    alpha: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Vrátí statistiky Rᵢ a kritické hodnoty λᵢ zobecněného ESD testu (Rosner) pro
    i = 1, …, ``max_outliers`` (README, sekce Rozšiřující úkoly).

    Krok i: Rᵢ = max |xⱼ − x̄| / s na zbytku výběru (n − i + 1 hodnot), nejvzdálenější
    hodnota se vyřadí vždy, i když nezamítá. Kritická hodnota

        λᵢ = (n − i)·t / √((n − i − 1 + t²)(n − i + 1)),   t = t_{1 − p}(n − i − 1),

    kde p = α / (2(n − i + 1)). Počet odlehlých hodnot je největší i, pro které Rᵢ > λᵢ
    (funkce ``esd_count``).

    Parametry:
        x: jednorozměrný výběr, n ≥ max_outliers + 3.
        max_outliers: horní odhad počtu odlehlých hodnot r ≥ 1.
        alpha: hladina významnosti celého postupu.
    """
    sample = np.asarray(x, dtype=float)
    if max_outliers < 1 or sample.size < max_outliers + 3:
        raise ValueError("Zobecněný ESD test potřebuje r ≥ 1 a n ≥ r + 3.")
    # assert  Ověřte, že obě pole mají délku max_outliers
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte zobecněný ESD test "
        "(src/extensions.py, funkce generalized_esd; README, sekce Rozšiřující úkoly).")


def esd_count(statistics: np.ndarray, critical: np.ndarray) -> int:
    """Počet odlehlých hodnot zobecněného ESD testu: největší i s Rᵢ > λᵢ (0, když
    žádné)."""
    exceed = np.flatnonzero(np.asarray(statistics) > np.asarray(critical))
    return int(exceed[-1] + 1) if exceed.size else 0


def jarque_bera(x: np.ndarray) -> tuple[float, float]:
    """Vrátí statistiku a p-hodnotu Jarqueova-Beraova testu normality
    (README, sekce Rozšiřující úkoly):

        JB = n/6 · (S² + (K − 3)²/4),   p = P(χ²(2) ≥ JB),

    kde S = m₃ / m₂^{3/2} je šikmost a K = m₄ / m₂² špičatost z centrálních momentů
    mₖ = (1/n)·Σ (xᵢ − x̄)ᵏ. Rozdělení χ²(2) je asymptotické (aproximace pro velká n).

    Parametry:
        x: jednorozměrný výběr, n ≥ 2, s nenulovým rozptylem.
    """
    sample = np.asarray(x, dtype=float)
    if sample.size < 2 or np.ptp(sample) == 0:
        raise ValueError("Jarqueův-Beraův test potřebuje aspoň dvě různé hodnoty.")
    # assert  Ověřte, že JB >= 0
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Jarqueův-Beraův test "
        "(src/extensions.py, funkce jarque_bera; README, sekce Rozšiřující úkoly).")


def ks_statistic(x: np.ndarray) -> float:
    """Vrátí Kolmogorovovu-Smirnovovu statistiku D = max |Fₙ(x) − Φ((x − x̄)/s)| výběru
    proti normálnímu rozdělení s odhadnutými parametry (s s dělitelem n − 1; README,
    sekce Rozšiřující úkoly). Fₙ je empirická distribuční funkce; maximum se hledá
    v bodech výběru zleva i zprava: D = max(i/n − Φ(z₍ᵢ₎), Φ(z₍ᵢ₎) − (i − 1)/n).

    Parametry:
        x: jednorozměrný výběr, n ≥ 2, s nenulovým rozptylem.
    """
    sample = np.asarray(x, dtype=float)
    if sample.size < 2 or np.ptp(sample) == 0:
        raise ValueError("Statistika potřebuje aspoň dvě různé hodnoty.")
    # assert  Ověřte, že 0 < D < 1
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Kolmogorovovu-Smirnovovu statistiku "
        "(src/extensions.py, funkce ks_statistic; README, sekce Rozšiřující úkoly).")
