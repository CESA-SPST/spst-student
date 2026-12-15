"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Proč tento soubor existuje:
    Soubor __init__.py označuje složku dataio za balík. Bez něj import
    ``from dataio import load_config`` skončí chybou ModuleNotFoundError.

Co tu je navíc:
    Řádky ``from .loader import …`` jsou jen zkratka: funkce z modulů balíku jsou
    dostupné přímo jako ``dataio.load_public`` bez znalosti, ve kterém modulu leží.

Veřejné API:
    ExperimentConfig        Kompletní konfigurace cvičení (typované dataclassy).
    load_config             Načte a ověří config.yaml.
    Sample                  Výběr a jeho popis pro výpis.
    load_public             Veřejná data Wisconsin Breast Cancer (scikit-learn).
    load_measurement        Měření z tabule, případně syntetická ukázka.
    read_measurement        Hodnoty jednoho sloupce souboru CSV.
    plot_outliers           Histogram s mezemi pravidel pro odlehlé hodnoty.
    plot_qq                 Normální Q-Q graf.
    plot_transform          Histogramy před transformací a po ní.
    plot_rejection          Podíl zamítnutí testu normality podle rozsahu výběru.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import Sample, load_measurement, load_public, read_measurement
from .plotting import plot_outliers, plot_qq, plot_rejection, plot_transform

__all__ = ["ExperimentConfig", "load_config", "Sample", "load_public", "load_measurement",
           "read_measurement", "plot_outliers", "plot_qq", "plot_transform",
           "plot_rejection"]
