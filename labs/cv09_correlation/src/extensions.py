"""Rozšiřující úkoly cvičení 9 (nepovinné; README, sekce Rozšiřující úkoly).

Kendallovo τ_b počítané z dvojic pozorování, test hypotézy H0: ρ = ρ0 přes Fisherovu z
a Spearmanův koeficient ze součtu čtverců rozdílů pořadí. Pipeline tyto funkce nevolá;
ověřují je testy třídy ``TestExtensions`` (dokud nejsou doplněné, skončí ``xfailed``).
"""

from __future__ import annotations

import math

import numpy as np

from spst_lib import correlation, nonparametric, tables
from spst_lib.core import check_alternative


def kendall_tau(x: np.ndarray, y: np.ndarray) -> float:
    """Vrátí Kendallovo τ_b (README, sekce Rozšiřující úkoly), shodně se statistikou
    ``scipy.stats.kendalltau(x, y)``:

        τ_b = Σ_{i<j} sgn(xᵢ − xⱼ)·sgn(yᵢ − yⱼ) / √(Σ_{i<j} sgn(xᵢ − xⱼ)² · Σ_{i<j} sgn(yᵢ − yⱼ)²).

    Čitatel je počet souhlasných dvojic bodů minus počet nesouhlasných; jmenovatel opraví
    koeficient na shody (dvojice se shodou v x nebo v y se v něm nepočítají).

    Parametry:
        x, y: dvojice hodnot stejné délky n ≥ 2, žádný výběr není konstantní.
    """
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    # assert  Ověřte, že -1 <= τ_b <= 1
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Kendallovo tau_b "
        "(src/extensions.py, funkce kendall_tau; README, sekce Rozšiřující úkoly).")


def fisher_z_test(r: float, rho0: float, n: int,
                  alternative: str = "two-sided") -> tuple[float, float]:
    """Vrátí statistiku z a p-hodnotu testu H0: ρ = ρ0 přes Fisherovu transformaci
    (README, sekce Rozšiřující úkoly):

        z = (artanh(r) − artanh(ρ0)) · √(n − 3),

    při platné H0 přibližně N(0; 1); p-hodnota funkcí ``tables.p_value("norm", z,
    alternative)``. Oboustranný test na hladině α nezamítá právě ta ρ0, která leží
    v intervalu ``correlation.fisher_ci(r, n, 1 − α)``.

    Parametry:
        r: výběrový korelační koeficient, −1 < r < 1.
        rho0: hodnota z H0, −1 < ρ0 < 1.
        n: počet dvojic, n ≥ 4.
        alternative: two-sided | less | greater.
    """
    check_alternative(alternative)
    if not (-1.0 < r < 1.0 and -1.0 < rho0 < 1.0 and n >= 4):
        raise ValueError("Test vyžaduje -1 < r < 1, -1 < rho0 < 1 a n >= 4.")
    # assert  Ověřte, že pro r = ρ0 je z = 0
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte test H0: rho = rho0 přes Fisherovu z "
        "(src/extensions.py, funkce fisher_z_test; README, sekce Rozšiřující úkoly).")


def spearman_formula(x: np.ndarray, y: np.ndarray) -> float:
    """Vrátí Spearmanův koeficient ze vzorce pro výpočet na papíře (README, sekce
    Rozšiřující úkoly):

        r_S = 1 − 6 Σ dᵢ² / (n(n² − 1)),   dᵢ = pořadí xᵢ − pořadí yᵢ,

    pořadí funkcí ``nonparametric.rankdata``. Bez shod je výsledek přesně Pearsonův
    koeficient pořadí (``correlation.spearmanr``), se shodami se od něj liší.

    Parametry:
        x, y: dvojice hodnot stejné délky n ≥ 2.
    """
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    # assert  Ověřte, že pro y = x je výsledek 1
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Spearmanův koeficient ze součtu čtverců rozdílů pořadí "
        "(src/extensions.py, funkce spearman_formula; README, sekce Rozšiřující úkoly).")
