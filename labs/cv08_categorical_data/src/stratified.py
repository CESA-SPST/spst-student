"""Stratifikované tabulky 2 × 2: souhrnná tabulka a Mantelův–Haenszelův odhad
společného poměru šancí (látka cvičení 8, README, sekce 5.10)."""

from __future__ import annotations

import numpy as np

from spst_lib.core import as_table


def as_strata(tables: np.ndarray) -> np.ndarray:
    """Převede stratifikované tabulky na pole tvaru (K, 2, 2) a ověří je (K ≥ 1 vrstev,
    každá vrstva je tabulka 2 × 2 nezáporných četností s nenulovým součtem)."""
    strata = np.asarray(tables, dtype=float)
    if strata.ndim != 3 or strata.shape[1:] != (2, 2) or strata.shape[0] < 1:
        raise ValueError("Stratifikované tabulky musí mít tvar (K, 2, 2), K ≥ 1.")
    for stratum in strata:
        as_table(stratum, shape=(2, 2), integer=False)
    return strata


def crude_table(tables: np.ndarray) -> np.ndarray:
    """Vrátí souhrnnou (nestratifikovanou) tabulku 2 × 2: součet tabulek všech vrstev.
    Poměr šancí z ní pomíjí vrstvy (README, sekce 5.10, Simpsonův paradox)."""
    return as_strata(tables).sum(axis=0)


def mantel_haenszel_or(tables: np.ndarray) -> float:
    """Vrátí Mantelův–Haenszelův odhad společného poměru šancí z K vrstev
    (README, sekce 5.10):

        OR_MH = Σ_k (a_k · d_k / n_k) / Σ_k (b_k · c_k / n_k),

    kde [[a_k, b_k], [c_k, d_k]] je tabulka k-té vrstvy a n_k její součet (jako
    ``statsmodels.stats.contingency_tables.StratifiedTable(tables).oddsratio_pooled``,
    kde má pole tvar (2, 2, K)).

    Parametry:
        tables: pole tvaru (K, 2, 2) s tabulkami vrstev (řádky skupiny exponovaní,
            neexponovaní; sloupce jev ano, ne), nezáporné četnosti; jmenovatel musí
            být kladný.
    """
    strata = as_strata(tables)
    if not np.any(strata[:, 0, 1] * strata[:, 1, 0] > 0):
        raise ValueError("Jmenovatel Mantelova–Haenszelova odhadu je nulový "
                         "(ve všech vrstvách b · c = 0).")
    # assert  Ověřte, že pro jedinou vrstvu vyjde poměr šancí této vrstvy
    # assert  Ověřte, že výsledek leží mezi nejmenším a největším poměrem šancí vrstev
    raise NotImplementedError(
        "Úkol: Doplňte Mantelův–Haenszelův odhad společného poměru šancí "
        "(src/stratified.py, funkce mantel_haenszel_or; README, sekce 5.10).")
