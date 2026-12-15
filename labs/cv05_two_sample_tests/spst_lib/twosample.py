"""Dvouvýběrové testy: Studentův a Welchův t-test, párový t-test, F-test shody rozptylů,
Cohenovo d a permutační test (spst-lib, nový modul cvičení 5).

Funkce mají jména a parametry jako ``scipy.stats`` (``ttest_ind``, ``ttest_rel``,
``permutation_test``) a vracejí přepravky ze ``spst_lib/core.py``: ``HypothesisResult``
(``statistic``, ``df``, ``pvalue``), ``FTestResult`` a ``PermutationResult``. Průměry
a rozptyly počítejte funkcemi ``describe.mean`` a ``describe.var``, p-hodnoty funkcí
``tables.p_value``. Rozdíl se vždy počítá jako první výběr minus druhý (x − y).
"""

from __future__ import annotations

import math

import numpy as np

from . import describe, onesample, tables
from .core import (FTestResult, HypothesisResult, PermutationResult, as_sample,
                   check_alternative)

TABLES_WITHOUT_F = (
    "Úkol: Soubor spst_lib/tables.py pochází ze cvičení 4 a nezná rozdělení F. Obnovte "
    "spst_lib/tables.py ze šablony cvičení 5 a vložte do něj jen své funkce critical_value "
    "a p_value (README, sekce Předpoklad: knihovna spst-lib).")


def require_f_distribution() -> None:
    """Ověří, že ``spst_lib/tables.py`` zná rozdělení F (předvyplněné).

    Soubor ``tables.py`` celý zkopírovaný ze cvičení 4 má ``DISTRIBUTIONS`` bez ``"f"``;
    pak funkce vyvolá ``NotImplementedError`` s pokynem, jak soubor opravit, a pipeline
    přeskočí jen fáze s rozdělením F.
    """
    if "f" not in getattr(tables, "DISTRIBUTIONS", ()):
        raise NotImplementedError(TABLES_WITHOUT_F)


def _two_samples(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Oba výběry jako pole typu float, každý aspoň se dvěma hodnotami."""
    return as_sample(x, 2), as_sample(y, 2)


def ttest_ind(x: np.ndarray, y: np.ndarray, equal_var: bool = True,
              alternative: str = "two-sided") -> HypothesisResult:
    """Vrátí dvouvýběrový t-test hypotézy H0: μ1 = μ2 pro dva nezávislé výběry
    (README, sekce 5.2 a 5.3). Výchozí ``equal_var=True`` jako ve ``scipy.stats``.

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
        "Úkol: Doplňte Studentův a Welchův dvouvýběrový t-test "
        "(spst_lib/twosample.py, funkce ttest_ind; README, sekce 5.2 a 5.3).")


def ttest_rel(x: np.ndarray, y: np.ndarray,
              alternative: str = "two-sided") -> HypothesisResult:
    """Vrátí párový t-test hypotézy H0: μ_d = 0 pro párová pozorování (README, sekce 5.4).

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
        "Úkol: Doplňte párový t-test jako jednovýběrový t-test rozdílů "
        "(spst_lib/twosample.py, funkce ttest_rel; README, sekce 5.4).")


def f_test(x: np.ndarray, y: np.ndarray, alternative: str = "two-sided") -> FTestResult:
    """Vrátí F-test hypotézy H0: σ1² = σ2² pro dva nezávislé výběry (README, sekce 5.5).

        F = s1² / s2²,   df1 = n1 − 1,  df2 = n2 − 1.

    Při platné H0 a normálním rozdělení obou výběrů má F rozdělení F(df1, df2); p-hodnota
    funkcí ``tables.p_value`` s rozdělením ``"f"`` a ``df = (df1, df2)`` (oboustranně
    dvojnásobek menšího chvostu). Funkce nejdřív ověří, že ``tables`` rozdělení F zná
    (``require_f_distribution``).

    Parametry:
        x, y: nezávislé výběry bez chybějících hodnot, každý n ≥ 2, y nekonstantní.
        alternative: two-sided (σ1² ≠ σ2²) | less (σ1² < σ2²) | greater (σ1² > σ2²).
    """
    check_alternative(alternative)
    first, second = _two_samples(x, y)
    if np.ptp(second) == 0:
        raise ValueError("Druhý výběr má nulový rozptyl; statistika F není definovaná.")
    require_f_distribution()
    # assert  Ověřte, že statistika je nezáporná
    # assert  Ověřte, že záměna x a y dá statistiku 1/F
    raise NotImplementedError(
        "Úkol: Doplňte F-test shody rozptylů "
        "(spst_lib/twosample.py, funkce f_test; README, sekce 5.5).")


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
        "Úkol: Doplňte Cohenovo d pro nezávislé výběry i párová data "
        "(spst_lib/twosample.py, funkce cohen_d; README, sekce 5.6).")


def permutation_test(x: np.ndarray, y: np.ndarray, rng: np.random.Generator,
                     n_resamples: int = 9999,
                     alternative: str = "two-sided") -> PermutationResult:
    """Vrátí permutační test hypotézy, že oba výběry pocházejí z téhož rozdělení, se
    statistikou x̄ − ȳ (README, sekce 5.7); jako ``scipy.stats.permutation_test``
    s ``permutation_type="independent"`` a náhodnými permutacemi.

    1. Pozorovaná statistika je x̄ − ȳ.
    2. Výběry spojte do jednoho pole (nejdřív x, pak y). V každé z ``n_resamples``
       replikací ho zamíchejte voláním ``rng.permutation(spojené_pole)``; prvních n1
       hodnot je nové x, zbytek nové y. Statistiky replikací tvoří rozdělení při H0
       (``null_distribution``).
    3. Počet replikací se statistikou aspoň tak extrémní jako pozorovaná, k němu 1 za
       pozorovaný výběr, děleno N + 1:

           less:       (#{T* ≤ T + γ} + 1) / (N + 1)
           greater:    (#{T* ≥ T − γ} + 1) / (N + 1)
           two-sided:  min(1, 2 · min(less, greater))

       kde γ = 100 · ε · |T| (ε = ``np.finfo(float).eps``) pokrývá zaokrouhlovací chyby:
       permutace se stejnou statistikou se tak počítají jako shodné (jako ve scipy).

    Parametry:
        x, y: nezávislé výběry bez chybějících hodnot, každý n ≥ 2.
        rng: generátor ``numpy.random.default_rng(seed)`` (vytváří vstupní skript).
        n_resamples: počet náhodných permutací N, N ≥ 1.
        alternative: two-sided | less (x̄ − ȳ spíš záporné) | greater (spíš kladné).
    """
    check_alternative(alternative)
    first, second = _two_samples(x, y)
    if n_resamples < 1:
        raise ValueError(f"Počet permutací musí být aspoň 1, zadáno {n_resamples}.")
    # assert  Ověřte, že null_distribution má tvar (n_resamples,)
    # assert  Ověřte, že p-hodnota je aspoň 1/(n_resamples + 1)
    raise NotImplementedError(
        "Úkol: Doplňte permutační test "
        "(spst_lib/twosample.py, funkce permutation_test; README, sekce 5.7).")
