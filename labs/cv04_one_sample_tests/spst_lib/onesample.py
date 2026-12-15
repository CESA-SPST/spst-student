"""Jednovýběrové testy: t-test o střední hodnotě a χ² test rozptylu (spst-lib, cvičení 4).

Funkce vracejí ``HypothesisResult`` (``statistic``, ``df``, ``pvalue``) jako
``scipy.stats.ttest_1samp``. Statistiku spočítejte z výběrového průměru a rozptylu
(``spst_lib/describe.py``), p-hodnotu funkcí ``p_value`` (``spst_lib/tables.py``).
"""

from __future__ import annotations

import math

import numpy as np

from . import describe, tables
from .core import HypothesisResult, as_sample, check_alternative


def ttest_1samp(x: np.ndarray, popmean: float,
                alternative: str = "two-sided") -> HypothesisResult:
    """Vrátí jednovýběrový t-test hypotézy H0: μ = popmean (README, sekce 5.5).

        t = (x̄ − μ0) / (s / √n),   df = n − 1,

    kde s je výběrová směrodatná odchylka (``ddof = 1``). Při platné H0 má t
    Studentovo rozdělení s n − 1 stupni volnosti; p-hodnota podle směru alternativy
    (``tables.p_value``).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2, s nenulovým rozptylem.
        popmean: hodnota μ0 z nulové hypotézy (ve stejných jednotkách jako x).
        alternative: two-sided (μ ≠ μ0) | less (μ < μ0) | greater (μ > μ0).
    """
    check_alternative(alternative)
    sample = as_sample(x, 2)
    if np.ptp(sample) == 0:
        raise ValueError("Výběr má nulový rozptyl; t-statistika není definovaná.")
    # assert  Ověřte, že df == n - 1
    # assert  Ověřte, že pro x̄ > popmean je statistika kladná
    raise NotImplementedError(
        "Úkol: Doplňte jednovýběrový t-test "
        "(spst_lib/onesample.py, funkce ttest_1samp; README, sekce 5.5).")


def chi2_var_test(x: np.ndarray, popvar: float,
                  alternative: str = "two-sided") -> HypothesisResult:
    """Vrátí χ² test rozptylu hypotézy H0: σ² = popvar (README, sekce 5.6).

        χ² = (n − 1) · s² / σ0²,   df = n − 1,

    kde s² je výběrový rozptyl (``ddof = 1``). Při platné H0 a normálním rozdělení má
    statistika rozdělení χ² s n − 1 stupni volnosti; p-hodnota podle směru alternativy
    (``tables.p_value``; oboustranně dvojnásobek menšího chvostu).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2.
        popvar: rozptyl σ0² z nulové hypotézy (v jednotkách x na druhou), kladný.
        alternative: two-sided (σ² ≠ σ0²) | less (σ² < σ0²) | greater (σ² > σ0²).
    """
    check_alternative(alternative)
    sample = as_sample(x, 2)
    if not popvar > 0:
        raise ValueError(f"Rozptyl z nulové hypotézy musí být kladný, zadáno {popvar!r}.")
    # assert  Ověřte, že statistika je nezáporná
    raise NotImplementedError(
        "Úkol: Doplňte χ² test rozptylu "
        "(spst_lib/onesample.py, funkce chi2_var_test; README, sekce 5.6).")
