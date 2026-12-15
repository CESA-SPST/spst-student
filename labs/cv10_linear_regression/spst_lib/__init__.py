"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core         Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe     Výběrový průměr a rozptyl (ze cvičení 2; zkopírujte své funkce).
    tables       Kvantily, kritické hodnoty a p-hodnoty rozdělení t a F (ze cvičení 4
                 a 5; zkopírujte funkce critical_value a p_value).
    regression   Jednoduchá lineární regrese, interval spolehlivosti pro střední hodnotu
                 a predikční interval (nový, cvičení 10).
"""

from . import core, describe, regression, tables

__all__ = ["core", "describe", "tables", "regression"]
