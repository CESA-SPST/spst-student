"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig        Kompletní konfigurace cvičení (typované dataclassy).
    load_config             Načte a ověří config.yaml.
    Sample                  Výběr a jeho popis pro výpis.
    load_public             Veřejná data Diabetes (scikit-learn).
    load_measurement        Měření z tabule, případně syntetická ukázka.
    read_measurement        Hodnoty jednoho sloupce souboru CSV.
    plot_critical_region    Hustota statistiky s kritickým oborem.
    plot_pvalues            Histogram simulovaných p-hodnot.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import Sample, load_measurement, load_public, read_measurement
from .plotting import plot_critical_region, plot_pvalues

__all__ = ["ExperimentConfig", "load_config", "Sample", "load_public", "load_measurement",
           "read_measurement", "plot_critical_region", "plot_pvalues"]
