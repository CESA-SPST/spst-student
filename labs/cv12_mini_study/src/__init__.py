"""Balík src - plán, volba testu a analýza mini-studie.

Veřejné API:
    required_sample_size  Potřebný rozsah pro plánovaný účinek (úkol, blok 1).
    planned_power         Síla pro plánovaný účinek při skutečném rozsahu (úkol, blok 1).
    choose_test           Volba testu podle pravidla z plánu (úkol, blok 2).
    rank_test             Pořadový test uspořádání, když ho předepíše plán (TEST_RULE).
    counterpart           Test citlivostní analýzy k zvolenému testu.
    TEST_NAMES            České názvy testů podle klíče.
    Summary, TestReport   Výsledky popisu dat a testu.
    describe_study        Souhrny podmínek a rozdílů párů (spst_lib.describe).
    normality_pvalues     p-hodnoty Shapirova–Wilkova testu pro pravidlo volby.
    sizes                 Rozsahy pro plán a pravidlo volby.
    run_test              Provedení testu s odhadem, intervalem a mírou účinku.
    simulated_power       Síla testu simulací (rozšiřující úkol R1).
    bootstrap_median_ci   Bootstrapový interval pro odhad pořadového testu (R2).
"""

from .analysis import (Summary, TestReport, describe_study, normality_pvalues, run_test,
                       sizes)
from .choice import TEST_NAMES, choose_test, counterpart, rank_test
from .extensions import bootstrap_median_ci, simulated_power
from .plan import planned_power, required_sample_size

__all__ = ["required_sample_size", "planned_power", "choose_test", "rank_test", "counterpart",
           "TEST_NAMES", "Summary", "TestReport", "describe_study", "normality_pvalues",
           "sizes", "run_test", "simulated_power", "bootstrap_median_ci"]
