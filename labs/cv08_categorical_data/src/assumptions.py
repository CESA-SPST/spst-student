"""Předpoklad χ² testů: očekávané četnosti (předvyplněné, README, sekce 5.4)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ExpectedCheck:
    """Souhrn očekávaných četností pro posouzení předpokladu χ² testu."""

    minimum: float              # nejmenší očekávaná četnost
    below: int                  # počet buněk s očekávanou četností pod prahem
    cells: int                  # počet buněk
    threshold: float            # práh (diagnostics.min_expected)

    @property
    def satisfied(self) -> bool:
        """Předpoklad splněn: žádná očekávaná četnost pod prahem."""
        return self.below == 0


def check_expected(expected: np.ndarray, threshold: float) -> ExpectedCheck:
    """Vrátí souhrn očekávaných četností (tabulka i jednorozměrné pole) pro práh
    ``threshold`` (obvykle 5)."""
    values = np.asarray(expected, dtype=float).ravel()
    return ExpectedCheck(float(values.min()), int(np.sum(values < threshold)), values.size,
                         threshold)


def add_half(table: np.ndarray) -> tuple[np.ndarray, bool]:
    """Vrátí tabulku s korekcí +0,5 ke všem buňkám, pokud některá buňka je nulová
    (Haldaneova–Anscombeova korekce pro poměr šancí a rizik), a příznak, zda se korekce
    použila; jinak tabulku beze změny."""
    values = np.asarray(table, dtype=float)
    if np.any(values == 0):
        return values + 0.5, True
    return values, False
