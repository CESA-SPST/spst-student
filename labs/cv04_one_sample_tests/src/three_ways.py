"""Tři cesty k rozhodnutí testu: kritický obor, interval spolehlivosti a p-hodnota.

Látka cvičení 4 (README, sekce 5.7). Pro tentýž test, hladinu α a směr alternativy
vedou všechny tři cesty ke stejnému rozhodnutí; neshoda znamená chybu v implementaci.
"""

from __future__ import annotations

from dataclasses import dataclass

from spst_lib.core import ConfidenceInterval, CriticalRegion


@dataclass(frozen=True)
class Decision:
    """Rozhodnutí o H0 třemi cestami (True = H0 zamítáme)."""

    by_region: bool         # statistika leží v kritickém oboru
    by_interval: bool       # hodnota z H0 neleží uvnitř intervalu spolehlivosti
    by_pvalue: bool         # p-hodnota ≤ α

    @property
    def consistent(self) -> bool:
        """Vedou všechny tři cesty ke stejnému rozhodnutí?"""
        return self.by_region == self.by_interval == self.by_pvalue


def decide(statistic: float, region: CriticalRegion, pvalue: float, alpha: float,
           interval: ConfidenceInterval, value0: float) -> Decision:
    """Vrátí rozhodnutí o H0 třemi cestami (README, sekce 5.7).

    1. Kritický obor: H0 zamítáme, když statistika ≤ ``region.low`` nebo
       ≥ ``region.high``.
    2. Interval spolehlivosti se spolehlivostí 1 − α a stejným směrem jako alternativa:
       H0 zamítáme, když hodnota z H0 (``value0``) neleží uvnitř intervalu, tj. není
       ``interval.low < value0 < interval.high``.
    3. p-hodnota: H0 zamítáme, když p ≤ α.

    Parametry:
        statistic: hodnota testové statistiky.
        region: kritický obor (``spst_lib.tables.critical_value``).
        pvalue: p-hodnota testu.
        alpha: hladina významnosti.
        interval: interval spolehlivosti (``spst_lib.intervals``).
        value0: hodnota parametru z H0 (μ0, nebo σ0²).
    """
    # assert  Ověřte, že 0 < alpha < 1
    raise NotImplementedError(
        "Úkol: Doplňte rozhodnutí o H0 třemi cestami "
        "(src/three_ways.py, funkce decide; README, sekce 5.7).")


def verdict(decision: Decision) -> str:
    """Slovní závěr: „H0 zamítáme“, nebo „H0 nezamítáme“."""
    if not decision.consistent:
        return "cesty se neshodují (chyba v implementaci; závěr nelze vyslovit)"
    return "H0 zamítáme" if decision.by_pvalue else "H0 nezamítáme"
