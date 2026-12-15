"""Rozšiřující úkoly cvičení 5 (nepovinné; README, sekce Rozšiřující úkoly).

Hedgesovo g (Cohenovo d s korekcí vychýlení), interval spolehlivosti pro poměr rozptylů
z kvantilů rozdělení F a permutační test párových dat změnou znamének rozdílů. Pipeline
tyto funkce nevolá; ověřují je testy třídy ``TestExtensions`` (dokud nejsou doplněné,
skončí ``xfailed``).
"""

from __future__ import annotations

import numpy as np

from spst_lib import describe, tables, twosample
from spst_lib.core import ConfidenceInterval, check_alternative, check_probability


def hedges_g(x: np.ndarray, y: np.ndarray) -> float:
    """Vrátí Hedgesovo g pro dva nezávislé výběry (README, sekce Rozšiřující úkoly):

        g = J · d,   J = 1 − 3 / (4 · (n1 + n2) − 9),

    kde d je Cohenovo d se sdruženou směrodatnou odchylkou (``twosample.cohen_d``).
    Korekce J zmenšuje d, které u malých výběrů velikost účinku nadhodnocuje.
    """
    # assert  Ověřte, že |g| < |d|
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Hedgesovo g "
        "(src/extensions.py, funkce hedges_g; README, sekce Rozšiřující úkoly).")


def var_ratio_ci(x: np.ndarray, y: np.ndarray,
                 confidence_level: float = 0.95) -> ConfidenceInterval:
    """Vrátí oboustranný interval spolehlivosti pro poměr rozptylů σ1²/σ2²
    (README, sekce Rozšiřující úkoly):

        ( (s1²/s2²) / F_{1−α/2}(n1 − 1, n2 − 1);  (s1²/s2²) / F_{α/2}(n1 − 1, n2 − 1) ),

    kvantily funkcí ``tables.quantile("f", q, (n1 - 1, n2 - 1))``. Interval obsahuje 1
    právě tehdy, když oboustranný F-test na hladině α = 1 − confidence_level H0
    nezamítá.

    Parametry:
        x, y: nezávislé výběry bez chybějících hodnot, každý n ≥ 2, y nekonstantní.
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
    """
    check_probability(confidence_level, "Spolehlivost")
    # assert  Ověřte, že dolní mez je menší než s1²/s2² a horní větší
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte interval spolehlivosti pro poměr rozptylů "
        "(src/extensions.py, funkce var_ratio_ci; README, sekce Rozšiřující úkoly).")


def paired_permutation_test(x: np.ndarray, y: np.ndarray, rng: np.random.Generator,
                            n_resamples: int = 9999,
                            alternative: str = "two-sided") -> tuple[float, float]:
    """Vrátí statistiku d̄ a p-hodnotu permutačního testu párových dat
    (README, sekce Rozšiřující úkoly).

    Při H0 je u každého páru stejně pravděpodobné pořadí (x, y) i (y, x), tedy rozdíl
    dᵢ = xᵢ − yᵢ i −dᵢ. V každé z ``n_resamples`` replikací vylosujte znaménka
    ``rng.choice([-1.0, 1.0], size=n)``, vynásobte jimi rozdíly a spočítejte průměr.
    p-hodnota se z těchto průměrů počítá stejně jako v ``twosample.permutation_test``.

    Parametry:
        x, y: párová měření stejné délky n ≥ 2.
        rng: generátor ``numpy.random.default_rng(seed)``.
        n_resamples: počet replikací N, N ≥ 1.
        alternative: two-sided | less | greater.
    """
    check_alternative(alternative)
    differences = np.asarray(x, dtype=float) - np.asarray(y, dtype=float)
    # assert  Ověřte, že p-hodnota je aspoň 1/(n_resamples + 1)
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte permutační test párových dat "
        "(src/extensions.py, funkce paired_permutation_test; README, sekce Rozšiřující úkoly).")
