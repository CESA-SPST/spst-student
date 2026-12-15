"""Balík src - látka cvičení 4: postup testu, tři cesty k rozhodnutí, simulace p-hodnot.

Veřejné API:
    HypothesisReport    Výsledek testu s kritickým oborem, intervalem a mírou účinku.
    run_mean_test       Jednovýběrový t-test se vším, co patří k výsledku.
    run_variance_test   χ² test rozptylu se vším, co patří k výsledku.
    Decision            Rozhodnutí o H0 třemi cestami.
    decide              Rozhodnutí kritickým oborem, intervalem a p-hodnotou (úkol).
    verdict             Slovní závěr „H0 zamítáme“ / „H0 nezamítáme“.
    draw_sample         Jeden výběr při platné H0.
    simulate_pvalues    p-hodnoty t-testu z replikací při platné H0 (úkol).
    rejection_rate      Podíl replikací s p ≤ α.
    mc_standard_error   Monte Carlo chyba odhadu podílu.

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .analysis import HypothesisReport, run_mean_test, run_variance_test
from .pvalue_simulation import draw_sample, mc_standard_error, rejection_rate, simulate_pvalues
from .three_ways import Decision, decide, verdict

__all__ = ["HypothesisReport", "run_mean_test", "run_variance_test", "Decision", "decide",
           "verdict", "draw_sample", "simulate_pvalues", "rejection_rate",
           "mc_standard_error"]
