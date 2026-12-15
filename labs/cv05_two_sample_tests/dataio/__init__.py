"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig        Kompletní konfigurace cvičení (typované dataclassy).
    load_config             Načte a ověří config.yaml.
    TwoSamples              Dva výběry (nezávislé, nebo párové) a jejich popis.
    load_public             Veřejná data Palmer Penguins (samci a samice).
    load_measurement        Párové měření z praxe, případně syntetická ukázka.
    read_measurement        Hodnoty dvou sloupců souboru CSV.
    plot_groups             Krabicové grafy dvou nezávislých výběrů.
    plot_paired             Párová měření a jejich rozdíly.
    plot_critical_region    Hustota statistiky s kritickým oborem.
    plot_null_distribution  Histogram statistik z permutací.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import TwoSamples, load_measurement, load_public, read_measurement
from .plotting import plot_critical_region, plot_groups, plot_null_distribution, plot_paired

__all__ = ["ExperimentConfig", "load_config", "TwoSamples", "load_public", "load_measurement",
           "read_measurement", "plot_groups", "plot_paired", "plot_critical_region",
           "plot_null_distribution"]
