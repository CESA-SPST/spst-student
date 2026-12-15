"""Balík src - látka cvičení 9: postup korelační analýzy, Simpsonův paradox, parciální
korelace, vlivné body a regrese k průměru.

Veřejné API:
    CorrelationReport    Korelace s testem, kritickým oborem, intervalem a pořadovými
                         koeficienty.
    GroupCorrelation     Korelace v jedné skupině.
    PartialReport        Parciální korelace a její test.
    run_correlation      Pearsonův koeficient, test, kritický obor, Kendallovo τ.
    with_interval        Doplní interval spolehlivosti přes Fisherovu z.
    with_spearman        Doplní Spearmanův koeficient.
    critical_r           Kritická hodnota |r| z kritické hodnoty t.
    by_group             Korelace ve všech datech a v každé skupině.
    partial_correlation  Parciální korelační koeficient (úkol).
    run_partial          Parciální korelace a její test.
    verdict              Slovní závěr „H0 zamítáme“ / „H0 nezamítáme“.
    QuartetRow, Influence, quartet_row, leave_one_out (úkol), most_influential
                         Anscombeho kvarteto a vlivné body.
    RetestSummary, simulate_retest (úkol), summarize_retest
                         Regrese k průměru.

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .analysis import (CorrelationReport, GroupCorrelation, PartialReport, by_group,
                       critical_r, partial_correlation, run_correlation, run_partial,
                       verdict, with_interval, with_spearman)
from .influence import Influence, QuartetRow, leave_one_out, most_influential, quartet_row
from .regression_to_mean import RetestSummary, simulate_retest, summarize_retest

__all__ = ["CorrelationReport", "GroupCorrelation", "PartialReport", "run_correlation",
           "with_interval", "with_spearman", "critical_r", "by_group", "partial_correlation",
           "run_partial", "verdict", "QuartetRow", "Influence", "quartet_row",
           "leave_one_out", "most_influential", "RetestSummary", "simulate_retest",
           "summarize_retest"]
