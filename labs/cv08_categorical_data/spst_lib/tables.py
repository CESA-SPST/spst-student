"""Kvantily, kritické hodnoty a p-hodnoty (spst-lib, modul cvičení 4, ve cvičení 5
rozšířený o rozdělení F).

Rozdělení se zadává jménem jako ve ``scipy.stats``: ``norm`` (normované normální),
``t`` (Studentovo, parametr ``df``), ``chi2`` (χ², parametr ``df``) a ``f``
(Fisherovo–Snedecorovo rozdělení F, parametr ``df`` je dvojice ``(df1, df2)``: stupně
volnosti čitatele a jmenovatele). Distribuční funkci, její doplněk a kvantily počítá
``scipy.stats`` (``distribution``, ``quantile``). Funkce jsou pro spojitá rozdělení;
p-hodnoty exaktních testů s diskrétním rozdělením (McNemarův, Fisherův) počítají vlastní
funkce cvičení 8.

Cvičení 8 volá ``quantile`` s rozdělením ``norm`` (intervaly poměru rizik a poměru šancí)
a ``critical_value`` a ``p_value`` s rozdělením ``chi2`` (testy dobré shody, nezávislosti
a McNemarův test). Zkopírujte do tohoto souboru své funkce ``critical_value``
a ``p_value`` (ze cvičení 4 nebo pozdějšího), nebo celý soubor ``tables.py`` ze cvičení 5
a novějšího (README, sekce *Předpoklad: knihovna spst-lib*). Soubor ze cvičení 4 rozdělení
``f`` nezná. Ostatní funkce jsou předvyplněné; funkce ``critical_table``
a ``format_critical_table`` cvičení 8 nevolá, proto v souboru nejsou.
"""

from __future__ import annotations

import math
import numbers
from functools import lru_cache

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

    H0 se zamítá, když statistika ≤ ``low`` nebo ≥ ``high`` (cvičení 4):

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
        "Úkol: Zkopírujte do spst_lib/tables.py svou funkci critical_value ze "
        "cvičení 4 (README, sekce Předpoklad: knihovna spst-lib).")


def p_value(dist: str, statistic: float, alternative: str = "two-sided",
            df: float | None = None) -> float:
    """Vrátí p-hodnotu pozorované statistiky pro zvolený směr alternativy.

    Pravděpodobnost, že statistika při platné H0 vyjde stejně nebo více v neprospěch H0
    než pozorovaná hodnota (cvičení 4). S distribuční funkcí F (``cdf``)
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
        "Úkol: Zkopírujte do spst_lib/tables.py svou funkci p_value ze "
        "cvičení 4 (README, sekce Předpoklad: knihovna spst-lib).")
