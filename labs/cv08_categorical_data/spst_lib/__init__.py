"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core        Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    intervals   Interval spolehlivosti pro podíl (ze cvičení 3; zkopírujte svou funkci).
    tables      Kritické hodnoty a p-hodnoty (ze cvičení 4; zkopírujte své funkce).
    categorical χ² testy, McNemarův test, RR, OR a Cramérovo V (nový, cvičení 8).
"""

from . import categorical, core, intervals, tables

__all__ = ["core", "intervals", "tables", "categorical"]
