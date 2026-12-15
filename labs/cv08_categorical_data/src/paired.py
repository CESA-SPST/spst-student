"""Tabulka párových dat pro McNemarův test (látka cvičení 8, README, sekce 5.7).

Párová data: každá osoba má dva výsledky (zásah dominantní a nedominantní rukou). Do
tabulky 2 × 2 se zapisují osoby (páry), ne jednotlivé hody.
"""

from __future__ import annotations

import numpy as np


def paired_table(first: np.ndarray, second: np.ndarray) -> np.ndarray:
    """Vrátí tabulku 2 × 2 počtů párů ze dvou párových binárních výsledků
    (README, sekce 5.7):

        [[oba úspěch,             úspěch jen v prvním],
         [úspěch jen ve druhém,   oba neúspěch]]

    Řádky jsou výsledek prvního měření (1, 0), sloupce výsledek druhého měření (1, 0);
    součet tabulky je počet párů n, ne počet pokusů 2n. Mimo diagonálu jsou nesouhlasné
    páry b (úspěch jen v prvním) a c (úspěch jen ve druhém).

    Parametry:
        first: výsledky prvního měření, pole 0 a 1 (1 = úspěch, zásah), délka n ≥ 1.
        second: výsledky druhého měření téže osoby, pole 0 a 1 stejné délky.
    """
    first = np.asarray(first)
    second = np.asarray(second)
    if first.ndim != 1 or first.shape != second.shape or first.size == 0:
        raise ValueError("Párové výsledky musí být dvě neprázdná jednorozměrná pole "
                         "stejné délky.")
    if not (np.isin(first, (0, 1)).all() and np.isin(second, (0, 1)).all()):
        raise ValueError("Párové výsledky smějí obsahovat jen 0 a 1.")
    # assert  Ověřte, že součet tabulky je roven počtu párů n
    # assert  Ověřte, že součet prvního řádku je počet úspěchů v prvním měření
    raise NotImplementedError(
        "Úkol: Doplňte tabulku párových výsledků "
        "(src/paired.py, funkce paired_table; README, sekce 5.7).")
