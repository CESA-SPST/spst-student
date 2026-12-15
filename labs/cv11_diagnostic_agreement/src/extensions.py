"""Rozšiřující úkoly (nepovinné; README, sekce Rozšiřující úkoly).

Pipeline tyto funkce nevolá; testují je testy ve třídě ``TestExtensions``
(``python -m pytest -v -k Extensions``).
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from spst_lib.core import ConfidenceInterval, as_pair, as_table, check_probability

WEIGHTS = ("linear", "quadratic")


def weighted_kappa(table: np.ndarray, weights: str = "linear") -> float:
    """R1: Vrátí váženou kappu shody dvou hodnotitelů na uspořádané stupnici
    (README, sekce Rozšiřující úkoly).

    S k kategoriemi, pozorovanými četnostmi n_ij, očekávanými četnostmi
    e_ij = n_i· n_·j / n a vahami nesouhlasu w_ij = |i − j| (``linear``), nebo
    w_ij = (i − j)² (``quadratic``):

        κ_w = 1 − Σ w_ij n_ij / Σ w_ij e_ij

    Výsledek odpovídá ``sklearn.metrics.cohen_kappa_score(..., weights=weights)``.

    Parametry:
        table: čtvercová tabulka četností k × k (řádky první, sloupce druhý hodnotitel,
            kategorie v pořadí stupnice), k ≥ 2.
        weights: linear | quadratic.
    """
    if weights not in WEIGHTS:
        raise ValueError(f"Váhy musí být jedny z {WEIGHTS}, zadáno {weights!r}.")
    counts = as_table(table)
    if counts.shape[0] != counts.shape[1]:
        raise ValueError("Tabulka shody musí být čtvercová.")
    # assert  Ověřte, že pro k = 2 vyjde vážená kappa stejně jako Cohenova kappa
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte váženou kappu "
        "(src/extensions.py, funkce weighted_kappa; README, sekce Rozšiřující úkoly).")


def likelihood_ratios(sensitivity: float, specificity: float) -> tuple[float, float]:
    """R2: Vrátí věrohodnostní poměry pozitivního a negativního výsledku testu
    (README, sekce Rozšiřující úkoly):

        LR+ = Se / (1 − Sp),    LR− = (1 − Se) / Sp

    Šance nemoci po testu jsou šance před testem krát LR (Bayesova věta v podobě šancí).

    Parametry:
        sensitivity: senzitivita, 0 ≤ Se ≤ 1.
        specificity: specificita, 0 < Sp < 1.
    """
    if not 0.0 <= sensitivity <= 1.0:
        raise ValueError(f"Senzitivita musí ležet v intervalu [0; 1], zadáno {sensitivity!r}.")
    check_probability(specificity, "Specificita")
    # assert  Ověřte, že LR+ ≥ 1 ≥ LR−, kdykoli Se + Sp ≥ 1
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte věrohodnostní poměry "
        "(src/extensions.py, funkce likelihood_ratios; README, sekce Rozšiřující úkoly).")


def agreement_limits_ci(a: np.ndarray, b: np.ndarray, coverage: float = 0.95,
                        confidence_level: float = 0.95
                        ) -> tuple[ConfidenceInterval, ConfidenceInterval]:
    """R3: Vrátí přibližné intervaly spolehlivosti pro dolní a horní mez shody
    (README, sekce Rozšiřující úkoly).

    S rozdíly d = a − b, průměrem d̄, směrodatnou odchylkou s (ddof = 1), n páry,
    z = z_{(1+coverage)/2} a t = t_{1−α/2}(n − 1), kde α = 1 − confidence_level:

        SE = s · √(1/n + z² / (2(n − 1))),     mez ± t · SE

    pro každou z mezí d̄ − z·s a d̄ + z·s. Vzorec plyne z rozptylu d̄ (s²/n) a přibližného
    rozptylu s (s² / (2(n − 1)) u normálně rozdělených rozdílů).

    Parametry:
        a: měření metodou A, aspoň 3 hodnoty.
        b: měření metodou B na týchž objektech, stejný rozsah.
        coverage: podíl rozdílů mezi mezemi shody, 0 < coverage < 1.
        confidence_level: spolehlivost intervalů, 0 < confidence_level < 1.
    """
    check_probability(coverage, "Pokrytí mezí shody")
    check_probability(confidence_level, "Spolehlivost")
    first, second = as_pair(a, b, 3)
    # assert  Ověřte, že každý interval obsahuje svou mez shody
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte intervaly spolehlivosti mezí shody "
        "(src/extensions.py, funkce agreement_limits_ci; README, sekce Rozšiřující "
        "úkoly).")
