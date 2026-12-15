# -*- coding: utf-8 -*-

"""
Created on 11. 12. 2026 at 08:00:00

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
    Cvičení 11: diagnostické testy a shoda metod. Vstupní skript je jízdní řád cvičení;
    nastavení je v config.yaml.

    Fáze:
        1. Data: znak Wisconsin Breast Cancer s diagnózou, hodnocení dvou hodnotitelů
           (s měřením pravítkem) a měření dvěma metodami.
        2. Binární test proti skutečnosti: tabulka 2 × 2, senzitivita a specificita
           s intervaly spolehlivosti (data.source: public = znak ≥ práh, board =
           hodnotitel 1 proti pravítku).
        3. Prediktivní hodnoty PPV a NPV v závislosti na prevalenci.
        4. ROC křivka znaku, AUC a práh s největším Youdenovým indexem
           (src/threshold.py).
        5. Shoda dvou hodnotitelů: Cohenova kappa.
        6. Shoda dvou metod: meze shody Blanda a Altmana porovnané s přijatelným
           rozdílem z config.yaml a proporcionální chyba (src/agreement.py).
        7. Kontrola knihovny spst_lib proti scikit-learn, statsmodels a scipy.

    Výpočty dělá vždy knihovna spst_lib a balík src; záložní výpočet není. Nedokončená
    funkce vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí a ostatní fáze
    pokračují.

    Spuštění z adresáře cvičení: python cviceni_11.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import numpy as np

    import spst_lib
    from dataio import (ExperimentConfig, MethodsData, RatingData, ScoreData,
                        load_breast_cancer_feature, load_config, load_methods, load_rating,
                        plot_bland_altman, plot_predictive_values, plot_roc)
    from src import classify, proportional_bias, youden_threshold
    from utils import (AgreementSummary, BinaryTestSummary, CheckResult, KappaSummary,
                       RocSummary, UnfinishedTasks, banner, check_library, fmt,
                       library_cases, report_data_error, report_implementation_error,
                       report_skipped)
except Exception as e:      # ImportError i SyntaxError ve studentském souboru
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)


def interval_text(low: float, high: float) -> str:
    """Interval do výpisu: (dolní mez; horní mez)."""
    return f"({fmt(low)}; {fmt(high)})"


def print_table(table: np.ndarray, rows: str, columns: str) -> None:
    """Tabulka 2 × 2 do výpisu: řádky a sloupce v pořadí 1, 0."""
    print(f"{rows} \\ {columns}: [[{table[0, 0]}, {table[0, 1]}], "
          f"[{table[1, 0]}, {table[1, 1]}]], n = {int(table.sum())}")


def phase_1_data(cfg: ExperimentConfig) -> tuple:
    """Fáze 1 -- znak Wisconsin Breast Cancer, hodnocení dvou hodnotitelů a měření dvěma
    metodami."""
    banner("Faze 1: Data")
    paths = cfg.paths
    loaders = (
        lambda: load_breast_cancer_feature(cfg.diagnostic_test.feature),
        lambda: load_rating(paths.rating_own_file, paths.rating_example_file),
        lambda: load_methods(paths.methods_own_file, paths.methods_example_file))
    loaded = []
    for loader in loaders:
        try:
            data = loader()
            print(f"Zdroj: {data.label}")
            if getattr(data, "notice", None):
                print(data.notice)
            if isinstance(data, RatingData) and data.truth is None:
                print("Sloupec truth je prázdný: senzitivitu a specificitu hodnotitele nelze "
                      "spočítat (data.source: board).")
            loaded.append(data)
        except (FileNotFoundError, ValueError) as exc:
            report_data_error(exc)
            loaded.append(None)
    return tuple(loaded)


def phase_2_test(cfg: ExperimentConfig, scores: ScoreData | None, rating: RatingData | None,
                 lib, tasks: UnfinishedTasks) -> BinaryTestSummary | None:
    """Fáze 2 -- tabulka 2 × 2 binárního testu proti skutečnosti (úkol confusion_table),
    senzitivita a specificita (úkoly sensitivity, specificity) s intervaly
    z intervals.proportion_ci a prediktivní hodnoty při prevalenci ve výběru."""
    banner("Faze 2: Senzitivita a specificita")
    if cfg.data.source == "public":
        if scores is None:
            report_skipped("Fáze 2 nemá data z fáze 1.")
            return None
        threshold = cfg.diagnostic_test.threshold
        truth, test = scores.truth, classify(scores.scores, threshold)
        print(f"Test: {scores.feature} >= {threshold:g} je pozitivní; skutečnost: zhoubný "
              "nález (1), nezhoubný (0).")
    else:
        if rating is None or rating.truth is None:
            report_skipped("Fáze 2 nemá data z fáze 1 (hodnocení se skutečností).")
            return None
        truth, test = rating.truth, rating.rater_1
        print("Test: hodnocení hodnotitele 1 (1 = A je delší); skutečnost: měření pravítkem.")
    est = cfg.estimation
    level = f"{100 * est.confidence_level:g}%"
    try:
        table = lib.diagnostic.confusion_table(truth, test)
        print_table(table, "skutečnost", "test")
        (tp, fn), (fp, tn) = table.tolist()
        se, sp = lib.diagnostic.sensitivity(table), lib.diagnostic.specificity(table)
        for name, value, count, nobs in (("Senzitivita", se, tp, tp + fn),
                                         ("Specificita", sp, tn, fp + tn)):
            ci = lib.intervals.proportion_ci(count, nobs, est.confidence_level,
                                             est.proportion_method)
            print(f"{name} {count}/{nobs} = {fmt(value)}, {level} IS "
                  f"({est.proportion_method}): {interval_text(ci.low, ci.high)}")
        prevalence = (tp + fn) / table.sum()
        print(f"Prevalence ve výběru (tp + fn)/n = {fmt(prevalence)}")
        if 0.0 < prevalence < 1.0 and se > 0.0 and sp > 0.0:
            values = lib.diagnostic.predictive_values(se, sp, prevalence)
            print(f"Při prevalenci ve výběru: PPV = {fmt(values.ppv)}, NPV = {fmt(values.npv)}")
        return BinaryTestSummary(table, se, sp, prevalence)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_3_prevalence(cfg: ExperimentConfig, summary: BinaryTestSummary | None, lib,
                       tasks: UnfinishedTasks):
    """Fáze 3 -- PPV a NPV pro prevalence z config.yaml a jejich graf (úkol
    predictive_values) se senzitivitou a specificitou z fáze 2."""
    banner("Faze 3: Prediktivni hodnoty a prevalence")
    if summary is None:
        report_skipped("Fáze 3 nemá výsledek fáze 2.")
        return None
    se, sp = summary.sensitivity, summary.specificity
    if se == 0.0 or sp == 0.0:
        report_skipped("Fáze 3: senzitivita nebo specificita je 0, prediktivní hodnoty "
                       "se nepočítají.")
        return None
    try:
        prevalences = np.array(cfg.diagnostic_test.prevalences)
        values = lib.diagnostic.predictive_values(se, sp, prevalences)
        print(f"Se = {fmt(se)}, Sp = {fmt(sp)}")
        print(f"{'prevalence':>12}{'PPV':>10}{'NPV':>10}")
        for p, ppv, npv in zip(prevalences, values.ppv, values.npv):
            print(f"{fmt(p):>12}{fmt(ppv):>10}{fmt(npv):>10}")
        grid = np.geomspace(0.001, 0.999, 400)
        curve = lib.diagnostic.predictive_values(se, sp, grid)
        path = plot_predictive_values(
            grid, curve.ppv, curve.npv, prevalences,
            f"Se = {fmt(se).replace('.', ',')}, Sp = {fmt(sp).replace('.', ',')}",
            cfg.plotting.figsize, cfg.plotting.dpi,
            cfg.paths.graphs_dir / f"predictive_values_{cfg.data.source}.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return values
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_roc(cfg: ExperimentConfig, scores: ScoreData | None, lib,
                tasks: UnfinishedTasks) -> RocSummary | None:
    """Fáze 4 -- ROC křivka a AUC znaku (úkoly roc_curve, roc_auc) a práh s největším
    Youdenovým indexem (úkol youden_threshold v src/threshold.py)."""
    banner("Faze 4: ROC krivka a AUC")
    if scores is None:
        report_skipped("Fáze 4 nemá data z fáze 1.")
        return None
    threshold = cfg.diagnostic_test.threshold
    try:
        curve = lib.diagnostic.roc_curve(scores.truth, scores.scores)
        auc = lib.diagnostic.roc_auc(curve.fpr, curve.tpr)
        print(f"Znak {scores.feature}: {curve.thresholds.size} bodů ROC křivky, "
              f"AUC = {fmt(auc)}")
        if auc < 0.5:
            print("AUC < 0.5: vyšší hodnota znaku svědčí spíše pro nezhoubný nález.")
        choice = youden_threshold(curve)
        print(f"Největší Youdenův index J = {fmt(choice.youden)} při prahu "
              f"{fmt(choice.threshold)}: Se = {fmt(choice.sensitivity)}, "
              f"Sp = {fmt(choice.specificity)}")
        index = int(np.flatnonzero(curve.thresholds >= threshold)[-1])
        config_se, config_sp = curve.tpr[index], 1.0 - curve.fpr[index]
        print(f"Práh z config.yaml {threshold:g}: Se = {fmt(config_se)}, "
              f"Sp = {fmt(config_sp)}, J = {fmt(config_se + config_sp - 1.0)}")
        path = plot_roc(curve.fpr, curve.tpr, auc,
                        [(f"Youden, práh {fmt(choice.threshold).replace('.', ',')}",
                          1.0 - choice.specificity, choice.sensitivity),
                         (f"práh {f'{threshold:g}'.replace('.', ',')} (config.yaml)",
                          curve.fpr[index], curve.tpr[index])],
                        scores.feature, cfg.plotting.figsize, cfg.plotting.dpi,
                        cfg.paths.graphs_dir / "roc.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return RocSummary(curve, auc, choice)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_kappa(cfg: ExperimentConfig, rating: RatingData | None, lib,
                  tasks: UnfinishedTasks) -> KappaSummary | None:
    """Fáze 5 -- tabulka shody dvou hodnotitelů (úkol confusion_table) a Cohenova kappa
    (úkol cohens_kappa); se skutečností i shoda každého hodnotitele s ní."""
    banner("Faze 5: Shoda hodnotitelu (Cohenova kappa)")
    if rating is None:
        report_skipped("Fáze 5 nemá data z fáze 1.")
        return None
    try:
        table = lib.diagnostic.confusion_table(rating.rater_1, rating.rater_2)
        print_table(table, "hodnotitel 1", "hodnotitel 2")
        n = int(table.sum())
        print(f"Podíl odpovědí ano: hodnotitel 1 {fmt(table[0].sum() / n)}, "
              f"hodnotitel 2 {fmt(table[:, 0].sum() / n)}")
        kappa = lib.diagnostic.cohens_kappa(table)
        print(f"p0 = {fmt(kappa.p_observed)}, pe = {fmt(kappa.p_expected)}, "
              f"kappa = {fmt(kappa.kappa)}")
        if rating.truth is not None:
            for name, answers in (("hodnotitel 1", rating.rater_1),
                                  ("hodnotitel 2", rating.rater_2)):
                own = lib.diagnostic.cohens_kappa(
                    lib.diagnostic.confusion_table(rating.truth, answers))
                print(f"Shoda se skutečností ({name}): p0 = {fmt(own.p_observed)}, "
                      f"kappa = {fmt(own.kappa)}")
        print("Kappa popisuje shodu hodnotitelů navzájem, ne správnost hodnocení.")
        return KappaSummary(table, kappa)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 5")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_agreement(cfg: ExperimentConfig, methods: MethodsData | None, lib,
                      tasks: UnfinishedTasks) -> AgreementSummary | None:
    """Fáze 6 -- meze shody Blanda a Altmana (úkol limits_of_agreement), jejich
    porovnání s přijatelným rozdílem agreement.max_difference a proporcionální chyba
    (úkol proportional_bias v src/agreement.py)."""
    banner("Faze 6: Shoda dvou metod (Bland-Altman)")
    if methods is None:
        report_skipped("Fáze 6 nemá data z fáze 1.")
        return None
    agr = cfg.agreement
    unit = agr.unit
    try:
        limits = lib.diagnostic.limits_of_agreement(methods.a, methods.b, agr.coverage)
        diffs = methods.a - methods.b
        print(f"Rozdíl d = {agr.method_a} - {agr.method_b} [{unit}], n = {diffs.size}")
        print(f"Průměrný rozdíl = {fmt(limits.bias)} {unit}, s = {fmt(limits.sd)} {unit}")
        z = (limits.high - limits.bias) / limits.sd if limits.sd > 0 else float("nan")
        print(f"Meze shody ({100 * agr.coverage:g} %, z = {z:.3f}): "
              f"{interval_text(limits.low, limits.high)} {unit}")
        outside = int(np.sum((diffs < limits.low) | (diffs > limits.high)))
        print(f"Mimo meze leží {outside} z {diffs.size} rozdílů.")
        # Přijatelnost mezí se posuzuje věcně (README, sekce 5.6): obě meze shody musí
        # ležet v intervalu ±max_difference daném předem v config.yaml.
        limit = agr.max_difference
        acceptable = bool(-limit <= limits.low and limits.high <= limit)
        print(f"Přijatelný rozdíl jednoho měření (agreement.max_difference): "
              f"±{limit:g} {unit}.")
        if acceptable:
            print(f"Závěr: obě meze shody leží v ±{limit:g} {unit}; z hlediska mezí shody "
                  f"lze metody zaměňovat (platí, pokud se nepotvrdí proporcionální chyba).")
        else:
            print(f"Závěr: meze shody přesahují ±{limit:g} {unit}; metody nelze zaměňovat.")
        trend = proportional_bias(methods.a, methods.b)
        decision = "zamítáme" if trend.pvalue <= agr.alpha else "nezamítáme"
        print(f"Přímka rozdílů proti průměrům: směrnice = {fmt(trend.slope)}, "
              f"p = {fmt(trend.pvalue)}; H0: směrnice 0 {decision} na hladině "
              f"alfa = {agr.alpha:g}.")
        path = plot_bland_altman((methods.a + methods.b) / 2.0, diffs, limits.bias,
                                 limits.low, limits.high, trend.slope, trend.intercept,
                                 agr.coverage, agr.method_a, agr.method_b, unit,
                                 cfg.plotting.figsize, cfg.plotting.dpi,
                                 cfg.paths.graphs_dir / "bland_altman.png")
        print(f"Graf uložen: {cfg.paths.graphs_dir.name}/{path.name}")
        return AgreementSummary(limits, trend, acceptable)
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 6")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_7_library(cfg: ExperimentConfig, lib) -> list[CheckResult] | None:
    """Fáze 7 -- funkce spst_lib na pevných vstupech proti hotové funkci scikit-learn,
    statsmodels nebo scipy; nezávisí na předchozích fázích."""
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
            print(f"{result.function:<34} není hotová: {cause}")
        else:
            label = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<34} {label}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(config_path: str | Path | None = None) -> None:
    """Načte konfiguraci (výchozí config.yaml vedle skriptu) a spustí fáze v pořadí."""
    banner("CVICENI 11 -- DIAGNOSTICKE TESTY A SHODA METOD -- start")

    try:
        cfg = load_config(config_path or Path(__file__).with_name("config.yaml"))
    except (ValueError, FileNotFoundError) as e:
        print(f"[CHYBA KONFIGURACE] {e}")
        sys.exit(1)

    tasks = UnfinishedTasks()
    scores, rating, methods = phase_1_data(cfg)
    summary = phase_2_test(cfg, scores, rating, spst_lib, tasks)
    phase_3_prevalence(cfg, summary, spst_lib, tasks)
    phase_4_roc(cfg, scores, spst_lib, tasks)
    phase_5_kappa(cfg, rating, spst_lib, tasks)
    phase_6_agreement(cfg, methods, spst_lib, tasks)
    phase_7_library(cfg, spst_lib)

    banner("CVICENI 11 -- konec")


if __name__ == "__main__":
    main()
