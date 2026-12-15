"""Balík spst_lib - vlastní knihovna statistických funkcí předmětu SPST (spst-lib).

Proč tento soubor existuje:
    Soubor __init__.py označuje složku spst_lib za balík. Bez něj import
    ``from spst_lib import describe`` skončí chybou ModuleNotFoundError.

Co tu je navíc:
    Řádek ``from . import describe`` je jen zkratka: po ``import spst_lib`` je modul
    dostupný jako ``spst_lib.describe`` bez dalšího importu. V dalších cvičeních přibude
    do tohoto řádku nový modul (zadání cvičení to vždy výslovně uvede).

Veřejné API (moduly):
    core        Přepravky výsledků a kontroly vstupů (předvyplněný, nekopíruje se).
    describe    Průměr, rozptyl, kvantil, IQR a MAD (nový, cvičení 2; funkce ze cvičení 1).
    outliers    Pravidla pro odlehlé hodnoty, Grubbsův test, body Q-Q grafu, winsorizace
                (nový, cvičení 2).
"""

from . import core, describe, outliers

__all__ = ["core", "describe", "outliers"]
