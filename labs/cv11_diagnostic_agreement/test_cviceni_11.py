# -*- coding: utf-8 -*-

"""
Created on 11. 12. 2026 at 08:30:00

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
    Testy cvičení 11. Knihovna spst_lib a funkce src se porovnávají s hodnotami uloženými
    v test_data/reference_cv11.npz (scikit-learn, statsmodels, scipy a přesné zlomky);
    testy nedokončených úkolů jsou označené xfail. Pipeline počítá vždy knihovnou
    spst_lib (záložní výpočet není): testy pipeline, které potřebují studentovy funkce,
    volají nejdřív require_tasks() a ve studentské verzi jsou xfail. Přeskočení přesně
    závislých fází se testuje v řešení s jednou funkcí nahrazenou nedokončenou. Vstupní
    skript, src a spst_lib se načítají až ve fixtures (lab_module), takže syntaktická
    chyba ve vašem souboru shodí jen testy, které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestIntervals, TestDiagnostic, TestRoc,
    TestKappa, TestAgreementLimits, TestThreshold, TestProportionalBias, TestExtensions
    (rozšiřující úkoly, nepovinné), TestLibraryCheck, TestPipeline.

    Spuštění z adresáře cvičení: python -m pytest -v
"""

from __future__ import annotations

import importlib
import importlib.util
import math
import re
from dataclasses import astuple
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import yaml
from matplotlib import image

from dataio import (load_breast_cancer_feature, load_config, load_methods, load_rating,
                    read_measurement)
from utils import UnfinishedTasks, check_library, library_cases
from utils.library_check import CheckCase, difference

LAB = Path(__file__).resolve().parent
student_task = pytest.mark.xfail(raises=NotImplementedError, strict=False,
                                 reason="Studentský úkol zatím není doplněn.")
# Rozšiřující úkoly jsou nepovinné. Nedoplněný úkol skončí xfailed jako povinný úkol
# a výsledek testů neovlivní; doplněný, ale chybný úkol skončí FAILED, protože pokus
# o řešení má dostat stejnou zpětnou vazbu jako povinný úkol.
extension_task = pytest.mark.xfail(raises=NotImplementedError, strict=False,
                                   reason="Rozšiřující úkol (nepovinný) zatím není doplněn.")
ALTERNATIVES = ("two-sided", "less", "greater")
# Vzorce a scikit-learn/statsmodels počítají stejné veličiny jiným pořadím operací;
# rozdíl je zaokrouhlovací chyba (řádově 1e-15 relativně). Tolerance 1e-12 ji pokryje
# s rezervou.
RTOL = 1e-12
# Absolutní tolerance pro hodnoty blízké nule (meze intervalů pro podíl 0 nebo 1).
ATOL = 1e-12
EXAMPLES = {"rating": LAB / "data" / "measurement_rating_example.csv",
            "methods": LAB / "data" / "measurement_methods_example.csv"}


def lab_module(name: str):
    """Načte modul cvičení (vstupní skript, src, spst_lib) až v testu, který ho používá.

    Chyba ve vašem souboru (např. SyntaxError ve zkopírovaném modulu spst_lib) tak shodí
    jen testy, které modul potřebují; ostatní testy proběhnou. Vstupní skript při chybě
    importu vypíše [CHYBA IMPORTU] a skončí (SystemExit); test to ohlásí jako chybu."""
    try:
        return importlib.import_module(name)
    except SystemExit:
        pytest.fail(f"{name} se nenačetl, viz hlášku [CHYBA IMPORTU] ve výpisu testu.",
                    pytrace=False)


@pytest.fixture
def entry():
    """Vstupní skript cviceni_11.py."""
    return lab_module("cviceni_11")


@pytest.fixture
def src():
    """Balík src (látka cvičení)."""
    return lab_module("src")


@pytest.fixture
def core():
    """Předvyplněný modul spst_lib/core.py (načte i balík spst_lib)."""
    return lab_module("spst_lib.core")


def spst_lib_module():
    """Knihovna spst_lib se načítá až v testech, které ji volají (viz lab_module)."""
    return lab_module("spst_lib")


@pytest.fixture
def spst_lib():
    return spst_lib_module()


@pytest.fixture(scope="session")
def reference() -> dict[str, np.ndarray]:
    """Referenční hodnoty (test_data/make_reference.py, mimo studentskou verzi).

    Klíče: prop_counts, prop_nobs, levels, propci_<metoda>_<alt>; binary_truth,
    binary_test, binary_tables; tables_2x2, rates_2x2 ([Se, Sp, PPV, NPV] ve výběru);
    pv_cases ([Se, Sp]), pv_prevalence, pv_ppv, pv_npv, r2_lr; roc_count,
    roc_truth|scores|fpr|tpr|thresholds|auc_<i>; kappa_count, kappa_table_<i>, kappa_<i>
    ([p0, pe, kappa]; i = 0 je ukázka hodnocení), rating_table, rating_r1_table,
    r1_tables, r1_weighted; loa_count, coverages, loa_a|b_<i>, loa_<i> (pokrytí ×
    [d̄, s, dolní, horní]; i = 0 je ukázka tepu), trend_<i> ([směrnice, absolutní člen,
    p]), r3_ci_<i>; bc_auc, bc_points, bc_table, bc_rates, bc_prevalences, bc_pv,
    bc_youden ([práh, Se, Sp, J]), bc_threshold; source.
    """
    with np.load(LAB / "test_data" / "reference_cv11.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def values_of(result) -> np.ndarray:
    """Výsledek (dataclass, číslo nebo pole) jako pole čísel."""
    if hasattr(result, "__dataclass_fields__"):
        result = astuple(result)
    return np.asarray(result, dtype=float)


def require_tasks() -> None:
    """Zavolá všech 11 povinných úkolů cvičení (včetně převzaté funkce) na malém vstupu;
    výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    table = np.array([[3, 1], [2, 4]])
    lib.intervals.proportion_ci(1, 3, 0.95, "wilson", "two-sided")
    lib.diagnostic.confusion_table(np.array([1, 0, 1]), np.array([1, 1, 0]))
    lib.diagnostic.sensitivity(table)
    lib.diagnostic.specificity(table)
    lib.diagnostic.predictive_values(0.8, 0.9, 0.3)
    curve = lib.diagnostic.roc_curve(np.array([1, 0, 1, 0]), np.array([0.9, 0.2, 0.4, 0.5]))
    lib.diagnostic.roc_auc(curve.fpr, curve.tpr)
    lib.diagnostic.cohens_kappa(table)
    lib.diagnostic.limits_of_agreement(np.array([1.0, 2.0, 4.0]), np.array([1.5, 2.0, 3.0]))
    src.youden_threshold(curve)
    src.proportional_bias(np.array([1.0, 2.0, 4.0]), np.array([1.5, 2.0, 3.0]))


def phase_blocks(out: str) -> dict[int, str]:
    """Rozdělí výpis pipeline na bloky podle nadpisů „Faze N: …“ (klíč N)."""
    blocks: dict[int, list[str]] = {}
    current = 0
    for line in out.splitlines():
        match = re.match(r"Faze (\d): ", line)
        if match:
            current = int(match.group(1))
        blocks.setdefault(current, []).append(line)
    return {phase: "\n".join(lines) for phase, lines in blocks.items()}


def _update(values: dict[str, Any], changes: dict[str, Any]) -> None:
    for key, value in changes.items():
        if isinstance(value, dict):
            _update(values[key], value)
        else:
            values[key] = value


@pytest.fixture
def make_config(tmp_path: Path):
    """Vrátí funkci, která zapíše kopii config.yaml se změnami do tmp_path. Výchozí změny:
    absolutní cesty k ukázkovým datům a k referenci, vlastní data v tmp_path/own
    (neexistují), grafy do tmp_path/graphs v nízkém rozlišení (rychlejší testy)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"paths": {
            "rating_own_file": str(tmp_path / "own" / "measurement_rating.csv"),
            "methods_own_file": str(tmp_path / "own" / "measurement_methods.csv"),
            "rating_example_file": str(LAB / paths["rating_example_file"]),
            "methods_example_file": str(LAB / paths["methods_example_file"]),
            "reference_file": str(LAB / paths["reference_file"]),
            "graphs_dir": str(tmp_path / "graphs")}, "plotting": {"dpi": 40}})
        _update(raw, changes or {})
        path = tmp_path / "config.yaml"
        path.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
        return path
    return factory


def write_own(tmp_path: Path, kind: str, text: str) -> Path:
    """Zapíše vlastní soubor měření do tmp_path/own (jako data\\own\\ ve cvičení)."""
    path = tmp_path / "own" / f"measurement_{kind}.csv"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class TestConfig:
    """Načtení a kontrola config.yaml (dataio/config_manager.py)."""

    def test_default_loads(self) -> None:
        cfg = load_config(LAB / "config.yaml")
        assert cfg.data.source == "public"
        assert (cfg.diagnostic_test.feature, cfg.diagnostic_test.threshold) == ("mean radius",
                                                                              14.0)
        assert cfg.diagnostic_test.prevalences == (0.01, 0.05, 0.2, 0.5)
        assert cfg.estimation.proportion_method == "wilson"
        assert (cfg.agreement.method_a, cfg.agreement.method_b) == ("palpace", "oxymetr")
        assert cfg.agreement.coverage == 0.95 and cfg.agreement.alpha == 0.05
        assert cfg.agreement.max_difference == 5.0      # tep: přijatelný rozdíl 5 tepů/min
        assert cfg.paths.rating_example_file == EXAMPLES["rating"]
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv11.npz"
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "sklearn"}, "backend"),          # přepínač backend neexistuje
        ({"data": {"source": "synthetic"}}, "data.source"),
        ({"diagnostic_test": {"feature": " "}}, "diagnostic_test.feature"),
        ({"diagnostic_test": {"threshold": "14"}}, "diagnostic_test.threshold"),
        ({"diagnostic_test": {"prevalences": []}}, "diagnostic_test.prevalences"),
        ({"diagnostic_test": {"prevalences": [0.1, 1.0]}},
         r"diagnostic_test.prevalences\[1\]"),
        ({"estimation": {"confidence_level": 95}}, "estimation.confidence_level"),
        ({"estimation": {"proportion_method": "exact"}}, "estimation.proportion_method"),
        ({"agreement": {"unit": ""}}, "agreement.unit"),
        ({"agreement": {"coverage": 0.0}}, "agreement.coverage"),
        ({"agreement": {"alpha": 1.5}}, "agreement.alpha"),
        ({"agreement": {"method_a": 1}}, "agreement.method_a"),
        ({"agreement": {"max_difference": 0.0}}, "agreement.max_difference"),
        ({"agreement": {"max_difference": -0.1}}, "agreement.max_difference"),
        ({"agreement": {"max_difference": "0.1"}}, "agreement.max_difference"),
        ({"diagnostics": {"check_atol": -1e-12}}, "diagnostics.check_atol"),
        ({"plotting": {"figsize": [8.0]}}, "plotting.figsize"),
        ({"seed": 1}, "seed"),                        # cvičení nemá náhodnost
    ])
    def test_invalid_values_rejected(self, make_config, changes, key) -> None:
        with pytest.raises(ValueError, match=key.replace(".", r"\.")):
            load_config(make_config(changes))

    def test_missing_key_rejected(self, make_config) -> None:
        path = make_config()
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        del raw["agreement"]["coverage"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"agreement\.coverage"):
            load_config(path)

    def test_invalid_yaml_reports_file(self, tmp_path: Path) -> None:
        path = tmp_path / "broken.yaml"
        path.write_text("data: [1, 2\n", encoding="utf-8")
        with pytest.raises(ValueError, match="broken.yaml"):
            load_config(path)

    def test_missing_file(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            load_config(tmp_path / "missing.yaml")


def load_script(name: str):
    """Načte skript z adresáře data/ (make_example.py, make_stimuli.py) jako modul."""
    spec = importlib.util.spec_from_file_location(name, LAB / "data" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestData:
    """Měření, ukázková data, list s iluzí a veřejná data (dataio/loader.py)."""

    @pytest.mark.parametrize("kind", ("rating", "methods"))
    def test_example_matches_template_header(self, kind) -> None:
        template = (LAB / "data" / f"measurement_{kind}_template.csv").read_text("utf-8")
        assert EXAMPLES[kind].read_text("utf-8").splitlines()[0] == template.strip()

    def test_example_regenerates(self) -> None:
        # Ukázková data vyrobil skript data/make_example.py se seedem v hlavičce.
        methods, rating = load_script("make_example").make()
        for kind, table in (("methods", methods), ("rating", rating)):
            assert table.to_csv(index=False, lineterminator="\n") == \
                EXAMPLES[kind].read_text("utf-8")

    def test_stimuli_match_example(self) -> None:
        # Skutečnost v ukázce hodnocení je měření pravítkem z listu make_stimuli.py.
        pairs = load_script("make_stimuli").stimuli()
        assert not pairs.duplicated(["length_a_mm", "length_b_mm", "fins_out"]).any()
        rating = load_rating(LAB / "missing.csv", EXAMPLES["rating"])
        np.testing.assert_array_equal(rating.truth, pairs["truth"])
        np.testing.assert_array_equal(
            rating.truth, (pairs["length_a_mm"] > pairs["length_b_mm"]).astype(int))
        sheet = image.imread(LAB / "data" / "muller_lyer_sheet.png")
        assert sheet.shape[:2] == (1753, 1240)          # A4 (210 × 297 mm) při 150 dpi

    def test_fallback_to_example(self, tmp_path: Path, reference) -> None:
        rating = load_rating(tmp_path / "missing.csv", EXAMPLES["rating"])
        assert rating.notice is not None and "Upozornění" in rating.notice
        assert rating.rater_1.size == rating.rater_2.size == rating.truth.size == 15
        methods = load_methods(tmp_path / "missing.csv", EXAMPLES["methods"])
        np.testing.assert_array_equal(methods.a, reference["loa_a_0"])
        np.testing.assert_array_equal(methods.b, reference["loa_b_0"])
        assert methods.notice is not None

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = write_own(tmp_path, "methods",
                        "measurement_id,method_a,method_b\n1,8.12,8.31\n2,7.95,8.10\n")
        methods = load_methods(own, EXAMPLES["methods"])
        np.testing.assert_array_equal(methods.a, [8.12, 7.95])
        assert methods.notice is None
        own = write_own(tmp_path, "rating",
                        "measurement_id,rater_1,rater_2,truth\n1,1,0,1\n2,0,0,0\n")
        rating = load_rating(own, EXAMPLES["rating"])
        np.testing.assert_array_equal(rating.rater_2, [0, 0])
        np.testing.assert_array_equal(rating.truth, [1, 0])

    def test_empty_truth_allowed(self, tmp_path: Path) -> None:
        # Hodnocení startu na praxi nemusí mít skutečnost: celý sloupec truth prázdný.
        own = write_own(tmp_path, "rating",
                        "measurement_id,rater_1,rater_2,truth\n1,1,0,\n2,0,0,\n")
        assert load_rating(own, EXAMPLES["rating"]).truth is None
        own.write_text("measurement_id,rater_1,rater_2,truth\n1,1,0,1\n2,0,0,\n",
                       encoding="utf-8")
        with pytest.raises(ValueError, match="prázdnou"):
            load_rating(own, EXAMPLES["rating"])

    @pytest.mark.parametrize("kind", ("rating", "methods"))
    def test_empty_template_rejected(self, kind) -> None:
        loader = load_rating if kind == "rating" else load_methods
        with pytest.raises(ValueError):
            loader(LAB / "data" / f"measurement_{kind}_template.csv", LAB)

    def test_invalid_value_rejected(self, tmp_path: Path) -> None:
        own = write_own(tmp_path, "rating",
                        "measurement_id,rater_1,rater_2,truth\n1,1,2,1\n")
        with pytest.raises(ValueError, match="řádcích"):
            load_rating(own, LAB)
        own = write_own(tmp_path, "methods",
                        "measurement_id,method_a,method_b\n1,72,70\n2,7O,68\n")
        with pytest.raises(ValueError, match=r"řádcích \[3\]"):
            load_methods(own, LAB)
        own.write_text("measurement_id,method_a\n1,72\n", encoding="utf-8")
        with pytest.raises(ValueError, match="'method_b'"):
            read_measurement(own, ("method_a", "method_b"))

    def test_breast_cancer(self) -> None:
        # Rozsah znaku a počet zhoubných nálezů podle popisu dat v balíku; tabulku 2 × 2
        # kontrolují test úkolu 1 (TestDiagnostic) a testy pipeline.
        data = load_breast_cancer_feature("mean radius")
        assert data.scores.size == 569 and int(data.truth.sum()) == 212
        assert set(np.unique(data.truth).tolist()) == {0, 1}
        assert (data.scores.min(), data.scores.max()) == (6.981, 28.11)
        with pytest.raises(ValueError, match="diagnostic_test.feature"):
            load_breast_cancer_feature("radius")


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    @pytest.mark.parametrize("values", ([], [[1, 0]], [1, 2], [0.5, 1], [1, np.nan]))
    def test_rejects_invalid_binary(self, core, values) -> None:
        with pytest.raises(ValueError):
            core.as_binary(np.array(values, dtype=float), "Pole")

    def test_pair(self, core) -> None:
        with pytest.raises(ValueError, match="stejný rozsah"):
            core.as_pair(np.ones(3), np.ones(4), 2)
        with pytest.raises(ValueError):
            core.as_pair(np.ones(1), np.ones(1), 2)
        first, second = core.as_pair([1, 2], [3, 4], 2)
        assert first.dtype == float and second.tolist() == [3.0, 4.0]


class TestIntervals:
    """spst_lib/intervals.py (funkce ze cvičení 3): interval pro podíl."""

    @student_task
    @pytest.mark.parametrize("method", ("normal", "wilson"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_proportion_ci(self, spst_lib, reference, method, alternative) -> None:
        rows = iter(reference[f"propci_{method}_{alternative}"])
        for count, nobs in zip(reference["prop_counts"], reference["prop_nobs"]):
            for level in reference["levels"]:
                ci = spst_lib.intervals.proportion_ci(int(count), int(nobs), float(level),
                                                      method, alternative)
                np.testing.assert_allclose(values_of(ci), next(rows), rtol=RTOL, atol=ATOL)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.intervals.proportion_ci(5, 3)
        with pytest.raises(ValueError):
            spst_lib.intervals.proportion_ci(1, 3, method="exact")


class TestDiagnostic:
    """spst_lib/diagnostic.py: tabulka 2 × 2, senzitivita, specificita, prediktivní
    hodnoty."""

    @student_task
    def test_confusion_table(self, spst_lib, reference) -> None:
        for truth, test, expected in zip(reference["binary_truth"], reference["binary_test"],
                                         reference["binary_tables"]):
            table = spst_lib.diagnostic.confusion_table(truth, test)
            np.testing.assert_array_equal(table, expected)

    @student_task
    def test_confusion_table_orientation(self, spst_lib) -> None:
        # Ruční příklad: (1, 1) TP, (1, 0) FN, (0, 1) FP, (0, 0) TN dvakrát.
        table = spst_lib.diagnostic.confusion_table(np.array([1, 1, 0, 0, 0]),
                                                   np.array([1, 0, 1, 0, 0]))
        np.testing.assert_array_equal(table, [[1, 1], [1, 2]])

    def test_confusion_table_rejects_invalid(self, spst_lib) -> None:
        with pytest.raises(ValueError, match="stejný rozsah"):
            spst_lib.diagnostic.confusion_table(np.array([1, 0]), np.array([1, 0, 1]))
        with pytest.raises(ValueError, match="0 a 1"):
            spst_lib.diagnostic.confusion_table(np.array([1, 2]), np.array([1, 0]))

    @student_task
    @pytest.mark.parametrize("function, column", [("sensitivity", 0), ("specificity", 1)])
    def test_rates(self, spst_lib, reference, function, column) -> None:
        for table, rates in zip(reference["tables_2x2"], reference["rates_2x2"]):
            value = getattr(spst_lib.diagnostic, function)(table)
            assert value == pytest.approx(float(rates[column]), rel=RTOL)

    def test_rates_reject_empty_group(self, spst_lib) -> None:
        with pytest.raises(ValueError, match="nemocného"):
            spst_lib.diagnostic.sensitivity(np.array([[0, 0], [3, 4]]))
        with pytest.raises(ValueError, match="zdravého"):
            spst_lib.diagnostic.specificity(np.array([[2, 1], [0, 0]]))

    @student_task
    def test_predictive_values_sample(self, spst_lib, reference) -> None:
        # Při prevalenci rovné podílu nemocných ve výběru jsou PPV a NPV přesnost
        # (precision_score) pozitivních a negativních výsledků ve výběru.
        for table, (se, sp, ppv, npv) in zip(reference["tables_2x2"], reference["rates_2x2"]):
            res = spst_lib.diagnostic.predictive_values(float(se), float(sp),
                                                        float(table[0].sum() / table.sum()))
            np.testing.assert_allclose(values_of(res), [ppv, npv], rtol=RTOL)
            assert isinstance(res.ppv, float) and isinstance(res.npv, float)

    @student_task
    def test_predictive_values_prevalence(self, spst_lib, reference) -> None:
        for (se, sp), ppv, npv in zip(reference["pv_cases"], reference["pv_ppv"],
                                      reference["pv_npv"]):
            res = spst_lib.diagnostic.predictive_values(float(se), float(sp),
                                                        reference["pv_prevalence"])
            np.testing.assert_allclose(res.ppv, ppv, rtol=RTOL)
            np.testing.assert_allclose(res.npv, npv, rtol=RTOL)

    @pytest.mark.parametrize("args", [(0.9, 0.9, 0.0), (0.9, 0.9, 1.0), (0.0, 0.9, 0.5),
                                      (0.9, 1.2, 0.5)])
    def test_predictive_values_rejects_invalid(self, spst_lib, args) -> None:
        with pytest.raises(ValueError):
            spst_lib.diagnostic.predictive_values(*args)


class TestRoc:
    """spst_lib/diagnostic.py: ROC křivka a plocha pod ní."""

    @student_task
    def test_roc_curve(self, spst_lib, reference) -> None:
        # Data obsahují shodná skóre zdravého a nemocného (krok křivky šikmo).
        for i in range(int(reference["roc_count"])):
            curve = spst_lib.diagnostic.roc_curve(reference[f"roc_truth_{i}"],
                                                  reference[f"roc_scores_{i}"])
            np.testing.assert_allclose(curve.fpr, reference[f"roc_fpr_{i}"], rtol=RTOL)
            np.testing.assert_allclose(curve.tpr, reference[f"roc_tpr_{i}"], rtol=RTOL)
            np.testing.assert_array_equal(curve.thresholds, reference[f"roc_thresholds_{i}"])

    @student_task
    def test_roc_auc(self, spst_lib, reference) -> None:
        for i in range(int(reference["roc_count"])):
            auc = spst_lib.diagnostic.roc_auc(reference[f"roc_fpr_{i}"],
                                              reference[f"roc_tpr_{i}"])
            assert auc == pytest.approx(float(reference[f"roc_auc_{i}"]), rel=RTOL)

    @student_task
    def test_roc_auc_by_hand(self, spst_lib) -> None:
        # Body (0; 0), (0; 0,5), (0,5; 1), (1; 1): lichoběžníky o šířkách 0; 0,5; 0,5
        # a plochách 0; 0,375; 0,5, celkem 0,875.
        auc = spst_lib.diagnostic.roc_auc(np.array([0.0, 0.0, 0.5, 1.0]),
                                          np.array([0.0, 0.5, 1.0, 1.0]))
        assert auc == pytest.approx(0.875, rel=RTOL)

    @student_task
    def test_breast_cancer_auc(self, spst_lib, reference) -> None:
        data = load_breast_cancer_feature("mean radius")
        curve = spst_lib.diagnostic.roc_curve(data.truth, data.scores)
        assert curve.thresholds.size == int(reference["bc_points"])
        auc = spst_lib.diagnostic.roc_auc(curve.fpr, curve.tpr)
        assert auc == pytest.approx(float(reference["bc_auc"]), rel=RTOL)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError, match="nemocného"):
            spst_lib.diagnostic.roc_curve(np.array([1, 1]), np.array([0.3, 0.4]))
        with pytest.raises(ValueError, match="vzestupně"):
            spst_lib.diagnostic.roc_auc(np.array([0.0, 1.0, 0.5]), np.array([0.0, 1.0, 1.0]))


class TestKappa:
    """spst_lib/diagnostic.py: Cohenova kappa."""

    @student_task
    def test_cohens_kappa(self, spst_lib, reference) -> None:
        # Tabulky 2 × 2 až 4 × 4, kappa paradox ([[40, 3], [4, 3]]) a záporná kappa.
        for i in range(int(reference["kappa_count"])):
            res = spst_lib.diagnostic.cohens_kappa(reference[f"kappa_table_{i}"])
            np.testing.assert_allclose(values_of(res), reference[f"kappa_{i}"], rtol=RTOL)

    @student_task
    def test_perfect_agreement(self, spst_lib) -> None:
        res = spst_lib.diagnostic.cohens_kappa(np.array([[4, 0], [0, 6]]))
        assert res.p_observed == 1.0 and res.kappa == pytest.approx(1.0, rel=RTOL)

    def test_rejects_invalid_table(self, spst_lib) -> None:
        with pytest.raises(ValueError, match="čtvercová"):
            spst_lib.diagnostic.cohens_kappa(np.ones((2, 3)))
        with pytest.raises(ValueError, match="p_e = 1"):
            spst_lib.diagnostic.cohens_kappa(np.array([[5, 0], [0, 0]]))


class TestAgreementLimits:
    """spst_lib/diagnostic.py: meze shody Blanda a Altmana."""

    @student_task
    def test_limits(self, spst_lib, reference) -> None:
        for i in range(int(reference["loa_count"])):
            for coverage, expected in zip(reference["coverages"], reference[f"loa_{i}"]):
                res = spst_lib.diagnostic.limits_of_agreement(
                    reference[f"loa_a_{i}"], reference[f"loa_b_{i}"], float(coverage))
                np.testing.assert_allclose(values_of(res), expected, rtol=RTOL)

    @student_task
    def test_direction(self, spst_lib, reference) -> None:
        # Rozdíl je A − B: záměna metod změní znaménko průměrného rozdílu a mezí.
        a, b = reference["loa_a_1"], reference["loa_b_1"]
        res = spst_lib.diagnostic.limits_of_agreement(a, b)
        swapped = spst_lib.diagnostic.limits_of_agreement(b, a)
        assert swapped.bias == pytest.approx(-res.bias, rel=RTOL)
        assert swapped.low == pytest.approx(-res.high, rel=RTOL)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError, match="stejný rozsah"):
            spst_lib.diagnostic.limits_of_agreement(np.ones(3), np.ones(4))
        with pytest.raises(ValueError):
            spst_lib.diagnostic.limits_of_agreement(np.ones(3), np.ones(3), 1.0)


class TestThreshold:
    """src/threshold.py: binární test podle prahu a Youdenův index."""

    def test_classify(self, src) -> None:
        np.testing.assert_array_equal(src.classify(np.array([13.9, 14.0, 15.2]), 14.0),
                                      [0, 1, 1])

    @student_task
    def test_youden_breast_cancer(self, src, spst_lib, reference) -> None:
        data = load_breast_cancer_feature("mean radius")
        curve = spst_lib.diagnostic.roc_curve(data.truth, data.scores)
        choice = src.youden_threshold(curve)
        np.testing.assert_allclose(values_of(choice), reference["bc_youden"], rtol=RTOL)

    @student_task
    def test_ties_choose_highest_threshold(self, src, core) -> None:
        # Body se stejným J = 0,5: vybere se první z nich, tedy nejvyšší práh 3.
        curve = core.RocCurve(np.array([0.0, 0.0, 0.5, 1.0]), np.array([0.0, 0.5, 1.0, 1.0]),
                              np.array([np.inf, 3.0, 2.0, 1.0]))
        choice = src.youden_threshold(curve)
        assert choice.threshold == 3.0 and choice.youden == pytest.approx(0.5, rel=RTOL)
        assert (choice.sensitivity, choice.specificity) == (0.5, 1.0)

    def test_rejects_invalid_curve(self, src, core) -> None:
        with pytest.raises(ValueError):
            src.youden_threshold(core.RocCurve(np.zeros(3), np.zeros(2), np.zeros(3)))


class TestProportionalBias:
    """src/agreement.py: přímka rozdílů proti průměrům."""

    @student_task
    def test_proportional_bias(self, src, reference) -> None:
        for i in range(int(reference["loa_count"])):
            res = src.proportional_bias(reference[f"loa_a_{i}"], reference[f"loa_b_{i}"])
            np.testing.assert_allclose(values_of(res), reference[f"trend_{i}"], rtol=1e-10)

    def test_rejects_constant_means(self, src) -> None:
        with pytest.raises(ValueError, match="Průměry"):
            src.proportional_bias(np.array([1.0, 2.0, 3.0]), np.array([3.0, 2.0, 1.0]))


@pytest.fixture
def extensions():
    """Modul rozšiřujících úkolů src/extensions.py (balík src ho nenačítá)."""
    return lab_module("src.extensions")


class TestExtensions:
    """src/extensions.py: rozšiřující úkoly R1–R3 (nepovinné)."""

    @extension_task
    @pytest.mark.parametrize("column, weights", [(0, "linear"), (1, "quadratic")])
    def test_weighted_kappa(self, extensions, reference, column, weights) -> None:
        for index, expected in zip(reference["r1_tables"], reference["r1_weighted"]):
            value = extensions.weighted_kappa(reference[f"kappa_table_{index}"], weights)
            assert value == pytest.approx(float(expected[column]), rel=RTOL)

    @extension_task
    def test_weighted_kappa_two_categories(self, extensions, reference) -> None:
        # U dvou kategorií jsou obě váhy 0 a 1 a vážená kappa je Cohenova kappa.
        value = extensions.weighted_kappa(reference["kappa_table_1"], "quadratic")
        assert value == pytest.approx(float(reference["kappa_1"][2]), rel=RTOL)

    @extension_task
    def test_likelihood_ratios(self, extensions, reference) -> None:
        for (se, sp), expected in zip(reference["pv_cases"], reference["r2_lr"]):
            ratios = extensions.likelihood_ratios(float(se), float(sp))
            np.testing.assert_allclose(ratios, expected, rtol=RTOL)

    @extension_task
    def test_agreement_limits_ci(self, extensions, reference) -> None:
        for i in range(int(reference["loa_count"])):
            low, high = extensions.agreement_limits_ci(reference[f"loa_a_{i}"],
                                                      reference[f"loa_b_{i}"])
            np.testing.assert_allclose([*values_of(low), *values_of(high)],
                                       reference[f"r3_ci_{i}"], rtol=1e-10)


class TestLibraryCheck:
    """utils/library_check.py: fáze Kontrola knihovny (scikit-learn, statsmodels a scipy
    jen ke kontrole, výsledek se dál nepoužívá)."""

    FUNCTIONS = ["intervals.proportion_ci", "diagnostic.confusion_table",
                 "diagnostic.sensitivity", "diagnostic.specificity",
                 "diagnostic.predictive_values", "diagnostic.roc_curve", "diagnostic.roc_auc",
                 "diagnostic.cohens_kappa", "diagnostic.limits_of_agreement"]

    def test_difference(self) -> None:
        assert difference((math.inf, 2.0), (math.inf, 2.0), 0) == 0
        assert difference((math.inf, 2.0), (3.0, 2.0), 0) == math.inf
        assert difference(1000.5, 1000.0, 0.0) == pytest.approx(0.5 / 1000.5)
        assert difference(0.0, 0.0, 0.0) == 0.0 and difference(1e-310, 0.0, 1e-12) == 0.0

    def test_noise_around_zero_matches(self) -> None:
        cfg = load_config(LAB / "config.yaml")
        case = CheckCase("diagnostic.roc_auc", "x", lambda: (4e-17, 0.3), lambda: (0.0, 0.3))
        assert check_library([case], cfg.diagnostics.check_rtol,
                             cfg.diagnostics.check_atol)[0].status == "shoda"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"intervals": ("proportion_ci",),
                   "diagnostic": ("confusion_table", "sensitivity", "specificity",
                                  "predictive_values", "roc_curve", "roc_auc",
                                  "cohens_kappa", "limits_of_agreement")}
        return SimpleNamespace(**{
            module: SimpleNamespace(**{name: functions.get(name, unfinished) for name in names})
            for module, names in modules.items()})

    def test_unfinished_and_faulty_reported(self, reference) -> None:
        def faulty(*_args, **_kwargs):
            raise TypeError("chybný typ")

        results = check_library(library_cases(self.fake_lib(cohens_kappa=faulty), reference),
                                1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        assert list(status) == self.FUNCTIONS
        assert status.pop("diagnostic.cohens_kappa") == "chyba"
        assert set(status.values()) == {"není hotová"}
        faulty_result = next(r for r in results if r.function == "diagnostic.cohens_kappa")
        assert faulty_result.message == "TypeError: chybný typ"

    def test_wrong_function_detected(self, reference, core) -> None:
        # Chybné funkce bez postupu úkolů (konstanty): kontrola je odhalí jako rozdíl.
        lib = self.fake_lib(
            sensitivity=lambda table: 0.5,
            confusion_table=lambda truth, test: np.array([[1, 1], [1, 1]]),
            roc_auc=lambda fpr, tpr: 0.5,
            cohens_kappa=lambda table: core.KappaResult(0.5, 0.5, 0.0),
            limits_of_agreement=lambda a, b, coverage=0.95: core.AgreementLimits(
                0.0, 1.0, -2.0, 2.0))
        results = check_library(library_cases(lib, reference), 1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        for name in ("sensitivity", "confusion_table", "roc_auc", "cohens_kappa",
                     "limits_of_agreement"):
            assert status[f"diagnostic.{name}"] == "rozdíl"
        sources = {result.function: result.reference for result in results}
        assert sources["diagnostic.roc_curve"] == "sklearn.metrics.roc_curve"
        assert sources["diagnostic.limits_of_agreement"].startswith("statsmodels")

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert [r.function for r in results] == self.FUNCTIONS
        assert {r.status for r in results} == {"shoda"}, results


class TestPipeline:
    """Vstupní skript cviceni_11.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    @pytest.mark.parametrize("source", ("public", "board"))
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys, source) -> None:
        require_tasks()
        entry.main(make_config({"data": {"source": source}}))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == 9                    # fáze 7: všech 9 funkcí
        for name in (f"predictive_values_{source}.png", "roc.png", "bland_altman.png"):
            assert (tmp_path / "graphs" / name).is_file()

    def test_unfinished_run_has_no_traceback(self, entry, make_config, capsys) -> None:
        # Platí pro řešení i studentskou verzi: žádný traceback ani chyba implementace,
        # nedokončené úkoly jen hláškou „Úkol: …“, fáze 7 proběhne vždy.
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        for line in out.splitlines():
            if line.startswith("[NENI HOTOVO]"):
                assert line.startswith("[NENI HOTOVO] Úkol: ")
        assert "Tolerance: relativně" in phase_blocks(out)[7]

    @student_task
    @pytest.mark.parametrize("target, label, skipped", [
        ("spst_lib.diagnostic.confusion_table", "diagnostic.confusion_table", {2, 3, 5}),
        ("spst_lib.diagnostic.sensitivity", "diagnostic.sensitivity", {2, 3}),
        ("spst_lib.diagnostic.specificity", "diagnostic.specificity", {2, 3}),
        ("spst_lib.diagnostic.predictive_values", "diagnostic.predictive_values", {2, 3}),
        ("spst_lib.diagnostic.roc_curve", "diagnostic.roc_curve", {4}),
        ("spst_lib.diagnostic.roc_auc", "diagnostic.roc_auc", {4}),
        ("spst_lib.diagnostic.cohens_kappa", "diagnostic.cohens_kappa", {5}),
        ("spst_lib.diagnostic.limits_of_agreement", "diagnostic.limits_of_agreement", {6}),
        ("spst_lib.intervals.proportion_ci", "intervals.proportion_ci", {2, 3}),
        ("cviceni_11.youden_threshold", None, {4}),
        ("cviceni_11.proportional_bias", None, {6}),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, monkeypatch, capsys,
                                               target, label, skipped) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají, a fáze 3, která potřebuje výsledek fáze 2; ostatní fáze doběhnou a fáze 7
        # vypíše funkci knihovny jako nedokončenou.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        monkeypatch.setattr(target, unfinished)
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        assert out.count("[NENI HOTOVO] Úkol: testovací nedokončená funkce.") == 1
        blocks = phase_blocks(out)
        assert {phase for phase, text in blocks.items() if "[PRESKOCENO]" in text} == skipped
        for phase in skipped:
            assert f"[PRESKOCENO] Fáze {phase}" in blocks[phase]
        library = [line.split()[0] for line in blocks[7].splitlines()
                   if " není hotová: testovací nedokončená funkce." in line]
        assert library == ([] if label is None else [label])

    @student_task
    def test_phase_results_match_reference(self, entry, make_config, reference) -> None:
        require_tasks()
        cfg = load_config(make_config())
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        scores, rating, methods = entry.phase_1_data(cfg)
        summary = entry.phase_2_test(cfg, scores, rating, lib, tasks)
        np.testing.assert_array_equal(summary.table, reference["bc_table"])
        np.testing.assert_allclose([summary.sensitivity, summary.specificity],
                                   reference["bc_rates"][:2], rtol=RTOL)
        values = entry.phase_3_prevalence(cfg, summary, lib, tasks)
        np.testing.assert_allclose(cfg.diagnostic_test.prevalences,
                                   reference["bc_prevalences"], rtol=RTOL)
        np.testing.assert_allclose([values.ppv, values.npv], reference["bc_pv"], rtol=RTOL)
        roc = entry.phase_4_roc(cfg, scores, lib, tasks)
        assert roc.auc == pytest.approx(float(reference["bc_auc"]), rel=RTOL)
        np.testing.assert_allclose(values_of(roc.choice), reference["bc_youden"], rtol=RTOL)
        kappa = entry.phase_5_kappa(cfg, rating, lib, tasks)
        np.testing.assert_array_equal(kappa.table, reference["rating_table"])
        np.testing.assert_allclose(values_of(kappa.kappa), reference["kappa_0"], rtol=RTOL)
        agreement = entry.phase_6_agreement(cfg, methods, lib, tasks)
        np.testing.assert_allclose(values_of(agreement.limits), reference["loa_0"][1],
                                   rtol=RTOL)
        np.testing.assert_allclose(values_of(agreement.trend), reference["trend_0"],
                                   rtol=1e-10)

    @student_task
    def test_settings_from_config(self, entry, make_config, reference, capsys) -> None:
        # Zdroj binárního testu, práh a pokrytí mezí shody se čtou z config.yaml.
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board"},
                                       "diagnostic_test": {"threshold": 15.05},
                                       "agreement": {"coverage": 0.99}}))
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        scores, rating, methods = entry.phase_1_data(cfg)
        summary = entry.phase_2_test(cfg, scores, rating, lib, tasks)
        np.testing.assert_array_equal(summary.table, reference["rating_r1_table"])
        entry.phase_4_roc(cfg, scores, lib, tasks)
        agreement = entry.phase_6_agreement(cfg, methods, lib, tasks)
        np.testing.assert_allclose(values_of(agreement.limits), reference["loa_0"][2],
                                   rtol=RTOL)
        out = capsys.readouterr().out
        assert "hodnotitele 1" in out
        # Práh 15.05 je Youdenův práh: oba řádky fáze 4 vypíšou stejné J.
        youden = f"J = {float(reference['bc_youden'][3]):#.4g}"
        assert out.count(youden) == 2

    @student_task
    @pytest.mark.parametrize("scale, acceptable", [(0.99, False), (1.0, True), (1.01, True)])
    def test_agreement_conclusion(self, entry, make_config, capsys, scale,
                                  acceptable) -> None:
        # Fáze 6 porovná obě meze shody s ±agreement.max_difference z config.yaml a vypíše
        # závěr; mez rovná přijatelnému rozdílu je ještě přijatelná. Hranice se odvodí
        # z mezí, které ve výchozí konfiguraci vrátí vaše funkce limits_of_agreement
        # (první běh fáze 6), aby případ „mez = hranice“ platil přesně.
        require_tasks()
        lib = spst_lib_module()
        cfg = load_config(make_config())
        _, _, methods = entry.phase_1_data(cfg)
        first = entry.phase_6_agreement(cfg, methods, lib, UnfinishedTasks())
        limit = scale * max(abs(first.limits.low), abs(first.limits.high))
        capsys.readouterr()
        cfg = load_config(make_config({"agreement": {"max_difference": limit}}))
        agreement = entry.phase_6_agreement(cfg, methods, lib, UnfinishedTasks())
        assert agreement.acceptable is acceptable
        out = phase_blocks(capsys.readouterr().out)[6]
        assert f"(agreement.max_difference): ±{limit:g} {cfg.agreement.unit}." in out
        verdict = "obě meze shody leží v" if acceptable else "meze shody přesahují"
        other = "meze shody přesahují" if acceptable else "obě meze shody leží v"
        assert f"Závěr: {verdict} ±{limit:g} {cfg.agreement.unit}" in out
        assert other not in out

    @student_task
    def test_missing_truth_skips_board_test(self, entry, make_config, tmp_path: Path,
                                            capsys) -> None:
        require_tasks()
        write_own(tmp_path, "rating",
                  "measurement_id,rater_1,rater_2,truth\n1,1,1,\n2,0,0,\n3,1,0,\n")
        entry.main(make_config({"data": {"source": "board"}}))
        blocks = phase_blocks(capsys.readouterr().out)
        assert "Sloupec truth je prázdný" in blocks[1]
        assert "[PRESKOCENO] Fáze 2 nemá data z fáze 1" in blocks[2]
        assert "[PRESKOCENO] Fáze 3 nemá výsledek fáze 2." in blocks[3]
        assert "kappa = " in blocks[5] and "Shoda se skutečností" not in blocks[5]

    def test_broken_measurement_reports_error(self, entry, make_config, tmp_path: Path,
                                              capsys) -> None:
        # Chybný vlastní soubor dvou metod: fáze 1 ohlásí chybu dat a fáze 6 se přeskočí;
        # ostatní fáze na něm nezávisejí (ve studentské verzi se přeskakují kvůli úkolům).
        write_own(tmp_path, "methods", "measurement_id,method_a,method_b\n1,72,x\n")
        entry.main(make_config())
        blocks = phase_blocks(capsys.readouterr().out)
        assert "[CHYBA DAT] Soubor measurement_methods.csv" in blocks[1]
        assert blocks[6].count("[PRESKOCENO]") == 1
        assert "[PRESKOCENO] Fáze 6 nemá data z fáze 1." in blocks[6]
        assert "Traceback" not in "\n".join(blocks.values())

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"data": {"source": "sklearn"}}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] data.source" in capsys.readouterr().out
