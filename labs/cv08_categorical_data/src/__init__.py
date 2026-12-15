"""Balík src - látka cvičení 8: párová tabulka, Fisherův test, stratifikace, předpoklady.

Veřejné API:
    paired_table            Tabulka 2 × 2 párů ze dvou párových binárních výsledků (úkol).
    table_probability       Pravděpodobnost tabulky 2 × 2 při pevných okrajích (úkol).
    fisher_exact            Oboustranná p-hodnota Fisherova exaktního testu (úkol).
    as_strata               Kontrola stratifikovaných tabulek tvaru (K, 2, 2).
    crude_table             Souhrnná tabulka všech vrstev.
    mantel_haenszel_or      Mantelův–Haenszelův společný poměr šancí (úkol).
    ExpectedCheck           Souhrn očekávaných četností (předpoklad χ² testů).
    check_expected          Souhrn očekávaných četností pro zadaný práh.
    add_half                Korekce +0,5 tabulky s nulovou buňkou.

Modul extensions (rozšiřující úkoly, nepovinné) balík nenačítá; testy ho importují
přímo (src.extensions).
"""

from .assumptions import ExpectedCheck, add_half, check_expected
from .exact import fisher_exact, table_probability
from .paired import paired_table
from .stratified import as_strata, crude_table, mantel_haenszel_or

__all__ = ["paired_table", "table_probability", "fisher_exact", "as_strata", "crude_table",
           "mantel_haenszel_or", "ExpectedCheck", "check_expected", "add_half"]
