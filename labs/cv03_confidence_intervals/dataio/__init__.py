"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig        Kompletní konfigurace cvičení (typované dataclassy).
    load_config             Načte a ověří config.yaml.
    Sample                  Výběr a jeho popis pro výpis.
    synthetic_sample        Syntetický výběr s popisem rozdělení.
    load_measurement        Měření z tabule, případně syntetická ukázka.
    read_measurement        Hodnoty jednoho sloupce souboru CSV.
    plot_interval           Hodnoty výběru a interval spolehlivosti pro μ.
    plot_means              Histogramy výběrových průměrů a normální aproximace.
    plot_coverage           Intervaly ze simulace pokrytí.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import Sample, load_measurement, read_measurement, synthetic_sample
from .plotting import plot_coverage, plot_interval, plot_means

__all__ = ["ExperimentConfig", "load_config", "Sample", "synthetic_sample",
           "load_measurement", "read_measurement", "plot_interval", "plot_means",
           "plot_coverage"]
