"""Dvouvýběrové testy: Studentův a Welchův t-test, párový t-test a Cohenovo d
(spst-lib, modul cvičení 5).

Modul vzniká ve cvičení 5. Cvičení 12 z něj volá funkce ``ttest_ind`` (Welchův test
dvou nezávislých skupin), ``ttest_rel`` (párový t-test) a ``cohen_d`` (míra účinku),
proto modul nese jen je a pomocnou funkci ``_two_samples`` (předvyplněná). Zkopírujte sem
své funkce ze cvičení 5, případně celý svůj soubor ``spst_lib/twosample.py``; README,
sekce *Předpoklad: knihovna spst-lib*.

Funkce mají jména a parametry jako ``scipy.stats`` (``ttest_ind``, ``ttest_rel``)
a vracejí ``HypothesisResult`` ze ``spst_lib/core.py``. Rozdíl se vždy počítá jako první
výběr minus druhý (x − y).
"""

from __future__ import annotations

import math

import numpy as np

from . import describe, onesample, tables
from .core import HypothesisResult, as_sample, check_alternative


def _two_samples(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Oba výběry jako pole typu float, každý aspoň se dvěma hodnotami."""
    return as_sample(x, 2), as_sample(y, 2)


def ttest_ind(x: np.ndarray, y: np.ndarray, equal_var: bool = True,
              alternative: str = "two-sided") -> HypothesisResult:
    """Vrátí dvouvýběrový t-test hypotézy H0: μ1 = μ2 pro dva nezávislé výběry
    (README cvičení 5, sekce 5.2 a 5.3). Výchozí ``equal_var=True`` jako ve ``scipy.stats``.

    Studentův test (``equal_var=True``), shodné rozptyly:

        s_p² = ((n1 − 1)·s1² + (n2 − 1)·s2²) / (n1 + n2 − 2)
        t = (x̄ − ȳ) / (s_p · √(1/n1 + 1/n2)),   df = n1 + n2 − 2

    Welchův test (``equal_var=False``), rozptyly se mohou lišit:

        t = (x̄ − ȳ) / √(s1²/n1 + s2²/n2)
        df = (s1²/n1 + s2²/n2)² / ((s1²/n1)²/(n1 − 1) + (s2²/n2)²/(n2 − 1))

    Welchovy (Welchovy–Satterthwaiteovy) stupně volnosti nejsou celé číslo. p-hodnota
    z rozdělení t (``tables.p_value``).

    Parametry:
        x, y: nezávislé výběry bez chybějících hodnot, každý n ≥ 2, ne oba konstantní.
        equal_var: True = Studentův test, False = Welchův test.
        alternative: two-sided (μ1 ≠ μ2) | less (μ1 < μ2) | greater (μ1 > μ2).
    """
    check_alternative(alternative)
    first, second = _two_samples(x, y)
    if np.ptp(first) == 0 and np.ptp(second) == 0:
        raise ValueError("Oba výběry mají nulový rozptyl; t-statistika není definovaná.")
    # assert  Ověřte, že Studentův test má df == n1 + n2 - 2
    # assert  Ověřte, že Welchovy df leží mezi min(n1, n2) - 1 a n1 + n2 - 2
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/twosample.py svou funkci ttest_ind ze cvičení 5 "
        "(README, sekce Předpoklad: knihovna spst-lib).")


def ttest_rel(x: np.ndarray, y: np.ndarray,
              alternative: str = "two-sided") -> HypothesisResult:
    """Vrátí párový t-test hypotézy H0: μ_d = 0 pro párová pozorování (README cvičení 5, sekce 5.4).

    Párový test je jednovýběrový t-test rozdílů dᵢ = xᵢ − yᵢ proti nule:

        t = d̄ / (s_d / √n),   df = n − 1,

    tedy ``onesample.ttest_1samp(x − y, 0, alternative)`` ze cvičení 4.

    Parametry:
        x, y: párová měření téže jednotky (stejná délka n ≥ 2, i-tá hodnota x a y patří
            k téže osobě); rozdíly nesmějí být všechny stejné.
        alternative: two-sided (μ_d ≠ 0) | less (μ_d < 0) | greater (μ_d > 0).
    """
    check_alternative(alternative)
    first, second = _two_samples(x, y)
    if first.size != second.size:
        raise ValueError(f"Párová měření musí mít stejný počet hodnot, zadáno {first.size} "
                         f"a {second.size}.")
    # assert  Ověřte, že df == n - 1, kde n je počet párů
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/twosample.py svou funkci ttest_rel ze cvičení 5 "
        "(README, sekce Předpoklad: knihovna spst-lib).")


def cohen_d(x: np.ndarray, y: np.ndarray, paired: bool = False) -> float:
    """Vrátí Cohenovo d, rozdíl průměrů v jednotkách směrodatné odchylky (README,
    sekce 5.6).

    Nezávislé výběry (``paired=False``): d = (x̄ − ȳ) / s_p se sdruženou směrodatnou
    odchylkou s_p = √(((n1 − 1)·s1² + (n2 − 1)·s2²) / (n1 + n2 − 2)).

    Párová data (``paired=True``): d_z = d̄ / s_d, průměr rozdílů dᵢ = xᵢ − yᵢ dělený
    jejich směrodatnou odchylkou.

    Parametry:
        x, y: výběry bez chybějících hodnot, každý n ≥ 2; u ``paired=True`` stejné délky.
        paired: False = nezávislé výběry, True = párová data.
    """
    first, second = _two_samples(x, y)
    if paired and first.size != second.size:
        raise ValueError(f"Párová měření musí mít stejný počet hodnot, zadáno {first.size} "
                         f"a {second.size}.")
    # assert  Ověřte, že záměna x a y změní jen znaménko d
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/twosample.py svou funkci cohen_d ze cvičení 5 "
        "(README, sekce Předpoklad: knihovna spst-lib).")
