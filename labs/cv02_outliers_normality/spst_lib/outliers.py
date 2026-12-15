"""Odlehlé hodnoty, body Q-Q grafu a winsorizace (spst-lib, nový modul cvičení 2).

Pravidla x·σ a 1,5·IQR vracejí meze ``Fences``; které hodnoty leží za mezemi, určí
předvyplněná funkce ``outside``. Grubbsův test počítá statistiku a kritickou hodnotu
z kvantilu Studentova rozdělení (``scipy.stats.t.ppf``), body Q-Q grafu kvantily
normovaného normálního rozdělení (``scipy.stats.norm.ppf``). Průměr, rozptyl a kvantily
počítají funkce modulu ``describe`` (README, sekce 5.1–5.4). Winsorizace nahradí
krajní hodnoty výběru hraničními hodnotami (README, sekce 5.7).
"""

from __future__ import annotations

import math

import numpy as np
from scipy import stats

from . import describe
from .core import (Fences, GrubbsResult, QQPoints, as_sample, check_alternative,
                   check_probability)


def _check_factor(k: float) -> None:
    if not k > 0:
        raise ValueError(f"Násobek k musí být kladný, zadáno {k!r}.")


def sigma_fences(x: np.ndarray, k: float = 3.0, ddof: int = 1) -> Fences:
    """Vrátí meze pravidla x·σ: (x̄ − k·s;  x̄ + k·s), kde s je výběrová směrodatná
    odchylka s dělitelem n − ddof (README, sekce 5.1).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n > ddof.
        k: násobek směrodatné odchylky (obvykle 2, nebo 3), k > 0.
        ddof: 1 (výběrová směrodatná odchylka), nebo 0.
    """
    _check_factor(k)
    sample = as_sample(x, ddof + 1)
    # assert  Ověřte, že průměr leží uprostřed mezi mezemi
    raise NotImplementedError(
        "Úkol: Doplňte meze pravidla x·σ "
        "(spst_lib/outliers.py, funkce sigma_fences; README, sekce 5.1).")


def iqr_fences(x: np.ndarray, k: float = 1.5, method: str = "linear") -> Fences:
    """Vrátí meze pravidla k·IQR: (Q₁ − k·IQR;  Q₃ + k·IQR), kde IQR = Q₃ − Q₁ a kvartily
    jsou ``describe.quantile`` se zvolenou konvencí (README, sekce 5.2).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
        k: násobek mezikvartilového rozpětí (obvykle 1,5), k > 0.
        method: konvence kvantilu, "linear", nebo "weibull".
    """
    _check_factor(k)
    sample = as_sample(x, 1)
    # assert  Ověřte, že low <= Q₁ a high >= Q₃
    raise NotImplementedError(
        "Úkol: Doplňte meze pravidla 1,5·IQR "
        "(spst_lib/outliers.py, funkce iqr_fences; README, sekce 5.2).")


def outside(x: np.ndarray, fences: Fences) -> np.ndarray:
    """Vrátí logické pole: ``True`` u hodnot menších než ``fences.low`` nebo větších než
    ``fences.high`` (odlehlé podle pravidla); hodnota rovná mezi odlehlá není."""
    values = np.asarray(x, dtype=float)
    return (values < fences.low) | (values > fences.high)


def grubbs_critical(n: int, alpha: float = 0.05, alternative: str = "two-sided") -> float:
    """Vrátí kritickou hodnotu Grubbsova testu pro výběr rozsahu n (README, sekce 5.3):

        G_krit = (n − 1)/√n · √( t² / (n − 2 + t²) ),

    kde t je kvantil Studentova rozdělení s n − 2 stupni volnosti (``stats.t.ppf``)
    řádu 1 − α/(2n) pro oboustranný test a 1 − α/n pro jednostranný test
    (``less``: podezřelé je minimum, ``greater``: maximum).

    Parametry:
        n: rozsah výběru, n ≥ 3.
        alpha: hladina významnosti, 0 < alpha < 1.
        alternative: two-sided | less | greater.
    """
    check_probability(alpha, "Hladina významnosti")
    check_alternative(alternative)
    if int(n) != n or n < 3:
        raise ValueError(f"Grubbsův test potřebuje celé n ≥ 3, zadáno {n!r}.")
    # assert  Ověřte, že G_krit je menší než (n − 1)/√n (největší možná hodnota G)
    # assert  Ověřte, že pro menší alpha je G_krit větší
    raise NotImplementedError(
        "Úkol: Doplňte kritickou hodnotu Grubbsova testu "
        "(spst_lib/outliers.py, funkce grubbs_critical; README, sekce 5.3).")


def grubbs_test(x: np.ndarray, alpha: float = 0.05,
                alternative: str = "two-sided") -> GrubbsResult:
    """Vrátí jeden krok Grubbsova testu hypotézy H0: výběr nemá odlehlou hodnotu
    (README, sekce 5.3). S průměrem x̄ a výběrovou směrodatnou odchylkou s:

        two-sided:  G = max |xᵢ − x̄| / s   (podezřelá je nejvzdálenější hodnota)
        greater:    G = (max xᵢ − x̄) / s   (podezřelé je maximum)
        less:       G = (x̄ − min xᵢ) / s   (podezřelé je minimum)

    ``index`` je poloha podezřelé hodnoty ve výběru (při shodě první z nich),
    ``critical`` je ``grubbs_critical(n, alpha, alternative)``. H0 se zamítá, když
    G ≥ G_krit. Test předpokládá, že výběr bez odlehlých hodnot pochází z normálního
    rozdělení.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 3, s nenulovým rozptylem.
        alpha: hladina významnosti, 0 < alpha < 1.
        alternative: two-sided | less | greater.
    """
    check_probability(alpha, "Hladina významnosti")
    check_alternative(alternative)
    sample = as_sample(x, 3)
    if np.ptp(sample) == 0:
        raise ValueError("Výběr má nulový rozptyl; Grubbsova statistika není definovaná.")
    # assert  Ověřte, že 0 <= index < n
    # assert  Ověřte, že pro two-sided je G aspoň tak velké jako pro less i greater
    raise NotImplementedError(
        "Úkol: Doplňte Grubbsovu statistiku "
        "(spst_lib/outliers.py, funkce grubbs_test; README, sekce 5.3).")


def qq_points(x: np.ndarray) -> QQPoints:
    """Vrátí body normálního Q-Q grafu (README, sekce 5.4), shodně se
    ``scipy.stats.probplot(x, dist="norm")``: seřazený výběr x₍₁₎ ≤ … ≤ x₍ₙ₎ a teoretické
    kvantily zᵢ = Φ⁻¹(mᵢ) normovaného normálního rozdělení (``stats.norm.ppf``)
    v polohách podle Fillibena:

        mₙ = 0,5^(1/n),   m₁ = 1 − mₙ,   mᵢ = (i − 0,3175)/(n + 0,365) pro i = 2, …, n − 1.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2.
    """
    sample = as_sample(x, 2)
    # assert  Ověřte, že teoretické kvantily jsou rostoucí a symetrické kolem nuly
    raise NotImplementedError(
        "Úkol: Doplňte body Q-Q grafu "
        "(spst_lib/outliers.py, funkce qq_points; README, sekce 5.4).")


def winsorize(x: np.ndarray, m: int) -> np.ndarray:
    """Vrátí winsorizovaný výběr (README, sekce 5.7): m nejmenších hodnot se nahradí
    hodnotou x₍ₘ₊₁₎ a m největších hodnotou x₍ₙ₋ₘ₎, kde x₍₁₎ ≤ … ≤ x₍ₙ₎ je seřazený výběr:

        wᵢ = min(max(xᵢ, x₍ₘ₊₁₎), x₍ₙ₋ₘ₎).

    Počet hodnot i jejich pořadí ve výběru se nemění (na rozdíl od useknutí, které m
    nejmenších a m největších hodnot vynechá); pro m = 0 je výsledek kopie x. Počet m se
    zadává přímo, ne podílem, takže nezáleží na zaokrouhlení součinu podílu a n
    (``scipy.stats.mstats.winsorize`` s podílem ``limits = m/n`` a
    ``inclusive=(False, False)`` dá týž výsledek).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
        m: počet nahrazených hodnot na každé straně, celé číslo, 0 ≤ m a 2m < n.
    """
    sample = as_sample(x, 1)
    if isinstance(m, bool) or int(m) != m or m < 0 or 2 * m >= sample.size:
        raise ValueError(f"Počet m musí být celé číslo, 0 ≤ m a 2m < n = {sample.size}, "
                         f"zadáno {m!r}.")
    m = int(m)
    # assert  Ověřte, že výsledek má stejný počet hodnot jako x
    # assert  Ověřte, že pro m = 0 je výsledek roven x
    raise NotImplementedError(
        "Úkol: Doplňte winsorizaci výběru "
        "(spst_lib/outliers.py, funkce winsorize; README, sekce 5.7).")
