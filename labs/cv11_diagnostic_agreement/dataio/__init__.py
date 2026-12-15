"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig        Kompletní konfigurace cvičení (typované dataclassy).
    load_config             Načte a ověří config.yaml.
    ScoreData               Spojitý znak a skutečná diagnóza.
    RatingData              Hodnocení dvou hodnotitelů a skutečnost.
    MethodsData             Měření dvěma metodami (párová data).
    load_breast_cancer_feature  Znak dat Wisconsin Breast Cancer a diagnóza.
    load_rating             Hodnocení dvou hodnotitelů (měření).
    load_methods            Měření dvěma metodami (měření).
    read_measurement        Sloupce souboru CSV s měřením.
    plot_predictive_values  PPV a NPV v závislosti na prevalenci.
    plot_roc                ROC křivka s vyznačenými prahy.
    plot_bland_altman       Blandův–Altmanův graf.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import (MethodsData, RatingData, ScoreData, load_breast_cancer_feature,
                     load_methods, load_rating, read_measurement)
from .plotting import plot_bland_altman, plot_predictive_values, plot_roc

__all__ = ["ExperimentConfig", "load_config", "ScoreData", "RatingData", "MethodsData",
           "load_breast_cancer_feature", "load_rating", "load_methods", "read_measurement",
           "plot_predictive_values", "plot_roc", "plot_bland_altman"]
