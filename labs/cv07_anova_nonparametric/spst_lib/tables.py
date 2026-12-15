"""Kritické hodnoty, p-hodnoty a vlastní tabulka kritických hodnot (spst-lib, modul
cvičení 4, ve cvičení 5 rozšířený o rozdělení F).

Rozdělení se zadává jménem jako ve ``scipy.stats``: ``norm`` (normované normální),
``t`` (Studentovo, parametr ``df``), ``chi2`` (χ², parametr ``df``) a ``f``
(Fisherovo–Snedecorovo rozdělení F, parametr ``df`` je dvojice ``(df1, df2)``: stupně
volnosti čitatele a jmenovatele). Distribuční funkci, její doplněk a kvantily počítá
``scipy.stats`` (``distribution``, ``quantile``).

Zkopírujte sem celý svůj soubor ``spst_lib/tables.py`` ze cvičení 5 (rozdělení F už zná),
nebo do tohoto souboru jen své dvě funkce ``critical_value`` a ``p_value`` ze cvičení 4
či 5; README, sekce *Předpoklad: knihovna spst-lib*. Cvičení 7 volá ``critical_value``
a ``p_value`` rozdělení F (analýza rozptylu) a χ² (Kruskalův–Wallisův test), ``p_value``
normálního rozdělení (aproximace pořadových testů) a rozdělení t (jednovýběrový t-test
v simulaci).
"""

from __future__ import annotations

import math
import numbers
from collections.abc import Sequence
from functools import lru_cache

import numpy as np
from scipy import stats

from .core import CriticalRegion, check_alternative, check_probability

DISTRIBUTIONS = ("norm", "t", "chi2", "f")


def distribution(dist: str, df: float | tuple[float, float] | None = None):
    """Vrátí „zmrazené“ rozdělení ``scipy.stats`` (metody ``cdf``, ``sf``, ``ppf``).

    Parametry:
        dist: norm | t | chi2 | f.
        df: stupně volnosti; u ``t`` a ``chi2`` kladné číslo, u ``f`` dvojice kladných
            čísel ``(df1, df2)`` (čitatel, jmenovatel), u ``norm`` se nezadává.
    """
    if dist not in DISTRIBUTIONS:
        raise ValueError(f"Rozdělení musí být jedno z {DISTRIBUTIONS}, zadáno {dist!r}.")
    if dist == "norm":
        if df is not None:
            raise ValueError("Normované normální rozdělení nemá stupně volnosti (df=None).")
        return stats.norm()
    if dist == "f":
        if not (isinstance(df, (tuple, list)) and len(df) == 2
                and all(isinstance(d, numbers.Real) and d > 0 for d in df)):
            raise ValueError("Rozdělení f potřebuje stupně volnosti jako dvojici kladných "
                             f"čísel df = (df1, df2), zadáno {df!r}.")
        return _frozen(dist, float(df[0]), float(df[1]))
    if isinstance(df, (tuple, list)) or df is None or not df > 0:
        raise ValueError(f"Rozdělení {dist} potřebuje kladný počet stupňů volnosti df, "
                         f"zadáno {df!r}.")
    return _frozen(dist, float(df))


@lru_cache(maxsize=512)
def _frozen(dist: str, *df: float):
    """Zmrazené rozdělení ``scipy.stats``; pro stejné parametry se vytvoří jen jednou
    (vytvoření trvá řádově milisekundu a kontrola knihovny ho volá stokrát)."""
    return {"t": stats.t, "chi2": stats.chi2, "f": stats.f}[dist](*df)


def quantile(dist: str, q: float, df: float | tuple[float, float] | None = None) -> float:
    """Vrátí kvantil rozdělení: hodnotu x, pro kterou P(X ≤ x) = q.

    Například ``quantile("t", 0.975, 9)`` je t_{0,975}(9) ≐ 2,262 a
    ``quantile("f", 0.975, (9, 11))`` je F_{0,975}(9, 11) ≐ 3,588.
    """
    check_probability(q, "Pravděpodobnost kvantilu")
    return float(distribution(dist, df).ppf(q))


def critical_value(dist: str, alpha: float, alternative: str = "two-sided",
                   df: float | None = None) -> CriticalRegion:
    """Vrátí kritický obor testu na hladině α jako dvojici kritických hodnot.

    H0 se zamítá, když statistika ≤ ``low`` nebo ≥ ``high``:

        two-sided:  low = kvantil α/2,   high = kvantil 1 − α/2
        greater:    low = −∞,            high = kvantil 1 − α
        less:       low = kvantil α,     high = +∞

    Pro symetrické rozdělení (``norm``, ``t``) vychází oboustranně low = −high, pro
    ``chi2`` a ``f`` ne.

    Parametry:
        dist: norm | t | chi2 | f.
        alpha: hladina významnosti, 0 < alpha < 1.
        alternative: two-sided | less | greater.
        df: stupně volnosti (u ``f`` dvojice (df1, df2), u ``norm`` None; anotace typu
            je převzatá ze cvičení 4, funkce dvojici jen předává dál).
    """
    check_probability(alpha, "Hladina významnosti")
    check_alternative(alternative)
    distribution(dist, df)
    # assert  Ověřte, že low < high
    # assert  Ověřte, že pravostranný test má low == -math.inf
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/tables.py svou funkci critical_value ze cvičení 5 "
        "(README, sekce Předpoklad: knihovna spst-lib).")


def p_value(dist: str, statistic: float, alternative: str = "two-sided",
            df: float | None = None) -> float:
    """Vrátí p-hodnotu pozorované statistiky pro zvolený směr alternativy.

    S distribuční funkcí F (``cdf``) a jejím doplňkem 1 − F (``sf``):

        less:       F(statistika)
        greater:    1 − F(statistika)
        two-sided:  2 · min(F(statistika), 1 − F(statistika)), nejvýše 1

    Parametry:
        dist: norm | t | chi2 | f.
        statistic: pozorovaná hodnota testové statistiky.
        alternative: two-sided | less | greater.
        df: stupně volnosti (u ``f`` dvojice (df1, df2), u ``norm`` None; anotace typu
            je převzatá ze cvičení 4, funkce dvojici jen předává dál).
    """
    check_alternative(alternative)
    frozen = distribution(dist, df)
    # assert  Ověřte, že výsledek leží v intervalu [0, 1]
    # assert  Ověřte, že p_value pro less a greater dává v součtu 1
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/tables.py svou funkci p_value ze cvičení 5 "
        "(README, sekce Předpoklad: knihovna spst-lib).")


def critical_table(dist: str, alphas: Sequence[float],
                   dfs: Sequence[float | tuple[float, float]],
                   alternative: str = "two-sided") -> np.ndarray:
    """Vrátí tabulku kritických hodnot: pole tvaru (len(dfs), len(alphas), 2) s mezemi
    ``low`` a ``high`` kritického oboru z funkce ``critical_value`` pro každou dvojici
    (df, α). U rozdělení ``f`` je každá položka ``dfs`` dvojice (df1, df2). Tabulka tedy
    vzniká z vaší implementace ``critical_value``."""
    table = np.empty((len(dfs), len(alphas), 2))
    for i, df in enumerate(dfs):
        for j, alpha in enumerate(alphas):
            region = critical_value(dist, alpha, alternative, df)
            table[i, j] = (region.low, region.high)
    return table


def format_critical_table(table: np.ndarray, dist: str, alphas: Sequence[float],
                          dfs: Sequence[float | tuple[float, float]],
                          alternative: str) -> str:
    """Vrátí tabulku z ``critical_table`` jako text pro výpis (desetinná tečka).

    Buňka obsahuje konečné meze kritického oboru: ``±c`` u symetrického oboustranného
    oboru, ``a; b`` u nesymetrického, jinak jedinou konečnou mez. Řádek rozdělení ``f``
    má popisek ``df1, df2``.
    """
    def cell(low: float, high: float) -> str:
        if math.isinf(low):
            return f"{high:.3f}"
        if math.isinf(high):
            return f"{low:.3f}"
        if math.isclose(low, -high, rel_tol=1e-12):
            return f"±{high:.3f}"
        return f"{low:.3f}; {high:.3f}"

    def label(df: float | tuple[float, float]) -> str:
        if isinstance(df, (tuple, list)):
            return ", ".join(f"{d:g}" for d in df)
        return f"{df:g}"

    cells = [[cell(*table[i, j]) for j in range(len(alphas))] for i in range(len(dfs))]
    width = max([len(c) for row in cells for c in row] + [9])
    head = "df1, df2 \\ alpha" if dist == "f" else "df \\ alpha"
    # První sloupec: u t, chi2 a norm 10 znaků jako ve cvičení 4 (stejný výpis), u f podle
    # nejdelšího popisku.
    first = max([len(label(df)) for df in dfs] + [len(head)]) + 2 if dist == "f" else 10
    lines = [f"Kritické hodnoty: {dist}, {alternative}",
             head.ljust(first) + "".join(f"{a:>{width + 2}g}" for a in alphas)]
    for df, row in zip(dfs, cells):
        lines.append(label(df).ljust(first) + "".join(f"{c:>{width + 2}}" for c in row))
    return "\n".join(lines)
