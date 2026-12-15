"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig        Kompletní konfigurace cvičení (typované dataclassy).
    load_config             Načte a ověří config.yaml.
    ContingencyData         Kontingenční tabulka s popisem pro výpis.
    PairedData              Párové binární výsledky téže osoby.
    StrataData              Stratifikované tabulky 2 × 2.
    load_penguins           Tabulka dvou proměnných Palmer Penguins.
    load_china_smoking      Tabulky kouření × rakovina plic v 8 městech.
    load_throw              Zásahy dominantní a nedominantní rukou (měření).
    load_laterality         Dominantní ruka × dominantní oko (měření).
    read_measurement        Sloupce souboru CSV s měřením.
    plot_goodness_of_fit    Pozorované a očekávané četnosti.
    plot_profiles           Řádkové profily kontingenční tabulky.
    plot_proportions        Podíly s intervaly spolehlivosti.
    plot_forest             Poměry šancí vrstev a společný odhad.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import (ContingencyData, PairedData, StrataData, load_china_smoking,
                     load_laterality, load_penguins, load_throw, read_measurement)
from .plotting import plot_forest, plot_goodness_of_fit, plot_profiles, plot_proportions

__all__ = ["ExperimentConfig", "load_config", "ContingencyData", "PairedData", "StrataData",
           "load_penguins", "load_china_smoking", "load_throw", "load_laterality",
           "read_measurement", "plot_goodness_of_fit", "plot_profiles", "plot_proportions",
           "plot_forest"]
