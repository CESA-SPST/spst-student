"""Opakovaný Grubbsův test (látka cvičení 2, README, sekce 5.3; předvyplněné).

Funkce knihovny ``lib.outliers.grubbs_test`` počítá jeden krok testu. Zde se krok
opakuje: dokud test zamítá H0, podezřelá hodnota se vyřadí a test se provede znovu na
zbytku výběru. Opakování má dvě slabiny, které README popisuje: hladina α platí pro
jeden krok, ne pro celý postup, a dvě blízké odlehlé hodnoty se mohou navzájem maskovat.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class GrubbsStep:
    """Jeden krok opakovaného Grubbsova testu."""

    n: int                      # rozsah výběru v tomto kroku
    value: float                # podezřelá hodnota
    statistic: float            # G
    critical: float             # G_krit
    rejected: bool              # G >= G_krit: hodnota se vyřadí


def iterative_grubbs(x: np.ndarray, alpha: float, alternative: str, max_steps: int,
                     lib) -> list[GrubbsStep]:
    """Opakuje Grubbsův test ``lib.outliers.grubbs_test``, dokud zamítá H0, nejvýš
    ``max_steps``krát a jen dokud zbývají aspoň tři hodnoty. Vrátí provedené kroky;
    poslední krok nezamítá, pokud se postup nezastavil limitem."""
    remaining = np.asarray(x, dtype=float)
    steps: list[GrubbsStep] = []
    while len(steps) < max_steps and remaining.size >= 3:
        result = lib.outliers.grubbs_test(remaining, alpha, alternative)
        rejected = result.statistic >= result.critical
        steps.append(GrubbsStep(remaining.size, float(remaining[result.index]),
                                result.statistic, result.critical, rejected))
        if not rejected:
            break
        remaining = np.delete(remaining, result.index)
    return steps
