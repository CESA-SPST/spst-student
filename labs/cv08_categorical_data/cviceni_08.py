# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 16:00:00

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
    Cvičení 8: kategoriální data. Vstupní skript je jízdní řád cvičení; nastavení je
    v config.yaml.

    Fáze:
        1. Data: tabulka pro test nezávislosti (Palmer Penguins, data.source: public,
           nebo dominantní ruka × dominantní oko, data.source: board), měření zásahů
           dominantní a nedominantní rukou, dominantní ruka × oko a China smoking.
        2. χ² test dobré shody (hod kostkou), očekávané četnosti a kritická hodnota.
        3. χ² test nezávislosti r × c a Cramérovo V.
        4. Tabulka 2 × 2 (ruka × oko): χ² s Yatesovou korekcí a bez ní, Fisherův test.
        5. McNemarův test zásahů dominantní a nedominantní rukou (párová data).
        6. Poměr rizik a poměr šancí s intervaly spolehlivosti.
        7. Stratifikace: poměry šancí v 8 městech, souhrnná tabulka a Mantelův–Haenszelův
           odhad (src/stratified.py).
        8. Kontrola knihovny spst_lib proti scipy, statsmodels a uloženým číslům.

    Výpočty dělá vždy knihovna spst_lib a balík src; záložní výpočet není. Nedokončená
    funkce vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_08.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ContingencyData, ExperimentConfig, PairedData, StrataData,
                        load_china_smoking, load_config, load_laterality, load_penguins,
                        load_throw, plot_forest, plot_goodness_of_fit, plot_profiles,
                        plot_proportions)
    from src import (add_half, check_expected, crude_table, fisher_exact, mantel_haenszel_or,
                     paired_table, table_probability)
    from utils import (CheckResult, McNemarSummary, StratifiedSummary, TwoByTwoSummary,
                       UnfinishedTasks, banner, check_library, fmt, library_cases,
                       report_data_error, report_implementation_error, report_skipped)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def interval_text(low: float, high: float) -> str:
    """Interval do výpisu: (dolní mez; horní mez)."""
    return f"({fmt(low)}; {fmt(high)})"


def verdict(pvalue: float, alpha: float) -> str:
    """Závěr testu do výpisu: p ≤ α zamítá H0."""
    return "H0 zamítáme" if pvalue <= alpha else "H0 nezamítáme"


def print_table(data: ContingencyData) -> None:
    """Kontingenční tabulka do výpisu s popisky řádků a sloupců."""
    width = max(8, *(len(label) + 2 for label in data.column_labels))
    first = max(len(data.row_name), *(len(label) for label in data.row_labels)) + 2
    corner = f"{data.row_name} \\ {data.column_name}"
    print(f"{corner:<{first + 4}}"
          + "".join(f"{label:>{width}}" for label in data.column_labels))
    for label, row in zip(data.row_labels, data.table):
        print(f"{label:<{first + 4}}" + "".join(f"{int(v):>{width}}" for v in row))


def print_expected(expected: np.ndarray, threshold: float) -> bool:
    """Očekávané četnosti a kontrola předpokladu χ² testu; vrátí, zda je splněný."""
    check = check_expected(expected, threshold)
    print("Očekávané četnosti: " + np.array2string(np.asarray(expected), precision=3,
                                                     floatmode="fixed", separator=", "))
    print(f"Nejmenší očekávaná četnost {fmt(check.minimum)}, pod {threshold:g}: "
          f"{check.below} z {check.cells} buněk; předpoklad χ² testu "
          f"{'je splněn' if check.satisfied else 'NENÍ splněn'}.")
    return check.satisfied


def phase_1_data(cfg: ExperimentConfig) -> tuple:
    """Fáze 1 -- tabulka pro test nezávislosti podle data.source, měření zásahů
    a laterality a stratifikovaná data China smoking."""
    banner("Faze 1: Data")
    paths = cfg.paths
    loaders = (
        lambda: (load_penguins(cfg.data.row, cfg.data.column) if cfg.data.source == "public"
                 else load_laterality(paths.laterality_own_file,
                                      paths.laterality_example_file)),
        lambda: load_laterality(paths.laterality_own_file, paths.laterality_example_file),
        lambda: load_throw(paths.throw_own_file, paths.throw_example_file,
                           cfg.throw.hit_radius_cm),
        load_china_smoking)
    loaded = []
    for loader in loaders:
        try:
            data = loader()
            if isinstance(data, PairedData):
                print(f"Zdroj: {data.label}, n = {data.first.size} osob")
            else:
                print(f"Zdroj: {data.label}")
            if getattr(data, "notice", None):
                print(data.notice)
            loaded.append(data)
        except (FileNotFoundError, ValueError) as exc:
            report_data_error(exc)
            loaded.append(None)
    return tuple(loaded)


def phase_2_goodness_of_fit(cfg: ExperimentConfig, lib, tasks: UnfinishedTasks):
    """Fáze 2 -- χ² test dobré shody (úkoly chi2_gof, critical_value, p_value)."""
    banner("Faze 2: Test dobre shody")
    gof = cfg.goodness_of_fit
    observed = np.array(gof.observed, dtype=float)
    weights = np.array(gof.weights, dtype=float)
    expected = observed.sum() * weights / weights.sum()
    labels = [str(i + 1) for i in range(observed.size)]
    try:
        print(f"Pozorované četnosti O: {list(gof.observed)}, n = {int(observed.sum())}")
        print("H0: kategorie mají pravděpodobnosti p_i = w_i / sum(w) "
              f"(w = {[f'{w:g}' for w in gof.weights]}), H1: alespoň jedna se liší; "
              f"alfa = {gof.alpha:g}")
        print_expected(expected, cfg.diagnostics.min_expected)
        result = lib.categorical.chi2_gof(observed, expected)
        region = lib.tables.critical_value("chi2", gof.alpha, "greater", result.df)
        print(f"chi2 = {fmt(result.statistic)}, df = {result.df:g}, p = {fmt(result.pvalue)}")
        # Kritické hodnoty na 3 desetinná místa jako ve statistických tabulkách.
        print(f"kritický obor: chi2 >= {region.high:.3f}")
        print(f"Závěr: {verdict(result.pvalue, gof.alpha)} na hladině alfa = {gof.alpha:g}.")
        path = plot_goodness_of_fit(observed, expected, labels, cfg.plotting.figsize,
                                    cfg.plotting.dpi, cfg.paths.graphs_dir / "goodness_of_fit.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return result
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_3_independence(cfg: ExperimentConfig, data: ContingencyData | None, lib,
                         tasks: UnfinishedTasks):
    """Fáze 3 -- χ² test nezávislosti r × c (úkoly expected_frequencies,
    chi2_independence) a Cramérovo V (úkol cramers_v)."""
    banner("Faze 3: Test nezavislosti")
    if data is None:
        report_skipped("Fáze 3 nemá data z fáze 1.")
        return None
    ind = cfg.independence
    try:
        print_table(data)
        print(f"H0: {data.row_name} a {data.column_name} jsou nezávislé, H1: jsou závislé; "
              f"alfa = {ind.alpha:g}")
        satisfied = print_expected(lib.categorical.expected_frequencies(data.table),
                                   cfg.diagnostics.min_expected)
        result = lib.categorical.chi2_independence(data.table, ind.correction)
        region = lib.tables.critical_value("chi2", ind.alpha, "greater", result.df)
        note = " (Yatesova korekce)" if ind.correction and result.df == 1 else ""
        print(f"chi2 = {fmt(result.statistic)}{note}, df = {result.df:g}, "
              f"p = {fmt(result.pvalue)}")
        print(f"kritický obor: chi2 >= {region.high:.3f}")
        print(f"Závěr: {verdict(result.pvalue, ind.alpha)} na hladině alfa = {ind.alpha:g}.")
        if not satisfied:
            print("Předpoklad není splněn, závěr χ² testu je jen orientační: u tabulky 2 × 2 "
                  "rozhoduje Fisherův test (fáze 4), jinak se slučují kategorie.")
        path = plot_profiles(data.table, data.row_labels, data.column_labels, data.row_name,
                             data.column_name, cfg.plotting.figsize, cfg.plotting.dpi,
                             cfg.paths.graphs_dir / f"profiles_{cfg.data.source}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        print(f"Cramérovo V = {fmt(lib.categorical.cramers_v(data.table))}")
        return result
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_two_by_two(cfg: ExperimentConfig, data: ContingencyData | None, lib,
                       tasks: UnfinishedTasks) -> TwoByTwoSummary | None:
    """Fáze 4 -- tabulka 2 × 2 ruka × oko: χ² bez korekce a s Yatesovou korekcí, Fisherův
    exaktní test (úkoly table_probability, fisher_exact v src/exact.py)."""
    banner("Faze 4: Tabulka 2 x 2 a Fisheruv test")
    if data is None:
        report_skipped("Fáze 4 nemá data z fáze 1.")
        return None
    alpha = cfg.independence.alpha
    try:
        print_table(data)
        print(f"H0: dominantní ruka a dominantní oko jsou nezávislé, H1: jsou závislé; "
              f"alfa = {alpha:g}")
        satisfied = print_expected(lib.categorical.expected_frequencies(data.table),
                                   cfg.diagnostics.min_expected)
        pearson = lib.categorical.chi2_independence(data.table, correction=False)
        yates = lib.categorical.chi2_independence(data.table, correction=True)
        region = lib.tables.critical_value("chi2", alpha, "greater", pearson.df)
        print(f"chi2 bez korekce = {fmt(pearson.statistic)}, p = {fmt(pearson.pvalue)}; "
              f"s Yatesovou korekcí = {fmt(yates.statistic)}, p = {fmt(yates.pvalue)}; "
              f"df = {pearson.df:g}")
        print(f"kritický obor: chi2 >= {region.high:.3f}")
        probability = table_probability(data.table)
        fisher = fisher_exact(data.table)
        print(f"Pravděpodobnost pozorované tabulky P = {fmt(probability)}; "
              f"Fisherův test p = {fmt(fisher)}")
        chosen, name = (yates.pvalue, "χ² test s Yatesovou korekcí") if satisfied else (
            fisher, "Fisherův exaktní test (předpoklad χ² testu není splněn)")
        print(f"Rozhoduje {name}: {verdict(chosen, alpha)} na hladině alfa = {alpha:g}.")
        return TwoByTwoSummary(pearson, yates, probability, fisher)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_mcnemar(cfg: ExperimentConfig, data: PairedData | None, lib,
                    tasks: UnfinishedTasks) -> McNemarSummary | None:
    """Fáze 5 -- McNemarův test párových zásahů (úkoly paired_table, mcnemar; podíly
    s intervaly z intervals.proportion_ci)."""
    banner("Faze 5: McNemaruv test")
    if data is None:
        report_skipped("Fáze 5 nemá data z fáze 1.")
        return None
    mc, est = cfg.mcnemar, cfg.estimation
    try:
        table = paired_table(data.first, data.second)
        n = int(table.sum())
        print("Páry (řádky dominantní ruka zásah/mine, sloupce nedominantní zásah/mine):")
        print(f"[[{table[0, 0]}, {table[0, 1]}], [{table[1, 0]}, {table[1, 1]}]], n = {n}")
        level = f"{100 * est.confidence_level:g}%"
        labels, estimates, lows, highs = [], [], [], []
        for label, hits in (("dominantní", table[0].sum()), ("nedominantní", table[:, 0].sum())):
            ci = lib.intervals.proportion_ci(int(hits), n, est.confidence_level,
                                             est.proportion_method)
            print(f"Podíl zásahů {label} rukou {int(hits)}/{n} = {fmt(hits / n)}, {level} IS "
                  f"({est.proportion_method}): {interval_text(ci.low, ci.high)}")
            labels.append(f"{label} ruka")
            estimates.append(hits / n)
            lows.append(ci.low)
            highs.append(ci.high)
        b, c = int(table[0, 1]), int(table[1, 0])
        print(f"Nesouhlasné páry: b = {b} (zásah jen dominantní), c = {c} (zásah jen "
              f"nedominantní); rozdíl podílů (b - c)/n = {fmt((b - c) / n)}")
        print(f"H0: podíl zásahů je pro obě ruce stejný, H1: liší se; alfa = {mc.alpha:g}")
        asymptotic = lib.categorical.mcnemar(table, exact=False, correction=mc.correction)
        region = lib.tables.critical_value("chi2", mc.alpha, "greater", 1)
        exact = lib.categorical.mcnemar(table, exact=True)
        print(f"chi2 = {fmt(asymptotic.statistic)} "
              f"({'s korekcí' if mc.correction else 'bez korekce'}), df = 1, "
              f"p = {fmt(asymptotic.pvalue)}; kritický obor: chi2 >= {region.high:.3f}")
        print(f"Exaktní test: min(b, c) = {exact.statistic:g} z b + c = {b + c}, "
              f"p = {fmt(exact.pvalue)}")
        chosen, name = ((exact.pvalue, "exaktní test") if mc.exact
                        else (asymptotic.pvalue, "χ² aproximace"))
        print(f"Rozhoduje {name}: {verdict(chosen, mc.alpha)} na hladině alfa = {mc.alpha:g}.")
        path = plot_proportions(labels, estimates, lows, highs, est.confidence_level,
                                cfg.plotting.figsize, cfg.plotting.dpi,
                                cfg.paths.graphs_dir / "hits_by_hand.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return McNemarSummary(table, asymptotic, exact)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 5")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_ratios(cfg: ExperimentConfig, data: ContingencyData | None, lib,
                   tasks: UnfinishedTasks) -> tuple | None:
    """Fáze 6 -- poměr rizik a poměr šancí s intervaly (úkoly relative_risk, odds_ratio;
    podíly z intervals.proportion_ci) pro dominantní oko P podle dominantní ruky."""
    banner("Faze 6: Pomer rizik a pomer sanci")
    if data is None:
        report_skipped("Fáze 6 nemá data z fáze 1.")
        return None
    est = cfg.estimation
    level = f"{100 * est.confidence_level:g}%"
    try:
        for label, row in zip(data.row_labels, data.table):
            ci = lib.intervals.proportion_ci(int(row[0]), int(row.sum()),
                                             est.confidence_level, est.proportion_method)
            print(f"Ruka {label}: dominantní oko P u {int(row[0])} z {int(row.sum())}, "
                  f"podíl {fmt(row[0] / row.sum())}, {level} IS {interval_text(ci.low, ci.high)}")
        table, corrected = add_half(data.table)
        if corrected:
            print("Tabulka má nulovou buňku: ke všem buňkám se přičte 0,5 (korekce +0,5).")
        rr = lib.categorical.relative_risk(table, est.confidence_level)
        odds = lib.categorical.odds_ratio(table, est.confidence_level)
        print(f"Poměr rizik (oko P, ruka P proti L) RR = {fmt(rr.estimate)}, {level} IS "
              f"{interval_text(rr.low, rr.high)}")
        print(f"Poměr šancí OR = {fmt(odds.estimate)}, {level} IS "
              f"{interval_text(odds.low, odds.high)}")
        contains = "obsahuje" if odds.low <= 1.0 <= odds.high else "neobsahuje"
        print(f"Interval pro OR {contains} hodnotu 1 (žádná asociace).")
        return rr, odds
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 6")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_7_stratified(cfg: ExperimentConfig, data: StrataData | None, lib,
                       tasks: UnfinishedTasks) -> StratifiedSummary | None:
    """Fáze 7 -- poměry šancí vrstev (úkol odds_ratio), souhrnná tabulka
    a Mantelův–Haenszelův odhad (úkol mantel_haenszel_or v src/stratified.py)."""
    banner("Faze 7: Stratifikace a Mantel-Haenszel")
    if data is None:
        report_skipped("Fáze 7 nemá data z fáze 1.")
        return None
    est = cfg.estimation
    level = f"{100 * est.confidence_level:g}%"
    try:
        print("Studie případů a kontrol: řádky kouřící, nekouřící; sloupce rakovina plic "
              "ano, ne. Poměr rizik se v ní neodhaduje (počet případů určil výzkumník).")
        strata = []
        for name, table in zip(data.names, data.tables):
            odds = lib.categorical.odds_ratio(table, est.confidence_level)
            print(f"{name:<10} [[{table[0, 0]}, {table[0, 1]}], [{table[1, 0]}, "
                  f"{table[1, 1]}]]  OR = {fmt(odds.estimate)}, {level} IS "
                  f"{interval_text(odds.low, odds.high)}")
            strata.append(odds)
        crude = lib.categorical.odds_ratio(crude_table(data.tables), est.confidence_level)
        print(f"Souhrnná tabulka (součet měst): OR = {fmt(crude.estimate)}, {level} IS "
              f"{interval_text(crude.low, crude.high)}")
        pooled = mantel_haenszel_or(data.tables)
        print(f"Mantelův-Haenszelův společný OR = {fmt(pooled)}")
        print(f"Poměr souhrnného a společného OR = {fmt(crude.estimate / pooled)}; hodnota "
              "daleko od 1 by znamenala, že souhrnná tabulka asociaci zkresluje.")
        path = plot_forest(data.names, [s.estimate for s in strata], [s.low for s in strata],
                           [s.high for s in strata], pooled, crude.estimate,
                           cfg.plotting.figsize, cfg.plotting.dpi,
                           cfg.paths.graphs_dir / "forest_china_smoking.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return StratifiedSummary(tuple(strata), crude, pooled)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 7")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_8_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 8 -- funkce spst_lib na pevných vstupech proti hotové funkci scipy nebo
    statsmodels, nebo proti uloženým číslům (test_data); nezávisí na předchozích fázích."""
    banner("Faze 8: Kontrola knihovny spst_lib")
    try:
        with np.load(cfg.paths.reference_file, allow_pickle=False) as data:
            reference = {key: data[key] for key in data.files}
    except (OSError, ValueError) as exc:
        report_data_error(exc)
        return None
    rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
    results = check_library(library_cases(lib, reference), rtol, atol)
    print(f"Tolerance: relativně {rtol:g}, absolutně {atol:g}.")
    for result in results:
        if result.status == "chyba":
            print(f"[CHYBA IMPLEMENTACE] {result.function}: {result.message}")
        elif result.status == "není hotová":
            # Text výjimky říká, která funkce chybí (i funkce volaná kontrolovanou).
            cause = result.message.removeprefix("Úkol:").strip()
            print(f"{result.function:<34} není hotová: {cause}")
        else:
            label = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<34} {label}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 08 -- KATEGORIALNI DATA -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    independence, laterality, throw, strata = phase_1_data(cfg)
    phase_2_goodness_of_fit(cfg, spst_lib, tasks)
    phase_3_independence(cfg, independence, spst_lib, tasks)
    phase_4_two_by_two(cfg, laterality, spst_lib, tasks)
    phase_5_mcnemar(cfg, throw, spst_lib, tasks)
    phase_6_ratios(cfg, laterality, spst_lib, tasks)
    phase_7_stratified(cfg, strata, spst_lib, tasks)
    phase_8_library(cfg, spst_lib)

    banner("CVICENI 08 -- konec")


if __name__ == "__main__":
    main()
