# -*- coding: utf-8 -*-

"""
Created on 08. 12. 2026 at 21:34:09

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
    Cvičení 4: jednovýběrové testy. Vstupní skript je jízdní řád cvičení; nastavení
    je v config.yaml.

    Fáze:
        1. Data: veřejná data Diabetes (data.source: public), nebo skok z místa
           (data.source: board); pro χ² test vždy hod na terč.
        2. Vlastní tabulka kritických hodnot (spst_lib/tables.py).
        3. Jednovýběrový t-test: hypotézy, statistika, p-hodnota, kritický obor,
           interval spolehlivosti, míra účinku a rozhodnutí třemi cestami.
        4. χ² test rozptylu se stejným postupem.
        5. Simulace rozdělení p-hodnot při platné H0 (src/pvalue_simulation.py).
        6. Kontrola knihovny spst_lib proti scipy a uloženým číslům (test_data).

    Výpočty dělá vždy knihovna spst_lib; záložní výpočet není. Nedokončená funkce
    vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_04.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ExperimentConfig, Sample, load_config, load_measurement, load_public,
                        plot_critical_region, plot_pvalues)
    from spst_lib.tables import format_critical_table
    from src import (HypothesisReport, decide, mc_standard_error, rejection_rate,
                     run_mean_test, run_variance_test, simulate_pvalues, verdict)
    from utils import (CheckResult, SimulationSummary, UnfinishedTasks, banner,
                       check_library, fmt, library_cases, relation, report_data_error,
                       report_implementation_error, report_skipped)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def phase_1_data(cfg: ExperimentConfig) -> tuple[Sample | None, Sample | None]:
    """Fáze 1 -- výběr pro t-test podle data.source a hod na terč pro χ² test."""
    banner("Faze 1: Data")
    samples: list[Sample | None] = []
    for loader in (lambda: load_public(cfg.data.dataset, cfg.data.variable)
                   if cfg.data.source == "public"
                   else load_measurement("jump", cfg.paths.jump_own_file,
                                         cfg.paths.jump_example_file),
                   lambda: load_measurement("throw", cfg.paths.throw_own_file,
                                            cfg.paths.throw_example_file)):
        try:
            sample = loader()
            print(f"Zdroj: {sample.label}, n = {sample.values.size}")
            if sample.notice:
                print(sample.notice)
            samples.append(sample)
        except (FileNotFoundError, ValueError) as exc:
            report_data_error(exc)
            samples.append(None)
    return samples[0], samples[1]


def phase_2_table(cfg: ExperimentConfig, lib, tasks: UnfinishedTasks) -> np.ndarray | None:
    """Fáze 2 -- vlastní tabulka kritických hodnot (úkol critical_value v spst_lib)."""
    banner("Faze 2: Tabulka kritickych hodnot")
    tab = cfg.tables
    try:
        table = lib.tables.critical_table(tab.dist, tab.alphas, tab.dfs, tab.alternative)
        print(format_critical_table(table, tab.dist, tab.alphas, tab.dfs, tab.alternative))
        return table
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def print_report(report: HypothesisReport, unit: str, symbol: str) -> None:
    """Výpis výsledku testu v pořadí: hypotézy → předpoklad → statistika → p-hodnota →
    kritický obor → interval spolehlivosti → míra účinku."""
    res = report.result
    unit0 = f"{unit}²" if report.parameter == "sigma2" else unit
    print(f"H0: {symbol} = {report.value0:g} {unit0}, "
          f"H1: {symbol} {relation(report.alternative)} {report.value0:g} {unit0} "
          f"(alternative = {report.alternative}), alfa = {report.alpha:g}")
    estimate = "průměr" if report.parameter == "mu" else "rozptyl s²"
    print(f"n = {report.n}, {estimate} = {fmt(report.estimate)} {unit0}, "
          f"s = {fmt(report.sd)} {unit}")
    print(f"Předpoklad normality: Shapirův-Wilkův test p = {fmt(report.normality_pvalue)}")
    name = "t" if report.parameter == "mu" else "chi2"
    print(f"{name} = {fmt(res.statistic)}, df = {res.df:g}, p = {fmt(res.pvalue)}")
    # Kritické hodnoty na 3 desetinná místa jako ve statistických tabulkách (STYLE).
    parts = [f"{name} <= {report.region.low:.3f}"] if np.isfinite(report.region.low) else []
    if np.isfinite(report.region.high):
        parts.append(f"{name} >= {report.region.high:.3f}")
    print(f"kritický obor: {' nebo '.join(parts)}")
    level = f"{100 * (1 - report.alpha):g}"
    print(f"{level}% IS pro {symbol}: ({fmt(report.interval.low)}; "
          f"{fmt(report.interval.high)}) {unit0}")
    effect = "d = (průměr - mu0)/s" if report.parameter == "mu" else "s²/sigma0²"
    print(f"míra účinku {effect} = {fmt(report.effect_size)}")


def print_decision(report: HypothesisReport) -> None:
    """Rozhodnutí třemi cestami (úkol decide) a slovní závěr."""
    res = report.result
    decision = decide(res.statistic, report.region, res.pvalue, report.alpha,
                      report.interval, report.value0)
    print(f"Rozhodnutí: kritický obor {'zamítá' if decision.by_region else 'nezamítá'}, "
          f"interval {'zamítá' if decision.by_interval else 'nezamítá'}, "
          f"p-hodnota {'zamítá' if decision.by_pvalue else 'nezamítá'}.")
    print(f"Závěr: {verdict(decision)} na hladině alfa = {report.alpha:g}.")


def phase_3_mean_test(cfg: ExperimentConfig, sample: Sample | None, lib,
                      tasks: UnfinishedTasks) -> HypothesisReport | None:
    """Fáze 3 -- jednovýběrový t-test H0: mu = mu0 (úkoly ttest_1samp a decide)."""
    banner("Faze 3: Jednovyberovy t-test")
    if sample is None:
        report_skipped("Fáze 3 nemá data z fáze 1.")
        return None
    hypothesis = cfg.hypothesis
    try:
        report = run_mean_test(sample.values, hypothesis.mu0, hypothesis.alternative,
                               cfg.mean_test.alpha, lib)
        print(f"Data: {sample.label}")
        print_report(report, sample.unit, "mu")
        path = plot_critical_region("t", report.result.df, report.result.statistic,
                                    report.region.low, report.region.high,
                                    cfg.plotting.figsize, cfg.plotting.dpi,
                                    cfg.paths.graphs_dir / f"ttest_{cfg.data.source}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        print_decision(report)
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_variance_test(cfg: ExperimentConfig, sample: Sample | None, lib,
                          tasks: UnfinishedTasks) -> HypothesisReport | None:
    """Fáze 4 -- χ² test rozptylu H0: sigma² = sigma0² (úkol chi2_var_test)."""
    banner("Faze 4: Chi-kvadrat test rozptylu")
    if sample is None:
        report_skipped("Fáze 4 nemá data hodu na terč z fáze 1.")
        return None
    test = cfg.variance_test
    try:
        report = run_variance_test(sample.values, test.var0, test.alternative, test.alpha,
                                   lib)
        print(f"Data: {sample.label}")
        print_report(report, sample.unit, "sigma²")
        path = plot_critical_region("chi2", report.result.df, report.result.statistic,
                                    report.region.low, report.region.high,
                                    cfg.plotting.figsize, cfg.plotting.dpi,
                                    cfg.paths.graphs_dir / "variance_test.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        print_decision(report)
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_simulation(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                       tasks: UnfinishedTasks) -> SimulationSummary | None:
    """Fáze 5 -- rozdělení p-hodnot t-testu při platné H0 (úkol simulate_pvalues)."""
    banner("Faze 5: Simulace p-hodnot pri platne H0")
    sim = cfg.simulation
    print(f"{sim.repetitions} výběrů rozsahu n = {sim.n}, rozdělení {sim.distribution}, "
          f"H0: mu = {sim.mu0:g} platí, alternative = {sim.alternative}, seed {cfg.seed}")
    try:
        pvalues = simulate_pvalues(rng, lib.onesample.ttest_1samp, sim.distribution, sim.n,
                                   sim.repetitions, sim.mu0, sim.sigma, sim.alternative)
        summary = SimulationSummary(pvalues, sim.alpha, rejection_rate(pvalues, sim.alpha),
                                    mc_standard_error(sim.alpha, sim.repetitions))
        tolerance = cfg.diagnostics.mc_tolerance
        print(f"podíl p <= {sim.alpha:g}: {fmt(summary.rate)} "
              f"(očekáváno {sim.alpha:g} při přesné hladině testu, "
              f"Monte Carlo chyba {fmt(summary.standard_error, 2)})")
        status = "v toleranci" if summary.deviation <= tolerance else "mimo toleranci"
        print(f"Odchylka od alfa je {fmt(summary.deviation, 2)} násobku Monte Carlo chyby "
              f"(práh {fmt(tolerance, 2)}): {status}.")
        path = plot_pvalues(pvalues, sim.alpha, cfg.plotting.figsize, cfg.plotting.dpi,
                            cfg.paths.graphs_dir / f"pvalues_{sim.distribution}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return summary
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 5")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 6 -- funkce spst_lib na pevných vstupech proti hotové funkci scipy, nebo
    proti uloženým číslům (test_data); nezávisí na předchozích fázích."""
    banner("Faze 6: Kontrola knihovny spst_lib")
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
            print(f"{result.function:<24} není hotová: {cause}")
        else:
            label = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<24} {label}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 04 -- JEDNOVYBEROVE TESTY -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    rng = np.random.default_rng(cfg.seed)
    mean_sample, throw_sample = phase_1_data(cfg)
    phase_2_table(cfg, spst_lib, tasks)
    phase_3_mean_test(cfg, mean_sample, spst_lib, tasks)
    phase_4_variance_test(cfg, throw_sample, spst_lib, tasks)
    phase_5_simulation(cfg, rng, spst_lib, tasks)
    phase_6_library(cfg, spst_lib)

    banner("CVICENI 04 -- konec")


if __name__ == "__main__":
    main()
