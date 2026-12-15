"""Anscombeho kvarteto a vlivné body: souhrnné statistiky a koeficient r bez jednoho bodu
(látka cvičení 9, README, sekce 5.5).

Funkci korelace dostává ``leave_one_out`` hotovou zvenku (dependency injection: vstupní
skript předá ``spst_lib.correlation.pearsonr``, testy hotovou funkci ``scipy.stats``).
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class QuartetRow:
    """Souhrnné statistiky jedné sady Anscombeho kvarteta."""

    name: str
    n: int
    mean_x: float
    mean_y: float
    var_x: float                    # výběrový rozptyl (ddof = 1)
    var_y: float
    r: float                        # Pearsonův koeficient


@dataclass(frozen=True)
class Influence:
    """Nejvlivnější bod sady: jeho vynechání změní r nejvíc."""

    index: int                      # pořadí bodu v datech (od 0)
    point: tuple[float, float]      # (x, y) vynechaného bodu
    r_without: float                # r bez bodu (nan, když zbylá data jsou konstantní)
    change: float                   # |r bez bodu − r| (inf, když r bez bodu nelze spočítat)


def quartet_row(name: str, x: np.ndarray, y: np.ndarray, lib) -> QuartetRow:
    """Průměry, rozptyly a Pearsonův koeficient jedné sady (``describe.mean``,
    ``describe.var``, ``correlation.pearsonr``)."""
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    return QuartetRow(name, int(first.size), lib.describe.mean(first),
                      lib.describe.mean(second), lib.describe.var(first, 1),
                      lib.describe.var(second, 1),
                      lib.correlation.pearsonr(first, second).statistic)


def leave_one_out(x: np.ndarray, y: np.ndarray, pearsonr: Callable) -> np.ndarray:
    """Vrátí pole délky n: i-tá hodnota je Pearsonův koeficient dat bez i-tého bodu
    (README, sekce 5.5).

    Pro každé i vynechte i-tou dvojici (např. ``np.delete(x, i)``) a spočítejte
    ``pearsonr(x_bez_i, y_bez_i).statistic``. Je-li po vynechání bodu některý výběr
    konstantní, ``pearsonr`` vyvolá ``ValueError``; zapište pak ``math.nan``
    (koeficient bez tohoto bodu nelze spočítat).

    Parametry:
        x, y: dvojice hodnot stejné délky n ≥ 4.
        pearsonr: funkce se signaturou ``(x, y)``, jejíž výsledek má atribut ``statistic``.
    """
    first, second = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    # assert  Ověřte, že výsledek má délku n
    raise NotImplementedError(
        "Úkol: Doplňte korelační koeficient bez jednoho bodu "
        "(src/influence.py, funkce leave_one_out; README, sekce 5.5).")


def most_influential(x: np.ndarray, y: np.ndarray, r: float,
                     without: np.ndarray) -> Influence:
    """Bod, jehož vynechání změní koeficient nejvíc (``without`` z ``leave_one_out``).
    Bod, bez kterého koeficient nelze spočítat, má změnu nekonečnou."""
    values = np.asarray(without, dtype=float)
    change = np.where(np.isnan(values), math.inf, np.abs(values - r))
    index = int(np.argmax(change))
    return Influence(index, (float(x[index]), float(y[index])), float(values[index]),
                     float(change[index]))
