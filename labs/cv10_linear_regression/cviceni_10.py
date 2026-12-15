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
    Cvičení 10: lineární regrese. Vstupní skript je jízdní řád cvičení; nastavení je
    v config.yaml.

    Fáze:
        1. Data: dvojice pro jednoduchou regresi (Diabetes, nebo měření podle
           data.source), celá data Diabetes, data Longley a měření kyvadla.
        2. Jednoduchá lineární regrese: přímka, testy koeficientů, kritický obor, R².
        3. Interval spolehlivosti pro střední hodnotu a predikční interval v bodech x0,
           pás v grafu, extrapolace.
        4. Diagnostika reziduí: graf reziduí, Q-Q graf, testy normality
           a homoskedasticity.
        5. Vícenásobná regrese a kategorický prediktor (statsmodels), F-test vnořených
           modelů.
        6. Kolinearita a VIF (data Longley).
        7. Mocninný vztah: log-log model kyvadla, test směrnice, odhad g.
        8. Simulace pokrytí intervalu spolehlivosti a predikčního intervalu.
        9. Kontrola knihovny spst_lib proti scipy, statsmodels a uloženým číslům.

    Výpočty jednoduché regrese dělá vždy knihovna spst_lib; záložní výpočet není.
    Nedokončená funkce vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí
    a ostatní fáze pokračují.

    Spuštění z adresáře cvičení: python cviceni_10.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ExperimentConfig, Pairs, load_config, load_diabetes_frame, load_longley,
                        load_measurement, load_public, plot_band, plot_loglog, plot_residuals)
    from spst_lib.core import CriticalRegion
    from src import (CollinearityReport, CoverageSummary, IntervalRow, ModelSummary,
                     PowerLawReport, RegressionReport, ResidualDiagnostics, band, diagnose,
                     fit_model, group_means, interval_rows, longley_models, partial_f_test,
                     power_law_report, residuals, run_regression, simulate_coverage,
                     slope_test, verdict, vif, with_prediction, with_region)
    from utils import (CheckResult, UnfinishedTasks, banner, check_library, fmt,
                       library_cases, relation, report_data_error,
                       report_implementation_error, report_skipped)
    from utils.containers import LabData
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def label(pairs: Pairs, i: int) -> str:
    """Popisek proměnné s jednotkou pro graf (bez jednotky, když ji data neuvádějí)."""
    unit = pairs.units[i]
    return f"{pairs.names[i]} [{unit}]" if unit else pairs.names[i]


def phase_1_data(cfg: ExperimentConfig) -> LabData:
    """Fáze 1 -- dvojice pro jednoduchou regresi podle data.source, celá data Diabetes,
    data Longley a měření kyvadla (vlastní, jinak syntetická ukázka)."""
    banner("Faze 1: Data")
    data = cfg.data
    main = diabetes = longley = pendulum = None
    try:
        diabetes = load_diabetes_frame()
        print(f"Diabetes (scikit-learn): {diabetes.shape[0]} pacientů, "
              f"{diabetes.shape[1]} sloupců")
        if data.source == "public":
            main = load_public(data.dataset, data.x_variable, data.y_variable)
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
    if data.source == "board":
        try:
            main = load_measurement(data.measurement, *cfg.measurement_files())
            if main.notice:
                print(main.notice)
        except (FileNotFoundError, ValueError) as exc:
            report_data_error(exc)
    if main is not None:
        print(f"Jednoduchá regrese: {main.label}, n = {main.x.size}; x = {main.names[0]}, "
              f"y = {main.names[1]}")
    try:
        longley = load_longley()
        print(f"Longley (statsmodels): {longley.shape[0]} let "
              f"({int(longley['YEAR'].min())}–{int(longley['YEAR'].max())})")
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
    try:
        pendulum = load_measurement("pendulum", *cfg.measurement_files("pendulum"))
        print(f"Kyvadlo: {pendulum.label}, {pendulum.x.size} délek")
        if pendulum.notice and not (data.source == "board" and data.measurement == "pendulum"):
            print(pendulum.notice)
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
    return LabData(main, diabetes, longley, pendulum)


def region_text(name: str, region: CriticalRegion) -> str:
    """Kritický obor na 3 desetinná místa jako ve statistických tabulkách."""
    parts = [f"{name} <= {region.low:.3f}"] if np.isfinite(region.low) else []
    if np.isfinite(region.high):
        parts.append(f"{name} >= {region.high:.3f}")
    return " nebo ".join(parts)


def phase_2_regression(cfg: ExperimentConfig, main: Pairs | None, lib,
                       tasks: UnfinishedTasks) -> RegressionReport | None:
    """Fáze 2 -- regresní přímka a testy H0: beta1 = 0 a H0: beta0 = 0 (úkol linregress,
    převzaté funkce describe a tables) a kritický obor (převzatá funkce
    tables.critical_value; bez ní se vynechá jen jeho řádek)."""
    banner("Faze 2: Jednoducha linearni regrese")
    if main is None:
        report_skipped("Fáze 2 nemá data z fáze 1.")
        return None
    alpha, alternative = cfg.regression.alpha, cfg.hypothesis.alternative
    try:
        report = run_regression(main.x, main.y, alternative, alpha, lib)
        fit = report.fit
        print(f"Data: {main.label}; x = {label(main, 0)}, y = {label(main, 1)}, n = {report.n}")
        print(f"Přímka: y = {fmt(fit.intercept)} + {fmt(fit.slope)}·x")
        print(f"Směrnice b1 = {fmt(fit.slope)}, SE = {fmt(fit.stderr)}; "
              f"H0: beta1 = 0, H1: beta1 {relation(alternative)} 0: t = {fmt(fit.tvalue)}, "
              f"df = {fit.df}, p = {fmt(fit.pvalue)}, {verdict(fit.pvalue, alpha)}")
        print(f"Úsek b0 = {fmt(fit.intercept)}, SE = {fmt(fit.intercept_stderr)}; "
              f"H0: beta0 = 0, H1: beta0 {relation(alternative)} 0: "
              f"t = {fmt(fit.intercept_tvalue)}, p = {fmt(fit.intercept_pvalue)}")
        try:
            report = with_region(report, lib)
            print(f"kritický obor (alfa = {alpha:g}): {region_text('t', report.region)}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 2", "kritický obor")
        print(f"R² = {fmt(fit.rsquared)} (r = {fmt(fit.rvalue)}, R² = r²); "
              f"reziduální směrodatná odchylka s = {fmt(fit.residual_sd)}")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_3_intervals(cfg: ExperimentConfig, main: Pairs | None,
                      report: RegressionReport | None, lib,
                      tasks: UnfinishedTasks) -> list[IntervalRow] | None:
    """Fáze 3 -- interval spolehlivosti pro střední hodnotu (úkol mean_interval)
    a predikční interval (úkol prediction_interval; bez něj se vynechá jen jeho část)
    v bodech x0 a pás v grafu."""
    banner("Faze 3: Interval spolehlivosti a predikcni interval")
    if main is None or report is None:
        report_skipped("Fáze 3: výpočet nepokračuje, chybí výsledek fáze 2.")
        return None
    level = 1.0 - cfg.regression.alpha
    alternative = cfg.regression.interval_alternative
    fit = report.fit
    try:
        rows = interval_rows(report, cfg.hypothesis.x0, level, alternative, lib)
        low, high = report.x_range
        print(f"Spolehlivost {100 * level:g} %, alternative = {alternative}; naměřené x "
              f"v rozsahu {fmt(low)} až {fmt(high)}")
        for row in rows:
            note = " (EXTRAPOLACE: mimo naměřený rozsah x)" if row.extrapolation else ""
            print(f"x0 = {fmt(row.x0)}: odhad y0 = {fmt(row.estimate)}; IS pro střední "
                  f"hodnotu ({fmt(row.mean.low)}; {fmt(row.mean.high)}){note}")
        grid = np.linspace(min(low, *cfg.hypothesis.x0), max(high, *cfg.hypothesis.x0), 120)
        mean_band = band(fit, grid, level, lib.regression.mean_interval)
        prediction_band = None
        try:
            rows = with_prediction(rows, report, level, alternative, lib)
            for row in rows:
                print(f"x0 = {fmt(row.x0)}: predikční interval nového pozorování "
                      f"({fmt(row.observation.low)}; {fmt(row.observation.high)})")
            prediction_band = band(fit, grid, level, lib.regression.prediction_interval)
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 3", "predikční interval")
        path = plot_band(main.x, main.y, grid, fit.predict(grid), mean_band, prediction_band,
                         report.x_range, label(main, 0), label(main, 1),
                         f"R² = {fit.rsquared:.4f}".replace(".", ","), cfg.plotting.figsize,
                         cfg.plotting.dpi, cfg.paths.graphs_dir / f"band_{cfg.data.source}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return rows
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_diagnostics(cfg: ExperimentConfig, main: Pairs | None,
                        report: RegressionReport | None) -> ResidualDiagnostics | None:
    """Fáze 4 -- rezidua přímky z fáze 2, jejich grafy a testy předpokladů (scipy,
    statsmodels)."""
    banner("Faze 4: Diagnostika rezidui")
    if main is None or report is None:
        report_skipped("Fáze 4: výpočet nepokračuje, chybí výsledek fáze 2.")
        return None
    alpha, fit = cfg.regression.alpha, report.fit
    try:
        errors = residuals(main.x, main.y, fit)
        result = diagnose(main.x, errors, fit.residual_sd)
        print(f"Rezidua: n = {result.n}, průměr {fmt(result.mean)} (u přímky s úsekem nulový), "
              f"|e| > 2s: {result.outside_two} z {result.n}")
        print(f"Normalita (Shapirův-Wilkův test): p = {fmt(result.shapiro_pvalue)}, "
              f"{verdict(result.shapiro_pvalue, alpha)}")
        print(f"Homoskedasticita (Breuschův-Paganův test): LM = {fmt(result.bp_statistic)}, "
              f"p = {fmt(result.bp_pvalue)}, {verdict(result.bp_pvalue, alpha)}")
        path = plot_residuals(fit.predict(main.x), errors, main.units[1], cfg.plotting.figsize,
                              cfg.plotting.dpi, cfg.paths.graphs_dir / f"residuals_{cfg.data.source}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return result
    except Exception as exc:
        report_implementation_error(exc)
    return None


def coefficient_lines(model: ModelSummary) -> list[str]:
    """Tabulka koeficientů modelu pro výpis."""
    lines = [f"{'koeficient':<16} {'odhad':>10} {'SE':>10} {'t':>9} {'p':>10}"]
    for c in model.coefficients:
        lines.append(f"{c.name:<16} {fmt(c.estimate):>10} {fmt(c.stderr):>10} "
                     f"{fmt(c.tvalue):>9} {fmt(c.pvalue):>10}")
    return lines


def phase_5_multiple(cfg: ExperimentConfig, frame, lib,
                     tasks: UnfinishedTasks) -> tuple[ModelSummary, ModelSummary] | None:
    """Fáze 5 -- menší a větší model ze statsmodels, umělá proměnná pohlaví a F-test
    vnořených modelů (úkol partial_f_test; bez něj se vynechá jen jeho řádek)."""
    banner("Faze 5: Vicenasobna regrese a kategoricky prediktor")
    if frame is None:
        report_skipped("Fáze 5 nemá data Diabetes z fáze 1.")
        return None
    multiple, alpha, response = cfg.multiple, cfg.regression.alpha, cfg.data.y_variable
    try:
        reduced = fit_model(frame, response, multiple.reduced)
        full = fit_model(frame, response, multiple.reduced + multiple.added)
        for model in (reduced, full):
            print(f"Model {model.formula}: n = {model.n}, R² = {fmt(model.rsquared)}, "
                  f"upravené R² = {fmt(model.rsquared_adj)}")
        print("\n".join(coefficient_lines(full)))
        if "sex" in multiple.added:
            means = group_means(frame, response, "sex")
            dummy = next(c for c in full.coefficients if c.name.startswith("C(sex)"))
            print(f"Umělá proměnná {dummy.name}: 1 pro kód 2, 0 pro kód 1; rozdíl průměrů "
                  f"y (kód 2 minus kód 1) při stejných ostatních proměnných: "
                  f"{fmt(dummy.estimate)}")
            print(f"Průměry y bez ohledu na ostatní proměnné: kód 1 {fmt(means[1.0])}, "
                  f"kód 2 {fmt(means[2.0])} (rozdíl {fmt(means[2.0] - means[1.0])})")
        try:
            test = partial_f_test(reduced.sse, reduced.df_resid, full.sse, full.df_resid, lib)
            print(f"F-test H0: koeficienty přidaných proměnných ({', '.join(multiple.added)}) "
                  f"jsou nulové: F = {fmt(test.statistic)}, df = ({test.df1:g}, {test.df2:g}), "
                  f"p = {fmt(test.pvalue)}, {verdict(test.pvalue, alpha)}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 5", "F-test vnořených modelů")
        return reduced, full
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_collinearity(cfg: ExperimentConfig, frame,
                         tasks: UnfinishedTasks) -> CollinearityReport | None:
    """Fáze 6 -- jednoduchá a vícenásobná regrese na datech Longley (statsmodels) a VIF
    (úkol vif; bez něj se vynechá jen tato část)."""
    banner("Faze 6: Kolinearita a VIF")
    if frame is None:
        report_skipped("Fáze 6 nemá data Longley z fáze 1.")
        return None
    col = cfg.collinearity
    try:
        report = longley_models(frame, col.predictors, col.focus)
        first, second, r = report.strongest_pair
        print(f"Longley, y = TOTEMP, n = {report.n}; nejsilnější párová korelace "
              f"{first} a {second}: r = {fmt(r)}")
        for name, slope in (("jednoduchá regrese", report.simple),
                            ("vícenásobná regrese", report.multiple)):
            print(f"Směrnice {col.focus}, {name}: {fmt(slope.estimate)}, SE = "
                  f"{fmt(slope.stderr)}, p = {fmt(slope.pvalue)}")
        print(f"Vícenásobná regrese: R² = {fmt(report.rsquared)}, číslo podmíněnosti "
              f"{fmt(report.condition_number)}")
        try:
            factors = vif(frame.loc[:, list(col.predictors)].to_numpy(dtype=float))
            for name, value in zip(col.predictors, factors):
                note = " (silná kolinearita)" if value > col.vif_threshold else ""
                print(f"VIF {name:<8} {fmt(value):>8}{note}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 6", "VIF")
        return report
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_7_power_law(cfg: ExperimentConfig, pendulum: Pairs | None, lib,
                      tasks: UnfinishedTasks) -> PowerLawReport | None:
    """Fáze 7 -- log-log regrese kyvadla (úkol linregress), odhad g a test směrnice
    (úkol slope_test; bez něj se vynechá jen jeho řádek)."""
    banner("Faze 7: Mocninny vztah: kyvadlo")
    if pendulum is None:
        report_skipped("Fáze 7 nemá data kyvadla z fáze 1.")
        return None
    law, alpha = cfg.power_law, cfg.regression.alpha
    try:
        report = power_law_report(pendulum.x, pendulum.y, law.slope0, lib)
        fit = report.fit
        print(f"Data: {pendulum.label}, n = {fit.n}")
        print(f"log-log přímka: ln T = {fmt(fit.intercept)} + {fmt(fit.slope)}·ln L, "
              f"SE(b1) = {fmt(fit.stderr)}, R² = {fmt(fit.rsquared, 6)}")
        print(f"T = {fmt(float(np.exp(fit.intercept)))}·L^{fmt(fit.slope)} "
              f"(teorie: T = 2π/√g · L^0.5)")
        print(f"g z úseku volné přímky: {fmt(report.g_intercept)} m/s²; g z přímky "
              f"s pevnou směrnicí {law.slope0:g}: {fmt(report.g_fixed)} m/s² "
              f"(srovnání: {law.g_reference:g} m/s²)")
        try:
            test = slope_test(fit, law.slope0, law.alternative, lib)
            print(f"H0: b = {law.slope0:g}, H1: b {relation(law.alternative)} {law.slope0:g}: "
                  f"t = {fmt(test.statistic)}, df = {test.df:g}, p = {fmt(test.pvalue)}, "
                  f"{verdict(test.pvalue, alpha)}")
        except NotImplementedError as exc:
            tasks.skip_line(exc, "Fáze 7", "test směrnice")
        path = plot_loglog(pendulum.x, pendulum.y, fit.intercept, fit.slope,
                           cfg.plotting.figsize, cfg.plotting.dpi,
                           cfg.paths.graphs_dir / "pendulum_loglog.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return report
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 7")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_8_coverage(cfg: ExperimentConfig, rng: np.random.Generator, lib,
                     tasks: UnfinishedTasks) -> CoverageSummary | None:
    """Fáze 8 -- simulace pokrytí intervalu spolehlivosti a predikčního intervalu
    (úkoly linregress, mean_interval, prediction_interval)."""
    banner("Faze 8: Simulace pokryti intervalu")
    cov, level = cfg.coverage, 1.0 - cfg.regression.alpha
    print(f"Model y = {cov.intercept:g} + {cov.slope:g}·x + N(0; {cov.sigma:g}²), x = "
          f"{', '.join(f'{v:g}' for v in cov.levels)} (každé {cov.repeats}×), x0 = {cov.x0:g}; "
          f"{cov.reps} opakování, spolehlivost {100 * level:g} %, seed {cfg.seed}")
    try:
        summary = simulate_coverage(rng, cov.levels, cov.repeats, cov.intercept, cov.slope,
                                    cov.sigma, cov.x0, cov.reps, level, lib)
        tolerance = cfg.diagnostics.mc_tolerance
        for row in summary.rows:
            if row.nominal is None:
                print(f"{row.name}: {fmt(row.fraction)} (nový bod kolísá kolem přímky "
                      f"s rozptylem σ², interval pro střední hodnotu s tím nepočítá)")
                continue
            status = "v toleranci" if row.deviation <= tolerance else "mimo toleranci"
            print(f"{row.name}: {fmt(row.fraction)}, očekáváno {fmt(row.nominal)} "
                  f"(odchylka {fmt(row.deviation, 2)} násobku Monte Carlo chyby: {status})")
        return summary
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 8")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_9_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 9 -- funkce spst_lib na pevných vstupech proti hotové funkci scipy nebo
    statsmodels, jinak proti uloženým číslům (test_data); nezávisí na předchozích fázích."""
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
            print(f"{result.function:<31} není hotová: {cause}")
        else:
            text = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<31} {text}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 10 -- LINEARNI REGRESE -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    rng = np.random.default_rng(cfg.seed)
    data = phase_1_data(cfg)
    report = phase_2_regression(cfg, data.main, spst_lib, tasks)
    phase_3_intervals(cfg, data.main, report, spst_lib, tasks)
    phase_4_diagnostics(cfg, data.main, report)
    phase_5_multiple(cfg, data.diabetes, spst_lib, tasks)
    phase_6_collinearity(cfg, data.longley, tasks)
    phase_7_power_law(cfg, data.pendulum, spst_lib, tasks)
    phase_8_coverage(cfg, rng, spst_lib, tasks)
    phase_9_library(cfg, spst_lib)

    banner("CVICENI 10 -- konec")


if __name__ == "__main__":
    main()
