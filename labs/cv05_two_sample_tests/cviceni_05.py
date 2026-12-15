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
    Cvičení 5: dva výběry (parametrické testy). Vstupní skript je jízdní řád cvičení;
    nastavení je v config.yaml.

    Fáze:
        1. Data: samci a samice z dat Palmer Penguins (nezávislé výběry) a párové
           měření z praxe (data/own/, jinak syntetická ukázka; data.measurement).
        2. Vlastní tabulka kritických hodnot rozdělení F (spst_lib/tables.py).
        3. F-test shody rozptylů a Leveneův test.
        4. Studentův a Welchův t-test, intervaly pro rozdíl středních hodnot, Cohenovo d.
        5. Permutační test rozdílu průměrů.
        6. Párový t-test a srovnání s analýzou jako dvou nezávislých výběrů.
        7. Simulace skutečné hladiny Studentova a Welchova testu při platné H0.
        8. Kontrola knihovny spst_lib proti scipy a uloženým číslům (test_data).

    Výpočty dělá vždy knihovna spst_lib; záložní výpočet není. Nedokončená funkce
    vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_05.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ExperimentConfig, TwoSamples, load_config, load_measurement,
                        load_public, plot_critical_region, plot_groups,
                        plot_null_distribution, plot_paired)
    from spst_lib.core import CriticalRegion, PermutationResult
    from spst_lib.tables import format_critical_table
    from src import (IndependentReport, PairedReport, TTestReport, VarianceReport,
                     mc_standard_error, rejection_rate, run_independent_test,
                     run_paired_test, run_variance_test, simulate_pvalues, verdict,
                     with_effect_size)
    from utils import (CheckResult, SimulationSummary, UnfinishedTasks, banner,
                       check_library, fmt, library_cases, relation, report_data_error,
                       report_implementation_error, report_skipped)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def phase_1_data(cfg: ExperimentConfig) -> tuple[TwoSamples | None, TwoSamples | None]:
    """Fáze 1 -- nezávislé výběry (Palmer Penguins) a párové měření; grafy dat."""
    banner("Faze 1: Data")
    data = cfg.data
    own_file, example_file = cfg.measurement_files
    samples: list[TwoSamples | None] = []
    for loader in (lambda: load_public(data.dataset, data.species, data.variable),
                   lambda: load_measurement(data.measurement, own_file, example_file)):
        try:
            sample = loader()
            print(f"Zdroj: {sample.label}, n = {sample.x.size} ({sample.names[0]}) "
                  f"a {sample.y.size} ({sample.names[1]})")
            if sample.notice:
                print(sample.notice)
            samples.append(sample)
        except (FileNotFoundError, ValueError) as exc:
            report_data_error(exc)
            samples.append(None)
    groups, pairs = samples
    graphs, plot = cfg.paths.graphs_dir, cfg.plotting
    if groups is not None:
        path = plot_groups(groups.x, groups.y, groups.names, groups.unit, data.variable,
                           plot.figsize, plot.dpi,
                           graphs / f"groups_{data.species}_{data.variable}.png")
        print(f"Graf uložen: {graphs.name}/{path.name}")
    if pairs is not None:
        path = plot_paired(pairs.x, pairs.y, pairs.names, pairs.unit, plot.figsize, plot.dpi,
                           graphs / f"paired_{data.measurement}.png")
        print(f"Graf uložen: {graphs.name}/{path.name}")
    return groups, pairs


def phase_2_table(cfg: ExperimentConfig, lib, tasks: UnfinishedTasks) -> np.ndarray | None:
    """Fáze 2 -- vlastní tabulka kritických hodnot rozdělení F (úkol critical_value)."""
    banner("Faze 2: Tabulka kritickych hodnot F")
    tab = cfg.tables
    try:
        lib.twosample.require_f_distribution()
        table = lib.tables.critical_table("f", tab.alphas, tab.dfs, tab.alternative)
        print(format_critical_table(table, "f", tab.alphas, tab.dfs, tab.alternative))
        return table
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def region_text(name: str, region: CriticalRegion) -> str:
    """Kritický obor na 3 desetinná místa jako ve statistických tabulkách."""
    parts = [f"{name} <= {region.low:.3f}"] if np.isfinite(region.low) else []
    if np.isfinite(region.high):
        parts.append(f"{name} >= {region.high:.3f}")
    return " nebo ".join(parts)


def phase_3_variance_test(cfg: ExperimentConfig, groups: TwoSamples | None, lib,
                          tasks: UnfinishedTasks) -> VarianceReport | None:
    """Fáze 3 -- F-test H0: sigma1² = sigma2² (úkol f_test) a Leveneův test."""
    banner("Faze 3: F-test shody rozptylu")
    if groups is None:
        report_skipped("Fáze 3 nemá data z fáze 1.")
        return None
    test = cfg.variance_test
    try:
        report = run_variance_test(groups.x, groups.y, test.alternative, test.alpha, lib)
        res, unit = report.result, groups.unit
        print(f"Data: {groups.label}; x = {groups.names[0]}, y = {groups.names[1]}")
        print(f"H0: sigma1² = sigma2², H1: sigma1² {relation(test.alternative)} sigma2² "
              f"(alternative = {test.alternative}), alfa = {test.alpha:g}")
        print(f"s1² = {fmt(report.variances[0])} {unit}², s2² = {fmt(report.variances[1])} "
              f"{unit}²")
        print(f"Předpoklad normality: Shapirův-Wilkův test p = "
              f"{fmt(report.normality_pvalues[0])} ({groups.names[0]}), "
              f"{fmt(report.normality_pvalues[1])} ({groups.names[1]})")
        print(f"F = s1²/s2² = {fmt(res.statistic)}, df = ({res.df1:g}, {res.df2:g}), "
              f"p = {fmt(res.pvalue)}")
        print(f"kritický obor: {region_text('F', report.region)}")
        print(f"Leveneův test (scipy, medián): p = {fmt(report.levene_pvalue)}")
        path = plot_critical_region("f", res.df, res.statistic, report.region.low,
                                    report.region.high, cfg.plotting.figsize, cfg.plotting.dpi,
                                    cfg.paths.graphs_dir / "ftest.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        print(f"Závěr F-testu: {verdict(res.pvalue, test.alpha)} na hladině "
              f"alfa = {test.alpha:g}.")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def df_text(df: float) -> str:
    """Stupně volnosti: celé číslo bez desetinných míst, Welchovy df na 4 platné číslice."""
    return f"{df:g}" if float(df).is_integer() else fmt(df)


def print_ttest(test: TTestReport, symbol: str, unit: str, alpha: float) -> None:
    """Výpis jednoho t-testu: statistika, p-hodnota, kritický obor, interval, závěr."""
    res = test.result
    level = f"{100 * (1 - alpha):g}"
    print(f"{test.name} t-test: t = {fmt(res.statistic)}, df = {df_text(res.df)}, "
          f"p = {fmt(res.pvalue)}")
    print(f"  kritický obor: {region_text('t', test.region)}")
    print(f"  {level}% IS pro {symbol}: ({fmt(test.interval.low)}; "
          f"{fmt(test.interval.high)}) {unit}")
    print(f"  závěr: {verdict(res.pvalue, alpha)} na hladině alfa = {alpha:g}")


def phase_4_mean_test(cfg: ExperimentConfig, groups: TwoSamples | None, lib,
                      tasks: UnfinishedTasks) -> IndependentReport | None:
    """Fáze 4 -- Studentův a Welchův t-test H0: mu1 = mu2 (úkol ttest_ind) a Cohenovo d
    (úkol cohen_d; bez něj se vynechá jen řádek míry účinku)."""
    banner("Faze 4: Studentuv a Welchuv t-test")
    if groups is None:
        report_skipped("Fáze 4 nemá data z fáze 1.")
        return None
    test = cfg.mean_test
    try:
        report = run_independent_test(groups.x, groups.y, test.alternative, test.alpha, lib)
        unit = groups.unit
        print(f"Data: {groups.label}; x = {groups.names[0]}, y = {groups.names[1]}")
        print(f"H0: mu1 = mu2, H1: mu1 {relation(test.alternative)} mu2 "
              f"(alternative = {test.alternative}), alfa = {test.alpha:g}")
        for i in range(2):
            print(f"{groups.names[i]}: n = {report.n[i]}, průměr = {fmt(report.means[i])} "
                  f"{unit}, s = {fmt(report.sds[i])} {unit}, Shapirův-Wilkův test "
                  f"p = {fmt(report.normality_pvalues[i])}")
        print(f"rozdíl průměrů = {fmt(report.means[0] - report.means[1])} {unit}")
        for ttest in (report.student, report.welch):
            print_ttest(ttest, "mu1 - mu2", unit, test.alpha)
        try:
            report = with_effect_size(report, groups.x, groups.y, lib)
            print(f"míra účinku: Cohenovo d = {fmt(report.effect_size)}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 4", "míra účinku (Cohenovo d)")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_permutation(cfg: ExperimentConfig, groups: TwoSamples | None,
                        rng: np.random.Generator, lib,
                        tasks: UnfinishedTasks) -> PermutationResult | None:
    """Fáze 5 -- permutační test se statistikou x̄ − ȳ (úkol permutation_test)."""
    banner("Faze 5: Permutacni test")
    if groups is None:
        report_skipped("Fáze 5 nemá data z fáze 1.")
        return None
    test = cfg.permutation_test
    print(f"{test.n_resamples} náhodných permutací, alternative = {test.alternative}, "
          f"seed {cfg.seed}")
    try:
        result = lib.twosample.permutation_test(groups.x, groups.y, rng, test.n_resamples,
                                                test.alternative)
        tails = 2 if test.alternative == "two-sided" else 1
        print(f"rozdíl průměrů x̄ - ȳ = {fmt(result.statistic)} {groups.unit}, "
              f"p = {fmt(result.pvalue)} (nejmenší možná p-hodnota "
              f"{tails}/(N + 1) = {fmt(tails / (test.n_resamples + 1))})")
        path = plot_null_distribution(result.null_distribution, result.statistic,
                                      groups.unit, cfg.plotting.figsize, cfg.plotting.dpi,
                                      cfg.paths.graphs_dir / "permutation.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        print(f"Závěr permutačního testu: {verdict(result.pvalue, test.alpha)} na hladině "
              f"alfa = {test.alpha:g}.")
        return result
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 5")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_paired_test(cfg: ExperimentConfig, pairs: TwoSamples | None, lib,
                        tasks: UnfinishedTasks) -> PairedReport | None:
    """Fáze 6 -- párový t-test H0: mu_d = 0 (úkol ttest_rel), míra účinku d_z (úkol
    cohen_d; bez něj se vynechá jen její řádek) a srovnání s analýzou týchž dat jako dvou
    nezávislých výběrů (úkol ttest_ind)."""
    banner("Faze 6: Parovy t-test")
    if pairs is None:
        report_skipped("Fáze 6 nemá párová data z fáze 1.")
        return None
    alternative, alpha = cfg.paired_hypothesis.alternative, cfg.paired_test.alpha
    try:
        report = run_paired_test(pairs.x, pairs.y, alternative, alpha, lib)
        unit = pairs.unit
        print(f"Data: {pairs.label}; d = {pairs.names[0]} - {pairs.names[1]}")
        print(f"H0: mu_d = 0, H1: mu_d {relation(alternative)} 0 "
              f"(alternative = {alternative}), alfa = {alpha:g}")
        print(f"n = {report.n} párů, průměr rozdílů = {fmt(report.mean_difference)} {unit}, "
              f"s_d = {fmt(report.sd_difference)} {unit}")
        print(f"Předpoklad normality rozdílů: Shapirův-Wilkův test "
              f"p = {fmt(report.normality_pvalue)}")
        print_ttest(report.paired, "mu_d", unit, alpha)
        try:
            report = with_effect_size(report, pairs.x, pairs.y, lib)
            print(f"míra účinku: d_z = průměr rozdílů / s_d = {fmt(report.effect_size)}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 6", "míra účinku (d_z)")
        wrong = report.unpaired
        print(f"Srovnání (chybná analýza): Studentův t-test, jako by výběry byly nezávislé: "
              f"t = {fmt(wrong.statistic)}, df = {df_text(wrong.df)}, p = {fmt(wrong.pvalue)}, "
              f"{verdict(wrong.pvalue, alpha)}")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 6")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_7_simulation(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                       tasks: UnfinishedTasks) -> SimulationSummary | None:
    """Fáze 7 -- skutečná hladina Studentova a Welchova testu při platné H0
    (úkol simulate_pvalues)."""
    banner("Faze 7: Simulace hladiny Studentova a Welchova testu")
    sim = cfg.simulation
    print(f"{sim.repetitions} dvojic výběrů: n1 = {sim.n1}, sigma1 = {sim.sigma1:g}; "
          f"n2 = {sim.n2}, sigma2 = {sim.sigma2:g}; H0: mu1 = mu2 platí, "
          f"alternative = {sim.alternative}, seed {cfg.seed}")
    try:
        pvalues = simulate_pvalues(rng, lib.twosample.ttest_ind, sim.n1, sim.n2, sim.sigma1,
                                   sim.sigma2, sim.repetitions, sim.alternative)
        summary = SimulationSummary(
            pvalues, sim.alpha,
            (rejection_rate(pvalues[:, 0], sim.alpha), rejection_rate(pvalues[:, 1], sim.alpha)),
            mc_standard_error(sim.alpha, sim.repetitions))
        tolerance = cfg.diagnostics.mc_tolerance
        print(f"Monte Carlo chyba podílu při přesné hladině: "
              f"{fmt(summary.standard_error, 2)}, práh {fmt(tolerance, 2)} násobku")
        for name, rate, deviation in zip(("Studentův", "Welchův"), summary.rates,
                                         summary.deviations):
            status = "v toleranci" if deviation <= tolerance else "mimo toleranci"
            print(f"{name} test: podíl p <= {sim.alpha:g} je {fmt(rate)} (očekáváno "
                  f"{sim.alpha:g}), odchylka {fmt(deviation, 2)} násobku Monte Carlo "
                  f"chyby: {status}")
        return summary
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 7")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_8_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 8 -- funkce spst_lib na pevných vstupech proti hotové funkci scipy, nebo
    proti uloženým číslům (test_data); nezávisí na předchozích fázích."""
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
            print(f"{result.function:<28} není hotová: {cause}")
        else:
            label = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<28} {label}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 05 -- DVA VYBERY -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    # Dva nezávislé proudy z jednoho seedu: výsledek simulace nezávisí na tom, zda
    # permutační test proběhl.
    permutation_rng, simulation_rng = np.random.default_rng(cfg.seed).spawn(2)
    groups, pairs = phase_1_data(cfg)
    phase_2_table(cfg, spst_lib, tasks)
    phase_3_variance_test(cfg, groups, spst_lib, tasks)
    phase_4_mean_test(cfg, groups, spst_lib, tasks)
    phase_5_permutation(cfg, groups, permutation_rng, spst_lib, tasks)
    phase_6_paired_test(cfg, pairs, spst_lib, tasks)
    phase_7_simulation(cfg, simulation_rng, spst_lib, tasks)
    phase_8_library(cfg, spst_lib)

    banner("CVICENI 05 -- konec")


if __name__ == "__main__":
    main()
