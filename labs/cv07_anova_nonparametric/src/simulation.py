"""Kdy volit neparametrický test: hladina a síla t-testu, Wilcoxonova a znaménkového
testu simulací (látka cvičení 7; README, sekce 5.11).

Jedna replikace vytvoří výběr rozsahu n z rozdělení se střední hodnotou (a mediánem)
δ·σ a směrodatnou odchylkou σ = 1 a otestuje H0: medián = 0 třemi testy. Podíl
replikací se zamítnutím je při δ = 0 odhad skutečné hladiny testu, jinak odhad síly.
Rozdělení jsou symetrická (normální a Laplaceovo s těžšími chvosty), takže H0 všech tří
testů je táž: střed symetrie je 0.

Funkce testů dostává studie hotové zvenku (dependency injection): vstupní skript předá
funkce ``spst_lib``, testy hotové funkce ze ``scipy.stats``.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

DISTRIBUTIONS = ("normal", "laplace")
TESTS = ("t-test", "Wilcoxon", "znaménkový")


def draw(rng: np.random.Generator, distribution: str, shift: float, size: int) -> np.ndarray:
    """Výběr rozsahu ``size`` se střední hodnotou ``shift`` a směrodatnou odchylkou 1:
    normální rozdělení N(shift; 1), nebo Laplaceovo rozdělení s parametrem měřítka
    b = 1/√2 (rozptyl 2b² = 1), které má těžší chvosty než normální."""
    if distribution == "normal":
        return rng.normal(shift, 1.0, size=size)
    if distribution == "laplace":
        return rng.laplace(shift, 1.0 / math.sqrt(2.0), size=size)
    raise ValueError(f"Rozdělení musí být jedno z {DISTRIBUTIONS}, zadáno {distribution!r}.")


@dataclass(frozen=True)
class LocationStudy:
    """Hladina a síla tří testů H0: medián = 0 na výběru z rozdělení ``distribution``
    posunutém o ``shift`` (v násobcích σ)."""

    ttest_1samp: Callable           # (x, popmean, alternative) → výsledek s atributem pvalue
    wilcoxon: Callable              # (x, y, alternative, method) → výsledek s atributem pvalue
    sign_test: Callable             # (x, y, alternative) → výsledek s atributem pvalue
    distribution: str               # normal | laplace
    nobs: int
    shift: float                    # skutečný medián δ (δ = 0: H0 platí)
    alpha: float
    alternative: str

    def run(self, rng: np.random.Generator, repetitions: int) -> np.ndarray:
        """Výsledky ``repetitions`` replikací jako pole tvaru (repetitions, 3)."""
        return np.array([self.replicate(rng) for _ in range(repetitions)], dtype=float)

    def replicate(self, rng: np.random.Generator) -> np.ndarray:
        """Vrátí pole tří čísel (t-test, Wilcoxonův test, znaménkový test): 1.0, když
        test zamítne H0: medián = 0 (p ≤ α), jinak 0.0.

        Výběr vytvořte jedním voláním ``draw(rng, distribution, shift, nobs)`` a na tomtéž
        výběru spusťte ``ttest_1samp(výběr, 0.0, alternative)``, ``wilcoxon(výběr, None,
        alternative, "exact")`` a ``sign_test(výběr, None, alternative)``. Výběr ze
        spojitého rozdělení nemá shody ani nulové hodnoty, přesné rozdělení Wilcoxonovy
        statistiky proto platí.
        """
        # assert  Ověřte, že výsledek má tři prvky 0.0, nebo 1.0
        raise NotImplementedError(
            "Úkol: Doplňte jednu replikaci srovnání t-testu, Wilcoxonova a znaménkového "
            "testu (src/simulation.py, metoda LocationStudy.replicate; README, sekce 5.11).")


def exact_levels(lib, nobs: int, alpha: float, alternative: str) -> np.ndarray:
    """Skutečné hladiny tří testů při platné H0 pro výběr ze spojitého symetrického
    rozdělení: t-test má přesně α jen pro normální rozdělení (vrací se α), Wilcoxonův
    a znaménkový test mají diskrétní statistiku a jejich hladina je součet
    pravděpodobností kritického oboru (``lib.nonparametric.signed_rank_pmf``
    a ``exact_pvalue``, ``lib.power.binom_pmf`` a ``binomtest``); nezávisí na tvaru
    rozdělení."""
    pmf = lib.nonparametric.signed_rank_pmf(nobs)
    wilcoxon_level = sum(pmf[t] for t in range(pmf.size)
                         if lib.nonparametric.exact_pvalue(pmf, t, alternative) <= alpha)
    binomial = lib.power.binom_pmf(nobs, 0.5)
    sign_level = sum(binomial[k] for k in range(nobs + 1)
                     if lib.power.binomtest(k, nobs, 0.5, alternative).pvalue <= alpha)
    return np.array([alpha, float(wilcoxon_level), float(sign_level)])


def rejection_rates(results: np.ndarray) -> np.ndarray:
    """Podíl replikací se zamítnutím H0 pro každý test (sloupec)."""
    return np.asarray(results, dtype=float).mean(axis=0)


def mc_standard_error(rate: float, repetitions: int) -> float:
    """Monte Carlo chyba odhadu podílu √(p(1 − p)/N)."""
    return math.sqrt(rate * (1.0 - rate) / repetitions)
