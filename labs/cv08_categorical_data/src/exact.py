"""Fisherův exaktní test tabulky 2 × 2 (látka cvičení 8, README, sekce 5.5).

Fisherův test není ve vlastní knihovně ``spst_lib`` (modul ``categorical`` obsahuje jen
vzorce, které se přenášejí do dalších cvičení); je látkou tohoto cvičení.
Pravděpodobnosti tabulek počítá hypergeometrické rozdělení z kombinačních čísel
(``math.comb``), hotový test ze ``scipy`` se nepoužívá (slouží jen ke kontrole v testech).
"""

from __future__ import annotations

import math

import numpy as np

from spst_lib.core import as_table


def table_probability(table: np.ndarray) -> float:
    """Vrátí pravděpodobnost tabulky 2 × 2 [[a, b], [c, d]] při pevných součtech řádků
    a sloupců a platné nezávislosti (hypergeometrické rozdělení, README, sekce 5.5):

        P = C(a + b, a) · C(c + d, c) / C(n, a + c),

    kde C(n, k) je kombinační číslo a n = a + b + c + d. Ekvivalentně
    P = (a + b)! (c + d)! (a + c)! (b + d)! / (n! a! b! c! d!).

    Parametry:
        table: tabulka 2 × 2, nezáporná celá čísla, nenulový součet.
    """
    counts = as_table(table, shape=(2, 2)).astype(int)
    # assert  Ověřte, že výsledek leží v intervalu (0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte pravděpodobnost tabulky z hypergeometrického rozdělení "
        "(src/exact.py, funkce table_probability; README, sekce 5.5).")


def fisher_exact(table: np.ndarray) -> float:
    """Vrátí oboustrannou p-hodnotu Fisherova exaktního testu nezávislosti v tabulce 2 × 2
    (README, sekce 5.5).

    Postup: projdou se všechny tabulky se stejnými součty řádků a sloupců jako pozorovaná
    (levá horní buňka a od max(0, r1 − c2) do min(r1, c1), ostatní buňky dopočítá
    z okrajů), u každé se spočítá pravděpodobnost (``table_probability``) a sečtou se
    pravděpodobnosti tabulek, které nejsou pravděpodobnější než pozorovaná:
    P_k ≤ P_pozorovaná · (1 + 1e-7). Relativní tolerance pohlcuje zaokrouhlovací chybu
    u stejně pravděpodobných tabulek (konvence ``scipy.stats.binomtest``). Výsledek je
    nejvýše 1 a odpovídá ``scipy.stats.fisher_exact(table).pvalue``.

    Parametry:
        table: tabulka 2 × 2, nezáporná celá čísla, žádný řádek ani sloupec se samými
            nulami.
    """
    counts = as_table(table, shape=(2, 2), positive_margins=True).astype(int)
    # assert  Ověřte, že součet pravděpodobností všech tabulek se stejnými okraji je 1
    # assert  Ověřte, že p-hodnota není menší než pravděpodobnost pozorované tabulky
    raise NotImplementedError(
        "Úkol: Doplňte Fisherův exaktní test "
        "(src/exact.py, funkce fisher_exact; README, sekce 5.5).")
