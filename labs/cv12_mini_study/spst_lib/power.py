"""Síla z-testu a rozsah výběru (spst-lib, modul cvičení 6).

Modul vzniká ve cvičení 6. Cvičení 12 z něj volá funkce ``z_sample_size`` (plán studie:
potřebný rozsah výběru) a ``z_power`` (síla při skutečném rozsahu), proto modul nese jen
je a předvyplněné pomocné funkce ``_check_design`` a ``effective_nobs``; binomický test
cvičení 12 nevolá. Zkopírujte sem své funkce ``z_power`` a ``z_sample_size`` ze
cvičení 6, případně celý svůj soubor ``spst_lib/power.py``; README, sekce *Předpoklad:
knihovna spst-lib*.

Síla a rozsah výběru se počítají z-aproximací: testová statistika má při skutečném
účinku normální rozdělení N(d·√n_ef; 1), kde d je standardizovaný účinek (Cohenovo d,
δ/σ) a n_ef efektivní rozsah výběru (``effective_nobs``). Jednovýběrový (i párový) test
je ``ratio = 0``, dvouvýběrový test s rozsahy n1 a n2 = ratio · n1 je ``ratio > 0``.
"""

from __future__ import annotations

import math

from . import tables
from .core import check_alternative, check_probability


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
    """Vrátí sílu z-testu 1 − β (README cvičení 6, sekce 5.2):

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
        "Úkol: Zkopírujte do spst_lib/power.py svou funkci z_power ze cvičení 6 "
        "(README, sekce Předpoklad: knihovna spst-lib).")


def z_sample_size(effect_size: float, power: float, alpha: float = 0.05,
                  ratio: float = 1.0, alternative: str = "two-sided") -> float:
    """Vrátí rozsah výběru n1, při kterém má z-test sílu ``power`` (README cvičení 6, sekce 5.3).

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
        "Úkol: Zkopírujte do spst_lib/power.py svou funkci z_sample_size ze cvičení 6 "
        "(README, sekce Předpoklad: knihovna spst-lib).")
