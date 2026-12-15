"""Balík src - látka cvičení 6: síla testu, binomický test ve skupině a Monte Carlo
studie (síla t-testu, korekce pro mnohonásobné testování, p-hacking).

Veřejné API:
    PowerReport            Síla z-testu a potřebný rozsah výběru pro jeden scénář.
    analyze_power          Síla z-testu pro jeden a pro dva výběry.
    with_sample_sizes      Doplní rozsahy výběru pro požadovanou sílu.
    power_curve            Síla z-testu pro řadu skutečných rozdílů δ.
    exact_t_power          Přesná síla jednovýběrového t-testu (necentrální t, scipy).
    GroupReport            Binomické testy všech osob ve skupině.
    analyze_group          Binomický test každé osoby, kritický obor, skutečná hladina.
    rejection_set          Kritický obor binomického testu.
    actual_level           Skutečná hladina testu (pravděpodobnost kritického oboru).
    MonteCarloStudy        Společná smyčka replikací (šablonová metoda).
    PowerStudy             Síla t-testu simulací (úkol replicate).
    MultipleOutcomesStudy  p-hacking: více výsledků.
    OptionalStoppingStudy  p-hacking: průběžné nahlížení do dat (úkol replicate).
    CorrectionStudy        FWER, FDR a síla korekcí simulací.
    correction_reference   Přesné hodnoty, se kterými se simulace korekcí porovnává.
    rejection_rate         Podíl replikací se zamítnutím H0.
    mc_standard_error      Monte Carlo chyba odhadu podílu.

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .binomial import GroupReport, actual_level, analyze_group, rejection_set
from .monte_carlo import (CorrectionStudy, MonteCarloStudy, MultipleOutcomesStudy,
                          OptionalStoppingStudy, PowerStudy, correction_reference,
                          mc_standard_error, rejection_rate)
from .power_analysis import (PowerReport, analyze_power, exact_t_power, power_curve,
                             with_sample_sizes)

__all__ = ["PowerReport", "analyze_power", "with_sample_sizes", "power_curve",
           "exact_t_power", "GroupReport", "analyze_group", "rejection_set", "actual_level",
           "MonteCarloStudy", "PowerStudy", "MultipleOutcomesStudy", "OptionalStoppingStudy",
           "CorrectionStudy", "correction_reference", "rejection_rate", "mc_standard_error"]
