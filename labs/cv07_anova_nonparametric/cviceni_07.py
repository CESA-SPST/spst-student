# -*- coding: utf-8 -*-

"""
Created on 11. 12. 2026 at 09:30:00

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
    Cvičení 7: ANOVA a neparametrické testy. Vstupní skript je jízdní řád cvičení;
    nastavení je v config.yaml.

    Fáze:
        1. Data: jedna veličina ve skupinách (veřejná data podle druhu, nebo dolet
           ve třech skupinách z data/own/, jinak syntetická ukázka).
        2. Popis skupin a předpoklady analýzy rozptylu: normalita ve skupinách a na
           reziduích, shoda rozptylů, grafy.
        3. Tabulka analýzy rozptylu, η², kritická hodnota a Tukeyho metoda.
        4. Kruskalův–Wallisův test a párové Mannovy–Whitneyovy testy s Bonferroniho
           korekcí.
        5. Kdy volit neparametrický test: hladina a síla t-testu, Wilcoxonova
           a znaménkového testu simulací.
        6. Kontrola knihovny spst_lib proti scipy, statsmodels a uloženým číslům.

    Výpočty dělá vždy knihovna spst_lib; záložní výpočet není. Nedokončená funkce
    vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_07.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ExperimentConfig, GroupedData, load_config, load_data, plot_groups,
                        plot_rejection_rates, plot_residuals)
    from spst_lib.anova import format_anova_table
    from src import (AnovaReport, AssumptionReport, LocationStudy, RankReport, analyze_anova,
                     analyze_ranks, check_assumptions, exact_levels, mc_standard_error,
                     pairwise_mannwhitney, rejection_rates, residuals, summarize_groups)
    from src.simulation import TESTS
    from utils import (CheckResult, RateCheck, UnfinishedTasks, banner, check_library, fmt,
                       library_cases, relation, report_data_error,
                       report_implementation_error, report_skipped)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def decision(pvalue: float, alpha: float) -> str:
    """Slovní rozhodnutí testu na hladině alfa."""
    return "H0 zamítáme" if pvalue <= alpha else "H0 nezamítáme"


def print_check(check: RateCheck, tolerance: float) -> None:
    """Řádek porovnání podílu ze simulace s přesnou hodnotou."""
    status = "v toleranci" if check.deviation <= tolerance else "mimo toleranci"
    print(f"    {check.label}: simulace {fmt(check.rate)}, přesně {fmt(check.exact)}, "
          f"odchylka {fmt(check.deviation, 2)} násobku Monte Carlo chyby "
          f"{fmt(check.standard_error, 2)}: {status}")


def phase_1_data(cfg: ExperimentConfig) -> GroupedData | None:
    """Fáze 1 -- veličina ve skupinách (veřejná data, nebo měření)."""
    banner("Faze 1: Data")
    try:
        data = load_data(cfg.data.source, cfg.data.dataset, cfg.data.variable,
                         cfg.paths.own_file, cfg.paths.example_file)
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
        return None
    print(f"Zdroj: {data.label}")
    if data.notice:
        print(data.notice)
    sizes = ", ".join(f"{name} {values.size}" for name, values in data.groups.items())
    total = sum(values.size for values in data.groups.values())
    print(f"Počet skupin k = {len(data.groups)}, rozsahy n_j: {sizes}; celkem N = {total}")
    return data


def phase_2_assumptions(cfg: ExperimentConfig, data: GroupedData | None, lib,
                        tasks: UnfinishedTasks) -> AssumptionReport | None:
    """Fáze 2 -- souhrny skupin (úkoly describe.mean a describe.var), předpoklady
    analýzy rozptylu (scipy, jen kontrola) a grafy."""
    banner("Faze 2: Popis skupin a predpoklady")
    if data is None:
        report_skipped("Fáze 2 nemá data z fáze 1.")
        return None
    try:
        summary = summarize_groups(lib, data.groups)
        print(f"{'skupina':<12}{'n':>5}{'průměr':>12}{'sm. odch.':>12}  [{data.unit}]")
        for name, n, mean, sd in zip(summary.names, summary.nobs, summary.means, summary.sds):
            print(f"{name:<12}{n:>5}{fmt(mean):>12}{fmt(sd):>12}")
        report = check_assumptions(lib, data.groups, summary)
        print("Normalita (Shapirův–Wilkův test, H0: normální rozdělení):")
        for name, pvalue in zip(summary.names, report.shapiro_groups):
            text = "n < 3, test nelze provést" if np.isnan(pvalue) else f"p = {fmt(pvalue)}"
            print(f"  skupina {name}: {text}")
        print(f"  rezidua x_ij - průměr skupiny: p = {fmt(report.shapiro_residuals)}")
        print(f"Shoda rozptylů (Leveneův test, center = median): W = "
              f"{fmt(report.levene_statistic)}, p = {fmt(report.levene_pvalue)}")
        print(f"Poměr největší a nejmenší směrodatné odchylky: {fmt(report.sd_ratio)}")
        path = plot_groups(data.groups, data.variable, data.unit, cfg.plotting.figsize,
                           cfg.plotting.dpi, cfg.paths.graphs_dir / "groups.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        path = plot_residuals(residuals(lib, data.groups), cfg.plotting.figsize,
                              cfg.plotting.dpi, cfg.paths.graphs_dir / "residuals_qq.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_3_anova(cfg: ExperimentConfig, data: GroupedData | None, lib,
                  tasks: UnfinishedTasks) -> AnovaReport | None:
    """Fáze 3 -- tabulka analýzy rozptylu (úkoly sum_of_squares a f_test), η² (úkol
    eta_squared), kritická hodnota F a Tukeyho metoda (scipy)."""
    banner("Faze 3: Analyza rozptylu")
    if data is None:
        report_skipped("Fáze 3 nemá data z fáze 1.")
        return None
    alpha = cfg.anova.alpha
    try:
        report = analyze_anova(lib, data.groups, alpha)
        table = report.table
        print("H0: střední hodnoty všech skupin jsou stejné; H1: aspoň dvě se liší; "
              f"alfa = {alpha:g}")
        print(format_anova_table(table))
        print(f"F = {fmt(table.statistic)}, df = ({table.df_between}, {table.df_within}), "
              f"p = {fmt(table.pvalue)}; kritická hodnota F >= {report.critical:.3f}: "
              f"{decision(table.pvalue, alpha)}")
        print(f"eta^2 = SS_A / SS_T = {fmt(report.eta_squared)} (podíl variability "
              "vysvětlený skupinami)")
        print(f"Tukeyho metoda, simultánní intervaly spolehlivosti {1 - alpha:g} "
              f"[{data.unit}]:")
        for pair in report.pairs:
            # scipy.stats.tukey_hsd vrací 0, když je p-hodnota pod přesností jeho výpočtu.
            p_text = fmt(pair.pvalue) if pair.pvalue > 0 else "0 (pod přesností výpočtu scipy)"
            print(f"  {pair.first} - {pair.second}: rozdíl {fmt(pair.difference)}, interval "
                  f"({fmt(pair.low)}; {fmt(pair.high)}), upravená p = {p_text}")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_ranks(cfg: ExperimentConfig, data: GroupedData | None, lib,
                  tasks: UnfinishedTasks) -> RankReport | None:
    """Fáze 4 -- pořadí (úkol rankdata), Kruskalův–Wallisův test (úkol kruskal)
    a párové Mannovy–Whitneyovy testy (úkol mannwhitneyu; bez něj se vynechají jen
    řádky párových porovnání)."""
    banner("Faze 4: Kruskaluv-Wallisuv test")
    if data is None:
        report_skipped("Fáze 4 nemá data z fáze 1.")
        return None
    rt = cfg.rank_tests
    try:
        report = analyze_ranks(lib, data.groups, rt.alpha)
        result = report.result
        print("H0: všechny skupiny pocházejí ze stejného rozdělení; H1: hodnoty aspoň jedné "
              f"skupiny bývají větší nebo menší; alfa = {rt.alpha:g}")
        print(f"{'skupina':<12}{'n':>5}{'součet pořadí':>16}{'průměrné pořadí':>18}")
        for name, rank_sum, mean_rank in zip(report.names, report.rank_sums,
                                             report.mean_ranks):
            print(f"{name:<12}{report.ranks[name].size:>5}{fmt(rank_sum):>16}"
                  f"{fmt(mean_rank):>18}")
        ties = ("s korekcí na shody, Σ(t^3 - t) = " + fmt(report.ties)) if report.ties \
            else "bez shod"
        print(f"H = {fmt(result.statistic)} ({ties}), df = {result.df:g}, "
              f"p = {fmt(result.pvalue)} (aproximace chi^2); kritická hodnota "
              f"H >= {report.critical:.3f}: {decision(result.pvalue, rt.alpha)}")
        try:
            pairs = pairwise_mannwhitney(lib, data.groups, rt.alpha, rt.method)
            print(f"Párové Mannovy–Whitneyovy testy (two-sided), Bonferroniho hladina "
                  f"alfa/m = {fmt(rt.alpha / len(pairs))}:")
            for pair in pairs:
                verdict = "zamítá" if pair.reject else "nezamítá"
                print(f"  {pair.first} - {pair.second}: U1 = {fmt(pair.statistic)}, "
                      f"p = {fmt(pair.pvalue)} ({pair.method}), H0 se {verdict}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 4", "párová porovnání")
        except ValueError as exc:
            report_data_error(exc)
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_simulation(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                       tasks: UnfinishedTasks) -> dict[tuple[str, float], np.ndarray] | None:
    """Fáze 5 -- hladina a síla t-testu, Wilcoxonova a znaménkového testu simulací (úkol
    LocationStudy.replicate) proti přesným hladinám (exact_levels)."""
    banner("Faze 5: Kdy volit neparametricky test")
    sim = cfg.simulation
    print(f"{sim.repetitions} výběrů pro každé rozdělení a posun: n = {sim.nobs}, sigma = 1, "
          f"H0: medián = 0, H1: medián {relation(sim.alternative)} 0, alfa = {sim.alpha:g}, "
          f"seed {cfg.seed}")
    try:
        levels = exact_levels(lib, sim.nobs, sim.alpha, sim.alternative)
        print("Skutečná hladina při platné H0 (přesně): " + ", ".join(
            f"{name} {fmt(level)}" for name, level in zip(TESTS, levels))
              + " (t-test jen pro normální rozdělení)")
        rates: dict[tuple[str, float], np.ndarray] = {}
        tolerance = cfg.diagnostics.mc_tolerance
        print(f"{'rozdělení':<10}{'delta':>7}" + "".join(f"{name:>13}" for name in TESTS))
        for distribution in sim.distributions:
            for shift in sim.shifts:
                study = LocationStudy(lib.onesample.ttest_1samp, lib.nonparametric.wilcoxon,
                                      lib.nonparametric.sign_test, distribution, sim.nobs,
                                      shift, sim.alpha, sim.alternative)
                rate = rejection_rates(study.run(rng, sim.repetitions))
                rates[(distribution, shift)] = rate
                print(f"{distribution:<10}{shift:>7g}" + "".join(f"{fmt(r):>13}" for r in rate))
                if shift == 0:
                    for j, name in enumerate(TESTS):
                        if name == "t-test" and distribution != "normal":
                            continue
                        print_check(RateCheck(f"hladina, {name}", float(rate[j]),
                                              float(levels[j]),
                                              mc_standard_error(float(levels[j]),
                                                                sim.repetitions)),
                                    tolerance)
        labels = [f"{dist}, δ = {shift:g}".replace(".", ",") for dist, shift in rates]
        path = plot_rejection_rates(labels, {name: np.array([r[j] for r in rates.values()])
                                             for j, name in enumerate(TESTS)},
                                    sim.alpha, cfg.plotting.figsize, cfg.plotting.dpi,
                                    cfg.paths.graphs_dir / "rejection_rates.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return rates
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
            print(f"{result.function:<28} není hotová: {cause}")
        else:
            label = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<28} {label}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 07 -- ANOVA A NEPARAMETRICKE TESTY -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    rng = np.random.default_rng(cfg.seed)
    data = phase_1_data(cfg)
    phase_2_assumptions(cfg, data, spst_lib, tasks)
    phase_3_anova(cfg, data, spst_lib, tasks)
    phase_4_ranks(cfg, data, spst_lib, tasks)
    phase_5_simulation(cfg, rng, spst_lib, tasks)
    phase_6_library(cfg, spst_lib)

    banner("CVICENI 07 -- konec")


if __name__ == "__main__":
    main()
