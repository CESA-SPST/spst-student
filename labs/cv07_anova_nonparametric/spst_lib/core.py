"""Společné přepravky výsledků a kontroly vstupů knihovny spst-lib (předvyplněné).

Modul neobsahuje žádný úkol a nekopíruje se mezi cvičeními: každé cvičení ho nese
v aktuální podobě. Přepravky jsou neměnné dataclassy se jmény atributů jako ve
``scipy.stats`` (``statistic``, ``pvalue``, ``df``; ``low``, ``high``). Proti cvičení 4
přibyly ve cvičení 5 přepravky ``FTestResult`` (F-test) a ``PermutationResult``
(permutační test), ve cvičení 6 ``BinomTestResult`` (binomický test),
``MultipleTestResult`` (korekce pro mnohonásobné testování) a kontrola ``as_pvalues``,
ve cvičení 7 ``AnovaTable`` (tabulka analýzy rozptylu) a ``RankTestResult`` (pořadové
testy).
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
class BinomTestResult:
    """Výsledek binomického testu (jako ``scipy.stats.BinomTestResult``)."""

    k: int                  # počet úspěchů
    n: int                  # počet pokusů
    statistic: float        # podíl úspěchů k/n (odhad pravděpodobnosti úspěchu)
    pvalue: float           # p-hodnota pro zvolený směr alternativy


@dataclass(frozen=True)
class MultipleTestResult:
    """Výsledek korekce pro mnohonásobné testování (jako první dvě položky výsledku
    ``statsmodels.stats.multitest.multipletests``); pořadí hodnot je stejné jako pořadí
    zadaných p-hodnot."""

    reject: np.ndarray              # True, když se H0 příslušného testu zamítá
    pvals_corrected: np.ndarray     # upravené (korigované) p-hodnoty, nejvýše 1


@dataclass(frozen=True)
class AnovaTable:
    """Tabulka jednofaktorové analýzy rozptylu (``statistic`` a ``pvalue`` jako
    ``scipy.stats.f_oneway``).

    Řádek „mezi skupinami“ (faktor A) má součet čtverců ``ss_between`` a stupně volnosti
    ``df_between`` = k − 1, řádek „uvnitř skupin“ (reziduální, E) ``ss_within``
    a ``df_within`` = N − k. Celkový řádek a střední čtverce (MS = SS/df) jsou
    vlastnosti.
    """

    ss_between: float       # SS_A, součet čtverců mezi skupinami
    ss_within: float        # SS_E, součet čtverců uvnitř skupin (reziduální)
    df_between: int         # k − 1
    df_within: int          # N − k
    statistic: float        # F = MS_A / MS_E
    pvalue: float           # P(F ≥ pozorovaná hodnota) při platné H0

    @property
    def ss_total(self) -> float:
        """Celkový součet čtverců SS_T = SS_A + SS_E."""
        return self.ss_between + self.ss_within

    @property
    def df_total(self) -> int:
        """Celkové stupně volnosti N − 1."""
        return self.df_between + self.df_within

    @property
    def ms_between(self) -> float:
        """Střední čtverec mezi skupinami MS_A = SS_A / (k − 1)."""
        return self.ss_between / self.df_between

    @property
    def ms_within(self) -> float:
        """Střední čtverec uvnitř skupin MS_E = SS_E / (N − k) (odhad rozptylu σ²)."""
        return self.ss_within / self.df_within


@dataclass(frozen=True)
class RankTestResult:
    """Výsledek pořadového testu (jako ``scipy.stats.wilcoxon`` a ``mannwhitneyu``)."""

    statistic: float        # testová statistika (konvence v docstringu funkce)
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


def as_pvalues(pvals: np.ndarray) -> np.ndarray:
    """Převede p-hodnoty na jednorozměrné pole typu float a ověří je.

    Vyvolá ``ValueError``, pokud pole není jednorozměrné, je prázdné nebo obsahuje
    hodnotu mimo interval [0; 1] (i chybějící hodnotu).
    """
    values = np.asarray(pvals, dtype=float)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("p-hodnoty musí být neprázdné jednorozměrné pole.")
    if not np.all((values >= 0.0) & (values <= 1.0)):
        raise ValueError("p-hodnoty musí ležet v intervalu [0; 1] a nesmějí chybět.")
    return values
