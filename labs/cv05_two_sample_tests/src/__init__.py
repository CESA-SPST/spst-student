"""Balík src - látka cvičení 5: postup dvouvýběrových testů a simulace hladiny testů.

Veřejné API:
    TTestReport          t-test s kritickým oborem a intervalem spolehlivosti.
    IndependentReport    Studentův a Welchův t-test se vším, co patří k výsledku.
    VarianceReport       F-test shody rozptylů se vším, co patří k výsledku.
    PairedReport         Párový t-test a srovnání s analýzou nezávislých výběrů.
    run_independent_test Dvouvýběrový t-test (Studentův i Welchův).
    run_variance_test    F-test shody rozptylů a Leveneův test.
    run_paired_test      Párový t-test.
    with_effect_size     Doplní míru účinku (Cohenovo d, d_z) k výsledku t-testu.
    mean_diff_ci         Interval spolehlivosti pro rozdíl středních hodnot.
    verdict              Slovní závěr „H0 zamítáme“ / „H0 nezamítáme“.
    draw_samples         Dvojice výběrů při platné H0.
    simulate_pvalues     p-hodnoty Studentova a Welchova testu při platné H0 (úkol).
    rejection_rate       Podíl replikací s p ≤ α.
    mc_standard_error    Monte Carlo chyba odhadu podílu.

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .analysis import (IndependentReport, PairedReport, TTestReport, VarianceReport,
                       mean_diff_ci, run_independent_test, run_paired_test,
                       run_variance_test, verdict, with_effect_size)
from .level_simulation import draw_samples, mc_standard_error, rejection_rate, simulate_pvalues

__all__ = ["TTestReport", "IndependentReport", "VarianceReport", "PairedReport",
           "run_independent_test", "run_variance_test", "run_paired_test", "mean_diff_ci",
           "verdict", "with_effect_size", "draw_samples", "simulate_pvalues", "rejection_rate",
           "mc_standard_error"]
