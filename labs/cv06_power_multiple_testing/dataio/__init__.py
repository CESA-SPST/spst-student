"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig        Kompletní konfigurace cvičení (typované dataclassy).
    load_config             Načte a ověří config.yaml.
    Successes               Počty úspěchů osob ve skupině a jejich popis.
    load_measurement        Počty úspěchů z praxe nebo z hodiny, případně syntetická ukázka.
    read_successes          Počty úspěchů ze souboru CSV.
    plot_successes          Rozložení počtů úspěchů a očekávané počty při H0.
    plot_power_curves       Křivky síly z-testu pro několik rozsahů výběru.
    plot_power_simulation   Síla t-testu přesně, z-aproximací a simulací.
    plot_corrections        FWER, FDR a síla korekcí ze simulace.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import Successes, load_measurement, read_successes
from .plotting import plot_corrections, plot_power_curves, plot_power_simulation, plot_successes

__all__ = ["ExperimentConfig", "load_config", "Successes", "load_measurement",
           "read_successes", "plot_successes", "plot_power_curves", "plot_power_simulation",
           "plot_corrections"]
