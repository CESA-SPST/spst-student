"""Balík src - látka cvičení 7: popis skupin a předpoklady, tabulka analýzy rozptylu
s Tukeyho metodou, Kruskalův–Wallisův test s párovými porovnáními a simulace, kdy volit
neparametrický test.

Veřejné API:
    GroupSummary           Rozsah, průměr a směrodatná odchylka každé skupiny.
    summarize_groups       Souhrny skupin (describe).
    residuals              Rezidua x_ij − x̄_j.
    AssumptionReport       Shapirův–Wilkův test ve skupinách a na reziduích, Leveneův test.
    check_assumptions      Kontrola předpokladů analýzy rozptylu (scipy).
    PairComparison         Tukeyho porovnání dvojice skupin.
    tukey_comparisons      Tukeyho metoda (scipy.stats.tukey_hsd).
    AnovaReport            Tabulka analýzy rozptylu, η², kritická hodnota, Tukey.
    analyze_anova          Analýza rozptylu jedné veličiny ve skupinách.
    RankReport             Společná pořadí a Kruskalův–Wallisův test.
    analyze_ranks          Pořadí, součty pořadí a Kruskalův–Wallisův test.
    PairwiseRank           Mannův–Whitneyův test jedné dvojice skupin.
    pairwise_mannwhitney   Párová porovnání s Bonferroniho korekcí.
    choose_method          Přesné rozdělení, nebo normální aproximace.
    LocationStudy          Hladina a síla t-testu, Wilcoxonova a znaménkového testu (úkol replicate).
    draw                   Výběr z normálního nebo Laplaceova rozdělení.
    exact_levels           Skutečné hladiny tří testů při platné H0.
    rejection_rates        Podíl replikací se zamítnutím H0.
    mc_standard_error      Monte Carlo chyba odhadu podílu.

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .anova_analysis import (AnovaReport, AssumptionReport, GroupSummary, PairComparison,
                             analyze_anova, check_assumptions, residuals, summarize_groups,
                             tukey_comparisons)
from .rank_analysis import (PairwiseRank, RankReport, analyze_ranks, choose_method,
                            pairwise_mannwhitney)
from .simulation import (LocationStudy, draw, exact_levels, mc_standard_error,
                         rejection_rates)

__all__ = ["GroupSummary", "summarize_groups", "residuals", "AssumptionReport",
           "check_assumptions", "PairComparison", "tukey_comparisons", "AnovaReport",
           "analyze_anova", "RankReport", "analyze_ranks", "PairwiseRank",
           "pairwise_mannwhitney", "choose_method", "LocationStudy", "draw", "exact_levels",
           "rejection_rates", "mc_standard_error"]
