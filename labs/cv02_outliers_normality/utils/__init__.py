"""Balík utils - orchestrace pipeline cvičení 2 (celý předvyplněný).

Proč tento soubor existuje:
    Soubor __init__.py označuje složku utils za balík. Bez něj import
    ``from utils import banner`` skončí chybou ModuleNotFoundError.

Co tu je navíc:
    Řádky ``from .reporting import …`` jsou jen zkratka: funkce z modulů balíku jsou
    dostupné přímo jako ``utils.banner`` bez znalosti, ve kterém modulu leží.

Veřejné API:
    RuleCount               Počet hodnot za mezemi pravidla a jeho očekávání.
    RejectionSummary        Podíl zamítnutí testu normality podle rozsahu výběru.
    UnfinishedTasks         Hlášky nedokončených úkolů (každá jednou za běh).
    CheckResult             Výsledek kontroly jedné funkce knihovny.
    check_library           Kontrola funkcí spst_lib proti scipy nebo uloženým číslům.
    library_cases           Porovnání pro funkce spst_lib, které cvičení volá.
    banner                  Nadpis fáze.
    report_not_done         Hláška [NENI HOTOVO] Úkol: ….
    report_implementation_error  Hláška [CHYBA IMPLEMENTACE] ….
    report_data_error       Hláška [CHYBA DAT] ….
    report_skipped          Hláška [PRESKOCENO] ….
    fmt                     Číslo ve výpisu (4 platné číslice, desetinná tečka).
"""

from .containers import RejectionSummary, RuleCount
from .library_check import CheckResult, check_library, library_cases
from .reporting import (UnfinishedTasks, banner, fmt, report_data_error,
                        report_implementation_error, report_not_done, report_skipped)

__all__ = ["RuleCount", "RejectionSummary", "UnfinishedTasks", "CheckResult",
           "check_library", "library_cases", "banner", "report_not_done",
           "report_implementation_error", "report_data_error", "report_skipped", "fmt"]
