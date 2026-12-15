"""Jednovýběrový t-test o střední hodnotě (spst-lib, modul cvičení 4).

Modul vzniká ve cvičení 4. Cvičení 7 z něj volá jen funkci ``ttest_1samp`` (simulace
srovnání t-testu s neparametrickými testy, ``src/simulation.py``), proto ji modul jako
jedinou nese. Zkopírujte sem svou funkci ``ttest_1samp`` ze cvičení 4 (nebo z kteréhokoli
pozdějšího cvičení, kde ji máte hotovou), případně celý svůj soubor
``spst_lib/onesample.py``; README, sekce *Předpoklad: knihovna spst-lib*.

Funkce vrací ``HypothesisResult`` (``statistic``, ``df``, ``pvalue``) jako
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
    """Vrátí jednovýběrový t-test hypotézy H0: μ = popmean (cvičení 4).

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
        "Úkol: Zkopírujte do spst_lib/onesample.py svou funkci ttest_1samp ze cvičení 4 "
        "(README, sekce Předpoklad: knihovna spst-lib).")
