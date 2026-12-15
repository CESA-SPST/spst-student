"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core        Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    intervals   Interval spolehlivosti pro podíl (ze cvičení 3; zkopírujte svou funkci).
    diagnostic  Senzitivita, specificita, prediktivní hodnoty, ROC, kappa a meze shody
                (nový, cvičení 11).
"""

from . import core, diagnostic, intervals

__all__ = ["core", "intervals", "diagnostic"]
