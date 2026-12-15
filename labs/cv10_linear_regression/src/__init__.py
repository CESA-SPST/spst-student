"""Balík src - látka cvičení 10: jednoduchá regrese s intervaly, diagnostika reziduí,
vícenásobná regrese s kategorickým prediktorem, kolinearita, log–log model a simulace
pokrytí intervalů.

Veřejné API:
    RegressionReport, IntervalRow, run_regression, with_region, residuals,
    interval_rows, with_prediction, band, verdict
                         Jednoduchá regrese, testy a intervaly v bodech x₀.
    ResidualDiagnostics, diagnose
                         Testy předpokladů na reziduích (scipy, statsmodels).
    ModelSummary, fit_model, group_means, partial_f_test (úkol)
                         Vícenásobná regrese a kategorický prediktor (statsmodels).
    CollinearityReport, longley_models, vif (úkol)
                         Kolinearita a VIF na datech Longley.
    PowerLawReport, power_law_report, slope_test (úkol)
                         Log–log model kyvadla a odhad g.
    CoverageSummary, simulate_coverage
                         Simulace pokrytí intervalů.

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .analysis import (IntervalRow, RegressionReport, band, interval_rows, residuals,
                       run_regression, verdict, with_prediction, with_region)
from .collinearity import CollinearityReport, longley_models, vif
from .coverage import CoverageSummary, simulate_coverage
from .diagnostics import ResidualDiagnostics, diagnose
from .multiple import ModelSummary, fit_model, group_means, partial_f_test
from .power_law import PowerLawReport, power_law_report, slope_test

__all__ = ["RegressionReport", "IntervalRow", "run_regression", "residuals", "interval_rows",
           "with_prediction", "with_region", "band", "verdict", "ResidualDiagnostics", "diagnose",
           "ModelSummary", "fit_model", "group_means", "partial_f_test",
           "CollinearityReport", "longley_models", "vif", "PowerLawReport",
           "power_law_report", "slope_test", "CoverageSummary", "simulate_coverage"]
