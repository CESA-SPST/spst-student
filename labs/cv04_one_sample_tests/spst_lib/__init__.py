"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core        Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe    Výběrový průměr a rozptyl (ze cvičení 2; zkopírujte svůj soubor).
    intervals   Intervaly spolehlivosti pro μ a σ² (ze cvičení 3; zkopírujte svůj soubor).
    tables      Kritické hodnoty, p-hodnoty a tabulka kritických hodnot (nový, cvičení 4).
    onesample   Jednovýběrový t-test a χ² test rozptylu (nový, cvičení 4).
"""

from . import core, describe, intervals, onesample, tables

__all__ = ["core", "describe", "intervals", "tables", "onesample"]
