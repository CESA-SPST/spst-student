"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core        Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe    Výběrový průměr a rozptyl (ze cvičení 2; zkopírujte své funkce).
    intervals   Interval spolehlivosti pro μ (ze cvičení 3; zkopírujte svou funkci mean_ci).
    tables      Kritické hodnoty a p-hodnoty, nově rozdělení F (ze cvičení 4; zkopírujte jen
                funkce critical_value a p_value, ne celý soubor).
    onesample   Jednovýběrový t-test (ze cvičení 4; zkopírujte svou funkci ttest_1samp).
    twosample   Dvouvýběrové testy, Cohenovo d, permutační test (nový, cvičení 5).
"""

from . import core, describe, intervals, onesample, tables, twosample

__all__ = ["core", "describe", "intervals", "tables", "onesample", "twosample"]
