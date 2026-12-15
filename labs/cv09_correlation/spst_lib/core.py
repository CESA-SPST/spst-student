"""Společné přepravky výsledků a kontroly vstupů knihovny spst-lib (předvyplněné).

Modul neobsahuje žádný úkol a nekopíruje se mezi cvičeními: každé cvičení ho nese
v aktuální podobě. Přepravky jsou neměnné dataclassy se jmény atributů jako ve
``scipy.stats`` (``statistic``, ``pvalue``, ``df``; ``low``, ``high``). Ve cvičení 5
přibyly přepravky ``FTestResult`` (F-test) a ``PermutationResult`` (permutační test), ve
cvičení 9 ``CorrelationResult`` (korelační koeficient a jeho p-hodnota).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

ALTERNATIVES = ("two-sided", "less", "greater")


@dataclass(frozen=True)
class HypothesisResult:
    """Výsledek testu hypotézy (jako ``scipy.stats.TtestResult``)."""

    statistic: float        # hodnota testové statistiky
    df: float               # stupně volnosti rozdělení statistiky při H0 (Welch: neceločíselné)
    pvalue: float           # p-hodnota pro zvolený směr alternativy


@dataclass(frozen=True)
class FTestResult:
    """Výsledek F-testu shody rozptylů (``scipy.stats`` F-test nemá).

    Rozdělení F má dva parametry, proto má výsledek stupně volnosti čitatele ``df1``
    a jmenovatele ``df2`` zvlášť; vlastnost ``df`` je vrátí jako dvojici, kterou berou
    funkce ``spst_lib.tables`` pro rozdělení ``"f"``.
    """

    statistic: float        # F = s1² / s2²
    df1: float              # stupně volnosti čitatele n1 − 1
    df2: float              # stupně volnosti jmenovatele n2 − 1
    pvalue: float           # p-hodnota pro zvolený směr alternativy

    @property
    def df(self) -> tuple[float, float]:
        """Stupně volnosti jako dvojice (df1, df2)."""
        return (self.df1, self.df2)


@dataclass(frozen=True)
class PermutationResult:
    """Výsledek permutačního testu (jako ``scipy.stats.PermutationTestResult``)."""

    statistic: float                # pozorovaná statistika (rozdíl průměrů x̄ − ȳ)
    pvalue: float                   # p-hodnota pro zvolený směr alternativy
    null_distribution: np.ndarray   # statistiky z náhodných permutací (rozdělení při H0)


@dataclass(frozen=True)
class CorrelationResult:
    """Korelační koeficient a p-hodnota testu H0: ρ = 0 (jako ``scipy.stats.pearsonr``
    a ``spearmanr``: atributy ``statistic`` a ``pvalue``).

    Výsledek ``scipy.stats.pearsonr`` má navíc metodu ``confidence_interval``; zde je
    interval spolehlivosti samostatná funkce ``correlation.fisher_ci(r, n, …)``.
    """

    statistic: float        # korelační koeficient r (Pearsonův), nebo r_S (Spearmanův)
    pvalue: float           # p-hodnota testu H0: ρ = 0 pro zvolený směr alternativy


@dataclass(frozen=True)
class ConfidenceInterval:
    """Interval spolehlivosti (jako ``scipy.stats`` ``ConfidenceInterval``).

    Jednostranný interval má jednu mez nekonečnou (``-inf`` nebo ``inf``); u korelačního
    koeficientu je touto mezí −1 nebo 1 (hranice možných hodnot ρ, jako ve ``scipy``).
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
