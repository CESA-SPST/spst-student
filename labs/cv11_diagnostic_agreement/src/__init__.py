"""Balík src - látka cvičení 11: volba prahu testu a proporcionální chyba metod.

Veřejné API:
    ThresholdChoice         Práh s největším Youdenovým indexem a jeho Se a Sp.
    classify                Binární test podle prahu (skóre ≥ práh).
    youden_threshold        Práh ROC křivky s největším Youdenovým indexem (úkol).
    ProportionalBias        Přímka rozdílů proti průměrům a test nulové směrnice.
    proportional_bias       Proporcionální chyba v Blandově–Altmanově grafu (úkol).

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .agreement import ProportionalBias, proportional_bias
from .threshold import ThresholdChoice, classify, youden_threshold

__all__ = ["ThresholdChoice", "classify", "youden_threshold", "ProportionalBias",
           "proportional_bias"]
