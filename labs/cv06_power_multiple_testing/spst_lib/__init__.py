"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core        Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe    Výběrový průměr a rozptyl (ze cvičení 2; zkopírujte své funkce).
    tables      Kritické hodnoty a p-hodnoty (ze cvičení 5; zkopírujte celý svůj soubor
                nebo jen funkce critical_value a p_value).
    onesample   Jednovýběrový t-test (ze cvičení 4; zkopírujte svou funkci ttest_1samp).
    power       Síla z-testu, rozsah výběru a binomický test (nový, cvičení 6).
    multiple    FWER a korekce pro mnohonásobné testování (nový, cvičení 6).
"""

from . import core, describe, multiple, onesample, power, tables

__all__ = ["core", "describe", "tables", "onesample", "power", "multiple"]
