# -*- coding: utf-8 -*-

"""
Created on 13. 12. 2026 at 10:00:00

Author: Richard Redina
Email: 195715@vut.cz
Affiliation:
         International Clinical Research Center, Brno
         Brno University of Technology, Brno
GitHub: RicRedi

(._.)
 <|>
_/|_

Description:
    Cvičení 12: Mini-studie. Vstupní skript je jízdní řád studie; nastavení jsou
    konstanty na začátku souboru.

    Fáze:
        1. Plán studie: otázka, hypotézy a potřebný rozsah pro plánovaný účinek.
        2. Data: vlastní měření skupiny z data/own/, jinak syntetická ukázka (bez
           souboru skupiny s upozorněním); graf.
        3. Popis dat a síla pro plánovaný účinek při skutečném rozsahu.
        4. Předpoklady a volba testu podle pravidla z plánu (TEST_RULE).
        5. Test: hlavní test s odhadem, intervalem a mírou účinku, citlivostní test.
        6. Kostra zprávy studie v Markdownu (graphs/study_report.md).

    Výpočty dělá vždy knihovna spst_lib; záložní výpočet není. Nedokončená funkce
    vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_12.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

try:
    import spst_lib
    from dataio import (Settings, StudyData, UnfinishedTasks, banner, check_settings, fmt,
                        load_study, plot_study, relation, report_data_error,
                        report_implementation_error, report_skipped, write_report)
    from src import (TEST_NAMES, Summary, TestReport, choose_test, counterpart,
                     describe_study, normality_pvalues, planned_power, rank_test,
                     required_sample_size, run_test, sizes)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)

# =========================================================================================
# Nastavení: chcete-li vyzkoušet jinou variantu, měňte tyto konstanty, ne kód níže.
# =========================================================================================

DATA_SOURCE = "example"     # example = syntetická ukázka | own = data skupiny (data/own)
DESIGN = "paired"           # paired = obě podmínky u týchž osob | independent = dvě skupiny
CONDITIONS = ("dominant", "nondominant")    # podmínka 1 a 2 (hodnoty sloupce condition)
QUESTION = "Liší se reakční doba měřená padajícím pravítkem mezi dominantní a nedominantní rukou?"
VALUE_LABEL = "dráha pádu pravítka"         # měřená veličina (sloupec value)
VALUE_UNIT = "cm"           # jednotka sloupce value
ALTERNATIVE = "two-sided"   # two-sided | less | greater (podmínka 1 proti podmínce 2)
ALPHA = 0.05                # hladina významnosti
TEST_RULE = "auto"          # auto = pravidlo z README, sekce 5.3 | rank = pořadový test (plán)
PLANNED_EFFECT = 0.8        # plánovaný standardizovaný účinek d (u párového designu d_z)
TARGET_POWER = 0.8          # požadovaná síla testu pro plánovaný účinek

HERE = Path(__file__).resolve().parent
OWN_FILE = HERE / "data" / "own" / "study.csv"      # data skupiny (git je ignoruje)
EXAMPLE_FILES = {                                   # syntetické ukázky podle designu
    "paired": HERE / "data" / "study_paired_example.csv",
    "independent": HERE / "data" / "study_independent_example.csv",
}
GRAPHS_DIR = HERE / "graphs"                        # graf a kostra zprávy


def settings_from_constants() -> Settings:
    """Nastavení z konstant na začátku souboru (čtou se až při volání)."""
    return Settings(DATA_SOURCE, DESIGN, CONDITIONS, QUESTION, VALUE_LABEL, VALUE_UNIT,
                    ALTERNATIVE, ALPHA, PLANNED_EFFECT, TARGET_POWER, OWN_FILE,
                    EXAMPLE_FILES, GRAPHS_DIR, TEST_RULE)


def decision(pvalue: float, alpha: float) -> str:
    """Slovní rozhodnutí testu na hladině alfa."""
    return "H0 zamítáme" if pvalue <= alpha else "H0 nezamítáme"


def unit_text(design: str) -> str:
    """Jednotka rozsahu pro výpis plánu."""
    return "párů" if design == "paired" else "osob v každé skupině"


def phase_1_plan(cfg: Settings, lib, tasks: UnfinishedTasks) -> dict[str, float]:
    """Fáze 1 -- otázka a hypotézy z nastavení, potřebný rozsah (úkol
    required_sample_size)."""
    banner("Faze 1: Plan studie")
    first, second = cfg.conditions
    print(f"Otázka: {cfg.question}")
    print(f"H0: {cfg.value_label} se mezi podmínkami {first} a {second} neliší")
    print(f"H1: {first} {relation(cfg.alternative)} {second} (alternativa {cfg.alternative})")
    design = "párový (obě podmínky u týchž osob)" if cfg.design == "paired" \
        else "dvě nezávislé skupiny"
    print(f"Design: {design}; hladina alfa = {fmt(cfg.alpha)}")
    plan: dict[str, float] = {}
    try:
        n = required_sample_size(lib, cfg.design, cfg.planned_effect, cfg.target_power,
                                 cfg.alpha, cfg.alternative)
        print(f"Potřebný rozsah pro d = {fmt(cfg.planned_effect)} a sílu "
              f"{fmt(cfg.target_power)} (z-aproximace): {n} {unit_text(cfg.design)}")
        plan["n"] = n
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 1 (potřebný rozsah)")
    except Exception as exc:
        report_implementation_error(exc)
    return plan


def phase_2_data(cfg: Settings) -> StudyData | None:
    """Fáze 2 -- data studie a graf."""
    banner("Faze 2: Data")
    try:
        data = load_study(cfg)
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
        return None
    if data.notice:
        print(data.notice)
    print(f"Zdroj: {data.label}")
    first, second = data.conditions
    if data.design == "paired":
        print(f"Počet párů n = {data.x.size} (podmínky {first} a {second})")
    else:
        print(f"Rozsahy skupin: {first} n1 = {data.x.size}, {second} n2 = {data.y.size}")
    path = plot_study(data, cfg.graphs_dir / "study.png")
    print(f"Graf uložen: {cfg.graphs_dir.name}/{path.name}")
    return data


def phase_3_description(cfg: Settings, data: StudyData | None, plan: dict[str, float], lib,
                        tasks: UnfinishedTasks) -> list[Summary] | None:
    """Fáze 3 -- souhrny podmínek (spst_lib.describe) a síla pro plánovaný účinek při
    skutečném rozsahu (úkol planned_power). Obě části jsou na sobě nezávislé: síla
    potřebuje jen rozsahy, ne popis dat."""
    banner("Faze 3: Popis dat")
    if data is None:
        report_skipped("Fáze 3 nemá data z fáze 2.")
        return None
    summaries = None
    try:
        summaries = describe_study(lib, data)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3 (popis dat)")
    except Exception as exc:
        report_implementation_error(exc)
    if summaries is not None:
        print(f"{'soubor':<32}{'n':>4}{'průměr':>10}{'sm. odch.':>11}{'medián':>10}"
              f"  [{data.value_unit}]")
        for s in summaries:
            print(f"{s.label:<32}{s.n:>4}{fmt(s.mean):>10}{fmt(s.sd):>11}{fmt(s.median):>10}")
    try:
        power = planned_power(lib, cfg.design, cfg.planned_effect, sizes(data), cfg.alpha,
                              cfg.alternative)
        print(f"Síla pro plánovaný účinek d = {fmt(cfg.planned_effect)} při skutečném "
              f"rozsahu (z-aproximace): {fmt(power)}")
        plan["power"] = power
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3 (síla při skutečném rozsahu)")
    except Exception as exc:
        report_implementation_error(exc)
    return summaries


def phase_4_choice(cfg: Settings, data: StudyData | None,
                   tasks: UnfinishedTasks) -> tuple[str | None, tuple[float, ...]]:
    """Fáze 4 -- Shapirův–Wilkův test (scipy) a volba testu: pravidlo z README, sekce 5.3
    (úkol choose_test), nebo pořadový test, který vynutil plán (TEST_RULE = "rank")."""
    banner("Faze 4: Predpoklady a volba testu")
    if data is None:
        report_skipped("Fáze 4 nemá data z fáze 2.")
        return None, ()
    pvalues = normality_pvalues(data)
    labels = ["rozdíly párů"] if data.design == "paired" else list(data.conditions)
    print("Normalita (Shapirův–Wilkův test, H0: normální rozdělení):")
    for label, pvalue, n in zip(labels, pvalues, sizes(data)):
        text = "test nelze provést" if math.isnan(pvalue) else f"p = {fmt(pvalue)}"
        print(f"  {label} (n = {n}): {text}")
    if cfg.test_rule == "rank":
        test = rank_test(data.design)
        print(f"Hlavní test předepsaný plánem (TEST_RULE = \"rank\"): {TEST_NAMES[test]}")
    else:
        try:
            test = choose_test(data.design, pvalues, sizes(data), cfg.alpha)
        except NotImplementedError as exc:
            tasks.skip_phase(exc, "Fáze 4")
            return None, pvalues
        except Exception as exc:
            report_implementation_error(exc)
            return None, pvalues
        print(f"Hlavní test podle pravidla z plánu: {TEST_NAMES[test]}")
    print(f"Citlivostní analýza: {TEST_NAMES[counterpart(test)]}")
    return test, pvalues


def print_report(report: TestReport, unit: str) -> None:
    """Výpis jednoho testu: statistika, p-hodnota, odhad, interval a míra účinku."""
    df = "" if math.isnan(report.df) else f", df = {fmt(report.df)}"
    print(f"  {report.statistic_label} = {fmt(report.statistic)}{df}, "
          f"p = {fmt(report.pvalue)} ({report.method})")
    print(f"  {report.estimate_label}: {fmt(report.estimate)} {unit}")
    if report.ci is not None:
        level = round(100 * (1 - report.alpha))
        print(f"  {level}% interval spolehlivosti: ({fmt(report.ci.low)}; "
              f"{fmt(report.ci.high)}) {unit}")
    print(f"  {report.effect_label}: {fmt(report.effect)}")


def phase_5_test(cfg: Settings, data: StudyData | None, test: str | None, lib,
                 tasks: UnfinishedTasks) -> tuple[TestReport | None, TestReport | None]:
    """Fáze 5 -- hlavní a citlivostní test (spst_lib.twosample, nonparametric,
    intervals, tables)."""
    banner("Faze 5: Test")
    if data is None or test is None:
        report_skipped("Fáze 5 nemá data z fáze 2 nebo zvolený test z fáze 4.")
        return None, None
    try:
        primary = run_test(lib, test, data, cfg.alternative, cfg.alpha)
        secondary = run_test(lib, counterpart(test), data, cfg.alternative, cfg.alpha)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 5")
        return None, None
    except Exception as exc:
        report_implementation_error(exc)
        return None, None
    first, second = data.conditions
    print(f"Hlavní test: {TEST_NAMES[primary.test]} ({first} − {second})")
    print_report(primary, data.value_unit)
    print(f"  Rozhodnutí na hladině {fmt(cfg.alpha)}: {decision(primary.pvalue, cfg.alpha)}")
    print(f"Citlivostní analýza: {TEST_NAMES[secondary.test]}")
    print_report(secondary, data.value_unit)
    same = primary.reject == secondary.reject
    print(f"  Rozhodnutí: {decision(secondary.pvalue, cfg.alpha)} "
          f"({'shoda s hlavním testem' if same else 'liší se od hlavního testu'})")
    if data.notice:
        print("Upozornění: výsledek je ze syntetické ukázky, ne z dat skupiny.")
    return primary, secondary


def phase_6_report(cfg: Settings, data: StudyData | None, plan: dict[str, float],
                   summaries: list[Summary] | None, test: str | None,
                   pvalues: tuple[float, ...], primary: TestReport | None,
                   secondary: TestReport | None) -> None:
    """Fáze 6 -- kostra zprávy v Markdownu s čísly, která jsou k dispozici."""
    banner("Faze 6: Zprava")
    if data is None:
        report_skipped("Fáze 6 nemá data z fáze 2.")
        return
    path = write_report(cfg.graphs_dir / "study_report.md", cfg, data, plan, summaries or [],
                        test, pvalues, primary, secondary, TEST_NAMES)
    print(f"Kostra zprávy uložena: {cfg.graphs_dir.name}/{path.name}")
    if data.notice:
        print("Upozornění: kostra zprávy je ze syntetické ukázky, ne z dat skupiny; "
              "zprávu studie z ní nepište.")
    else:
        print("Doplňte měření, závěr a omezení (README, sekce 5.5).")


def main(cfg: Settings | None = None) -> None:
    """Spustí fáze v pořadí; bez argumentu s nastavením z konstant na začátku souboru."""
    banner("CVICENI 12 -- MINI-STUDIE -- start")
    cfg = cfg or settings_from_constants()
    try:
        check_settings(cfg)
    except ValueError as e:
        print(f"[CHYBA NASTAVENI] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    plan = phase_1_plan(cfg, spst_lib, tasks)
    data = phase_2_data(cfg)
    summaries = phase_3_description(cfg, data, plan, spst_lib, tasks)
    test, pvalues = phase_4_choice(cfg, data, tasks)
    primary, secondary = phase_5_test(cfg, data, test, spst_lib, tasks)
    phase_6_report(cfg, data, plan, summaries, test, pvalues, primary, secondary)

    banner("CVICENI 12 -- konec")


if __name__ == "__main__":
    main()
