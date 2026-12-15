"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig        Kompletní konfigurace cvičení (typované dataclassy).
    load_config             Načte a ověří config.yaml.
    GroupedData             Hodnoty jedné veličiny v k skupinách a jejich popis.
    load_data               Data podle data.source (veřejná data, nebo měření).
    load_public             Palmer Penguins nebo Iris podle druhu.
    load_measurement        Dolet ve skupinách z praxe nebo z hodiny, případně ukázka.
    read_groups             Dolet ve skupinách ze souboru CSV.
    plot_groups             Krabicový graf skupin s jednotlivými hodnotami a průměry.
    plot_residuals          Normální Q-Q graf reziduí.
    plot_rejection_rates    Podíl zamítnutí H0 ze simulace pro každý test a scénář.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import GroupedData, load_data, load_measurement, load_public, read_groups
from .plotting import plot_groups, plot_rejection_rates, plot_residuals

__all__ = ["ExperimentConfig", "load_config", "GroupedData", "load_data", "load_public",
           "load_measurement", "read_groups", "plot_groups", "plot_residuals",
           "plot_rejection_rates"]
