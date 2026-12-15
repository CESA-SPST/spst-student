"""Balík dataio - nastavení, data, grafy, zpráva a hlášky do konzole (předvyplněné).

Veřejné API:
    Settings            Nastavení jednoho běhu (z konstant vstupního skriptu).
    check_settings      Kontrola nastavení se jménem konstanty v hlášce.
    StudyData           Data studie: hodnoty obou podmínek a jejich popis.
    load_study          Vlastní data (data/own), nebo syntetická ukázka.
    read_study          Načtení a kontrola souboru CSV studie.
    plot_study          Graf dat studie do graphs/.
    write_report        Kostra zprávy studie v Markdownu do graphs/.
    UnfinishedTasks     Hlášky nedokončených úkolů (každá jednou za běh).
    banner              Nadpis fáze.
    report_data_error   Hláška [CHYBA DAT] ….
    report_implementation_error  Hláška [CHYBA IMPLEMENTACE] ….
    report_skipped      Hláška [PRESKOCENO] ….
    fmt                 Číslo ve výpisu (4 platné číslice, desetinná tečka).
    relation            Znak alternativy pro výpis (≠, <, >).
"""

from .loader import StudyData, load_study, read_study
from .messages import (UnfinishedTasks, banner, fmt, relation, report_data_error,
                       report_implementation_error, report_skipped)
from .plotting import plot_study
from .report import write_report
from .settings import Settings, check_settings

__all__ = ["Settings", "check_settings", "StudyData", "load_study", "read_study",
           "plot_study", "write_report", "UnfinishedTasks", "banner", "report_data_error",
           "report_implementation_error", "report_skipped", "fmt", "relation"]
