"""Balík src - látka cvičení 3: odhady a intervaly, výběrové rozdělení průměru, pokrytí.

Veřejné API:
    EstimationReport        Odhady a intervaly spolehlivosti z jednoho výběru.
    estimate                Odhady x̄, s, s/√n a intervaly pro μ, σ² a σ.
    count_below             Počet hodnot menších než zadaná hodnota.
    statistic_function      Funkce statistiky pro bootstrap podle jména.
    draw_sample             Výběr z rozdělení se zadanou střední hodnotou a σ.
    population_sd           Směrodatná odchylka rozdělení z draw_sample.
    simulate_means          Výběrové průměry z mnoha výběrů (úkol).
    skewness                Výběrová šikmost.
    sample_drawer           Funkce, která vygeneruje jeden výběr.
    count_drawer            Funkce, která vygeneruje počet úspěchů.
    simulate_intervals      Meze intervalů z mnoha replikací (úkol).
    covers                  Zda interval obsahuje hodnotu (úkol).
    coverage_rate           Podíl intervalů, které obsahují skutečnou hodnotu.
    mc_standard_error       Monte Carlo chyba odhadu podílu.
    exact_proportion_coverage   Přesné pokrytí intervalu pro podíl.

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .coverage import (count_drawer, coverage_rate, covers, exact_proportion_coverage,
                       mc_standard_error, sample_drawer, simulate_intervals)
from .estimation import EstimationReport, count_below, estimate, statistic_function
from .sampling import draw_sample, population_sd, simulate_means, skewness

__all__ = ["EstimationReport", "estimate", "count_below", "statistic_function",
           "draw_sample", "population_sd", "simulate_means", "skewness", "sample_drawer",
           "count_drawer", "simulate_intervals", "covers", "coverage_rate",
           "mc_standard_error", "exact_proportion_coverage"]
