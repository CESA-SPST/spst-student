"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Veřejné API (moduly):
    core           Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe       Průměr, rozptyl a kvantil (ze cvičení 2; zkopírujte své funkce).
    intervals      Interval spolehlivosti pro střední hodnotu (ze cvičení 3; zkopírujte
                   funkci mean_ci).
    tables         Kvantily, kritické hodnoty a p-hodnoty (ze cvičení 4 a 5; zkopírujte
                   funkce critical_value a p_value).
    onesample      Jednovýběrový t-test (ze cvičení 4; zkopírujte funkci ttest_1samp).
    twosample      Welchův a párový t-test, Cohenovo d (ze cvičení 5; zkopírujte své
                   funkce).
    power          Síla z-testu a rozsah výběru (ze cvičení 6; zkopírujte své funkce).
    nonparametric  Wilcoxonův a Mannův–Whitneyův test (ze cvičení 7; zkopírujte své
                   funkce).
"""

from . import core, describe, intervals, nonparametric, onesample, power, tables, twosample

__all__ = ["core", "describe", "intervals", "tables", "onesample", "twosample", "power",
           "nonparametric"]
