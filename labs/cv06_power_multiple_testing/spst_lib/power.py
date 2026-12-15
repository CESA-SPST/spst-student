"""Síla testu, rozsah výběru a binomický test (spst-lib, nový modul cvičení 6).

Síla z-testu a rozsah výběru se počítají z-aproximací: testová statistika má při
skutečném účinku normální rozdělení N(d·√n_ef; 1), kde d je standardizovaný účinek
(Cohenovo d, δ/σ) a n_ef efektivní rozsah výběru (``effective_nobs``). Jména
parametrů a výsledky odpovídají ``statsmodels.stats.power.NormalIndPower``
(``effect_size``, ``nobs1``, ``alpha``, ``ratio``), směr alternativy má konvenci
``scipy.stats`` (two-sided | less | greater; ve statsmodels larger | smaller).
Jednovýběrový test je ``ratio = 0`` (jako ``NormalIndPower`` s ``ratio=0``),
dvouvýběrový test s rozsahy n1 a n2 = ratio · n1 je ``ratio > 0``.

Binomický test má diskrétní rozdělení, proto nepoužívá ``tables.p_value`` (ta je jen
pro spojitá rozdělení): p-hodnota se sčítá z pravděpodobností ``binom_pmf`` s konvencí
``scipy.stats.binomtest``.
"""

from __future__ import annotations

import math
import numbers

import numpy as np
from scipy import stats

from . import tables
from .core import BinomTestResult, check_alternative, check_probability

# Relativní tolerance, se kterou se pravděpodobnosti považují za stejné (oboustranný
# binomický test); stejná hodnota jako ve scipy.stats.binomtest.
RELATIVE_TOLERANCE = 1 + 1e-7


def _check_design(nobs1: float, ratio: float) -> None:
    """Ověří rozsah výběru a poměr rozsahů; jinak vyvolá ``ValueError``."""
    if not (math.isfinite(nobs1) and nobs1 > 0):
        raise ValueError(f"Rozsah výběru nobs1 musí být kladné číslo, zadáno {nobs1!r}.")
    if not (math.isfinite(ratio) and ratio >= 0):
        raise ValueError(f"Poměr rozsahů ratio musí být nezáporné číslo, zadáno {ratio!r}.")


def effective_nobs(nobs1: float, ratio: float) -> float:
    """Vrátí efektivní rozsah výběru n_ef, se kterým se počítá posun statistiky d·√n_ef.

    Jednovýběrový test (``ratio = 0``): n_ef = n1. Dvouvýběrový test s rozsahy n1
    a n2 = ratio · n1: n_ef = 1 / (1/n1 + 1/n2) = n1 · ratio / (1 + ratio); pro dva
    stejně velké výběry (``ratio = 1``) je n_ef = n1/2.
    """
    _check_design(nobs1, ratio)
    if ratio == 0:
        return float(nobs1)
    return float(nobs1 * ratio / (1.0 + ratio))


def z_power(effect_size: float, nobs1: float, alpha: float = 0.05, ratio: float = 1.0,
            alternative: str = "two-sided") -> float:
    """Vrátí sílu z-testu 1 − β (README, sekce 5.2):

        síla = P(Z ≥ high − d·√n_ef) + P(Z ≤ low − d·√n_ef),   Z ~ N(0; 1),

    kde (low, high) je kritický obor ``tables.critical_value("norm", alpha,
    alternative)``. Oboustranný test tedy sčítá oba chvosty; pravostranný má
    low = −∞, levostranný high = +∞. Při d = 0 vyjde síla rovna α.

    Parametry:
        effect_size: standardizovaný účinek d = δ/σ (kladný: skutečná hodnota je větší
            než hodnota z H0).
        nobs1: rozsah (prvního) výběru, kladné číslo.
        alpha: hladina významnosti, 0 < alpha < 1.
        ratio: 0 pro jednovýběrový test, jinak n2/n1 (``effective_nobs``).
        alternative: two-sided | less | greater.
    """
    check_probability(alpha, "Hladina významnosti")
    check_alternative(alternative)
    if not math.isfinite(effect_size):
        raise ValueError(f"Účinek effect_size musí být konečné číslo, zadáno {effect_size!r}.")
    n_ef = effective_nobs(nobs1, ratio)
    # assert  Ověřte, že síla leží v intervalu [0, 1]
    # assert  Ověřte, že při effect_size = 0 vyjde síla rovna alpha
    raise NotImplementedError(
        "Úkol: Doplňte sílu z-testu "
        "(spst_lib/power.py, funkce z_power; README, sekce 5.2).")


def z_sample_size(effect_size: float, power: float, alpha: float = 0.05,
                  ratio: float = 1.0, alternative: str = "two-sided") -> float:
    """Vrátí rozsah výběru n1, při kterém má z-test sílu ``power`` (README, sekce 5.3).

    Výsledek je reálné číslo (jako ``statsmodels.stats.power.zt_ind_solve_power``);
    potřebný počet měření je nejbližší vyšší celé číslo. Jednostranný test:

        d·√n_ef = z_{1−α} + z_{síla},   tedy   n_ef = ((z_{1−α} + z_{síla}) / |d|)²,

    kvantily ``tables.quantile("norm", …)``. Oboustranný test má místo z_{1−α} kvantil
    z_{1−α/2} a sílu zvyšuje i druhý chvost P(Z ≤ −z_{1−α/2} − d·√n_ef): jeho
    pravděpodobnost odečtěte od požadované síly, spočítejte n znovu a opakujte, dokud se
    druhý chvost nemění (stačí několik kroků; začněte s nulovým druhým chvostem).
    Nakonec převeďte n_ef na n1 (``ratio = 0``: n1 = n_ef, jinak
    n1 = n_ef · (1 + ratio) / ratio).

    Parametry:
        effect_size: standardizovaný účinek d = δ/σ, nenulový; u greater kladný,
            u less záporný.
        power: požadovaná síla, alpha < power < 1.
        alpha: hladina významnosti, 0 < alpha < 1.
        ratio: 0 pro jednovýběrový test, jinak n2/n1.
        alternative: two-sided | less | greater.
    """
    check_probability(alpha, "Hladina významnosti")
    check_probability(power, "Síla")
    check_alternative(alternative)
    _check_design(1.0, ratio)
    if not (math.isfinite(effect_size) and effect_size != 0):
        raise ValueError(f"Účinek effect_size musí být nenulové číslo, zadáno {effect_size!r}.")
    if (alternative == "greater" and effect_size < 0) or (alternative == "less"
                                                          and effect_size > 0):
        raise ValueError(f"Účinek {effect_size!r} má opačný směr než alternativa "
                         f"{alternative!r}; síla by nepřekročila alpha.")
    if not power > alpha:
        raise ValueError(f"Síla musí být větší než hladina významnosti, zadáno "
                         f"power = {power!r}, alpha = {alpha!r}.")
    # assert  Ověřte, že z_power(effect_size, výsledek, alpha, ratio, alternative) == power
    raise NotImplementedError(
        "Úkol: Doplňte rozsah výběru pro danou sílu "
        "(spst_lib/power.py, funkce z_sample_size; README, sekce 5.3).")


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
    """Vrátí binomický test hypotézy H0: π = p pro k úspěchů z n pokusů (README,
    sekce 5.5; konvence ``scipy.stats.binomtest``).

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
        "Úkol: Doplňte binomický test "
        "(spst_lib/power.py, funkce binomtest; README, sekce 5.5).")
