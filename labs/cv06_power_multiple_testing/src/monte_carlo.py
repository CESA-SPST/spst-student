"""Monte Carlo studie cvičení 6: síla t-testu, chybová pravděpodobnost korekcí
a p-hacking (látka; README, sekce 5.4, 5.8 a 5.9).

Všechny studie sdílejí tutéž smyčku replikací (šablonová metoda): ``run`` zavolá
``repetitions``krát metodu ``replicate``, která z generátoru ``rng`` vytvoří data jedné
replikace a vrátí její výsledek (1.0 = test zamítl H0, 0.0 = nezamítl; studie korekcí
vrací více čísel). Studie se liší jen metodou ``replicate``. Generátor a funkci testu
dostávají studie hotové zvenku (dependency injection): vstupní skript předá funkce
``spst_lib``, testy hotové funkce ze ``scipy.stats`` a ``statsmodels``.
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from scipy import stats


class MonteCarloStudy(ABC):
    """Společná smyčka replikací; podtřída doplní výsledek jedné replikace."""

    def run(self, rng: np.random.Generator, repetitions: int) -> np.ndarray:
        """Vrátí výsledky ``repetitions`` replikací jako pole (řádek = replikace)."""
        return np.array([self.replicate(rng) for _ in range(repetitions)], dtype=float)

    @abstractmethod
    def replicate(self, rng: np.random.Generator) -> float | np.ndarray:
        """Výsledek jedné replikace z dat vytvořených generátorem ``rng``."""


@dataclass(frozen=True)
class PowerStudy(MonteCarloStudy):
    """Síla jednovýběrového t-testu H0: μ = 0, má-li výběr rozdělení N(δ; σ²)
    (README, sekce 5.4)."""

    ttest_1samp: Callable           # (x, popmean, alternative) → výsledek s atributem pvalue
    nobs: int                       # rozsah výběru n
    delta: float                    # skutečná střední hodnota δ (δ = 0: H0 platí)
    sigma: float                    # směrodatná odchylka σ
    alpha: float
    alternative: str

    def replicate(self, rng: np.random.Generator) -> float:
        """Vrátí 1.0, když t-test na jednom výběru zamítne H0 (p ≤ α), jinak 0.0.

        Výběr rozsahu ``nobs`` vygenerujte jedním voláním ``rng.normal(delta, sigma,
        size=nobs)`` a otestujte ho funkcí ``ttest_1samp(výběr, 0.0, alternative)``.
        Podíl jedniček ze všech replikací (``rejection_rate``) je odhad síly testu.
        """
        # assert  Ověřte, že výsledek je 0.0, nebo 1.0
        raise NotImplementedError(
            "Úkol: Doplňte jednu replikaci simulace síly t-testu "
            "(src/monte_carlo.py, metoda PowerStudy.replicate; README, sekce 5.4).")


@dataclass(frozen=True)
class MultipleOutcomesStudy(MonteCarloStudy):
    """p-hacking „více výsledků“: tentýž výzkum měří ``outcomes`` nezávislých veličin,
    H0: μ = 0 platí u všech, a za objev se vydá kterýkoli test s p ≤ α (README,
    sekce 5.9)."""

    ttest_1samp: Callable
    nobs: int                       # rozsah výběru každé veličiny
    outcomes: int                   # počet testovaných veličin
    alpha: float

    def replicate(self, rng: np.random.Generator) -> float:
        """Vrátí 1.0, když aspoň jeden z oboustranných t-testů dá p ≤ α."""
        data = rng.normal(0.0, 1.0, size=(self.outcomes, self.nobs))
        pvalues = [self.ttest_1samp(row, 0.0, "two-sided").pvalue for row in data]
        return float(min(pvalues) <= self.alpha)


@dataclass(frozen=True)
class OptionalStoppingStudy(MonteCarloStudy):
    """p-hacking „průběžné nahlížení do dat“: měří se dál, dokud test nevyjde, nejvýše
    do ``n_max`` měření; H0: μ = 0 platí (README, sekce 5.9)."""

    ttest_1samp: Callable
    n_start: int                    # první test po n_start měřeních
    n_step: int                     # další test po každých n_step měřeních
    n_max: int                      # nejvyšší rozsah výběru
    alpha: float

    def replicate(self, rng: np.random.Generator) -> float:
        """Vrátí 1.0, když oboustranný t-test zamítne H0 při některém nahlédnutí.

        Vygenerujte najednou všech ``n_max`` měření, ``rng.normal(0.0, 1.0,
        size=n_max)``, a testujte jejich začátky délky n = n_start, n_start + n_step, …
        (nejvýše n_max) funkcí ``ttest_1samp(začátek, 0.0, "two-sided")``. Při prvním
        p ≤ α vraťte 1.0 (výzkumník přestane měřit a hlásí objev); když nevyjde žádný
        test, vraťte 0.0.
        """
        # assert  Ověřte, že výsledek je 0.0, nebo 1.0
        raise NotImplementedError(
            "Úkol: Doplňte jednu replikaci průběžného nahlížení do dat "
            "(src/monte_carlo.py, metoda OptionalStoppingStudy.replicate; README, "
            "sekce 5.9).")


def error_rates(reject: np.ndarray, false_null: np.ndarray) -> tuple[float, float, float]:
    """Jedna replikace studie korekcí: (aspoň jedno chybné zamítnutí, podíl chybných
    zamítnutí mezi zamítnutými, podíl zamítnutých nepravdivých H0). Podíl chybných
    zamítnutí je 0, když se nezamítlo nic; síla je ``nan``, když všechny H0 platí."""
    reject = np.asarray(reject, dtype=bool)
    false_rejections = int(np.count_nonzero(reject & ~false_null))
    rejections = int(np.count_nonzero(reject))
    proportion = false_rejections / rejections if rejections else 0.0
    power = (np.count_nonzero(reject & false_null) / np.count_nonzero(false_null)
             if np.any(false_null) else math.nan)
    return float(false_rejections > 0), proportion, float(power)


@dataclass(frozen=True)
class CorrectionStudy(MonteCarloStudy):
    """FWER, FDR a síla korekcí: v každé replikaci ``m`` nezávislých oboustranných
    z-testů, u prvních ``m_false`` neplatí H0 (z-statistika posunutá o ``effect``)
    (README, sekce 5.8)."""

    multipletests: Callable         # (pvals, alpha, method) → výsledek s atributem reject
    methods: tuple[str, ...]
    m: int
    m_false: int
    effect: float
    alpha: float

    def replicate(self, rng: np.random.Generator) -> np.ndarray:
        """Pole tvaru (1 + počet metod, 3): řádek 0 bez korekce (p ≤ α), další řádky
        metody v pořadí ``methods``; sloupce podle ``error_rates``."""
        statistic = rng.normal(0.0, 1.0, size=self.m)
        statistic[:self.m_false] += self.effect
        pvalues = 2.0 * stats.norm.sf(np.abs(statistic))
        false_null = np.arange(self.m) < self.m_false
        rows = [error_rates(pvalues <= self.alpha, false_null)]
        for method in self.methods:
            rows.append(error_rates(self.multipletests(pvalues, self.alpha, method).reject,
                                    false_null))
        return np.array(rows)


def correction_reference(m: int, m_false: int, effect: float,
                         alpha: float) -> dict[tuple[str, str], float]:
    """Přesné hodnoty pro studii korekcí s nezávislými testy (README, sekce 5.8), klíč
    (metoda, veličina):

    - bez korekce: FWER = 1 − (1 − α)^m0, kde m0 = m − m_false je počet platných H0;
      síla jednoho oboustranného z-testu P(|Z + effect| ≥ z_{1−α/2});
    - Bonferroni: FWER = 1 − (1 − α/m)^m0 (testy s platnou H0 jsou nezávislé);
    - Benjamini–Hochberg: FDR = m0 · α / m (pro nezávislé testy přesně).

    Holmova metoda přesný vzorec nemá; FWER má nejvýš α."""
    m0 = m - m_false
    z = stats.norm.isf(alpha / 2.0)
    reference = {("none", "fwer"): 1.0 - (1.0 - alpha) ** m0,
                 ("bonferroni", "fwer"): 1.0 - (1.0 - alpha / m) ** m0,
                 ("fdr_bh", "fdr"): m0 * alpha / m}
    if m_false:
        reference[("none", "power")] = float(stats.norm.sf(z - effect)
                                             + stats.norm.cdf(-z - effect))
    return reference


def rejection_rate(results: np.ndarray) -> float:
    """Podíl replikací, v nichž test zamítl H0 (průměr jedniček a nul)."""
    return float(np.mean(np.asarray(results, dtype=float)))


def mc_standard_error(p: float, repetitions: int) -> float:
    """Monte Carlo chyba odhadu podílu √(p(1 − p)/N)."""
    return math.sqrt(p * (1.0 - p) / repetitions)
