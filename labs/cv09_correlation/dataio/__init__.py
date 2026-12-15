"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig    Kompletní konfigurace cvičení (typované dataclassy).
    load_config         Načte a ověří config.yaml.
    Pairs               Dvojice hodnot (x, y) a jejich popis.
    load_public         Veřejná data Palmer Penguins (dvě proměnné, druh, proměnná z).
    load_measurement    Měření z praxe, případně syntetická ukázka.
    read_measurement    Hodnoty dvou sloupců souboru CSV.
    load_anscombe       Anscombeho kvarteto.
    plot_scatter        Bodový graf.
    plot_groups         Bodový graf podle skupin s přímkami (Simpsonův paradox).
    plot_quartet        Anscombeho kvarteto.
    plot_retest         Dvě měření téže osoby (regrese k průměru).
"""

from .config_manager import ExperimentConfig, load_config
from .loader import Pairs, load_anscombe, load_measurement, load_public, read_measurement
from .plotting import plot_groups, plot_quartet, plot_retest, plot_scatter

__all__ = ["ExperimentConfig", "load_config", "Pairs", "load_public", "load_measurement",
           "read_measurement", "load_anscombe", "plot_scatter", "plot_groups",
           "plot_quartet", "plot_retest"]
