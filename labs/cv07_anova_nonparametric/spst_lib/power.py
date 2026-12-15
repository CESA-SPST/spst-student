"""Binomický test (spst-lib, modul cvičení 6).

Modul vzniká ve cvičení 6. Cvičení 7 z něj volá jen binomický test ``binomtest``
(znaménkový test, ``spst_lib/nonparametric.py``), proto nese jen jeho a pomocné funkce
``binom_pmf`` a ``_check_binomial`` (předvyplněné). Zkopírujte sem svou funkci
``binomtest`` ze cvičení 6, případně celý svůj soubor ``spst_lib/power.py``; README,
sekce *Předpoklad: knihovna spst-lib*.

Binomický test má diskrétní rozdělení, proto nepoužívá ``tables.p_value`` (ta je jen
pro spojitá rozdělení): p-hodnota se sčítá z pravděpodobností ``binom_pmf`` s konvencí
``scipy.stats.binomtest``.
"""

from __future__ import annotations

import numbers

import numpy as np
from scipy import stats

from .core import BinomTestResult, check_alternative, check_probability

# Relativní tolerance, se kterou se pravděpodobnosti považují za stejné (oboustranný
# binomický test); stejná hodnota jako ve scipy.stats.binomtest.
RELATIVE_TOLERANCE = 1 + 1e-7


def binom_pmf(n: int, p: float) -> np.ndarray:
    """Vrátí pravděpodobnosti P(X = 0), …, P(X = n) binomického rozdělení Bi(n; p)
    (``scipy.stats.binom.pmf``; ``tables`` zná jen spojitá rozdělení).

        P(X = k) = C(n, k) · pᵏ · (1 − p)ⁿ⁻ᵏ
    """
    return stats.binom.pmf(np.arange(n + 1), n, p)


def _check_binomial(k: int, n: int, p: float) -> None:
    """Ověří vstupy binomického testu; jinak vyvolá ``ValueError``."""
    for name, value in (("k", k), ("n", n)):
        if not isinstance(value, numbers.Integral) or isinstance(value, bool):
            raise ValueError(f"Počet {name} musí být celé číslo, zadáno {value!r}.")
    if not 0 <= k <= n or n < 1:
        raise ValueError(f"Musí platit 0 ≤ k ≤ n a n ≥ 1, zadáno k = {k}, n = {n}.")
    check_probability(p, "Pravděpodobnost úspěchu p")


def binomtest(k: int, n: int, p: float = 0.5,
              alternative: str = "two-sided") -> BinomTestResult:
    """Vrátí binomický test hypotézy H0: π = p pro k úspěchů z n pokusů (cvičení 6;
    konvence ``scipy.stats.binomtest``). Ve cvičení 7 ho volá znaménkový test
    (``spst_lib/nonparametric.py``, funkce ``sign_test``).

    Pravděpodobnosti P(X = i) při platné H0 dává ``binom_pmf(n, p)``. p-hodnota:

        less:       P(X ≤ k)
        greater:    P(X ≥ k)
        two-sided:  součet P(X = i) přes všechna i, pro která
                    P(X = i) ≤ P(X = k) · RELATIVE_TOLERANCE,

    nejvýše 1. Oboustranná p-hodnota tedy sčítá všechny výsledky nejvýše tak
    pravděpodobné jako pozorovaný (tolerance pokryje zaokrouhlení u stejně
    pravděpodobných výsledků); u p ≠ 0,5 to není dvojnásobek menšího chvostu.
    Statistika je podíl úspěchů k/n.

    Parametry:
        k: počet úspěchů, celé číslo 0 ≤ k ≤ n.
        n: počet pokusů, celé číslo n ≥ 1.
        p: pravděpodobnost úspěchu z H0, 0 < p < 1.
        alternative: two-sided (π ≠ p) | less (π < p) | greater (π > p).
    """
    check_alternative(alternative)
    _check_binomial(k, n, p)
    # assert  Ověřte, že p-hodnota leží v intervalu (0, 1]
    # assert  Ověřte, že pro k = n·p vychází oboustranná p-hodnota ≈ 1 (math.isclose)
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/power.py svou funkci binomtest ze cvičení 6 "
        "(README, sekce Předpoklad: knihovna spst-lib).")
