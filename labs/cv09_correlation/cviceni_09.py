# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 18:40:00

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
    Cvičení 9: korelace. Vstupní skript je jízdní řád cvičení; nastavení je
    v config.yaml.

    Fáze:
        1. Data: dvojice pro korelační analýzu (Palmer Penguins, nebo měření podle
           data.source), data Palmer Penguins se skupinami a Anscombeho kvarteto.
        2. Korelační analýza: Pearsonův koeficient, t-test H0: rho = 0, kritický obor,
           interval spolehlivosti přes Fisherovu z, Spearmanův koeficient, Kendallovo tau.
        3. Korelace v jednotlivých druzích tučňáků (Simpsonův paradox).
        4. Parciální korelace při pevné třetí proměnné.
        5. Anscombeho kvarteto a vlivné body.
        6. Regrese k průměru (simulace dvou měření).
        7. Kontrola knihovny spst_lib proti scipy a uloženým číslům (test_data).

    Výpočty dělá vždy knihovna spst_lib; záložní výpočet není. Nedokončená funkce
    vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_09.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ExperimentConfig, Pairs, load_anscombe, load_config, load_measurement,
                        load_public, plot_groups, plot_quartet, plot_retest, plot_scatter)
    from spst_lib.core import CriticalRegion
    from src import (CorrelationReport, GroupCorrelation, PartialReport, QuartetRow,
                     RetestSummary, by_group, critical_r, leave_one_out, most_influential,
                     quartet_row, run_correlation, run_partial, simulate_retest,
                     summarize_retest, verdict, with_interval, with_spearman)
    from utils import (CheckResult, UnfinishedTasks, banner, check_library, fmt,
                       library_cases, relation, report_data_error,
                       report_implementation_error, report_skipped)
    from utils.containers import LabData
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def label(pairs: Pairs, i: int) -> str:
    """Popisek proměnné s jednotkou pro graf."""
    return f"{pairs.names[i]} [{pairs.units[i]}]"


def phase_1_data(cfg: ExperimentConfig) -> LabData:
    """Fáze 1 -- dvojice pro korelační analýzu podle data.source, data Palmer Penguins
    (druh, proměnná z) a Anscombeho kvarteto; bodový graf."""
    banner("Faze 1: Data")
    data = cfg.data
    public = main = None
    try:
        public = load_public(data.dataset, data.species, data.x_variable, data.y_variable,
                             data.control_variable)
        print(f"Zdroj: {public.label}, n = {public.x.size} dvojic ({public.names[0]}, "
              f"{public.names[1]}; proměnná z: {public.control_name})")
        if public.notice:
            print(public.notice)
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
    if data.source == "public":
        main = public
    else:
        try:
            main = load_measurement(data.measurement, *cfg.measurement_files)
            print(f"Zdroj: {main.label}, n = {main.x.size} osob ({main.names[0]}, "
                  f"{main.names[1]})")
            if main.notice:
                print(main.notice)
        except (FileNotFoundError, ValueError) as exc:
            report_data_error(exc)
    quartet = load_anscombe()
    print(f"Anscombeho kvarteto: {len(quartet)} sady po "
          f"{next(iter(quartet.values()))[0].size} bodech")
    if main is not None:
        path = plot_scatter(main.x, main.y, label(main, 0), label(main, 1), None,
                            cfg.plotting.figsize, cfg.plotting.dpi,
                            cfg.paths.graphs_dir / f"scatter_{data.source}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
    return LabData(main, public, quartet)


def region_text(name: str, region: CriticalRegion) -> str:
    """Kritický obor na 3 desetinná místa jako ve statistických tabulkách."""
    parts = [f"{name} <= {region.low:.3f}"] if np.isfinite(region.low) else []
    if np.isfinite(region.high):
        parts.append(f"{name} >= {region.high:.3f}")
    return " nebo ".join(parts)


def phase_2_correlation(cfg: ExperimentConfig, main: Pairs | None, lib,
                        tasks: UnfinishedTasks) -> CorrelationReport | None:
    """Fáze 2 -- Pearsonův koeficient a t-test H0: rho = 0 (úkoly pearsonr,
    correlation_test), interval přes Fisherovu z (úkol fisher_ci) a Spearmanův koeficient
    (úkol spearmanr, převzatá funkce nonparametric.rankdata); bez nich se vynechá jen
    jejich řádek."""
    banner("Faze 2: Korelacni analyza")
    if main is None:
        report_skipped("Fáze 2 nemá data z fáze 1.")
        return None
    alpha, alternative = cfg.correlation_test.alpha, cfg.hypothesis.alternative
    try:
        report = run_correlation(main.x, main.y, alternative, alpha, lib)
        res = report.test
        print(f"Data: {main.label}; x = {main.names[0]} [{main.units[0]}], "
              f"y = {main.names[1]} [{main.units[1]}]")
        print(f"H0: rho = 0, H1: rho {relation(alternative)} 0 "
              f"(alternative = {alternative}), alfa = {alpha:g}")
        print(f"Předpoklad normality: Shapirův-Wilkův test p = "
              f"{fmt(report.normality_pvalues[0])} (x), {fmt(report.normality_pvalues[1])} (y)")
        print(f"Pearsonův koeficient r = {fmt(report.pearson.statistic)}, n = {report.n}")
        print(f"t = r·sqrt(n - 2)/sqrt(1 - r²) = {fmt(res.statistic)}, df = {res.df:g}, "
              f"p = {fmt(res.pvalue)}")
        print(f"kritický obor: {region_text('t', report.region)}, tj. |r| >= "
              f"{critical_r(report.region, report.n):.3f}")
        try:
            report = with_interval(report, lib)
            level = f"{100 * (1 - alpha):g}"
            print(f"{level}% IS pro rho (Fisherova z): ({fmt(report.interval.low)}; "
                  f"{fmt(report.interval.high)})")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 2", "interval spolehlivosti")
        try:
            report = with_spearman(report, main.x, main.y, lib)
            print(f"Spearmanův koeficient r_S = {fmt(report.spearman.statistic)}, "
                  f"p = {fmt(report.spearman.pvalue)}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 2", "Spearmanův koeficient")
        print(f"Kendallovo tau_b (scipy) = {fmt(report.kendall.statistic)}, "
              f"p = {fmt(report.kendall.pvalue)}")
        path = plot_scatter(main.x, main.y, label(main, 0), label(main, 1),
                            report.pearson.statistic, cfg.plotting.figsize, cfg.plotting.dpi,
                            cfg.paths.graphs_dir / f"correlation_{cfg.data.source}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        print(f"Závěr testu korelace: {verdict(res.pvalue, alpha)} na hladině alfa = {alpha:g}.")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_3_groups(cfg: ExperimentConfig, public: Pairs | None, lib,
                   tasks: UnfinishedTasks) -> list[GroupCorrelation] | None:
    """Fáze 3 -- Pearsonův koeficient ve všech datech Palmer Penguins a v každém druhu
    zvlášť (úkol pearsonr); Simpsonův paradox."""
    banner("Faze 3: Korelace v jednotlivych druzich")
    if public is None:
        report_skipped("Fáze 3 nemá data Palmer Penguins z fáze 1.")
        return None
    alternative, alpha = cfg.correlation_test.public.alternative, cfg.correlation_test.alpha
    try:
        groups = by_group(public.x, public.y, public.groups, alternative, lib)
        print(f"x = {public.names[0]}, y = {public.names[1]}; H1: rho "
              f"{relation(alternative)} 0, alfa = {alpha:g}")
        for group in groups:
            res = group.result
            print(f"{group.name:<14} n = {group.n:>3}, r = {fmt(res.statistic)}, "
                  f"p = {fmt(res.pvalue)}, {verdict(res.pvalue, alpha)}")
        path = plot_groups(public.x, public.y, public.groups, label(public, 0),
                           label(public, 1), cfg.plotting.figsize, cfg.plotting.dpi,
                           cfg.paths.graphs_dir / "groups.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        signs = {np.sign(g.result.statistic) for g in groups[1:]}
        if len(groups) > 2 and len(signs) == 1 and signs != {np.sign(groups[0].result.statistic)}:
            print("Ve všech skupinách má korelace opačné znaménko než ve všech datech "
                  "dohromady (Simpsonův paradox).")
        return groups
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_partial(cfg: ExperimentConfig, public: Pairs | None, lib,
                    tasks: UnfinishedTasks) -> PartialReport | None:
    """Fáze 4 -- parciální korelace x a y při pevném z (úkol partial_correlation)
    a její t-test (úkoly pearsonr, correlation_test)."""
    banner("Faze 4: Parcialni korelace")
    if public is None:
        report_skipped("Fáze 4 nemá data Palmer Penguins z fáze 1.")
        return None
    alternative, alpha = cfg.correlation_test.public.alternative, cfg.correlation_test.alpha
    try:
        report = run_partial(public.x, public.y, public.control, alternative, lib)
        res = report.test
        names = f"x = {public.names[0]}, y = {public.names[1]}, z = {public.control_name}"
        print(f"{public.label}; {names}")
        print(f"r_xy = {fmt(report.r_xy)}, r_xz = {fmt(report.r_xz)}, r_yz = {fmt(report.r_yz)}")
        print(f"parciální korelace r_xy.z = {fmt(report.partial)}")
        print(f"H0: rho_xy.z = 0, H1: rho_xy.z {relation(alternative)} 0: t = "
              f"{fmt(res.statistic)}, df = {res.df:g}, p = {fmt(res.pvalue)}, "
              f"{verdict(res.pvalue, alpha)}")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_quartet(cfg: ExperimentConfig, quartet: dict, lib,
                    tasks: UnfinishedTasks) -> list[QuartetRow] | None:
    """Fáze 5 -- souhrnné statistiky Anscombeho kvarteta (úkoly mean, var, pearsonr)
    a nejvlivnější bod každé sady (úkol leave_one_out; bez něj se vynechá jen tato
    část)."""
    banner("Faze 5: Anscombeho kvarteto a vlivne body")
    try:
        rows = [quartet_row(name, x, y, lib) for name, (x, y) in quartet.items()]
        print("sada   n   průměr x  průměr y  rozptyl x  rozptyl y        r")
        for row in rows:
            print(f"{row.name:>4} {row.n:>3} {fmt(row.mean_x):>10} {fmt(row.mean_y):>9} "
                  f"{fmt(row.var_x):>10} {fmt(row.var_y):>10} {fmt(row.r):>8}")
        path = plot_quartet(quartet, cfg.plotting.figsize, cfg.plotting.dpi,
                            cfg.paths.graphs_dir / "anscombe.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        try:
            for row in rows:
                x, y = quartet[row.name]
                influence = most_influential(x, y, row.r, leave_one_out(
                    x, y, lib.correlation.pearsonr))
                point = f"bod {influence.index + 1} ({influence.point[0]:g}; {influence.point[1]:g})"
                if np.isnan(influence.r_without):
                    print(f"sada {row.name}: nejvlivnější {point}; bez něj je x konstantní "
                          f"a r nelze spočítat")
                else:
                    print(f"sada {row.name}: nejvlivnější {point}; r bez něj = "
                          f"{fmt(influence.r_without)} (změna {fmt(influence.change)})")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 5", "řádek vlivných bodů")
        return rows
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 5")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_regression_to_mean(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                               tasks: UnfinishedTasks) -> RetestSummary | None:
    """Fáze 6 -- dvě měření téže skupiny osob (úkol simulate_retest): průměr nejlepších
    a nejhorších z prvního měření ve druhém měření."""
    banner("Faze 6: Regrese k prumeru")
    sim = cfg.regression_to_mean
    print(f"{sim.n} osob: skutečná hodnota N({sim.mean:g}; {sim.sd_true:g}²), chyba měření "
          f"N(0; {sim.sd_error:g}²), dvě měření; vybráno {100 * sim.top_fraction:g} % "
          f"nejlepších a nejhorších podle 1. měření; seed {cfg.seed}")
    try:
        first, second = simulate_retest(rng, sim.n, sim.mean, sim.sd_true, sim.sd_error)
        summary = summarize_retest(first, second, sim.top_fraction, sim.mean, sim.sd_true,
                                   sim.sd_error, lib)
        print(f"korelace měření: teoreticky rho = {fmt(summary.reliability)}, v simulaci "
              f"r = {fmt(summary.r)}")
        tolerance = cfg.diagnostics.mc_tolerance
        for group in summary.groups:
            status = "v toleranci" if group.deviation <= tolerance else "mimo toleranci"
            print(f"{group.name} ({group.count} osob): 1. měření {fmt(group.mean_first)}, "
                  f"2. měření {fmt(group.mean_second)}, očekáváno {fmt(group.predicted)} "
                  f"(odchylka {fmt(group.deviation, 2)} násobku Monte Carlo chyby: {status})")
        order = np.argsort(first, kind="stable")
        count = summary.groups[0].count
        top, bottom = np.zeros(first.size, bool), np.zeros(first.size, bool)
        top[order[-count:]], bottom[order[:count]] = True, True
        path = plot_retest(first, second, top, bottom, sim.mean, cfg.plotting.figsize,
                           cfg.plotting.dpi, cfg.paths.graphs_dir / "regression_to_mean.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return summary
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 6")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_7_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 7 -- funkce spst_lib na pevných vstupech proti hotové funkci scipy, nebo
    proti uloženým číslům (test_data); nezávisí na předchozích fázích."""
    banner("Faze 7: Kontrola knihovny spst_lib")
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
            print(f"{result.function:<29} není hotová: {cause}")
        else:
            text = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<29} {text}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 09 -- KORELACE -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    rng = np.random.default_rng(cfg.seed)
    data = phase_1_data(cfg)
    phase_2_correlation(cfg, data.main, spst_lib, tasks)
    phase_3_groups(cfg, data.public, spst_lib, tasks)
    phase_4_partial(cfg, data.public, spst_lib, tasks)
    phase_5_quartet(cfg, data.quartet, spst_lib, tasks)
    phase_6_regression_to_mean(cfg, rng, spst_lib, tasks)
    phase_7_library(cfg, spst_lib)

    banner("CVICENI 09 -- konec")


if __name__ == "__main__":
    main()
