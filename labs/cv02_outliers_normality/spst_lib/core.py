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
class CriticalRegion:
    """Kritický obor testu: H0 se zamítá, když statistika ≤ ``low`` nebo ≥ ``high``.

    Strana bez kritického oboru má mez nekonečnou: pravostranný test má ``low = -inf``,
    levostranný ``high = inf``. Meze jsou kritické hodnoty.
    """

    low: float
    high: float


@dataclass(frozen=True)
class Fences:
    """Meze pravidla pro odlehlé hodnoty: odlehlá je hodnota menší než ``low`` nebo větší
    než ``high`` (hodnota rovná mezi odlehlá není)."""

    low: float
    high: float


@dataclass(frozen=True)
class GrubbsResult:
    """Výsledek jednoho kroku Grubbsova testu: H0 (žádná odlehlá hodnota) se zamítá,
    když ``statistic`` ≥ ``critical``."""

    statistic: float        # G pro podezřelou hodnotu
    critical: float         # kritická hodnota G_krit pro rozsah výběru a hladinu α
    index: int              # poloha podezřelé hodnoty ve výběru (číslováno od 0)


@dataclass(frozen=True)
class QQPoints:
    """Body Q-Q grafu (jako ``scipy.stats.probplot``): teoretické kvantily normovaného
    normálního rozdělení a seřazený výběr."""

    theoretical: np.ndarray
    ordered: np.ndarray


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
