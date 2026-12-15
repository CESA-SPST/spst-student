"""Rozšiřující úkoly cvičení 3 (nepovinné; README, sekce Rozšiřující úkoly).

Rozsah výběru pro požadovanou přesnost odhadu, Clopperův–Pearsonův (exaktní) interval
pro podíl a bootstrapová směrodatná chyba. Pipeline tyto funkce nevolá; ověřují je testy
třídy ``TestExtensions`` (dokud nejsou doplněné, skončí ``xfailed``).
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
from scipy import stats

from spst_lib.core import ConfidenceInterval, check_probability


def sample_size_for_margin(sd: float, margin: float, confidence_level: float = 0.95) -> int:
    """Vrátí nejmenší rozsah výběru n, pro který má interval x̄ ± z·σ/√n polovinu šířky
    nejvýš ``margin``: n = ⌈(z·σ/E)²⌉, z = z_{1−α/2} (``stats.norm.ppf``; README, sekce
    Rozšiřující úkoly).

    Parametry:
        sd: předpokládaná směrodatná odchylka σ (z pilotní studie nebo literatury), > 0.
        margin: požadovaná polovina šířky intervalu E ve stejných jednotkách, > 0.
        confidence_level: spolehlivost 1 − α.
    """
    check_probability(confidence_level, "Spolehlivost")
    if sd <= 0 or margin <= 0:
        raise ValueError("Směrodatná odchylka i požadovaná přesnost musí být kladné.")
    # assert  Ověřte, že výsledek je kladné celé číslo
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte rozsah výběru pro požadovanou přesnost "
        "(src/extensions.py, funkce sample_size_for_margin; README, sekce Rozšiřující úkoly).")


def clopper_pearson_ci(count: int, nobs: int,
                       confidence_level: float = 0.95) -> ConfidenceInterval:
    """Vrátí oboustranný Clopperův–Pearsonův (exaktní) interval pro podíl z kvantilů
    beta rozdělení (``stats.beta.ppf``; README, sekce Rozšiřující úkoly):

        dolní mez = B_{α/2}(k, n − k + 1)   (0 pro k = 0)
        horní mez = B_{1−α/2}(k + 1, n − k) (1 pro k = n)

    Parametry:
        count: počet úspěchů k, 0 ≤ k ≤ n.
        nobs: počet pokusů n ≥ 1.
        confidence_level: spolehlivost 1 − α.
    """
    check_probability(confidence_level, "Spolehlivost")
    if not (nobs >= 1 and 0 <= count <= nobs):
        raise ValueError("Musí platit 0 ≤ count ≤ nobs a nobs ≥ 1.")
    # assert  Ověřte, že interval obsahuje výběrový podíl count/nobs
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Clopperův–Pearsonův interval pro podíl "
        "(src/extensions.py, funkce clopper_pearson_ci; README, sekce Rozšiřující úkoly).")


def bootstrap_standard_error(x: np.ndarray, statistic: Callable[[np.ndarray], float],
                             rng: np.random.Generator, n_resamples: int = 9999) -> float:
    """Vrátí bootstrapový odhad směrodatné chyby statistiky: výběrovou směrodatnou
    odchylku (``ddof = 1``) hodnot ``statistic`` z ``n_resamples`` bootstrapových výběrů
    (README, sekce Rozšiřující úkoly).

    Parametry:
        x: jednorozměrný výběr, n ≥ 2.
        statistic: funkce jednorozměrného pole vracející číslo (např. ``numpy.median``).
        rng: generátor ``numpy.random.default_rng(seed)``.
        n_resamples: počet bootstrapových výběrů B ≥ 2.
    """
    sample = np.asarray(x, dtype=float)
    if sample.ndim != 1 or sample.size < 2 or n_resamples < 2:
        raise ValueError("Bootstrap potřebuje jednorozměrný výběr s n ≥ 2 a B ≥ 2.")
    # assert  Ověřte, že výsledek je nezáporný
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte bootstrapovou směrodatnou chybu "
        "(src/extensions.py, funkce bootstrap_standard_error; README, sekce Rozšiřující úkoly).")
