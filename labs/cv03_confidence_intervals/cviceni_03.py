# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 11:20:00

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
    Cvičení 3: výběrová rozdělení a intervaly spolehlivosti. Vstupní skript je jízdní
    řád cvičení; nastavení je v config.yaml.

    Fáze:
        1. Data: syntetický výběr ze známého rozdělení (data.source: synthetic), nebo
           měření času z tabule (data.source: board).
        2. Odhady x̄, s, směrodatná chyba a intervaly spolehlivosti pro μ, σ² a σ;
           obsahuje interval pro μ skutečnou hodnotu?
        3. Waldův a Wilsonův interval pro podíl hodnot menších než skutečná hodnota.
        4. Percentilový bootstrap a srovnání s intervalem z t-rozdělení.
        5. Výběrové rozdělení průměru simulací (centrální limitní věta, src/sampling.py).
        6. Pokrytí intervalů simulací (src/coverage.py).
        7. Kontrola knihovny spst_lib proti scipy, statsmodels a uloženým číslům.

    Výpočty dělá vždy knihovna spst_lib; záložní výpočet není. Nedokončená funkce
    vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují. Každá fáze se simulací dostane vlastní generátor odvozený ze seedu,
    takže její výsledek nezávisí na tom, zda předchozí fáze proběhly.

    Spuštění z adresáře cvičení: python cviceni_03.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ExperimentConfig, Sample, load_config, load_measurement,
                        plot_coverage, plot_interval, plot_means, synthetic_sample)
    from src import (EstimationReport, count_below, count_drawer, coverage_rate, covers,
                     draw_sample, estimate, exact_proportion_coverage, mc_standard_error,
                     population_sd, sample_drawer, simulate_intervals, simulate_means,
                     skewness, statistic_function)
    from utils import (CheckResult, CoverageSummary, MeansSummary, UnfinishedTasks, banner,
                       check_library, fmt, library_cases, report_data_error,
                       report_implementation_error, report_skipped)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def interval_text(low: float, high: float) -> str:
    """Interval do výpisu: (dolní mez; horní mez)."""
    return f"({fmt(low)}; {fmt(high)})"


def width_text(ci, unit: str) -> str:
    """Šířka oboustranného intervalu do výpisu; jednostranný interval šířku nemá."""
    if math.isinf(ci.low) or math.isinf(ci.high):
        return ""
    return f", šířka {fmt(ci.high - ci.low)} {unit}"


def coverage_text(summary: CoverageSummary, status: str) -> str:
    """Řádek výpisu fáze 6: simulované pokrytí proti spolehlivosti, nebo (je-li známé
    přesné pokrytí) přesné pokrytí proti spolehlivosti a simulace proti přesnému pokrytí."""
    deviation = fmt(summary.deviation, 2)
    if summary.exact is None:
        return (f"{summary.label:<18} pokrytí {fmt(summary.rate)}; odchylka od "
                f"{summary.nominal:g} je {deviation} násobku Monte Carlo chyby: {status}")
    difference = summary.exact_difference
    if difference == 0:
        compared = f"rovná se {summary.nominal:g}"
    else:
        side = "nižší" if difference < 0 else "vyšší"
        compared = f"o {fmt(abs(difference))} {side} než {summary.nominal:g}"
    return (f"{summary.label:<18} přesné pokrytí {fmt(summary.exact)}, {compared}; simulace "
            f"{fmt(summary.rate)} se od přesného liší o {deviation} násobku Monte Carlo "
            f"chyby: simulace {status}")


def phase_1_data(cfg: ExperimentConfig, rng: np.random.Generator) -> Sample | None:
    """Fáze 1 -- syntetický výběr ze známého rozdělení, nebo měření z tabule."""
    banner("Faze 1: Data")
    try:
        if cfg.data.source == "synthetic":
            pop = cfg.data.population
            values = draw_sample(rng, pop.distribution, pop.mean, pop.sd, cfg.data.n)
            sample = synthetic_sample(values, pop.distribution, pop.mean,
                                      population_sd(pop.distribution, pop.mean, pop.sd))
        else:
            sample = load_measurement(cfg.paths.own_file, cfg.paths.example_file)
        print(f"Zdroj: {sample.label}, n = {sample.values.size}")
        if sample.notice:
            print(sample.notice)
        return sample
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
    return None


def phase_2_estimation(cfg: ExperimentConfig, sample: Sample | None, lib,
                       tasks: UnfinishedTasks) -> EstimationReport | None:
    """Fáze 2 -- odhady a intervaly pro μ, σ² a σ (úkoly mean_ci, var_ci); obsahuje
    interval pro μ skutečnou hodnotu (úkol covers)?"""
    banner("Faze 2: Odhady a intervaly spolehlivosti")
    if sample is None:
        report_skipped("Fáze 2 nemá data z fáze 1.")
        return None
    est = cfg.estimation
    try:
        report = estimate(sample.values, est.confidence_level, est.alternative, lib)
        unit, level = sample.unit, f"{100 * est.confidence_level:g}%"
        print(f"n = {report.n}, průměr = {fmt(report.mean)} {unit}, "
              f"s = {fmt(report.sd)} {unit}")
        print(f"směrodatná chyba průměru s/sqrt(n) = {fmt(report.standard_error)} {unit}")
        print(f"{level} IS pro mu (alternative = {est.alternative}): "
              f"{interval_text(report.mean_interval.low, report.mean_interval.high)} {unit}")
        print(f"{level} IS pro sigma²: "
              f"{interval_text(report.var_interval.low, report.var_interval.high)} {unit}²")
        print(f"{level} IS pro sigma: "
              f"{interval_text(report.sd_interval.low, report.sd_interval.high)} {unit}")
        reference = cfg.reference_value
        path = plot_interval(sample.values, report.mean, report.mean_interval.low,
                             report.mean_interval.high, reference, est.confidence_level,
                             unit, cfg.plotting.figsize, cfg.plotting.dpi,
                             cfg.paths.graphs_dir / f"interval_{cfg.data.source}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        if reference is None:
            print("Skutečná hodnota není zadaná (data.board_reference: null); zda ji "
                  "interval obsahuje, nelze posoudit.")
        else:
            inside = covers(report.mean_interval.low, report.mean_interval.high, reference)
            print(f"Skutečná hodnota {reference:g} {unit}: interval pro mu ji "
                  f"{'obsahuje' if inside else 'neobsahuje'}.")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_3_proportion(cfg: ExperimentConfig, sample: Sample | None, lib,
                       tasks: UnfinishedTasks) -> tuple | None:
    """Fáze 3 -- Waldův a Wilsonův interval pro podíl hodnot menších než skutečná
    hodnota (úkol proportion_ci)."""
    banner("Faze 3: Interval spolehlivosti pro podil")
    if sample is None:
        report_skipped("Fáze 3 nemá data z fáze 1.")
        return None
    reference = cfg.reference_value
    if reference is None:
        report_skipped("Fáze 3 nemá skutečnou hodnotu (data.board_reference: null).")
        return None
    est = cfg.estimation
    try:
        n = sample.values.size
        count = count_below(sample.values, reference)
        print(f"Hodnoty menší než {reference:g} {sample.unit}: {count} z {n}, "
              f"výběrový podíl = {fmt(count / n)}")
        intervals = []
        for method, name in (("normal", "Waldův"), ("wilson", "Wilsonův")):
            ci = lib.intervals.proportion_ci(count, n, est.confidence_level, method,
                                             est.alternative)
            print(f"{100 * est.confidence_level:g}% {name} IS pro p (method = {method}): "
                  f"{interval_text(ci.low, ci.high)}")
            intervals.append(ci)
        return tuple(intervals)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_bootstrap(cfg: ExperimentConfig, sample: Sample | None,
                      rng: np.random.Generator, lib, tasks: UnfinishedTasks) -> tuple | None:
    """Fáze 4 -- percentilový bootstrap (úkol bootstrap_ci) a interval pro μ
    z t-rozdělení (úkol mean_ci) pro srovnání."""
    banner("Faze 4: Percentilovy bootstrap")
    if sample is None:
        report_skipped("Fáze 4 nemá data z fáze 1.")
        return None
    est, boot = cfg.estimation, cfg.bootstrap
    level, unit = f"{100 * est.confidence_level:g}%", sample.unit
    try:
        statistic = statistic_function(boot.statistic)
        print(f"{boot.n_resamples} bootstrapových výběrů s vracením, statistika "
              f"{boot.statistic}, seed {cfg.seed}")
        ci = lib.intervals.bootstrap_ci(sample.values, statistic, rng, est.confidence_level,
                                        est.alternative, boot.n_resamples)
        print(f"{level} percentilový bootstrapový IS ({boot.statistic}): "
              f"{interval_text(ci.low, ci.high)} {unit}{width_text(ci, unit)}")
        t_ci = lib.intervals.mean_ci(sample.values, est.confidence_level, est.alternative)
        print(f"{level} IS pro mu z t-rozdělení: {interval_text(t_ci.low, t_ci.high)} "
              f"{unit}{width_text(t_ci, unit)}")
        return ci, t_ci
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_sampling(cfg: ExperimentConfig, rng: np.random.Generator,
                     tasks: UnfinishedTasks) -> list[MeansSummary] | None:
    """Fáze 5 -- výběrové rozdělení průměru simulací (úkol simulate_means)."""
    banner("Faze 5: Vyberove rozdeleni prumeru")
    clt = cfg.clt
    pop = clt.population
    sigma = population_sd(pop.distribution, pop.mean, pop.sd)
    print(f"Rozdělení {pop.distribution}, mu = {pop.mean:g}, sigma = {sigma:g}; "
          f"{clt.repetitions} výběrů pro každé n, seed {cfg.seed}")
    try:
        summaries, means = [], {}
        print(f"{'n':>4} {'průměr průměrů':>15} {'sd průměrů':>11} "
              f"{'sigma/sqrt(n)':>14} {'šikmost':>9}")
        for n in clt.sizes:
            values = simulate_means(rng, pop.distribution, n, clt.repetitions, pop.mean,
                                    pop.sd)
            summary = MeansSummary(n, float(np.mean(values)), float(np.std(values, ddof=1)),
                                   sigma / math.sqrt(n), skewness(values))
            print(f"{n:>4} {fmt(summary.mean):>15} {fmt(summary.sd):>11} "
                  f"{fmt(summary.standard_error):>14} {fmt(summary.skewness, 3):>9}")
            summaries.append(summary)
            means[n] = values
        path = plot_means(means, pop.mean, sigma, cfg.plotting.figsize, cfg.plotting.dpi,
                          cfg.paths.graphs_dir / f"means_{pop.distribution}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return summaries
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 5")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_coverage(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                     tasks: UnfinishedTasks) -> list[CoverageSummary] | None:
    """Fáze 6 -- pokrytí intervalů pro μ, σ² a p simulací (úkoly simulate_intervals,
    covers; intervaly z knihovny)."""
    banner("Faze 6: Pokryti intervalu simulaci")
    cov, est = cfg.coverage, cfg.estimation
    pop = cov.population
    sigma = population_sd(pop.distribution, pop.mean, pop.sd)
    level, alt, nobs = est.confidence_level, est.alternative, cov.proportion_nobs
    standard_error = mc_standard_error(level, cov.repetitions)
    tolerance = cfg.diagnostics.mc_tolerance
    print(f"{cov.repetitions} replikací, spolehlivost {level:g}, alternative = {alt}, "
          f"seed {cfg.seed}; Monte Carlo chyba {fmt(standard_error, 2)}, "
          f"práh {fmt(tolerance, 2)} násobku")
    print(f"Intervaly pro mu a sigma²: výběry rozsahu n = {cov.n} z rozdělení "
          f"{pop.distribution} (mu = {pop.mean:g}, sigma = {sigma:g}).")
    print(f"Intervaly pro p: počet úspěchů z n = {nobs} pokusů, p = {cov.proportion_p:g}; "
          "přesné pokrytí se porovná se spolehlivostí, simulace s přesným pokrytím.")
    samples = sample_drawer(pop.distribution, cov.n, pop.mean, pop.sd)
    counts = count_drawer(nobs, cov.proportion_p)
    specs = (
        ("IS pro mu", samples, lambda x: lib.intervals.mean_ci(x, level, alt), pop.mean),
        ("IS pro sigma²", samples, lambda x: lib.intervals.var_ci(x, level, alt), sigma**2),
        ("Waldův IS pro p", counts,
         lambda k: lib.intervals.proportion_ci(k, nobs, level, "normal", alt),
         cov.proportion_p),
        ("Wilsonův IS pro p", counts,
         lambda k: lib.intervals.proportion_ci(k, nobs, level, "wilson", alt),
         cov.proportion_p))
    summaries = []
    try:
        for label, draw, interval, true_value in specs:
            low, high = simulate_intervals(rng, draw, interval, cov.repetitions)
            covered = covers(low, high, true_value)
            exact = (exact_proportion_coverage(interval, nobs, true_value)
                     if draw is counts else None)
            summary = CoverageSummary(label, coverage_rate(covered), level, cov.repetitions,
                                      exact)
            status = "v toleranci" if summary.deviation <= tolerance else "mimo toleranci"
            print(coverage_text(summary, status))
            if not summaries:
                path = plot_coverage(low, high, covered, true_value, cfg.plotting.figsize,
                                     cfg.plotting.dpi, cfg.paths.graphs_dir / "coverage_mean.png")
                print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
            summaries.append(summary)
        return summaries
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 6")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_7_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 7 -- funkce spst_lib na pevných vstupech proti hotové funkci scipy nebo
    statsmodels, nebo proti uloženým číslům (test_data); nezávisí na předchozích fázích."""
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
            print(f"{result.function:<24} není hotová: {cause}")
        else:
            label = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<24} {label}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 03 -- INTERVALY SPOLEHLIVOSTI -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    # Jeden generátor ze seedu; každá fáze s náhodností dostane vlastní odvozený generátor.
    data_rng, bootstrap_rng, sampling_rng, coverage_rng = np.random.default_rng(
        cfg.seed).spawn(4)
    sample = phase_1_data(cfg, data_rng)
    phase_2_estimation(cfg, sample, spst_lib, tasks)
    phase_3_proportion(cfg, sample, spst_lib, tasks)
    phase_4_bootstrap(cfg, sample, bootstrap_rng, spst_lib, tasks)
    phase_5_sampling(cfg, sampling_rng, tasks)
    phase_6_coverage(cfg, coverage_rng, spst_lib, tasks)
    phase_7_library(cfg, spst_lib)

    banner("CVICENI 03 -- konec")


if __name__ == "__main__":
    main()
