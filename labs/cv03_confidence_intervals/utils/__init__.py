"""Balík utils - orchestrace pipeline cvičení 3 (celý předvyplněný).

Veřejné API:
    MeansSummary            Souhrn simulovaných výběrových průměrů pro jedno n.
    CoverageSummary         Souhrn simulace pokrytí jednoho intervalu.
    UnfinishedTasks         Hlášky nedokončených úkolů (každá jednou za běh).
    CheckResult             Výsledek kontroly jedné funkce knihovny.
    check_library           Kontrola funkcí spst_lib proti scipy, statsmodels nebo uloženým číslům.
    library_cases           Porovnání pro funkce spst_lib, které cvičení volá.
    banner                  Nadpis fáze.
    report_not_done         Hláška [NENI HOTOVO] Úkol: ….
    report_implementation_error  Hláška [CHYBA IMPLEMENTACE] ….
    report_data_error       Hláška [CHYBA DAT] ….
    report_skipped          Hláška [PRESKOCENO] ….
    fmt                     Číslo ve výpisu (4 platné číslice, desetinná tečka).
    relation                Znak alternativy pro výpis (≠, <, >).
"""

from .containers import CoverageSummary, MeansSummary
from .library_check import CheckResult, check_library, library_cases
from .reporting import (UnfinishedTasks, banner, fmt, relation, report_data_error,
                        report_implementation_error, report_not_done, report_skipped)

__all__ = ["MeansSummary", "CoverageSummary", "UnfinishedTasks", "CheckResult",
           "check_library", "library_cases", "banner", "report_not_done",
           "report_implementation_error", "report_data_error", "report_skipped", "fmt",
           "relation"]
