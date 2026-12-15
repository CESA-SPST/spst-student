"""Intervaly spolehlivosti (spst-lib, modul cvičení 3).

Modul vzniká v tomto cvičení: interval spolehlivosti pro střední hodnotu a pro rozptyl
(oboustranný i jednostranný), Waldův a Wilsonův interval pro podíl a percentilový
bootstrap. Další cvičení modul převezmou (cvičení 4 volá ``mean_ci`` a ``var_ci``).

Směr ``alternative`` odpovídá směru alternativy testu: ``two-sided`` dává oboustranný
interval, ``greater`` dolní mez (horní je ``inf``, u podílu ``1``), ``less`` horní mez
(dolní je ``-inf``, u rozptylu a podílu ``0``). Kvantily rozdělení se berou ze
``scipy.stats`` (``t.ppf``, ``chi2.ppf``, ``norm.ppf``); hotové intervaly ze ``scipy``
se zde nepoužívají.
"""

from __future__ import annotations

import math
import numbers
from collections.abc import Callable

import numpy as np
from scipy import stats

from . import describe
from .core import ConfidenceInterval, as_sample, check_alternative, check_probability

METHODS = ("normal", "wilson")


def mean_ci(x: np.ndarray, confidence_level: float = 0.95,
            alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí interval spolehlivosti pro střední hodnotu μ při neznámém rozptylu
    (README, sekce 5.3 a 5.5).

    S α = 1 − confidence_level, směrodatnou chybou SE = s/√n a kvantilem
    t-rozdělení s n − 1 stupni volnosti (``stats.t.ppf``):

        two-sided:  (x̄ − t_{1−α/2}·SE;  x̄ + t_{1−α/2}·SE)
        greater:    (x̄ − t_{1−α}·SE;    ∞)
        less:       (−∞;                x̄ + t_{1−α}·SE)

    Průměr a rozptyl počítají funkce ``describe.mean`` a ``describe.var``.
    Předpoklad: nezávislá pozorování z normálního rozdělení (nebo dost velké n).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2.
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
        alternative: two-sided | less | greater.
    """
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    sample = as_sample(x, 2)
    # assert  Ověřte, že interval obsahuje výběrový průměr
    # assert  Ověřte, že s vyšší spolehlivostí je interval širší
    raise NotImplementedError(
        "Úkol: Doplňte interval spolehlivosti pro střední hodnotu "
        "(spst_lib/intervals.py, funkce mean_ci; README, sekce 5.3 a 5.5).")


def var_ci(x: np.ndarray, confidence_level: float = 0.95,
           alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí interval spolehlivosti pro rozptyl σ² normálního rozdělení
    (README, sekce 5.4 a 5.5).

    S α = 1 − confidence_level, k = n − 1 a kvantily χ²_p(k) rozdělení χ² s k stupni
    volnosti (``stats.chi2.ppf``):

        two-sided:  (k·s² / χ²_{1−α/2}(k);  k·s² / χ²_{α/2}(k))
        greater:    (k·s² / χ²_{1−α}(k);    ∞)
        less:       (0;                     k·s² / χ²_{α}(k))

    Rozptyl počítá funkce ``describe.var``. Interval pro směrodatnou odchylku σ dají
    odmocniny mezí. Předpoklad: nezávislá pozorování z normálního rozdělení; na porušení
    normality je interval citlivý i při velkém n.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2.
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
        alternative: two-sided | less | greater.
    """
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    sample = as_sample(x, 2)
    # assert  Ověřte, že interval obsahuje výběrový rozptyl
    raise NotImplementedError(
        "Úkol: Doplňte interval spolehlivosti pro rozptyl "
        "(spst_lib/intervals.py, funkce var_ci; README, sekce 5.4 a 5.5).")


def proportion_ci(count: int, nobs: int, confidence_level: float = 0.95,
                  method: str = "normal",
                  alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí interval spolehlivosti pro podíl (pravděpodobnost) p z ``count`` úspěchů
    v ``nobs`` pokusech (README, sekce 5.6).

    S výběrovým podílem p̂ = count/nobs, n = nobs a kvantilem z normovaného normálního
    rozdělení (``stats.norm.ppf``), z = z_{1−α/2} oboustranně a z = z_{1−α} jednostranně:

        normal (Waldův):  střed p̂,  polovina šířky z·√(p̂(1 − p̂)/n)
        wilson:           střed (p̂ + z²/(2n)) / (1 + z²/n),
                          polovina šířky z/(1 + z²/n) · √(p̂(1 − p̂)/n + z²/(4n²))

    Meze střed ± polovina šířky se oříznou na interval [0, 1] (jako
    ``statsmodels.stats.proportion.proportion_confint``). Jednostranný interval:
    ``greater`` → (dolní mez; 1), ``less`` → (0; horní mez).

    Parametry:
        count: počet úspěchů, celé číslo 0 ≤ count ≤ nobs.
        nobs: počet pokusů, celé číslo nobs ≥ 1.
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
        method: normal (Waldův interval) | wilson.
        alternative: two-sided | less | greater.
    """
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    if method not in METHODS:
        raise ValueError(f"Metoda musí být jedna z {METHODS}, zadáno {method!r}.")
    if not (isinstance(count, numbers.Integral) and isinstance(nobs, numbers.Integral)
            and nobs >= 1 and 0 <= count <= nobs):
        raise ValueError(f"Počet úspěchů a pokusů musí být celá čísla, 0 ≤ count ≤ nobs "
                         f"a nobs ≥ 1; zadáno count = {count!r}, nobs = {nobs!r}.")
    # assert  Ověřte, že meze leží v intervalu [0, 1]
    # assert  Ověřte, že interval obsahuje výběrový podíl count/nobs
    raise NotImplementedError(
        "Úkol: Doplňte Waldův a Wilsonův interval spolehlivosti pro podíl "
        "(spst_lib/intervals.py, funkce proportion_ci; README, sekce 5.6).")


def bootstrap_ci(x: np.ndarray, statistic: Callable[[np.ndarray], float],
                 rng: np.random.Generator, confidence_level: float = 0.95,
                 alternative: str = "two-sided",
                 n_resamples: int = 9999) -> ConfidenceInterval:
    """Vrátí percentilový bootstrapový interval spolehlivosti pro parametr, který odhaduje
    ``statistic`` (README, sekce 5.7).

    Postup: ``n_resamples`` bootstrapových výběrů rozsahu n s vracením (indexy z jedné
    matice tvaru (n_resamples, n) z generátoru ``rng``, řádek = jeden výběr), u každého
    hodnota ``statistic``; meze jsou kvantily těchto hodnot (``numpy.quantile``, výchozí
    lineární interpolace):

        two-sided:  (q_{α/2};  q_{1−α/2})
        greater:    (q_{α};    ∞)
        less:       (−∞;       q_{1−α})

    Stejný postup má ``scipy.stats.bootstrap(..., method="percentile")``; se stejně
    nastaveným generátorem dá stejný interval.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2.
        statistic: funkce jednorozměrného pole vracející číslo (např. ``numpy.median``).
        rng: generátor ``numpy.random.default_rng(seed)`` (vytváří vstupní skript).
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
        alternative: two-sided | less | greater.
        n_resamples: počet bootstrapových výběrů B ≥ 1.
    """
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    sample = as_sample(x, 2)
    if n_resamples < 1:
        raise ValueError(f"Počet bootstrapových výběrů musí být aspoň 1, zadáno {n_resamples}.")
    # assert  Ověřte, že matice indexů má tvar (n_resamples, n)
    # assert  Ověřte, že dolní mez není větší než horní
    raise NotImplementedError(
        "Úkol: Doplňte percentilový bootstrapový interval spolehlivosti "
        "(spst_lib/intervals.py, funkce bootstrap_ci; README, sekce 5.7).")
