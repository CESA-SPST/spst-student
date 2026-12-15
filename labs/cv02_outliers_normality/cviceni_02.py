# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 09:12:41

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
    Cvičení 2: odlehlé hodnoty, normalita, transformace. Vstupní skript je jízdní
    řád cvičení; nastavení je v config.yaml.

    Fáze:
        1. Data: veřejná data Wisconsin Breast Cancer (data.source: public), nebo
           měření (data.source: board, data.board: sprint | ruler); vždy i pravítko.
        2. Reakční doba z dráhy pádu pravítka (src/reaction.py).
        3. Pravidla x·σ a k·IQR pro odlehlé hodnoty (spst_lib/outliers.py).
        4. Opakovaný Grubbsův test (spst_lib/outliers.py, src/grubbs.py) a winsorizace
           hlavního výběru (spst_lib/outliers.py, src/robust.py).
        5. Normalita: Q-Q graf (spst_lib/outliers.py) a testy normality.
        6. Transformace: logaritmus a Box-Coxova transformace (src/transform.py).
        7. Pravidla na 10 000 hodnotách z normálního rozdělení (src/rules.py).
        8. Simulace podílu zamítnutí testu normality (src/simulation.py).
        9. Kontrola knihovny spst_lib proti scipy, numpy a uloženým číslům (test_data).

    Výpočty dělá vždy knihovna spst_lib; záložní výpočet není. Nedokončená funkce
    vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_02.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import numpy as np
    from scipy import stats

    import spst_lib
    from dataio import (ExperimentConfig, Sample, load_config, load_measurement, load_public,
                        plot_outliers, plot_qq, plot_rejection, plot_transform)
    from src import (TESTS, RobustSummary, boxcox, format_pvalue, boxcox_lambda, boxcox_llf,
                     iterative_grubbs, mc_standard_error, normal_outside_probability,
                     normality_pvalues, normality_verdict, reaction_time, rejection_rate,
                     robust_summary, simulate_pvalues, winsor_count)
    from utils import (CheckResult, RejectionSummary, RuleCount, UnfinishedTasks, banner,
                       check_library, fmt, library_cases, report_data_error,
                       report_implementation_error, report_skipped)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def _load(label: str, loader) -> Sample | None:
    """Načte výběr a vypíše jeho zdroj; chybu dat ohlásí a vrátí None."""
    try:
        sample = loader()
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
        return None
    print(f"{label}: {sample.label}, n = {sample.values.size}")
    if sample.notice:
        print(sample.notice)
    return sample


def phase_1_data(cfg: ExperimentConfig) -> tuple[Sample | None, Sample | None]:
    """Fáze 1 -- hlavní výběr podle data.source a dráhy pádu pravítka. Při
    data.board: ruler je hlavním výběrem reakční doba z fáze 2 (zde se vrací None)."""
    banner("Faze 1: Data")
    paths = cfg.paths
    main_sample = None
    if cfg.data.source == "public":
        main_sample = _load("Hlavní výběr",
                            lambda: load_public(cfg.data.dataset, cfg.data.variable))
    elif cfg.data.board == "sprint":
        main_sample = _load("Hlavní výběr",
                            lambda: load_measurement("sprint", paths.sprint_own_file,
                                                     paths.sprint_example_file))
    ruler = _load("Pravítko", lambda: load_measurement("ruler", paths.ruler_own_file,
                                                       paths.ruler_example_file))
    if cfg.data.source == "board" and cfg.data.board == "ruler":
        print("Hlavní výběr: reakční doba z pravítka (fáze 2).")
    return main_sample, ruler


def phase_2_reaction(cfg: ExperimentConfig, ruler: Sample | None, lib,
                     tasks: UnfinishedTasks) -> Sample | None:
    """Fáze 2 -- reakční doba z dráhy pádu pravítka (úkol reaction_time)."""
    banner("Faze 2: Reakcni doba z padajiciho pravitka")
    if ruler is None:
        report_skipped("Fáze 2 nemá data pravítka z fáze 1.")
        return None
    try:
        times = reaction_time(ruler.values, cfg.ruler.g)
        print(f"Dráhy pádu [cm]: {', '.join(f'{d:g}' for d in ruler.values)}")
        print(f"Reakční doby [s]: {', '.join(fmt(t) for t in times)}")
        mean_drop = lib.describe.mean(ruler.values)
        print(f"průměr dob = {fmt(lib.describe.mean(times))} s, doba z průměrné dráhy "
              f"{fmt(mean_drop)} cm = {fmt(float(reaction_time(np.array([mean_drop]), cfg.ruler.g)[0]))} s "
              "(převod je nelineární, průměr se nepřevádí)")
        return Sample(times, f"reakční doba z pravítka ({ruler.label})", "s")
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def _values(values: np.ndarray, limit: int = 8) -> str:
    """Nejvýš ``limit`` seřazených hodnot do výpisu."""
    ordered = np.sort(values)
    text = ", ".join(fmt(v) for v in ordered[:limit])
    return text + (f", … (celkem {ordered.size})" if ordered.size > limit else "")


def phase_3_rules(cfg: ExperimentConfig, sample: Sample | None, lib,
                  tasks: UnfinishedTasks) -> dict[str, tuple[float, float]] | None:
    """Fáze 3 -- popis výběru a meze pravidel x·σ a k·IQR (úkoly describe.*,
    sigma_fences, iqr_fences)."""
    banner("Faze 3: Pravidla x*sigma a k*IQR")
    if sample is None:
        report_skipped("Fáze 3 nemá hlavní výběr.")
        return None
    rules, x, unit = cfg.outliers, sample.values, f" {sample.unit}".rstrip()
    try:
        method = rules.quantile_method
        print(f"Data: {sample.label}")
        print(f"n = {x.size}, průměr = {fmt(lib.describe.mean(x))}{unit}, "
              f"s = {fmt(float(np.sqrt(lib.describe.var(x, rules.ddof))))}{unit} "
              f"(ddof = {rules.ddof}), medián = {fmt(lib.describe.quantile(x, 0.5, method))}"
              f"{unit}, IQR = {fmt(lib.describe.iqr(x, method))}{unit}, "
              f"MAD = {fmt(lib.describe.mad(x))}{unit}")
        fences = {}
        for k in rules.sigma_factors:
            fences[f"x̄ ± {k:g}·s"] = lib.outliers.sigma_fences(x, k, rules.ddof)
        fences[f"{rules.iqr_factor:g}·IQR ({method})"] = lib.outliers.iqr_fences(
            x, rules.iqr_factor, method)
        for label, fence in fences.items():
            flagged = x[lib.outliers.outside(x, fence)]
            print(f"{label:<22} meze ({fmt(fence.low)}; {fmt(fence.high)}){unit}: "
                  f"počet hodnot za mezemi {flagged.size}"
                  + (f" ({_values(flagged)})" if flagged.size else ""))
        print("Pravidlo hodnotu jen označí; zda jde o chybu měření, rozhoduje její původ.")
        bounds = {label.replace(".", ","): (f.low, f.high) for label, f in fences.items()}
        path = plot_outliers(x, bounds, f"hodnota{unit}", cfg.plotting.figsize,
                             cfg.plotting.dpi, cfg.paths.graphs_dir / "outliers.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return bounds
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_grubbs(cfg: ExperimentConfig, sample: Sample | None, lib,
                   tasks: UnfinishedTasks) -> list | None:
    """Fáze 4 -- opakovaný Grubbsův test (úkoly grubbs_critical a grubbs_test)."""
    banner("Faze 4: Grubbsuv test a winsorizace")
    if sample is None:
        report_skipped("Fáze 4 nemá hlavní výběr.")
        return None
    test = cfg.grubbs
    try:
        steps = iterative_grubbs(sample.values, test.alpha, test.alternative,
                                 test.max_steps, lib)
        print(f"H0: výběr nemá odlehlou hodnotu, alternative = {test.alternative}, "
              f"alfa = {test.alpha:g} v každém kroku")
        for i, step in enumerate(steps, start=1):
            decision = "zamítáme H0, hodnota se vyřadí" if step.rejected else "H0 nezamítáme"
            print(f"krok {i}: n = {step.n}, podezřelá hodnota {fmt(step.value)}, "
                  f"G = {fmt(step.statistic)}, G_krit = {step.critical:.3f}: {decision}")
        if steps and steps[-1].rejected:
            print(f"Postup se zastavil limitem grubbs.max_steps = {test.max_steps}.")
        print("Upozornění: hladina alfa platí pro jeden krok, ne pro celý opakovaný postup; "
              "test předpokládá normalitu výběru bez odlehlých hodnot (fáze 5) a blízké "
              "odlehlé hodnoty se mohou maskovat.")
        return steps
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_winsorize(cfg: ExperimentConfig, sample: Sample | None, lib,
                      tasks: UnfinishedTasks) -> RobustSummary | None:
    """Fáze 4 (pokračování) -- winsorizace hlavního výběru a srovnání měr polohy (úkol
    winsorize); nezávisí na výsledku Grubbsova testu."""
    print("Winsorizace:")
    if sample is None:
        report_skipped("Fáze 4 (winsorizace) nemá hlavní výběr.")
        return None
    unit = f" {sample.unit}".rstrip()
    try:
        m = winsor_count(sample.values.size, cfg.winsorize.proportion)
        res = robust_summary(sample.values, m, lib)
        print(f"podíl gama = {cfg.winsorize.proportion:g}, n = {res.n}: počet nahrazených "
              f"hodnot na každé straně m = {m} (stanoví se předem a uvede v protokolu)")
        if m == 0:
            print("m = 0: winsorizace výběr nemění (gama · n < 1).")
        else:
            print(f"hodnoty menší než x_({m + 1}) = {fmt(res.low)}{unit} se nahradí hodnotou "
                  f"x_({m + 1}), hodnoty větší než x_({res.n - m}) = {fmt(res.high)}{unit} "
                  f"hodnotou x_({res.n - m})")
        print(f"původní data (n = {res.n}): průměr = {fmt(res.mean)}{unit}, "
              f"s = {fmt(res.sd)}{unit}, medián = {fmt(res.median)}{unit}")
        print(f"useknutý průměr (m hodnot z každé strany vynechá, zbývá n = {res.n - 2 * m}) "
              f"= {fmt(res.trimmed_mean)}{unit}")
        print(f"winsorizovaná data (n = {res.n}): průměr = {fmt(res.winsorized_mean)}{unit}, "
              f"s = {fmt(res.winsorized_sd)}{unit}")
        print("Winsorizace chybu měření neopraví. Winsorizovaná s není větší než s a podhodnocuje "
              "směrodatnou odchylku populace; t-test s ní bez úpravy neplatí.")
        return res
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4 (winsorizace)")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def print_normality(x: np.ndarray, alpha: float) -> dict[str, float]:
    """p-hodnoty tří testů normality a jejich slovní závěr."""
    pvalues = normality_pvalues(x)
    for name, pvalue in pvalues.items():
        print(f"{TESTS[name][0]:<26} {format_pvalue(name, pvalue)}: "
              f"{normality_verdict(pvalue, alpha)}")
    return dict(pvalues)


def phase_5_normality(cfg: ExperimentConfig, sample: Sample | None, lib,
                      tasks: UnfinishedTasks) -> dict[str, float] | None:
    """Fáze 5 -- Q-Q graf (úkol qq_points) a testy normality."""
    banner("Faze 5: Normalita")
    if sample is None:
        report_skipped("Fáze 5 nemá hlavní výběr.")
        return None
    try:
        points = lib.outliers.qq_points(sample.values)
        unit = f" [{sample.unit}]" if sample.unit else ""
        path = plot_qq(points.theoretical, points.ordered, f"seřazená data{unit}",
                       cfg.plotting.figsize, cfg.plotting.dpi,
                       cfg.paths.graphs_dir / "qq_plot.png")
        print(f"Q-Q graf uložen: {cfg.paths.graphs_dir.name}/{path.name} "
              f"(n = {points.ordered.size}, krajní kvantily N(0; 1): "
              f"{fmt(points.theoretical[0])} a {fmt(points.theoretical[-1])})")
        print(f"H0: data pocházejí z normálního rozdělení, alfa = {cfg.normality.alpha:g}")
        return print_normality(sample.values, cfg.normality.alpha)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 5")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_transform(cfg: ExperimentConfig, sample: Sample | None,
                      tasks: UnfinishedTasks) -> float | None:
    """Fáze 6 -- logaritmus a Box-Coxova transformace (úkoly boxcox a boxcox_llf)."""
    banner("Faze 6: Transformace")
    if sample is None:
        report_skipped("Fáze 6 nemá hlavní výběr.")
        return None
    x = sample.values
    if np.any(x <= 0):
        report_skipped("Fáze 6: logaritmus a Box-Coxova transformace vyžadují kladná data.")
        return None
    try:
        lam = boxcox_lambda(x, boxcox_llf)
        lam_scipy = float(stats.boxcox(x)[1])
        gap = abs(lam - lam_scipy)
        status = "shoda" if gap <= cfg.diagnostics.lambda_atol else "ROZDÍL NAD TOLERANCÍ"
        print(f"Box-Cox: lambda = {fmt(lam)} (scipy.stats.boxcox {fmt(lam_scipy)}, "
              f"rozdíl {gap:.2g}, práh {cfg.diagnostics.lambda_atol:g}: {status})")
        variants = {"původní data": x, "ln x": boxcox(x, 0.0),
                    f"Box-Cox, lambda = {fmt(lam, 3)}": boxcox(x, lam)}
        for label, values in variants.items():
            print(f"{label}: šikmost = {fmt(float(stats.skew(values)))}")
            print_normality(values, cfg.normality.alpha)
        panels = {label.replace("lambda", "λ").replace(".", ","): values
                  for label, values in variants.items()}
        path = plot_transform(panels, cfg.plotting.figsize, cfg.plotting.dpi,
                              cfg.paths.graphs_dir / "transform.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return lam
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 6")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_7_rules_normal(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                         tasks: UnfinishedTasks) -> list[RuleCount] | None:
    """Fáze 7 -- kolik hodnot z normálního rozdělení označí pravidla, i když odlehlé
    hodnoty v datech nejsou (úkol normal_outside_probability)."""
    banner("Faze 7: Pravidla na datech z normalniho rozdeleni")
    sim, rules = cfg.rules_simulation, cfg.outliers
    # Výběr se generuje vždy jako první, aby nedokončený úkol nezměnil fázi 8.
    x = rng.normal(sim.mean, sim.sd, size=sim.n)
    print(f"{sim.n} hodnot z N({sim.mean:g}; {sim.sd:g}²), seed {cfg.seed}")
    try:
        cases = [(f"x̄ ± {k:g}·s", "sigma", k, lib.outliers.sigma_fences(x, k, rules.ddof))
                 for k in rules.sigma_factors]
        cases.append((f"{rules.iqr_factor:g}·IQR", "iqr", rules.iqr_factor,
                      lib.outliers.iqr_fences(x, rules.iqr_factor, rules.quantile_method)))
        counts = []
        for label, rule, k, fence in cases:
            p = normal_outside_probability(rule, k)
            count = RuleCount(label, int(np.count_nonzero(lib.outliers.outside(x, fence))),
                              sim.n * p, float(np.sqrt(sim.n * p * (1 - p))))
            counts.append(count)
            print(f"{label:<12} počet hodnot za mezemi {count.count}, očekávání "
                  f"{fmt(count.expected)} ± {fmt(count.sd, 2)} (p = {fmt(p)})")
        return counts
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 7")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_8_simulation(cfg: ExperimentConfig, rng: np.random.Generator,
                       tasks: UnfinishedTasks) -> RejectionSummary | None:
    """Fáze 8 -- podíl zamítnutí testu normality podle rozsahu výběru (úkol
    simulate_pvalues)."""
    banner("Faze 8: Simulace testu normality")
    sim = cfg.simulation
    title, test = TESTS[sim.test]
    print(f"{title}, rozdělení {sim.distribution}, {sim.repetitions} replikací pro každé n, "
          f"alfa = {sim.alpha:g}, seed {cfg.seed}")
    try:
        rates = []
        for n in sim.sizes:
            pvalues = simulate_pvalues(rng, test, sim.distribution, n, sim.repetitions)
            rates.append(rejection_rate(pvalues, sim.alpha))
        rates = np.array(rates)
        errors = np.array([mc_standard_error(r, sim.repetitions) for r in rates])
        summary = RejectionSummary(tuple(sim.sizes), rates, errors, sim.alpha)
        for n, rate, error in zip(sim.sizes, rates, errors):
            line = f"n = {n:<5} podíl zamítnutí {fmt(rate)} (Monte Carlo chyba {fmt(error, 2)})"
            if sim.distribution == "normal":
                limit = cfg.diagnostics.mc_tolerance * mc_standard_error(sim.alpha,
                                                                         sim.repetitions)
                state = "v toleranci" if abs(rate - sim.alpha) <= limit else "mimo toleranci"
                line += f", odchylka od alfa {fmt(abs(rate - sim.alpha), 2)}: {state}"
            print(line)
        if sim.distribution == "normal":
            print(f"H0 platí: podíl zamítnutí odhaduje skutečnou hladinu testu (tolerance "
                  f"{cfg.diagnostics.mc_tolerance:g} Monte Carlo chyby kolem alfa).")
        else:
            print("H0 neplatí: podíl zamítnutí odhaduje sílu testu proti rozdělení "
                  f"{sim.distribution}.")
        path = plot_rejection(summary.sizes, rates, errors, sim.alpha,
                              f"{title}, rozdělení {sim.distribution}", cfg.plotting.figsize,
                              cfg.plotting.dpi,
                              cfg.paths.graphs_dir / f"rejection_{sim.test}_{sim.distribution}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return summary
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 8")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_9_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 9 -- funkce spst_lib na pevných vstupech proti hotové funkci scipy nebo
    numpy, nebo proti uloženým číslům (test_data); nezávisí na předchozích fázích."""
    banner("Faze 9: Kontrola knihovny spst_lib")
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
            print(f"{result.function:<26} není hotová: {cause}")
        else:
            label = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<26} {label}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 02 -- ODLEHLE HODNOTY, NORMALITA, TRANSFORMACE -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    rng = np.random.default_rng(cfg.seed)
    main_sample, ruler = phase_1_data(cfg)
    times = phase_2_reaction(cfg, ruler, spst_lib, tasks)
    if cfg.data.source == "board" and cfg.data.board == "ruler":
        main_sample = times
    phase_3_rules(cfg, main_sample, spst_lib, tasks)
    phase_4_grubbs(cfg, main_sample, spst_lib, tasks)
    phase_4_winsorize(cfg, main_sample, spst_lib, tasks)
    phase_5_normality(cfg, main_sample, spst_lib, tasks)
    phase_6_transform(cfg, main_sample, tasks)
    phase_7_rules_normal(cfg, rng, spst_lib, tasks)
    phase_8_simulation(cfg, rng, tasks)
    phase_9_library(cfg, spst_lib)

    banner("CVICENI 02 -- konec")


if __name__ == "__main__":
    main()
