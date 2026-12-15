"""Hlášky pipeline: bannery, [NENI HOTOVO], [CHYBA ...], [PRESKOCENO] a formát čísel ve
výpisu (předvyplněné). Značky v hranatých závorkách jsou bez diakritiky, aby se zobrazily
v každé konzoli."""

from __future__ import annotations

import math

WIDTH = 60
RELATIONS = {"two-sided": "≠", "less": "<", "greater": ">"}
METHOD_NAMES = {"none": "bez korekce", "bonferroni": "Bonferroni", "holm": "Holm",
                "fdr_bh": "Benjamini–Hochberg"}


def banner(title: str) -> None:
    """Vypíše nadpis oddělený řádky ``=``."""
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def report_not_done(exc: BaseException) -> None:
    """Nedokončený studentský úkol: ``[NENI HOTOVO] Úkol: …``."""
    print(f"[NENI HOTOVO] {exc}")


def report_implementation_error(exc: BaseException) -> None:
    """Chyba ve studentském kódu (jiná výjimka než ``NotImplementedError``)."""
    print(f"[CHYBA IMPLEMENTACE] {type(exc).__name__}: {exc}")


def report_data_error(exc: BaseException) -> None:
    """Data nelze načíst (chybějící soubor, chybná hodnota)."""
    print(f"[CHYBA DAT] {exc}")


def report_skipped(reason: str) -> None:
    """Fáze se přeskočila, protože jí chybí výsledek předchozí fáze."""
    print(f"[PRESKOCENO] {reason}")


class UnfinishedTasks:
    """Nedokončené úkoly za jeden běh pipeline (záložní výpočet není).

    Fáze, které chybí funkce z nedokončeného úkolu, se přeskočí. Hláška
    ``[NENI HOTOVO] Úkol: …`` se vypíše jen při prvním výskytu; každá přeskočená fáze
    vypíše ``[PRESKOCENO]``."""

    def __init__(self) -> None:
        self.reported: list[str] = []

    def skip_phase(self, exc: NotImplementedError, phase: str) -> None:
        """Vypíše hlášku úkolu (poprvé) a přeskočení fáze ``phase``."""
        message = str(exc)
        if message not in self.reported:
            self.reported.append(message)
            report_not_done(exc)
            report_skipped(f"{phase}: výpočet nepokračuje, chybí funkce z úkolu výše.")
        else:
            report_skipped(f"{phase}: výpočet nepokračuje, chybí funkce z nedokončeného "
                           "úkolu (hláška [NENI HOTOVO] výše).")

    def skip_line(self, exc: NotImplementedError, phase: str, what: str) -> None:
        """Vypíše hlášku úkolu (poprvé) a vynechání jednoho řádku výpisu ``what`` ve fázi
        ``phase``; zbytek fáze pokračuje (např. t-test bez míry účinku)."""
        message = str(exc)
        if message not in self.reported:
            self.reported.append(message)
            report_not_done(exc)
            report_skipped(f"{phase}: {what} se nevypíše, chybí funkce z úkolu výše.")
        else:
            report_skipped(f"{phase}: {what} se nevypíše, chybí funkce z nedokončeného "
                           "úkolu (hláška [NENI HOTOVO] výše).")


def fmt(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou tečkou (výpis, formát Pythonu);
    nekonečno jako ``inf`` / ``-inf``, malé p-hodnoty v exponentovém tvaru."""
    if math.isinf(value) or math.isnan(value):
        return str(value)
    if value != 0 and abs(value) < 1e-4:
        return f"{value:.{digits - 1}e}"
    return f"{value:#.{digits}g}".rstrip(".")


def relation(alternative: str) -> str:
    """Znak alternativní hypotézy pro výpis: two-sided → ≠, less → <, greater → >."""
    return RELATIONS[alternative]


def method_name(method: str) -> str:
    """Název korekce pro výpis: none → bez korekce, fdr_bh → Benjamini–Hochberg, …"""
    return METHOD_NAMES[method]
