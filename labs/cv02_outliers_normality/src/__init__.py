"""Balík src - látka cvičení 2: reakční doba, opakovaný Grubbsův test, winsorizace,
testy normality, transformace a simulace.

Proč tento soubor existuje:
    Soubor __init__.py označuje složku src za balík. Bez něj import
    ``from src import reaction_time`` skončí chybou ModuleNotFoundError.

Co tu je navíc:
    Řádky ``from .reaction import …`` jsou jen zkratka: funkce z modulů balíku jsou
    dostupné přímo jako ``src.reaction_time`` bez znalosti, ve kterém modulu leží.
    Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
    přímo (src.extensions).

Veřejné API:
    reaction_time               Reakční doba z dráhy pádu pravítka (úkol).
    drop_for_time               Dráha pádu za danou dobu.
    GrubbsStep                  Jeden krok opakovaného Grubbsova testu.
    iterative_grubbs            Opakovaný Grubbsův test.
    RobustSummary               Míry polohy a variability před winsorizací a po ní.
    winsor_count                Počet m = ⌊γ·n⌋ winsorizovaných hodnot na každé straně.
    robust_summary              Průměr, s, medián, useknutý a winsorizovaný průměr.
    TESTS                       Testy normality: název → (popis, funkce p-hodnoty).
    normality_pvalues           p-hodnoty tří testů normality.
    format_pvalue               p-hodnota testu normality do výpisu (meze tabulky).
    normality_verdict           Slovní závěr testu normality.
    boxcox                      Box-Coxova transformace (úkol).
    boxcox_llf                  Logaritmická věrohodnost Box-Coxovy transformace (úkol).
    boxcox_lambda               λ s největší věrohodností.
    normal_outside_probability  Podíl hodnot za mezemi pravidla u N(μ; σ²) (úkol).
    draw_sample                 Jeden výběr ze zvoleného rozdělení.
    simulate_pvalues            p-hodnoty testu normality z replikací (úkol).
    rejection_rate              Podíl replikací s p ≤ α.
    mc_standard_error           Monte Carlo chyba odhadu podílu.
"""

from .grubbs import GrubbsStep, iterative_grubbs
from .normality import TESTS, format_pvalue, normality_pvalues, normality_verdict
from .reaction import drop_for_time, reaction_time
from .robust import RobustSummary, robust_summary, winsor_count
from .rules import normal_outside_probability
from .simulation import draw_sample, mc_standard_error, rejection_rate, simulate_pvalues
from .transform import boxcox, boxcox_lambda, boxcox_llf

__all__ = ["reaction_time", "drop_for_time", "GrubbsStep", "iterative_grubbs",
           "RobustSummary", "winsor_count", "robust_summary", "TESTS",
           "normality_pvalues", "format_pvalue", "normality_verdict", "boxcox", "boxcox_llf",
           "boxcox_lambda", "normal_outside_probability", "draw_sample",
           "simulate_pvalues", "rejection_rate", "mc_standard_error"]
