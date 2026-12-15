"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core            Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe        Výběrový průměr a rozptyl (ze cvičení 2; zkopírujte své funkce).
    tables          Kritické hodnoty a p-hodnoty (ze cvičení 5; zkopírujte celý svůj soubor
                    nebo jen funkce critical_value a p_value).
    onesample       Jednovýběrový t-test (ze cvičení 4; zkopírujte svou funkci ttest_1samp).
    power           Binomický test (ze cvičení 6; zkopírujte svou funkci binomtest).
    anova           Tabulka jednofaktorové analýzy rozptylu a η² (nový, cvičení 7).
    nonparametric   Pořadí se shodami, znaménkový, Wilcoxonův, Mannův–Whitneyův
                    a Kruskalův–Wallisův test (nový, cvičení 7).
"""

from . import anova, core, describe, nonparametric, onesample, power, tables

__all__ = ["core", "describe", "tables", "onesample", "power", "anova", "nonparametric"]
