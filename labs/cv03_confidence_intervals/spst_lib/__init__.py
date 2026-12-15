"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core        Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe    Výběrový průměr a rozptyl (ze cvičení 2; zkopírujte svůj soubor).
    intervals   Intervaly spolehlivosti pro μ, σ², podíl a bootstrap (nový, cvičení 3).
"""

from . import core, describe, intervals

__all__ = ["core", "describe", "intervals"]
