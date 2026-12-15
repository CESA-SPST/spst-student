"""Rozšiřující úkoly (nepovinné; README, sekce Rozšiřující úkoly).

Pipeline tyto funkce nevolá; testují je testy ve třídě ``TestExtensions``
(``python -m pytest -v -k Extensions``).
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from spst_lib.core import HypothesisResult, check_probability

from .exact import table_probability
from .stratified import as_strata


def simulate_gof_rejection(rng: np.random.Generator, gof: Callable, probabilities: np.ndarray,
                           n: int, repetitions: int, alpha: float) -> float:
    """R1: Vrátí podíl simulovaných výběrů, ve kterých χ² test dobré shody zamítne
    platnou H0 na hladině ``alpha`` (skutečná hladina testu při malých očekávaných
    četnostech; README, sekce 5.4 a Rozšiřující úkoly).

    Postup: ``repetitions`` výběrů četností z multinomického rozdělení s n pokusy
    a pravděpodobnostmi ``probabilities`` (jedna matice ``rng.multinomial``, řádek = jeden
    výběr), u každého p-hodnota testu ``gof(observed, expected)`` s očekávanými četnostmi
    n · p; výsledek je podíl p-hodnot menších nebo rovných ``alpha``.

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)``.
        gof: test dobré shody se signaturou ``gof(observed, expected)``, jehož výsledek má
            atribut ``pvalue`` (``spst_lib.categorical.chi2_gof``, v testech
            ``scipy.stats.chisquare``).
        probabilities: pravděpodobnosti kategorií při H0 (kladné, součet 1).
        n: rozsah výběru (počet pokusů), n ≥ 1.
        repetitions: počet simulovaných výběrů, ≥ 1.
        alpha: hladina významnosti, 0 < alpha < 1.
    """
    check_probability(alpha, "Hladina významnosti")
    p = np.asarray(probabilities, dtype=float)
    if p.ndim != 1 or p.size < 2 or np.any(p <= 0) or not np.isclose(p.sum(), 1.0):
        raise ValueError("Pravděpodobnosti kategorií musí být kladné a mít součet 1.")
    if n < 1 or repetitions < 1:
        raise ValueError("Rozsah výběru i počet opakování musí být aspoň 1.")
    # assert  Ověřte, že matice četností má tvar (repetitions, počet kategorií)
    # assert  Ověřte, že každý řádek matice četností má součet n
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte simulaci skutečné hladiny χ² testu dobré shody "
        "(src/extensions.py, funkce simulate_gof_rejection; README, sekce Rozšiřující "
        "úkoly).")


def cmh_test(tables: np.ndarray, p_value: Callable, correction: bool = False) -> HypothesisResult:
    """R2: Vrátí Cochranův–Mantelův–Haenszelův test H0: společný poměr šancí všech
    vrstev je 1 (README, sekce 5.10 a Rozšiřující úkoly):

        χ²_MH = (|Σ_k (a_k − E_k)| − k_c)² / Σ_k V_k,   df = 1,
        E_k = r1_k · c1_k / n_k,
        V_k = r1_k · r2_k · c1_k · c2_k / (n_k² · (n_k − 1)),

    kde r1_k, r2_k jsou součty řádků, c1_k, c2_k součty sloupců k-té vrstvy a k_c = 0,5
    s korekcí na spojitost, jinak 0. p-hodnota je pravý chvost χ²(1) z funkce
    ``p_value(dist, statistic, alternative, df)`` (``spst_lib.tables.p_value``). Výsledek
    jako ``StratifiedTable(tables).test_null_odds(correction)`` ze ``statsmodels``.

    Parametry:
        tables: pole tvaru (K, 2, 2) s tabulkami vrstev, každá vrstva n_k ≥ 2.
        p_value: funkce p-hodnoty se signaturou ``tables.p_value``.
        correction: korekce na spojitost.
    """
    strata = as_strata(tables)
    if np.any(strata.sum(axis=(1, 2)) < 2):
        raise ValueError("Každá vrstva musí mít aspoň dvě pozorování.")
    # assert  Ověřte, že statistika je nezáporná
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Cochranův–Mantelův–Haenszelův test "
        "(src/extensions.py, funkce cmh_test; README, sekce Rozšiřující úkoly).")


def fisher_one_sided(table: np.ndarray, alternative: str) -> float:
    """R3: Vrátí jednostrannou p-hodnotu Fisherova exaktního testu tabulky 2 × 2
    [[a, b], [c, d]] (README, sekce 5.5 a Rozšiřující úkoly):

        less:     součet pravděpodobností tabulek se stejnými okraji a levou horní
                  buňkou ≤ a,
        greater:  totéž pro levou horní buňku ≥ a,

    pravděpodobnosti z ``table_probability``. Výsledek jako
    ``scipy.stats.fisher_exact(table, alternative)``.

    Parametry:
        table: tabulka 2 × 2, nezáporná celá čísla, žádný řádek ani sloupec se samými
            nulami.
        alternative: less (poměr šancí < 1) | greater (poměr šancí > 1).
    """
    if alternative not in ("less", "greater"):
        raise ValueError(f"Jednostranná alternativa je less nebo greater, zadáno "
                         f"{alternative!r}.")
    counts = np.asarray(table, dtype=int)
    if counts.shape != (2, 2) or np.any(counts < 0) or np.any(counts.sum(axis=0) == 0) \
            or np.any(counts.sum(axis=1) == 0):
        raise ValueError("Tabulka musí mít tvar 2 × 2, nezáporné četnosti a nenulové "
                         "součty řádků i sloupců.")
    # assert  Ověřte, že součet p-hodnot pro less a greater je 1 + pravděpodobnost tabulky
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte jednostranný Fisherův test "
        "(src/extensions.py, funkce fisher_one_sided; README, sekce Rozšiřující úkoly).")
