# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 09:12:40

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
    Cvičení 6: síla testu a mnohonásobné testování. Vstupní skript je jízdní řád
    cvičení; nastavení je v config.yaml.

    Fáze:
        1. Data: počty úspěchů z 20 pokusů pro každou osobu ve skupině (data/own/,
           jinak syntetická ukázka).
        2. Síla z-testu a rozsah výběru pro požadovanou sílu (z-aproximace), křivky
           síly.
        3. Síla t-testu simulací proti přesné hodnotě a z-aproximaci.
        4. Binomický test každé osoby, kritický obor a skutečná hladina testu.
        5. Skupina jako mnoho testů najednou: FWER, čekaný počet chybných zamítnutí,
           korekce Bonferroni, Holm a Benjamini–Hochberg.
        6. Simulace korekcí: FWER, FDR a síla.
        7. Simulace p-hackingu: více výsledků a průběžné nahlížení do dat.
        8. Kontrola knihovny spst_lib proti scipy, statsmodels a uloženým číslům.

    Výpočty dělá vždy knihovna spst_lib; záložní výpočet není. Nedokončená funkce
    vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_06.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ExperimentConfig, Successes, load_config, load_measurement,
                        plot_corrections, plot_power_curves, plot_power_simulation,
                        plot_successes)
    from spst_lib.core import CriticalRegion
    from src import (CorrectionStudy, GroupReport, MultipleOutcomesStudy,
                     OptionalStoppingStudy, PowerReport, PowerStudy, analyze_group,
                     analyze_power, correction_reference, exact_t_power, mc_standard_error,
                     power_curve, rejection_rate, with_sample_sizes)
    from utils import (CheckResult, CorrectionSummary, RateCheck, UnfinishedTasks, banner,
                       check_library, fmt, library_cases, method_name, relation,
                       report_data_error, report_implementation_error, report_skipped)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)

def region_text(name: str, region: CriticalRegion, digits: int = 3) -> str:
    """Kritický obor (na 3 desetinná místa jako ve statistických tabulkách)."""
    parts = [f"{name} <= {region.low:.{digits}f}"] if np.isfinite(region.low) else []
    if np.isfinite(region.high):
        parts.append(f"{name} >= {region.high:.{digits}f}")
    return " nebo ".join(parts)


def count_region_text(region: np.ndarray, trials: int) -> str:
    """Kritický obor binomického testu jako souvislé úseky hodnot k."""
    if region.size == 0:
        return "prázdný (žádné k nedává p <= alfa)"
    parts, start = [], int(region[0])
    for previous, current in zip(region[:-1], region[1:]):
        if current != previous + 1:
            parts.append((start, int(previous)))
            start = int(current)
    parts.append((start, int(region[-1])))
    texts = []
    for low, high in parts:
        if low == 0:
            texts.append(f"k <= {high}")
        elif high == trials:
            texts.append(f"k >= {low}")
        else:
            texts.append(f"{low} <= k <= {high}")
    return " nebo ".join(texts)


def print_check(check: RateCheck, tolerance: float) -> None:
    """Řádek porovnání podílu ze simulace s přesnou hodnotou."""
    status = "v toleranci" if check.deviation <= tolerance else "mimo toleranci"
    print(f"  {check.label}: simulace {fmt(check.rate)}, přesně {fmt(check.exact)}, "
          f"odchylka {fmt(check.deviation, 2)} násobku Monte Carlo chyby "
          f"{fmt(check.standard_error, 2)}: {status}")


def phase_1_data(cfg: ExperimentConfig) -> Successes | None:
    """Fáze 1 -- počty úspěchů osob ve skupině (vlastní měření, nebo ukázka)."""
    banner("Faze 1: Data")
    try:
        data = load_measurement(cfg.paths.own_file, cfg.paths.example_file,
                                cfg.measurement.trials)
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
        return None
    print(f"Zdroj: {data.label}")
    if data.notice:
        print(data.notice)
    counts = data.counts
    total = counts.size * data.trials
    print(f"Počet osob m = {counts.size}, celkem {int(counts.sum())} úspěchů z {total} "
          f"pokusů (podíl {fmt(counts.sum() / total)})")
    print(f"Nejmenší počet úspěchů {counts.min()}, největší {counts.max()}")
    return data


def phase_2_power(cfg: ExperimentConfig, lib, tasks: UnfinishedTasks) -> PowerReport | None:
    """Fáze 2 -- síla z-testu (úkol z_power), rozsah výběru pro požadovanou sílu (úkol
    z_sample_size; bez něj se vynechají jen řádky rozsahu) a křivky síly."""
    banner("Faze 2: Sila z-testu a rozsah vyberu")
    pw = cfg.power
    try:
        report = analyze_power(lib, pw.delta, pw.sigma, pw.nobs, pw.alpha, pw.alternative)
        print(f"H0: mu = mu0, H1: mu {relation(pw.alternative)} mu0 "
              f"(alternative = {pw.alternative}), alfa = {pw.alpha:g}")
        print(f"skutečný rozdíl delta = {pw.delta:g} cm, sigma = {pw.sigma:g} cm, "
              f"d = delta/sigma = {fmt(report.effect_size)}")
        print(f"kritický obor: {region_text('z', report.region)}")
        print(f"jeden výběr, n = {pw.nobs}: síla 1 - beta = {fmt(report.power_one)}, "
              f"beta = {fmt(report.beta_one)}")
        print(f"dva výběry po n = {pw.nobs}: síla = {fmt(report.power_two)}")
        try:
            report = with_sample_sizes(report, lib, pw.target_power, pw.alpha, pw.alternative)
            one, two = report.needed
            print(f"pro sílu {pw.target_power:g}: jeden výběr n = {fmt(report.nobs_one)}, "
                  f"tedy {one} měření; dva výběry n = {fmt(report.nobs_two)}, tedy {two} "
                  f"v každé skupině")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 2", "rozsah výběru")
        grid = np.linspace(0.0, pw.curve_max_delta, cfg.plotting.curve_points)
        curves = {f"n = {n}": power_curve(lib.power.z_power, grid, pw.sigma, n, pw.alpha,
                                          0.0, pw.alternative) for n in pw.curve_nobs}
        path = plot_power_curves(grid, curves, pw.alpha, pw.target_power, "cm",
                                 cfg.plotting.figsize, cfg.plotting.dpi,
                                 cfg.paths.graphs_dir / "power_curves.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_3_simulation(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                       tasks: UnfinishedTasks) -> list[RateCheck] | None:
    """Fáze 3 -- síla jednovýběrového t-testu simulací (úkol PowerStudy.replicate)
    proti přesné hodnotě (necentrální t) a z-aproximaci (úkol z_power)."""
    banner("Faze 3: Sila t-testu simulaci")
    pw, sim = cfg.power, cfg.simulation
    print(f"{sim.repetitions} výběrů pro každé delta: n = {pw.nobs}, sigma = {pw.sigma:g} cm, "
          f"H0: mu = 0, alternative = {pw.alternative}, alfa = {pw.alpha:g}, seed {cfg.seed}")
    try:
        checks = []
        for delta in sim.deltas:
            study = PowerStudy(lib.onesample.ttest_1samp, pw.nobs, delta, pw.sigma, pw.alpha,
                               pw.alternative)
            rate = rejection_rate(study.run(rng, sim.repetitions))
            exact = exact_t_power(delta, pw.sigma, pw.nobs, pw.alpha, pw.alternative)
            approximate = lib.power.z_power(delta / pw.sigma, pw.nobs, pw.alpha, 0.0,
                                            pw.alternative)
            check = RateCheck(f"delta = {delta:g} cm", rate, exact,
                              mc_standard_error(exact, sim.repetitions))
            print_check(check, cfg.diagnostics.mc_tolerance)
            gap = approximate - exact
            print(f"    z-aproximace {fmt(approximate)} (rozdíl od přesné hodnoty "
                  f"{fmt(gap) if abs(gap) > 1e-12 else '0'})")
            checks.append(check)
        grid = np.linspace(min(0.0, min(sim.deltas)), max(sim.deltas),
                           cfg.plotting.curve_points)
        exact_curve = np.array([exact_t_power(d, pw.sigma, pw.nobs, pw.alpha, pw.alternative)
                                for d in grid])
        z_curve = power_curve(lib.power.z_power, grid, pw.sigma, pw.nobs, pw.alpha, 0.0,
                              pw.alternative)
        path = plot_power_simulation(grid, exact_curve, z_curve, np.array(sim.deltas),
                                     np.array([c.rate for c in checks]),
                                     np.array([c.standard_error for c in checks]), "cm",
                                     cfg.plotting.figsize, cfg.plotting.dpi,
                                     cfg.paths.graphs_dir / "power_simulation.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return checks
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_binomial(cfg: ExperimentConfig, data: Successes | None, lib,
                     tasks: UnfinishedTasks) -> GroupReport | None:
    """Fáze 4 -- binomický test H0: pi = p0 pro každou osobu (úkol binomtest),
    kritický obor a skutečná hladina testu."""
    banner("Faze 4: Binomicky test kazde osoby")
    if data is None:
        report_skipped("Fáze 4 nemá data z fáze 1.")
        return None
    meas = cfg.measurement
    try:
        report = analyze_group(lib, data.counts, data.trials, meas.p0, meas.alpha,
                               meas.alternative)
        print(f"H0: pi = {meas.p0:g}, H1: pi {relation(meas.alternative)} {meas.p0:g} "
              f"(alternative = {meas.alternative}), n = {data.trials} pokusů, "
              f"alfa = {meas.alpha:g}")
        print(f"kritický obor: {count_region_text(report.region, data.trials)}")
        print(f"skutečná hladina testu P(k v kritickém oboru | H0) = {fmt(report.level)} "
              f"(nominální alfa = {meas.alpha:g})")
        smallest = int(np.argmin(report.pvalues))
        print(f"nejmenší p-hodnota {fmt(report.pvalues[smallest])} (osoba "
              f"{smallest + 1}, k = {report.counts[smallest]})")
        print(f"H0 se zamítá u {report.rejections} z {report.counts.size} osob")
        path = plot_successes(report.counts, data.trials, report.pmf, report.region,
                              cfg.plotting.figsize, cfg.plotting.dpi,
                              cfg.paths.graphs_dir / "successes.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_group(cfg: ExperimentConfig, group: GroupReport | None, lib,
                  tasks: UnfinishedTasks) -> dict[str, int] | None:
    """Fáze 5 -- skupina jako m testů najednou: FWER (úkol fwer; bez něj se vynechají
    jen řádky FWER) a korekce (úkoly bonferroni, holm, fdr_bh; nedokončená korekce
    vynechá jen svůj řádek)."""
    banner("Faze 5: Skupina jako mnoho testu najednou")
    if group is None:
        report_skipped("Fáze 5 nemá výsledky binomických testů z fáze 4.")
        return None
    m, alpha = group.counts.size, cfg.measurement.alpha
    try:
        print(f"m = {m} testů, každý na hladině alfa = {alpha:g}; platí-li všechny H0:")
        try:
            print(f"  FWER při hladině alfa: 1 - (1 - alfa)^m = {fmt(lib.multiple.fwer(alpha, m))}")
            chance = lib.multiple.fwer(group.level, m) if group.level > 0 else 0.0
            print(f"  se skutečnou hladinou {fmt(group.level)}: čekaný počet chybných "
                  f"zamítnutí m * hladina = {fmt(m * group.level)}, P(aspoň jedno) = "
                  f"{fmt(chance)}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 5", "FWER")
        print(f"Bonferroniho hladina jednoho testu alfa/m = {fmt(alpha / m)}")
        rejections: dict[str, int] = {}
        for method in cfg.multiple_testing.methods:
            try:
                result = lib.multiple.multipletests(group.pvalues, alpha, method)
                rejections[method] = int(np.count_nonzero(result.reject))
                print(f"  {method_name(method)}: H0 zamítnuta u {rejections[method]} z {m}, "
                      f"nejmenší upravená p-hodnota {fmt(float(np.min(result.pvals_corrected)))}")
            except NotImplementedError as exc:
                tasks.skip_line(exc, "Fáze 5", f"korekce {method}")
        return rejections
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_corrections(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                        tasks: UnfinishedTasks) -> CorrectionSummary | None:
    """Fáze 6 -- FWER, FDR a průměrná síla korekcí simulací (úkoly bonferroni, holm,
    fdr_bh) proti přesným hodnotám, kde je známe."""
    banner("Faze 6: Simulace korekci")
    mt = cfg.multiple_testing
    print(f"{mt.repetitions} studií po m = {mt.m} nezávislých z-testech, H0 neplatí u "
          f"{mt.m_false} (posun {mt.effect:g}), alfa = {mt.alpha:g}, seed {cfg.seed}")
    try:
        study = CorrectionStudy(lib.multiple.multipletests, mt.methods, mt.m, mt.m_false,
                                mt.effect, mt.alpha)
        results = study.run(rng, mt.repetitions)
        means = results.mean(axis=0)
        keys = ("none",) + mt.methods
        summary = CorrectionSummary(tuple(method_name(k) for k in keys), means[:, 0],
                                    means[:, 1], means[:, 2], mt.repetitions)
        print(f"{'metoda':<20} {'FWER':>8} {'FDR':>8} {'síla':>8}")
        for label, fwer, fdr, power in zip(summary.labels, summary.fwer, summary.fdr,
                                           summary.power):
            power_text = fmt(power) if math.isfinite(power) else "—"   # m_false = 0
            print(f"{label:<20} {fmt(fwer):>8} {fmt(fdr):>8} {power_text:>8}")
        print("Porovnání s přesnými hodnotami:")
        columns = {"fwer": 0, "fdr": 1, "power": 2}
        names = {"fwer": "FWER", "fdr": "FDR", "power": "síla"}
        for (method, quantity), exact in correction_reference(
                mt.m, mt.m_false, mt.effect, mt.alpha).items():
            if method not in keys:
                continue
            values = results[:, keys.index(method), columns[quantity]]
            check = RateCheck(f"{method_name(method)}, {names[quantity]}",
                              float(values.mean()), exact,
                              float(values.std(ddof=1) / math.sqrt(values.size)))
            print_check(check, cfg.diagnostics.mc_tolerance)
        path = plot_corrections(summary.labels, {"FWER": summary.fwer, "FDR": summary.fdr,
                                                 "průměrná síla": summary.power},
                                mt.alpha, cfg.plotting.figsize, cfg.plotting.dpi,
                                cfg.paths.graphs_dir / "corrections.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return summary
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 6")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_7_p_hacking(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                      tasks: UnfinishedTasks) -> list[RateCheck] | None:
    """Fáze 7 -- p-hacking simulací: více výsledků (přesná hodnota 1 - (1 - alfa)^k)
    a průběžné nahlížení do dat (úkol OptionalStoppingStudy.replicate; bez něj se
    vynechá jen jeho řádek)."""
    banner("Faze 7: Simulace p-hackingu")
    hack = cfg.p_hacking
    print(f"{hack.repetitions} replikací, H0: mu = 0 platí ve všech testech, oboustranný "
          f"t-test, alfa = {hack.alpha:g}, seed {cfg.seed}")
    try:
        tolerance = cfg.diagnostics.mc_tolerance
        outcomes = MultipleOutcomesStudy(lib.onesample.ttest_1samp, hack.nobs, hack.outcomes,
                                         hack.alpha)
        rate = rejection_rate(outcomes.run(rng, hack.repetitions))
        exact = 1.0 - (1.0 - hack.alpha) ** hack.outcomes
        checks = [RateCheck(f"více výsledků ({hack.outcomes} veličin, n = {hack.nobs})",
                            rate, exact, mc_standard_error(exact, hack.repetitions))]
        print_check(checks[0], tolerance)
        try:
            stopping = OptionalStoppingStudy(lib.onesample.ttest_1samp, hack.n_start,
                                             hack.n_step, hack.n_max, hack.alpha)
            rate = rejection_rate(stopping.run(rng, hack.repetitions))
            looks = len(range(hack.n_start, hack.n_max + 1, hack.n_step))
            error = mc_standard_error(rate, hack.repetitions)
            print(f"  průběžné nahlížení ({looks} testů, n = {hack.n_start} až "
                  f"{hack.n_max} po {hack.n_step}): podíl zamítnutí {fmt(rate)} "
                  f"(Monte Carlo chyba {fmt(error, 2)}), nominální alfa = {hack.alpha:g}")
            checks.append(RateCheck("průběžné nahlížení", rate, math.nan, error))
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 7", "průběžné nahlížení do dat")
        return checks
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 7")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_8_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 8 -- funkce spst_lib na pevných vstupech proti hotové funkci scipy
    a statsmodels, nebo proti uloženým číslům (test_data); nezávisí na předchozích
    fázích."""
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
    banner("CVICENI 06 -- SILA TESTU A MNOHONASOBNE TESTOVANI -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    # Tři nezávislé proudy z jednoho seedu: výsledek každé simulace nezávisí na tom,
    # zda ostatní simulace proběhly.
    power_rng, correction_rng, hacking_rng = np.random.default_rng(cfg.seed).spawn(3)
    data = phase_1_data(cfg)
    phase_2_power(cfg, spst_lib, tasks)
    phase_3_simulation(cfg, power_rng, spst_lib, tasks)
    group = phase_4_binomial(cfg, data, spst_lib, tasks)
    phase_5_group(cfg, group, spst_lib, tasks)
    phase_6_corrections(cfg, correction_rng, spst_lib, tasks)
    phase_7_p_hacking(cfg, hacking_rng, spst_lib, tasks)
    phase_8_library(cfg, spst_lib)

    banner("CVICENI 06 -- konec")


if __name__ == "__main__":
    main()
