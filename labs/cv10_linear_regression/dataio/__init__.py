"""Balík dataio - data a nastavení dovnitř, grafy ven (předvyplněný).

Veřejné API:
    ExperimentConfig    Kompletní konfigurace cvičení (typované dataclassy).
    load_config         Načte a ověří config.yaml.
    Pairs               Dvojice hodnot (x, y) a jejich popis.
    load_public         Dvě proměnné z dat Diabetes.
    load_diabetes_frame Celá data Diabetes (vícenásobná regrese).
    load_longley        Data Longley (kolinearita).
    load_measurement    Měření z praxe nebo z hodiny, případně syntetická ukázka.
    read_measurement    Hodnoty dvou sloupců souboru CSV.
    plot_band           Bodový graf s přímkou, intervalem spolehlivosti a predikčním
                        intervalem.
    plot_residuals      Rezidua proti vyrovnaným hodnotám a Q-Q graf.
    plot_loglog         Kyvadlo v původních a v logaritmických souřadnicích.
"""

from .config_manager import ExperimentConfig, load_config
from .loader import (Pairs, load_diabetes_frame, load_longley, load_measurement, load_public,
                     read_measurement)
from .plotting import plot_band, plot_loglog, plot_residuals

__all__ = ["ExperimentConfig", "load_config", "Pairs", "load_public", "load_diabetes_frame",
           "load_longley", "load_measurement", "read_measurement", "plot_band",
           "plot_residuals", "plot_loglog"]
