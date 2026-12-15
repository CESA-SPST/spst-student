"""Společné přepravky výsledků a kontroly vstupů knihovny spst-lib (předvyplněné).

Modul neobsahuje žádný úkol a nekopíruje se mezi cvičeními: každé cvičení ho nese
v aktuální podobě. Přepravky jsou neměnné dataclassy se jmény atributů jako ve
``scipy.stats`` (``statistic``, ``pvalue``, ``df``; ``low``, ``high``).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

ALTERNATIVES = ("two-sided", "less", "greater")


@dataclass(frozen=True)
class HypothesisResult:
    """Výsledek testu hypotézy (jako ``scipy.stats.TtestResult``)."""

    statistic: float        # hodnota testové statistiky
    df: float               # počet stupňů volnosti rozdělení statistiky při H0
    pvalue: float           # p-hodnota pro zvolený směr alternativy


@dataclass(frozen=True)
class ConfidenceInterval:
    """Interval spolehlivosti (jako ``scipy.stats`` ``ConfidenceInterval``).

    Jednostranný interval má jednu mez nekonečnou (``-inf`` nebo ``inf``).
    """

    low: float
    high: float


@dataclass(frozen=True)
class RatioEstimate:
    """Poměr rizik nebo poměr šancí s intervalem spolehlivosti (meze ``low``, ``high``
    jako u ``ConfidenceInterval``)."""

    estimate: float         # bodový odhad poměru
    low: float              # dolní mez intervalu spolehlivosti
    high: float             # horní mez intervalu spolehlivosti


@dataclass(frozen=True)
class CriticalRegion:
    """Kritický obor testu: H0 se zamítá, když statistika ≤ ``low`` nebo ≥ ``high``.

    Strana bez kritického oboru má mez nekonečnou: pravostranný test má ``low = -inf``,
    levostranný ``high = inf``. Meze jsou kritické hodnoty.
    """

    low: float
    high: float


def check_alternative(alternative: str) -> None:
    """Ověří směr alternativy; neznámý směr vyvolá ``ValueError``."""
    if alternative not in ALTERNATIVES:
        raise ValueError(f"Směr alternativy musí být jeden z {ALTERNATIVES}, "
                         f"zadáno {alternative!r}.")


def check_probability(value: float, name: str) -> None:
    """Ověří, že pravděpodobnost (hladina, spolehlivost) leží v intervalu (0; 1)."""
    if not 0.0 < value < 1.0:
        raise ValueError(f"{name} musí ležet v intervalu (0; 1), zadáno {value!r}.")


def as_sample(x: np.ndarray, min_size: int) -> np.ndarray:
    """Převede výběr na jednorozměrné pole typu float a ověří jeho rozsah.

    Vyvolá ``ValueError``, pokud výběr není jednorozměrný, má méně než ``min_size``
    hodnot nebo obsahuje chybějící či nekonečnou hodnotu.
    """
    sample = np.asarray(x, dtype=float)
    if sample.ndim != 1:
        raise ValueError("Výběr musí být jednorozměrné pole.")
    if sample.size < min_size:
        raise ValueError(f"Výběr musí mít aspoň {min_size} hodnot(y), má {sample.size}.")
    if not np.all(np.isfinite(sample)):
        raise ValueError("Výběr obsahuje chybějící nebo nekonečné hodnoty.")
    return sample


def as_table(table: np.ndarray, shape: tuple[int, int] | None = None,
             integer: bool = True, positive_margins: bool = False) -> np.ndarray:
    """Převede kontingenční tabulku četností na dvourozměrné pole typu float a ověří ji.

    Vyvolá ``ValueError``, pokud tabulka není dvourozměrná (nebo nemá tvar ``shape``),
    má méně než dva řádky či sloupce, obsahuje zápornou, chybějící nebo nekonečnou
    hodnotu, necelé číslo (při ``integer=True``), má nulový součet, nebo (při
    ``positive_margins=True``) nulový součet některého řádku či sloupce.
    """
    values = np.asarray(table, dtype=float)
    if values.ndim != 2 or min(values.shape) < 2:
        raise ValueError("Kontingenční tabulka musí být dvourozměrná, aspoň 2 × 2.")
    if shape is not None and values.shape != tuple(shape):
        raise ValueError(f"Tabulka musí mít tvar {shape[0]} × {shape[1]}, "
                         f"má {values.shape[0]} × {values.shape[1]}.")
    if not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError("Četnosti musí být nezáporná konečná čísla.")
    if integer and not np.all(values == np.round(values)):
        raise ValueError("Četnosti musí být celá čísla.")
    if values.sum() == 0:
        raise ValueError("Tabulka nesmí mít nulový součet četností.")
    if positive_margins and (np.any(values.sum(axis=0) == 0)
                             or np.any(values.sum(axis=1) == 0)):
        raise ValueError("Tabulka má řádek nebo sloupec se samými nulami; očekávané "
                         "četnosti by byly nulové. Prázdnou kategorii vynechte.")
    return values


def as_counts(observed: np.ndarray) -> np.ndarray:
    """Převede četnosti kategorií na jednorozměrné pole typu float a ověří je.

    Vyvolá ``ValueError``, pokud četnosti nejsou jednorozměrné, mají méně než dvě
    kategorie, obsahují zápornou, chybějící, nekonečnou nebo necelou hodnotu nebo mají
    nulový součet.
    """
    values = np.asarray(observed, dtype=float)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("Četnosti musí být jednorozměrné pole aspoň dvou kategorií.")
    if (not np.all(np.isfinite(values)) or np.any(values < 0)
            or not np.all(values == np.round(values))):
        raise ValueError("Četnosti musí být nezáporná celá čísla.")
    if values.sum() == 0:
        raise ValueError("Četnosti nesmějí mít nulový součet.")
    return values
