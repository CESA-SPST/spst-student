"""Kritické hodnoty, p-hodnoty a vlastní tabulka kritických hodnot (spst-lib, cvičení 4).

Rozdělení se zadává jménem jako ve ``scipy.stats``: ``norm`` (normované normální),
``t`` (Studentovo, parametr ``df``) a ``chi2`` (χ², parametr ``df``). Distribuční
funkci, její doplněk a kvantily počítá ``scipy.stats`` (``distribution``, ``quantile``);
logiku směru alternativy doplňujete vy (README, sekce 5.3 a 5.4).

Ve cvičení 5 se modul rozšiřuje o rozdělení F. Do souboru ``spst_lib/tables.py``
cvičení 5 proto zkopírujte jen své funkce ``critical_value`` a ``p_value``, ne celý tento
soubor (README cvičení 5, sekce *Předpoklad: knihovna spst-lib*).
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
from scipy import stats

from .core import CriticalRegion, check_alternative, check_probability

DISTRIBUTIONS = ("norm", "t", "chi2")


def distribution(dist: str, df: float | None = None):
    """Vrátí „zmrazené“ rozdělení ``scipy.stats`` (metody ``cdf``, ``sf``, ``ppf``).

    Parametry:
        dist: norm | t | chi2.
        df: počet stupňů volnosti (u ``t`` a ``chi2`` povinný, u ``norm`` se nezadává).
    """
    if dist not in DISTRIBUTIONS:
        raise ValueError(f"Rozdělení musí být jedno z {DISTRIBUTIONS}, zadáno {dist!r}.")
    if dist == "norm":
        if df is not None:
            raise ValueError("Normované normální rozdělení nemá stupně volnosti (df=None).")
        return stats.norm()
    if df is None or not df > 0:
        raise ValueError(f"Rozdělení {dist} potřebuje kladný počet stupňů volnosti df.")
    return stats.t(df) if dist == "t" else stats.chi2(df)


def quantile(dist: str, q: float, df: float | None = None) -> float:
    """Vrátí kvantil rozdělení: hodnotu x, pro kterou P(X ≤ x) = q.

    Například ``quantile("t", 0.975, 9)`` je t_{0,975}(9) ≐ 2,262. Rozšiřující úkol R2
    (README, sekce Rozšiřující úkoly) počítá kvantil bisekcí z ``cdf``.
    """
    check_probability(q, "Pravděpodobnost kvantilu")
    return float(distribution(dist, df).ppf(q))


def critical_value(dist: str, alpha: float, alternative: str = "two-sided",
                   df: float | None = None) -> CriticalRegion:
    """Vrátí kritický obor testu na hladině α jako dvojici kritických hodnot.

    H0 se zamítá, když statistika ≤ ``low`` nebo ≥ ``high`` (README, sekce 5.3):

        two-sided:  low = kvantil α/2,   high = kvantil 1 − α/2
        greater:    low = −∞,            high = kvantil 1 − α
        less:       low = kvantil α,     high = +∞

    Pro symetrické rozdělení (``norm``, ``t``) vychází oboustranně low = −high, pro
    ``chi2`` ne.

    Parametry:
        dist: norm | t | chi2.
        alpha: hladina významnosti, 0 < alpha < 1.
        alternative: two-sided | less | greater.
        df: počet stupňů volnosti (u ``norm`` None).
    """
    check_probability(alpha, "Hladina významnosti")
    check_alternative(alternative)
    distribution(dist, df)
    # assert  Ověřte, že low < high
    # assert  Ověřte, že pravostranný test má low == -math.inf
    raise NotImplementedError(
        "Úkol: Doplňte kritické hodnoty podle směru alternativy "
        "(spst_lib/tables.py, funkce critical_value; README, sekce 5.3).")


def p_value(dist: str, statistic: float, alternative: str = "two-sided",
            df: float | None = None) -> float:
    """Vrátí p-hodnotu pozorované statistiky pro zvolený směr alternativy.

    Pravděpodobnost, že statistika při platné H0 vyjde stejně nebo více v neprospěch H0
    než pozorovaná hodnota (README, sekce 5.4). S distribuční funkcí F (``cdf``)
    a jejím doplňkem 1 − F (``sf``):

        less:       F(statistika)
        greater:    1 − F(statistika)
        two-sided:  2 · min(F(statistika), 1 − F(statistika)), nejvýše 1

    Oboustranná p-hodnota je dvojnásobek menšího z obou chvostů; pro symetrické
    rozdělení je to 2 · (1 − F(|statistika|)).

    Parametry:
        dist: norm | t | chi2.
        statistic: pozorovaná hodnota testové statistiky.
        alternative: two-sided | less | greater.
        df: počet stupňů volnosti (u ``norm`` None).
    """
    check_alternative(alternative)
    frozen = distribution(dist, df)
    # assert  Ověřte, že výsledek leží v intervalu [0, 1]
    # assert  Ověřte, že p_value pro less a greater dává v součtu 1
    raise NotImplementedError(
        "Úkol: Doplňte p-hodnotu podle směru alternativy "
        "(spst_lib/tables.py, funkce p_value; README, sekce 5.4).")


def critical_table(dist: str, alphas: Sequence[float], dfs: Sequence[float],
                   alternative: str = "two-sided") -> np.ndarray:
    """Vrátí tabulku kritických hodnot: pole tvaru (len(dfs), len(alphas), 2) s mezemi
    ``low`` a ``high`` kritického oboru z funkce ``critical_value`` pro každou dvojici
    (df, α). Tabulka tedy vzniká z vaší implementace ``critical_value``."""
    table = np.empty((len(dfs), len(alphas), 2))
    for i, df in enumerate(dfs):
        for j, alpha in enumerate(alphas):
            region = critical_value(dist, alpha, alternative, df)
            table[i, j] = (region.low, region.high)
    return table


def format_critical_table(table: np.ndarray, dist: str, alphas: Sequence[float],
                          dfs: Sequence[float], alternative: str) -> str:
    """Vrátí tabulku z ``critical_table`` jako text pro výpis (desetinná tečka).

    Buňka obsahuje konečné meze kritického oboru: ``±c`` u symetrického oboustranného
    oboru, ``a; b`` u nesymetrického, jinak jedinou konečnou mez.
    """
    def cell(low: float, high: float) -> str:
        if math.isinf(low):
            return f"{high:.3f}"
        if math.isinf(high):
            return f"{low:.3f}"
        if math.isclose(low, -high, rel_tol=1e-12):
            return f"±{high:.3f}"
        return f"{low:.3f}; {high:.3f}"

    cells = [[cell(*table[i, j]) for j in range(len(alphas))] for i in range(len(dfs))]
    width = max([len(c) for row in cells for c in row] + [9])
    lines = [f"Kritické hodnoty: {dist}, {alternative}",
             "df \\ alpha".ljust(10) + "".join(f"{a:>{width + 2}g}" for a in alphas)]
    for df, row in zip(dfs, cells):
        lines.append(f"{df:<10g}" + "".join(f"{c:>{width + 2}}" for c in row))
    return "\n".join(lines)
