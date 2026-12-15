"""Pořadí se shodami a neparametrické (pořadové) testy (spst-lib, nový modul cvičení 7).

Úkoly: pořadí s průměrnými pořadími shod (``rankdata``), znaménkový test
(``sign_test``), Wilcoxonův test jednovýběrový a párový (``wilcoxon``), Mannův–Whitneyův
test (``mannwhitneyu``) a Kruskalův–Wallisův test (``kruskal``). Předvyplněné jsou
přesná rozdělení statistik při platné H0 (``signed_rank_pmf``, ``rank_sum_pmf``),
p-hodnota z přesného rozdělení (``exact_pvalue``), p-hodnota normální aproximace
s korekcí na spojitost (``normal_pvalue``) a součet Σ (t³ − t) přes skupiny shod
(``tie_term``).

Konvence výsledků jsou jako ve ``scipy.stats`` (README, sekce 5.8 a 5.9):

- ``wilcoxon`` odpovídá ``scipy.stats.wilcoxon(x, y, zero_method="wilcox",
  correction=True, alternative=…, method=…)``: nulové rozdíly se vynechají, statistika
  je oboustranně min(T⁺, T⁻), jednostranně T⁺;
- ``mannwhitneyu`` odpovídá ``scipy.stats.mannwhitneyu(x, y, use_continuity=True,
  alternative=…, method=…)``: statistika je U₁ prvního výběru ``x`` pro každý směr
  alternativy;
- ``method="exact"`` je přesné rozdělení (jen bez shod), ``method="asymptotic"`` normální
  aproximace s korekcí na shody a na spojitost;
- ``kruskal`` odpovídá ``scipy.stats.kruskal`` (χ² aproximace s korekcí na shody),
  ``sign_test`` ``scipy.stats.binomtest(k, n, 0.5)`` pro k kladných z n nenulových
  rozdílů.
"""

from __future__ import annotations

import numpy as np

from . import power, tables
from .core import (BinomTestResult, HypothesisResult, RankTestResult, as_sample,
                   check_alternative)

METHODS = ("exact", "asymptotic")


def rankdata(x: np.ndarray) -> np.ndarray:
    """Vrátí pořadí hodnot výběru (README, sekce 5.6; jako ``scipy.stats.rankdata``
    s výchozím ``method="average"``).

    Nejmenší hodnota má pořadí 1, největší n. Shodné hodnoty dostanou průměr pořadí,
    která by jinak obsadily: hodnoty 3, 5, 5, 8 mají pořadí 1; 2,5; 2,5; 4. Pořadí se
    vrací ve stejném pořadí jako hodnoty ve výběru (ne seřazené).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
    """
    sample = as_sample(x, 1)
    # assert  Ověřte, že součet pořadí je n(n + 1)/2
    raise NotImplementedError(
        "Úkol: Doplňte pořadí s průměrnými pořadími shod "
        "(spst_lib/nonparametric.py, funkce rankdata; README, sekce 5.6).")


def tie_term(x: np.ndarray) -> float:
    """Vrátí Σ (t³ − t) přes skupiny shodných hodnot výběru, t je velikost skupiny
    (předvyplněné). Bez shod je součet 0; hodnoty 3, 5, 5, 8 dávají 2³ − 2 = 6."""
    counts = np.unique(as_sample(x, 1), return_counts=True)[1].astype(float)
    return float(np.sum(counts**3 - counts))


def signed_rank_pmf(n: int) -> np.ndarray:
    """Vrátí přesné rozdělení Wilcoxonovy statistiky T⁺ při platné H0 bez shod
    (předvyplněné): pole P(T⁺ = t) pro t = 0, 1, …, n(n + 1)/2.

    Při platné H0 má každé z pořadí 1, …, n nezávisle s pravděpodobností 1/2 kladné
    znaménko. Počet podmnožin {1, …, n} se součtem t se počítá postupně: přidání čísla
    k ke všem dosavadním podmnožinám posune jejich součty o k."""
    if not (isinstance(n, (int, np.integer)) and n >= 1):
        raise ValueError(f"Počet nenulových rozdílů n musí být celé číslo aspoň 1, zadáno {n!r}.")
    top = n * (n + 1) // 2
    counts = np.zeros(top + 1)
    counts[0] = 1.0
    for k in range(1, n + 1):
        shifted = np.zeros_like(counts)
        shifted[k:] = counts[:top + 1 - k]
        counts = counts + shifted
    return counts / 2.0**n


def rank_sum_pmf(n1: int, n2: int) -> np.ndarray:
    """Vrátí přesné rozdělení Mannovy–Whitneyovy statistiky U při platné H0 bez shod
    (předvyplněné): pole P(U = u) pro u = 0, 1, …, n1·n2.

    U je počet dvojic (xᵢ, yⱼ) s xᵢ > yⱼ. Počty uspořádání se počítají rekurzí podle
    největší hodnoty: je-li to x, přidá U počet všech y (posun o n2), jinak nic."""
    for name, value in (("n1", n1), ("n2", n2)):
        if not (isinstance(value, (int, np.integer)) and value >= 1):
            raise ValueError(f"Rozsah {name} musí být celé číslo aspoň 1, zadáno {value!r}.")
    top = n1 * n2
    # counts[i][j] = počty uspořádání i hodnot x a j hodnot y podle U (pole délky top + 1)
    counts = [[None] * (n2 + 1) for _ in range(n1 + 1)]
    for i in range(n1 + 1):
        for j in range(n2 + 1):
            if i == 0 or j == 0:
                row = np.zeros(top + 1)
                row[0] = 1.0
            else:
                row = counts[i][j - 1].copy()
                row[j:] += counts[i - 1][j][:top + 1 - j]
            counts[i][j] = row
    result = counts[n1][n2]
    return result / result.sum()


def exact_pvalue(pmf: np.ndarray, statistic: float, alternative: str) -> float:
    """Vrátí p-hodnotu z přesného rozdělení statistiky (předvyplněné):

        less:       P(S ≤ s)
        greater:    P(S ≥ s)
        two-sided:  2 · min(P(S ≤ s), P(S ≥ s)), nejvýše 1

    kde ``pmf[i]`` = P(S = i) a s je celé číslo (pozorovaná statistika)."""
    check_alternative(alternative)
    pmf = np.asarray(pmf, dtype=float)
    value = int(round(statistic))
    if abs(statistic - value) > 1e-9 or not 0 <= value < pmf.size:
        raise ValueError(f"Statistika {statistic!r} není celé číslo z rozsahu rozdělení "
                         f"0 až {pmf.size - 1}.")
    lower = float(np.sum(pmf[:value + 1]))
    upper = float(np.sum(pmf[value:]))
    tails = {"less": lower, "greater": upper, "two-sided": min(1.0, 2.0 * min(lower, upper))}
    return tails[alternative]


def normal_pvalue(statistic: float, mean: float, variance: float, alternative: str) -> float:
    """Vrátí p-hodnotu normální aproximace s korekcí na spojitost (předvyplněné;
    konvence ``scipy.stats``):

        z = (S − E(S) − 0,5·c) / √D(S),

    kde c = 1 pro greater, c = −1 pro less a c = znaménko S − E(S) pro two-sided. Korekce
    posune statistiku o půl jednotky k E(S), p-hodnota se tím zvětší. p-hodnota je
    ``tables.p_value("norm", z, alternative)``."""
    check_alternative(alternative)
    if not variance > 0:
        raise ValueError(f"Rozptyl statistiky musí být kladný, zadáno {variance!r}.")
    signs = {"greater": 1.0, "less": -1.0}
    correction = signs.get(alternative, float(np.sign(statistic - mean)))
    z = (statistic - mean - 0.5 * correction) / np.sqrt(variance)
    return tables.p_value("norm", float(z), alternative)


def _differences(x: np.ndarray, y: np.ndarray | None) -> np.ndarray:
    """Rozdíly d = x − y párových výběrů, nebo hodnoty x jednoho výběru (y = None)."""
    sample = as_sample(x, 1)
    if y is None:
        return sample
    other = as_sample(y, 1)
    if other.size != sample.size:
        raise ValueError(f"Párové výběry musejí mít stejný rozsah, zadáno {sample.size} "
                         f"a {other.size}.")
    return sample - other


def _check_method(method: str) -> None:
    if method not in METHODS:
        raise ValueError(f"Metoda musí být jedna z {METHODS}, zadáno {method!r}.")


def sign_test(x: np.ndarray, y: np.ndarray | None = None,
              alternative: str = "two-sided") -> BinomTestResult:
    """Vrátí znaménkový test hypotézy H0: medián rozdílů d = x − y je 0 (párový test),
    nebo H0: medián x je 0 (jeden výběr, ``y = None``); README, sekce 5.7.

    Nulové rozdíly se vynechají. Při platné H0 má počet kladných rozdílů k z n nenulových
    binomické rozdělení Bi(n; 1/2), test je tedy ``power.binomtest(k, n, 0.5,
    alternative)``. Výsledek je ``BinomTestResult`` binomického testu (statistika k/n).

    Parametry:
        x: výběr (nebo první z párových výběrů) bez chybějících hodnot.
        y: druhý párový výběr stejného rozsahu, nebo None.
        alternative: two-sided | less (medián < 0) | greater (medián > 0).
    """
    check_alternative(alternative)
    d = _differences(x, y)
    if not np.any(d != 0):
        raise ValueError("Všechny rozdíly jsou nulové; znaménkový test nelze provést.")
    # assert  Ověřte, že n je počet nenulových rozdílů
    raise NotImplementedError(
        "Úkol: Doplňte znaménkový test "
        "(spst_lib/nonparametric.py, funkce sign_test; README, sekce 5.7).")


def wilcoxon(x: np.ndarray, y: np.ndarray | None = None, alternative: str = "two-sided",
             method: str = "exact") -> RankTestResult:
    """Vrátí Wilcoxonův test hypotézy H0: rozdělení rozdílů d = x − y je symetrické
    kolem 0 (párový test), nebo rozdělení x je symetrické kolem 0 (jeden výběr,
    ``y = None``); README, sekce 5.8.

    Nulové rozdíly se vynechají, n je počet nenulových rozdílů. Absolutní hodnoty |d|
    dostanou pořadí (``rankdata``), T⁺ je součet pořadí kladných rozdílů
    a T⁻ = n(n + 1)/2 − T⁺ součet pořadí záporných. p-hodnota se počítá z T⁺:

        exact:       ``exact_pvalue(signed_rank_pmf(n), T⁺, alternative)``; jen bez shod
                     v |d|, při shodách vyvolá ``ValueError``;
        asymptotic:  E(T⁺) = n(n + 1)/4,
                     D(T⁺) = n(n + 1)(2n + 1)/24 − Σ (t³ − t)/48  (``tie_term(|d|)``),
                     ``normal_pvalue(T⁺, E(T⁺), D(T⁺), alternative)``.

    Statistika výsledku je jako ve ``scipy.stats.wilcoxon``: pro two-sided
    min(T⁺, T⁻), pro less a greater T⁺.

    Parametry:
        x: výběr (nebo první z párových výběrů) bez chybějících hodnot.
        y: druhý párový výběr stejného rozsahu, nebo None.
        alternative: two-sided | less (posun pod 0) | greater (posun nad 0).
        method: exact | asymptotic.
    """
    check_alternative(alternative)
    _check_method(method)
    d = _differences(x, y)
    if not np.any(d != 0):
        raise ValueError("Všechny rozdíly jsou nulové; Wilcoxonův test nelze provést.")
    # assert  Ověřte, že T⁺ + T⁻ == n(n + 1)/2
    raise NotImplementedError(
        "Úkol: Doplňte Wilcoxonův test "
        "(spst_lib/nonparametric.py, funkce wilcoxon; README, sekce 5.8).")


def mannwhitneyu(x: np.ndarray, y: np.ndarray, alternative: str = "two-sided",
                 method: str = "exact") -> RankTestResult:
    """Vrátí Mannův–Whitneyův test hypotézy H0: oba výběry pocházejí ze stejného
    rozdělení (README, sekce 5.9; alternativa greater: hodnoty x bývají větší než y).

    Všech N = n₁ + n₂ hodnot dostane společná pořadí (``rankdata``), R₁ je součet pořadí
    výběru x a U₁ = R₁ − n₁(n₁ + 1)/2 (počet dvojic s xᵢ > yⱼ, shoda se počítá 1/2).
    p-hodnota:

        exact:       ``exact_pvalue(rank_sum_pmf(n₁, n₂), U₁, alternative)``; jen bez
                     shod, při shodách vyvolá ``ValueError``;
        asymptotic:  E(U₁) = n₁n₂/2,
                     D(U₁) = n₁n₂/12 · ((N + 1) − Σ (t³ − t) / (N(N − 1)))
                     (``tie_term`` všech N hodnot),
                     ``normal_pvalue(U₁, E(U₁), D(U₁), alternative)``.

    Statistika výsledku je U₁ (jako ``scipy.stats.mannwhitneyu``); U₂ = n₁n₂ − U₁.

    Parametry:
        x, y: nezávislé výběry bez chybějících hodnot, každý aspoň s jednou hodnotou.
        alternative: two-sided | less | greater.
        method: exact | asymptotic.
    """
    check_alternative(alternative)
    _check_method(method)
    first, second = as_sample(x, 1), as_sample(y, 1)
    pooled = np.hstack((first, second))
    if np.ptp(pooled) == 0:
        raise ValueError("Všechny hodnoty jsou shodné; Mannův–Whitneyův test nelze provést.")
    # assert  Ověřte, že U₁ leží mezi 0 a n₁·n₂
    raise NotImplementedError(
        "Úkol: Doplňte Mannův–Whitneyův test "
        "(spst_lib/nonparametric.py, funkce mannwhitneyu; README, sekce 5.9).")


def kruskal(*groups: np.ndarray) -> HypothesisResult:
    """Vrátí Kruskalův–Wallisův test hypotézy H0: všech k výběrů pochází ze stejného
    rozdělení (README, sekce 5.10; jako ``scipy.stats.kruskal``).

    Všech N hodnot dostane společná pořadí (``rankdata``), R_j je součet pořadí ve
    skupině j s rozsahem n_j:

        H = 12 / (N(N + 1)) · Σ R_j²/n_j − 3(N + 1),
        C = 1 − Σ (t³ − t) / (N³ − N)       (korekce na shody, ``tie_term``),

    statistika je H/C (bez shod C = 1). Při platné H0 má přibližně rozdělení χ²(k − 1),
    p-hodnota je ``tables.p_value("chi2", H/C, "greater", k − 1)``. Výsledek je
    ``HypothesisResult`` se statistikou H/C a df = k − 1.

    Parametry:
        groups: aspoň dvě skupiny bez chybějících hodnot, každá aspoň s jednou hodnotou.
    """
    if len(groups) < 2:
        raise ValueError("Kruskalův–Wallisův test potřebuje aspoň dvě skupiny.")
    samples = [as_sample(group, 1) for group in groups]
    pooled = np.concatenate(samples)
    if np.ptp(pooled) == 0:
        raise ValueError("Všechny hodnoty jsou shodné; Kruskalův–Wallisův test nelze "
                         "provést.")
    # assert  Ověřte, že součet R_j přes skupiny je N(N + 1)/2
    raise NotImplementedError(
        "Úkol: Doplňte Kruskalův–Wallisův test "
        "(spst_lib/nonparametric.py, funkce kruskal; README, sekce 5.10).")
