"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core         Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe     Výběrový průměr a rozptyl (ze cvičení 2; zkopírujte své funkce).
    tables       Kvantily, kritické hodnoty a p-hodnoty (ze cvičení 4 a 5; zkopírujte
                 funkce critical_value a p_value).
    nonparametric  Pořadí se shodami (ze cvičení 7; zkopírujte funkci rankdata).
    correlation  Pearsonův a Spearmanův koeficient, test korelace, interval přes
                 Fisherovu z (nový, cvičení 9).
"""

from . import core, correlation, describe, nonparametric, tables

__all__ = ["core", "describe", "tables", "nonparametric", "correlation"]
