"""Kategoriální data: očekávané četnosti, χ² testy, McNemarův test, poměr rizik, poměr
šancí a Cramérovo V (spst-lib, modul cvičení 8).

Kontingenční tabulka je dvourozměrné pole četností: řádky jsou kategorie jedné
proměnné, sloupce kategorie druhé. Tabulka 2 × 2 pro poměr rizik a poměr šancí má
v řádcích skupiny (exponovaní, neexponovaní) a v prvním sloupci výskyt jevu, ve druhém
jeho absenci (jako ``statsmodels.stats.contingency_tables.Table2x2``):

    [[a, b],        a = exponovaní s jevem,     b = exponovaní bez jevu
     [c, d]]        c = neexponovaní s jevem,   d = neexponovaní bez jevu

χ² testy berou p-hodnotu a kvantily z modulu ``tables``; exaktní McNemarův test sčítá
binomické pravděpodobnosti (``math.comb``). Hotové testy ze ``scipy`` a ``statsmodels``
se zde nepoužívají.
"""

from __future__ import annotations

import math

import numpy as np

from . import tables
from .core import HypothesisResult, RatioEstimate, as_counts, as_table, check_probability


def expected_frequencies(table: np.ndarray) -> np.ndarray:
    """Vrátí tabulku očekávaných četností při nezávislosti řádků a sloupců
    (README, sekce 5.1):

        e_ij = r_i · c_j / n,

    kde r_i je součet i-tého řádku, c_j součet j-tého sloupce a n součet celé tabulky
    (jako ``scipy.stats.contingency.expected_freq``).

    Parametry:
        table: kontingenční tabulka četností r × c (r, c ≥ 2), nezáporná celá čísla,
            žádný řádek ani sloupec se samými nulami.
    """
    observed = as_table(table, positive_margins=True)
    # assert  Ověřte, že součty řádků očekávaných četností jsou rovné součtům řádků tabulky
    # assert  Ověřte, že výsledek má stejný tvar jako tabulka
    raise NotImplementedError(
        "Úkol: Doplňte očekávané četnosti při nezávislosti "
        "(spst_lib/categorical.py, funkce expected_frequencies; README, sekce 5.1).")


def chi2_gof(observed: np.ndarray, expected: np.ndarray | None = None,
             ddof: int = 0) -> HypothesisResult:
    """Vrátí χ² test dobré shody pozorovaných četností s očekávanými (README, sekce 5.2):

        χ² = Σ (O_i − E_i)² / E_i,   df = k − 1 − ddof,

    kde k je počet kategorií. Bez ``expected`` jsou všechny kategorie stejně
    pravděpodobné (E_i = n / k). p-hodnota je pravý chvost rozdělení χ² s df stupni
    volnosti (``tables.p_value``, ``alternative="greater"``). Signatura a výsledek jako
    ``scipy.stats.chisquare(f_obs, f_exp, ddof)``.

    Parametry:
        observed: pozorované četnosti k ≥ 2 kategorií (nezáporná celá čísla).
        expected: očekávané četnosti při H0 (kladná čísla se stejným součtem jako
            ``observed``, relativní tolerance 1e-8 jako ve ``scipy``), nebo None.
        ddof: počet parametrů odhadnutých z dat (snižuje df), 0 ≤ ddof ≤ k − 2.
    """
    counts = as_counts(observed)
    k, n = counts.size, counts.sum()
    if expected is None:
        expected_counts = np.full(k, n / k)
    else:
        expected_counts = np.asarray(expected, dtype=float)
        if expected_counts.shape != counts.shape or not np.all(expected_counts > 0):
            raise ValueError("Očekávané četnosti musí být kladná čísla, jedno pro každou "
                             "kategorii.")
        if not math.isclose(expected_counts.sum(), n, rel_tol=1e-8):
            raise ValueError(f"Součet očekávaných četností ({expected_counts.sum():g}) "
                             f"se musí rovnat součtu pozorovaných ({n:g}).")
    if not 0 <= ddof <= k - 2:
        raise ValueError(f"ddof musí ležet mezi 0 a k − 2 = {k - 2}, zadáno {ddof}.")
    # assert  Ověřte, že df == k - 1 - ddof
    # assert  Ověřte, že pro observed rovné expected vyjde statistika 0 a p-hodnota 1
    raise NotImplementedError(
        "Úkol: Doplňte χ² test dobré shody "
        "(spst_lib/categorical.py, funkce chi2_gof; README, sekce 5.2).")


def chi2_independence(table: np.ndarray, correction: bool = True) -> HypothesisResult:
    """Vrátí χ² test nezávislosti řádků a sloupců kontingenční tabulky r × c
    (README, sekce 5.3):

        χ² = Σ_ij (O_ij − E_ij)² / E_ij,   df = (r − 1)(c − 1),

    kde E_ij jsou očekávané četnosti (``expected_frequencies``). Při ``correction=True``
    a df = 1 (tabulka 2 × 2) se použije Yatesova korekce na spojitost: každé |O − E| se
    zmenší o 0,5, nejvýše však na nulu,

        χ² = Σ_ij max(|O_ij − E_ij| − 0,5; 0)² / E_ij.

    Při df > 1 korekce nic nemění. p-hodnota je pravý chvost rozdělení χ²
    (``tables.p_value``). Výsledek jako ``scipy.stats.chi2_contingency`` se stejnou
    hodnotou ``correction`` (výchozí True jako ve ``scipy``).

    Parametry:
        table: kontingenční tabulka četností r × c (r, c ≥ 2), nezáporná celá čísla,
            žádný řádek ani sloupec se samými nulami.
        correction: použít u tabulky 2 × 2 Yatesovu korekci.
    """
    observed = as_table(table, positive_margins=True)
    # assert  Ověřte, že df == (r - 1) * (c - 1)
    # assert  Ověřte, že statistika s korekcí není větší než bez korekce
    raise NotImplementedError(
        "Úkol: Doplňte χ² test nezávislosti "
        "(spst_lib/categorical.py, funkce chi2_independence; README, sekce 5.3).")


def cramers_v(table: np.ndarray) -> float:
    """Vrátí Cramérovo V, míru síly asociace dvou kategoriálních proměnných
    (README, sekce 5.9):

        V = √( χ² / (n · (min(r, c) − 1)) ),

    kde χ² je statistika testu nezávislosti bez Yatesovy korekce
    (``chi2_independence(table, correction=False)``) a n součet tabulky. V leží
    v intervalu [0, 1] (jako ``scipy.stats.contingency.association(table, "cramer")``).

    Parametry:
        table: kontingenční tabulka četností r × c (r, c ≥ 2), nezáporná celá čísla,
            žádný řádek ani sloupec se samými nulami.
    """
    observed = as_table(table, positive_margins=True)
    # assert  Ověřte, že výsledek leží v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte Cramérovo V "
        "(spst_lib/categorical.py, funkce cramers_v; README, sekce 5.9).")


def mcnemar(table: np.ndarray, exact: bool = True, correction: bool = True) -> HypothesisResult:
    """Vrátí McNemarův test shody podílů ve dvou párových měřeních (README, sekce 5.7).

    Tabulka 2 × 2 párů: řádky = výsledek prvního měření (ano, ne), sloupce = výsledek
    druhého měření (ano, ne). Test používá jen nesouhlasné páry b = table[0, 1]
    a c = table[1, 0]; při H0 má b binomické rozdělení Bi(b + c; 0,5).

        exact=True:   statistika = min(b, c); p-hodnota = součet binomických
                      pravděpodobností C(m, j)/2^m (m = b + c) všech výsledků j, které
                      nejsou pravděpodobnější než pozorovaný (s relativní tolerancí
                      1 + 1e-7, jako ``scipy.stats.binomtest``), nejvýše 1; df = nan.
        exact=False:  χ² = (|b − c| − 1)² / (b + c) s korekcí na spojitost
                      (``correction=True``), jinak χ² = (b − c)² / (b + c); df = 1,
                      p-hodnota je pravý chvost χ²(1) (``tables.p_value``). Vzorec
                      s korekcí se použije doslova i pro b = c (jako ve ``statsmodels``).

    Výsledek jako ``statsmodels.stats.contingency_tables.mcnemar(table, exact,
    correction)`` (atributy ``statistic``, ``pvalue``; výchozí hodnoty stejné).

    Parametry:
        table: tabulka 2 × 2 počtů párů, nezáporná celá čísla, b + c ≥ 1.
        exact: exaktní binomický test (True), nebo χ² aproximace (False).
        correction: korekce na spojitost u χ² aproximace.
    """
    pairs = as_table(table, shape=(2, 2))
    if pairs[0, 1] + pairs[1, 0] == 0:
        raise ValueError("McNemarův test potřebuje aspoň jeden nesouhlasný pár "
                         "(b + c ≥ 1).")
    # assert  Ověřte, že p-hodnota leží v intervalu [0, 1]
    # assert  Ověřte, že pro b == c vyjde p-hodnota 1 (exaktní test)
    raise NotImplementedError(
        "Úkol: Doplňte McNemarův test "
        "(spst_lib/categorical.py, funkce mcnemar; README, sekce 5.7).")


def relative_risk(table: np.ndarray, confidence_level: float = 0.95) -> RatioEstimate:
    """Vrátí poměr rizik (relativní riziko) s oboustranným intervalem spolehlivosti
    z logaritmické transformace (README, sekce 5.8):

        RR = (a / (a + b)) / (c / (c + d)),
        SE(ln RR) = √(1/a − 1/(a + b) + 1/c − 1/(c + d)),
        IS: exp(ln RR ± z_{1−α/2} · SE),

    kde z_{1−α/2} je kvantil normovaného normálního rozdělení (``tables.quantile``).
    Výsledek jako ``scipy.stats.contingency.relative_risk(a, a + b, c, c + d)``
    a ``Table2x2.riskratio_confint``.

    Parametry:
        table: tabulka 2 × 2 (řádky skupiny exponovaní, neexponovaní; sloupce jev ano,
            ne), nezáporné četnosti, a ≥ 1 i c ≥ 1 (jinak RR nebo jeho logaritmus není
            definován); necelé četnosti (po korekci +0,5) jsou povolené.
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
    """
    check_probability(confidence_level, "Spolehlivost")
    counts = as_table(table, shape=(2, 2), integer=False)
    if counts[0, 0] == 0 or counts[1, 0] == 0:
        raise ValueError("Poměr rizik potřebuje kladné počty jevů v obou skupinách "
                         "(a > 0, c > 0); u nulové buňky použijte korekci +0,5.")
    # assert  Ověřte, že interval obsahuje odhad
    # assert  Ověřte, že po prohození skupin (řádků) vyjde převrácená hodnota odhadu
    raise NotImplementedError(
        "Úkol: Doplňte poměr rizik s intervalem spolehlivosti "
        "(spst_lib/categorical.py, funkce relative_risk; README, sekce 5.8).")


def odds_ratio(table: np.ndarray, confidence_level: float = 0.95) -> RatioEstimate:
    """Vrátí poměr šancí s oboustranným intervalem spolehlivosti z logaritmické
    transformace (Woolfův interval, README, sekce 5.8):

        OR = (a · d) / (b · c),
        SE(ln OR) = √(1/a + 1/b + 1/c + 1/d),
        IS: exp(ln OR ± z_{1−α/2} · SE),

    kde z_{1−α/2} je kvantil normovaného normálního rozdělení (``tables.quantile``).
    Výsledek jako ``scipy.stats.contingency.odds_ratio(table, kind="sample")``
    a ``Table2x2.oddsratio_confint``.

    Parametry:
        table: tabulka 2 × 2 (řádky skupiny exponovaní, neexponovaní; sloupce jev ano,
            ne), kladné četnosti (u nulové buňky se předem přičte 0,5 ke všem buňkám).
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
    """
    check_probability(confidence_level, "Spolehlivost")
    counts = as_table(table, shape=(2, 2), integer=False)
    if np.any(counts == 0):
        raise ValueError("Poměr šancí potřebuje kladné četnosti ve všech buňkách; "
                         "u nulové buňky použijte korekci +0,5.")
    # assert  Ověřte, že interval obsahuje odhad
    # assert  Ověřte, že po prohození sloupců vyjde převrácená hodnota odhadu
    raise NotImplementedError(
        "Úkol: Doplňte poměr šancí s intervalem spolehlivosti "
        "(spst_lib/categorical.py, funkce odds_ratio; README, sekce 5.8).")
