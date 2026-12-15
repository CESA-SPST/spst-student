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
    Testy cvičení 4. Knihovna spst_lib se porovnává s hodnotami uloženými
    v test_data/reference_cv04.npz (scipy.stats; χ² test rozptylu a interval pro
    rozptyl nezávisle integrací hustoty a inverzí testu); testy nedokončených úkolů
    jsou označené xfail. Pipeline počítá vždy knihovnou spst_lib (záložní výpočet
    není): testy pipeline, které potřebují studentovy funkce, volají nejdřív
    require_tasks() a ve studentské verzi jsou xfail. Přeskočení přesně závislých
    fází se testuje v řešení s jednou funkcí nahrazenou nedokončenou. Vstupní skript,
    src a spst_lib se načítají až ve fixtures (lab_module), takže syntaktická chyba
    ve vašem souboru shodí jen testy, které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestDescribe, TestIntervals, TestTables,
    TestOnesample, TestThreeWays, TestSimulation, TestExtensions (rozšiřující úkoly,
    nepovinné), TestLibraryCheck, TestPipeline.

    Spuštění z adresáře cvičení: python -m pytest -v
"""

from __future__ import annotations

import importlib
import math
import re
from dataclasses import astuple
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import yaml
from scipy import stats

from dataio import load_config, load_measurement, load_public, read_measurement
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
SAMPLES = ("jump", "throw", "small", "skew", "bmi")
# Vzorce a scipy.stats počítají stejné veličiny jiným pořadím operací; rozdíl je
# zaokrouhlovací chyba (řádově 1e-15 relativně). Tolerance 1e-12 ji pokryje s rezervou.
RTOL = 1e-12
# χ² test a interval pro rozptyl jsou v referenci spočítané integrací hustoty a inverzí
# testu (scipy.integrate.quad); relativní rozdíl proti distribuční funkci scipy.stats
# je nejvýš 3e-14, tolerance 1e-10 ho pokryje.
RTOL_INTEGRATED = 1e-10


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
    """Vstupní skript cviceni_04.py."""
    return lab_module("cviceni_04")


@pytest.fixture
def src():
    """Balík src (látka cvičení)."""
    return lab_module("src")


@pytest.fixture
def core():
    """Předvyplněný modul spst_lib/core.py (načte i balík spst_lib)."""
    return lab_module("spst_lib.core")


@pytest.fixture(scope="session")
def reference() -> dict[str, np.ndarray]:
    """Referenční hodnoty (test_data/make_reference.py, mimo studentskou verzi).

    Klíče: x_<výběr> (kromě bmi), mean_/var_/var0_<výběr>, ttest_/chi2_<výběr>_<alt>
    = [statistic, df, pvalue], meanci_/varci_<výběr>_<alt> = [low, high] (spolehlivost
    0,95), crit_<rozdělení>_<alt> tvaru (df, alpha, 2), pval_<rozdělení>_<alt>,
    stat_<rozdělení>, alphas, dfs, popmean, popvar, samples, n_bmi, source.
    """
    with np.load(LAB / "test_data" / "reference_cv04.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


@pytest.fixture(scope="session")
def samples(reference) -> dict[str, np.ndarray]:
    """Výběry k referenci; BMI z balíku scikit-learn (data se v repozitáři nešíří)."""
    values = {name: reference[f"x_{name}"] for name in SAMPLES if name != "bmi"}
    values["bmi"] = load_public("diabetes", "bmi").values
    return values


def popmean(reference, name: str) -> float:
    return float(reference["popmean"][list(reference["samples"]).index(name)])


def popvar(reference, name: str) -> float:
    return float(reference["popvar"][list(reference["samples"]).index(name)])


def assert_close(actual, expected: np.ndarray, rtol: float = RTOL) -> None:
    """Shoda výsledku (dataclass nebo číslo) s referencí: konečné hodnoty relativně
    |a − b| ≤ rtol · max(1, |b|), nekonečné meze přesně."""
    values = np.asarray(astuple(actual) if hasattr(actual, "__dataclass_fields__")
                        else actual, dtype=float)
    expected = np.asarray(expected, dtype=float)
    assert values.shape == expected.shape
    finite = np.isfinite(expected)
    np.testing.assert_array_equal(values[~finite], expected[~finite])
    assert np.all(np.abs(values[finite] - expected[finite])
                  <= rtol * np.maximum(1.0, np.abs(expected[finite]))), (values, expected)


def scipy_ttest(x: np.ndarray, popmean: float, alternative: str):
    """Hotový t-test ze scipy se signaturou úkolu ttest_1samp (x, popmean, alternative)
    pro testy simulace; třetí poziční argument scipy.stats.ttest_1samp je axis."""
    return stats.ttest_1samp(x, popmean, alternative=alternative)


def require_tasks() -> None:
    """Zavolá všech 10 úkolů cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src, core = lab_module("spst_lib"), lab_module("src"), lab_module("spst_lib.core")
    x = np.array([1.0, 2.0, 4.0])
    lib.describe.mean(x)
    lib.describe.var(x, 1)
    lib.intervals.mean_ci(x, 0.95, "two-sided")
    lib.intervals.var_ci(x, 0.95, "two-sided")
    lib.tables.critical_value("t", 0.05, "two-sided", 2)
    lib.tables.p_value("t", 1.0, "two-sided", 2)
    lib.onesample.ttest_1samp(x, 2.0, "two-sided")
    lib.onesample.chi2_var_test(x, 1.0, "two-sided")
    src.decide(1.0, core.CriticalRegion(-2.0, 2.0), 0.5, 0.05, core.ConfidenceInterval(0.0, 3.0),
               1.0)
    src.simulate_pvalues(np.random.default_rng(0), scipy_ttest, "normal", 3, 2, 0.0, 1.0,
                     "two-sided")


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
    (neexistují), grafy do tmp_path/graphs a 100 replikací simulace (rychlost; žádný test
    pipeline nepotřebuje přesnost simulace, tu ověřuje TestSimulation)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"simulation": {"repetitions": 100},
                      "paths": {"jump_own_file": str(tmp_path / "own" / "jump.csv"),
                                "throw_own_file": str(tmp_path / "own" / "throw.csv"),
                                "jump_example_file": str(LAB / paths["jump_example_file"]),
                                "throw_example_file": str(LAB / paths["throw_example_file"]),
                                "reference_file": str(LAB / paths["reference_file"]),
                                "graphs_dir": str(tmp_path / "graphs")}})
        _update(raw, changes or {})
        path = tmp_path / "config.yaml"
        path.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
        return path
    return factory


class TestConfig:
    """Načtení a kontrola config.yaml (dataio/config_manager.py)."""

    def test_default_loads(self) -> None:
        cfg = load_config(LAB / "config.yaml")
        assert cfg.data.source == "public"
        assert cfg.hypothesis.mu0 == 25.0 and cfg.hypothesis.alternative == "greater"
        assert cfg.variance_test.alternative == "greater"
        assert cfg.paths.jump_example_file == LAB / "data" / "measurement_jump_example.csv"
        assert cfg.paths.graphs_dir == LAB / "graphs"
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv04.npz"
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)
        assert cfg.tables.alphas == (0.10, 0.05, 0.01)

    def test_board_hypothesis(self, make_config) -> None:
        cfg = load_config(make_config({"data": {"source": "board"}}))
        assert cfg.hypothesis == cfg.mean_test.board

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"data": {"source": "own"}}, "data.source"),
        ({"data": {"variable": "weight"}}, "data.variable"),
        ({"mean_test": {"alpha": 1.5}}, "mean_test.alpha"),
        ({"mean_test": {"alfa": 0.05}}, "mean_test.alfa"),
        ({"mean_test": {"board": {"alternative": "left"}}}, "mean_test.board.alternative"),
        ({"mean_test": {"public": {"mu0": "25"}}}, "mean_test.public.mu0"),
        ({"variance_test": {"var0": 0.0}}, "variance_test.var0"),
        ({"tables": {"dfs": []}}, "tables.dfs"),
        ({"tables": {"alphas": [0.05, 1.0]}}, r"tables.alphas\[1\]"),
        ({"simulation": {"n": 1}}, "simulation.n"),
        ({"simulation": {"distribution": "uniform"}}, "simulation.distribution"),
        ({"seed": -1}, "seed"),
        ({"seed": 1.5}, "seed"),
        ({"diagnostics": {"mc_tolerance": 0}}, "diagnostics.mc_tolerance"),
        ({"diagnostics": {"check_rtol": 0}}, "diagnostics.check_rtol"),
        ({"diagnostics": {"check_atol": -1e-12}}, "diagnostics.check_atol"),
        ({"diagnostics": {"check_atol": "0"}}, "diagnostics.check_atol"),
        ({"plotting": {"figsize": [8.0]}}, "plotting.figsize"),
    ])
    def test_invalid_values_rejected(self, make_config, changes, key) -> None:
        with pytest.raises(ValueError, match=key.replace(".", r"\.")):
            load_config(make_config(changes))

    def test_missing_key_rejected(self, make_config, tmp_path: Path) -> None:
        path = make_config()
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        del raw["variance_test"]["var0"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"variance_test\.var0"):
            load_config(path)

    def test_invalid_yaml_reports_file(self, tmp_path: Path) -> None:
        path = tmp_path / "broken.yaml"
        path.write_text("seed: [1, 2\n", encoding="utf-8")
        with pytest.raises(ValueError, match="broken.yaml"):
            load_config(path)

    def test_missing_file(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            load_config(tmp_path / "missing.yaml")


class TestData:
    """Měření z tabule, ukázková data a veřejná data (dataio/loader.py)."""

    @pytest.mark.parametrize("kind", ("jump", "throw"))
    def test_example_matches_template_header(self, kind) -> None:
        template = (LAB / "data" / f"measurement_{kind}_template.csv").read_text("utf-8")
        example = (LAB / "data" / f"measurement_{kind}_example.csv").read_text("utf-8")
        assert example.splitlines()[0] == template.strip()

    def test_example_sizes(self, reference) -> None:
        # Náhradní měření (README, sekce Měření): 8 skoků, 10 hodů.
        assert reference["x_jump"].size == 8 and reference["x_throw"].size == 10

    def test_example_regenerates(self) -> None:
        # Ukázková data vyrobil skript data/make_example.py se seedem v hlavičce.
        spec = importlib.util.spec_from_file_location("make_example",
                                                      LAB / "data" / "make_example.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        jumps, throws = module.make()
        assert jumps.to_csv(index=False, lineterminator="\n") == \
            (LAB / "data" / "measurement_jump_example.csv").read_text("utf-8")
        assert throws.to_csv(index=False, lineterminator="\n") == \
            (LAB / "data" / "measurement_throw_example.csv").read_text("utf-8")

    def test_fallback_to_example(self, tmp_path: Path, reference) -> None:
        sample = load_measurement("jump", tmp_path / "missing.csv",
                                  LAB / "data" / "measurement_jump_example.csv")
        np.testing.assert_array_equal(sample.values, reference["x_jump"])
        assert sample.notice is not None and "Upozornění" in sample.notice

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "jump.csv"
        own.write_text("measurement_id,jump_cm\n1,180\n2,190\n3,200\n", encoding="utf-8")
        sample = load_measurement("jump", own, LAB / "data" / "measurement_jump_example.csv")
        np.testing.assert_array_equal(sample.values, [180.0, 190.0, 200.0])
        assert sample.notice is None

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError):
            read_measurement(LAB / "data" / "measurement_jump_template.csv", "jump_cm")

    def test_non_numeric_value_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "throw.csv"
        own.write_text("measurement_id,throw,distance_cm\n1,1,12\n2,2,x\n", encoding="utf-8")
        with pytest.raises(ValueError, match="řádcích"):
            read_measurement(own, "distance_cm")

    def test_public_loads(self, reference) -> None:
        # Diabetes ze scikit-learn (verze v requirements.txt): 442 pacientů, BMI v kg/m².
        sample = load_public("diabetes", "bmi")
        assert sample.values.size == int(reference["n_bmi"])
        assert sample.unit == "kg/m²"
        assert float(np.mean(sample.values)) == pytest.approx(float(reference["mean_bmi"]),
                                                              rel=RTOL)


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    def test_rejects_unknown_alternative(self, core) -> None:
        with pytest.raises(ValueError):
            core.check_alternative("left")

    @pytest.mark.parametrize("x", ([1.0], [1.0, np.nan], [[1.0, 2.0], [3.0, 4.0]]))
    def test_rejects_invalid_sample(self, core, x) -> None:
        with pytest.raises(ValueError):
            core.as_sample(np.array(x), 2)


def spst_lib_module():
    """Knihovna spst_lib se načítá až v testech, které ji volají (viz lab_module)."""
    return lab_module("spst_lib")


@pytest.fixture
def spst_lib():
    return spst_lib_module()


class TestDescribe:
    """spst_lib/describe.py (modul ze cvičení 2): průměr a rozptyl."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_mean(self, spst_lib, reference, samples, name) -> None:
        assert_close(spst_lib.describe.mean(samples[name]), reference[f"mean_{name}"])

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("ddof", (0, 1))
    def test_var(self, spst_lib, reference, samples, name, ddof) -> None:
        key = "var" if ddof == 1 else "var0"
        assert_close(spst_lib.describe.var(samples[name], ddof), reference[f"{key}_{name}"])


class TestIntervals:
    """spst_lib/intervals.py (modul ze cvičení 3): intervaly spolehlivosti."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_mean_ci(self, spst_lib, reference, samples, name, alternative) -> None:
        ci = spst_lib.intervals.mean_ci(samples[name], 0.95, alternative)
        assert_close(ci, reference[f"meanci_{name}_{alternative}"])

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_var_ci(self, spst_lib, reference, samples, name, alternative) -> None:
        ci = spst_lib.intervals.var_ci(samples[name], 0.95, alternative)
        assert_close(ci, reference[f"varci_{name}_{alternative}"], RTOL_INTEGRATED)


class TestTables:
    """spst_lib/tables.py: kritické hodnoty, p-hodnoty a tabulka kritických hodnot."""

    @student_task
    @pytest.mark.parametrize("dist", ("norm", "t", "chi2"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_critical_value(self, spst_lib, reference, dist, alternative) -> None:
        dfs = [None] if dist == "norm" else reference["dfs"]
        for i, df in enumerate(dfs):
            for j, alpha in enumerate(reference["alphas"]):
                region = spst_lib.tables.critical_value(dist, float(alpha), alternative, df)
                assert_close(region, reference[f"crit_{dist}_{alternative}"][i, j])

    @student_task
    def test_printed_table_values(self, spst_lib) -> None:
        # Hodnoty ze statistických tabulek (3 desetinná místa):
        # t_0,975(7) = 2,365, t_0,95(7) = 1,895, chi2_0,95(9) = 16,919,
        # chi2_0,025(9) = 2,700, chi2_0,975(9) = 19,023.
        tables = spst_lib.tables
        assert tables.critical_value("t", 0.05, "two-sided", 7).high == pytest.approx(2.365, abs=5e-4)
        assert tables.critical_value("t", 0.05, "greater", 7).high == pytest.approx(1.895, abs=5e-4)
        assert tables.critical_value("chi2", 0.05, "greater", 9).high == pytest.approx(16.919, abs=5e-4)
        region = tables.critical_value("chi2", 0.05, "two-sided", 9)
        assert (region.low, region.high) == pytest.approx((2.700, 19.023), abs=5e-4)

    @student_task
    @pytest.mark.parametrize("dist", ("norm", "t", "chi2"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_p_value(self, spst_lib, reference, dist, alternative) -> None:
        df = {"norm": None, "t": 7, "chi2": 9}[dist]
        values = [spst_lib.tables.p_value(dist, float(s), alternative, df)
                  for s in reference[f"stat_{dist}"]]
        assert_close(values, reference[f"pval_{dist}_{alternative}"])

    @student_task
    def test_critical_table(self, spst_lib, reference) -> None:
        alphas, dfs = reference["alphas"], reference["dfs"]
        table = spst_lib.tables.critical_table("t", alphas, dfs, "two-sided")
        assert table.shape == (len(dfs), len(alphas), 2)
        assert_close(table.ravel(), reference["crit_t_two-sided"].ravel())
        text = spst_lib.tables.format_critical_table(table, "t", alphas, dfs, "two-sided")
        assert "±2.365" in text                         # t_0,975(7)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.tables.critical_value("t", 0.05, "two-sided", None)     # chybí df
        with pytest.raises(ValueError):
            spst_lib.tables.critical_value("norm", 1.2)
        with pytest.raises(ValueError):
            spst_lib.tables.p_value("t", 1.0, "left", 5)


class TestOnesample:
    """spst_lib/onesample.py: jednovýběrový t-test a χ² test rozptylu."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_ttest(self, spst_lib, reference, samples, name, alternative) -> None:
        result = spst_lib.onesample.ttest_1samp(samples[name], popmean(reference, name),
                                                alternative)
        assert_close(result, reference[f"ttest_{name}_{alternative}"])

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_chi2_var_test(self, spst_lib, reference, samples, name, alternative) -> None:
        result = spst_lib.onesample.chi2_var_test(samples[name], popvar(reference, name),
                                                  alternative)
        assert_close(result, reference[f"chi2_{name}_{alternative}"], RTOL_INTEGRATED)

    def test_rejects_constant_sample(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.onesample.ttest_1samp(np.full(5, 2.0), 1.0)

    def test_rejects_nonpositive_variance(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.onesample.chi2_var_test(np.array([1.0, 2.0, 4.0]), 0.0)


class TestThreeWays:
    """src/three_ways.py: rozhodnutí kritickým oborem, intervalem a p-hodnotou."""

    @student_task
    def test_reject(self, src, core) -> None:
        # Pravostranný t-test: t = 2,5 v oboru t ≥ 1,895; μ0 = 10 pod dolní mezí (10,5; ∞);
        # p = 0,02 ≤ 0,05. Všechny tři cesty zamítají.
        decision = src.decide(2.5, core.CriticalRegion(-math.inf, 1.895), 0.02, 0.05,
                          core.ConfidenceInterval(10.5, math.inf), 10.0)
        assert (decision.by_region, decision.by_interval, decision.by_pvalue) == (True,) * 3
        assert src.verdict(decision) == "H0 zamítáme"

    @student_task
    def test_not_reject(self, src, core) -> None:
        # Oboustranně: t = −1 mezi kritickými hodnotami ±2,365, μ0 = 0 uvnitř (−1; 2),
        # p = 0,35 > 0,05.
        decision = src.decide(-1.0, core.CriticalRegion(-2.365, 2.365), 0.35, 0.05,
                          core.ConfidenceInterval(-1.0, 2.0), 0.0)
        assert (decision.by_region, decision.by_interval, decision.by_pvalue) == (False,) * 3
        assert src.verdict(decision) == "H0 nezamítáme"

    @student_task
    def test_boundaries(self, src, core) -> None:
        # Statistika rovná kritické hodnotě leží v kritickém oboru, hodnota z H0 na mezi
        # intervalu leží mimo jeho vnitřek a p = α zamítá (README, sekce 5.7).
        decision = src.decide(16.919, core.CriticalRegion(-math.inf, 16.919), 0.05, 0.05,
                          core.ConfidenceInterval(100.0, math.inf), 100.0)
        assert (decision.by_region, decision.by_interval, decision.by_pvalue) == (True,) * 3

    @student_task
    def test_left_sided(self, src, core) -> None:
        # Levostranně: obor t ≤ −1,833; t = 1,73 v něm není, ani při kladném směru.
        decision = src.decide(1.73, core.CriticalRegion(-1.833, math.inf), 0.94, 0.05,
                          core.ConfidenceInterval(-math.inf, 2.17), 1.95)
        assert (decision.by_region, decision.by_interval, decision.by_pvalue) == (False,) * 3


class TestSimulation:
    """src/pvalue_simulation.py: p-hodnoty při platné H0."""

    @student_task
    def test_level_and_uniform_pvalues(self, src) -> None:
        # Pro normální data má t-test přesnou hladinu, P(p ≤ α) = α, a p-hodnoty jsou při
        # platné H0 rovnoměrné na (0; 1), a to pro každý směr alternativy. Jedna simulace
        # o N = 1000 replikacích na směr (rychlost testů):
        # - podíl zamítnutí má Monte Carlo chybu √(α(1 − α)/N) = √(0,05 · 0,95/1000) = 0,0069;
        # - podíl každé desetiny (0; 1) ze všech 3N = 3000 p-hodnot má chybu
        #   √(0,1 · 0,9/3000) = 0,0055.
        # Tolerance 4 chyby: správná implementace ji v jednom porovnání překročí
        # s pravděpodobností 6e-5, ve všech 13 porovnáních nejvýš 8e-4; seed je pevný.
        repetitions, alpha = 1000, 0.05
        rng = np.random.default_rng(20261208)
        pooled = []
        for alternative in ALTERNATIVES:
            pvalues = src.simulate_pvalues(rng, scipy_ttest, "normal", 10, repetitions, 25.0,
                                           4.4, alternative)
            assert pvalues.shape == (repetitions,)
            assert np.all((pvalues >= 0.0) & (pvalues <= 1.0))
            rate = src.rejection_rate(pvalues, alpha)
            assert abs(rate - alpha) <= 4 * src.mc_standard_error(alpha, repetitions), alternative
            pooled.append(pvalues)
        total = len(ALTERNATIVES) * repetitions
        shares = np.histogram(np.concatenate(pooled), bins=np.linspace(0, 1, 11))[0] / total
        assert np.all(np.abs(shares - 0.1) <= 4 * src.mc_standard_error(0.1, total))

    @student_task
    def test_uses_injected_generator(self, src) -> None:
        # Stejný seed → stejné p-hodnoty (generátor se nevytváří uvnitř funkce).
        first = src.simulate_pvalues(np.random.default_rng(3), scipy_ttest, "exponential", 5,
                                     50, 2.0, 1.0, "two-sided")
        second = src.simulate_pvalues(np.random.default_rng(3), scipy_ttest, "exponential", 5,
                                      50, 2.0, 1.0, "two-sided")
        np.testing.assert_array_equal(first, second)

    def test_mc_standard_error(self, src) -> None:
        assert src.mc_standard_error(0.05, 2000) == pytest.approx(0.004873397, rel=1e-6)


@pytest.fixture
def extensions():
    """Modul src/extensions.py (rozšiřující úkoly)."""
    return lab_module("src.extensions")


class TestExtensions:
    """src/extensions.py: rozšiřující úkoly (nepovinné)."""

    @extension_task
    def test_norm_cdf(self, extensions) -> None:
        # Shoda se scipy.stats.norm.cdf v rozsahu statistických tabulek |x| ≤ 4; vzorec
        # s math.erf a scipy se liší jen zaokrouhlením (nejvýš 4e-15 relativně při x = −4).
        for x in (-4.0, -1.96, -1.0, -0.25, 0.0, 0.5, 1.645, 1.96, 4.0):
            assert extensions.norm_cdf(x) == pytest.approx(stats.norm.cdf(x), rel=1e-12), x
        assert extensions.norm_cdf(0.0) == 0.5

    @extension_task
    @pytest.mark.parametrize("dist, q, df, low, high", [
        ("norm", 0.975, None, -10.0, 10.0), ("t", 0.975, 7, 0.0, 10.0),
        ("t", 0.05, 29, -10.0, 10.0), ("chi2", 0.95, 9, 0.0, 100.0),
        ("chi2", 0.025, 9, 0.0, 100.0)])
    def test_bisect_quantile(self, extensions, spst_lib, dist, q, df, low, high) -> None:
        # Bisekce podle zadání skončí s intervalem kratším než tol = 1e-10 (chyba nejvýš
        # 1e-10). Tolerance 1e-7 propustí i ukončení podle |F(m) - q| <= tol, které dává
        # chybu kvantilu řádu 1e-8 (sklon F je u těchto kvantilů nad 0,01), a stále odhalí
        # chybný směr nebo málo kroků. Reference: tables.quantile (ppf).
        value = extensions.bisect_quantile(spst_lib.tables.distribution(dist, df).cdf, q,
                                           low, high)
        assert value == pytest.approx(spst_lib.tables.quantile(dist, q, df), abs=1e-7)

    def test_bisect_rejects_interval_without_quantile(self, extensions) -> None:
        with pytest.raises(ValueError):
            extensions.bisect_quantile(stats.norm.cdf, 0.975, 2.0, 5.0)
        with pytest.raises(ValueError):
            extensions.bisect_quantile(stats.norm.cdf, 1.0, -5.0, 5.0)

    @extension_task
    def test_t_statistics(self, extensions) -> None:
        # Při platné H0 a n = 5 má T rozdělení t(4): podíl |T| ≥ t_0,975(4) je 0,05,
        # podíl |T| ≥ z_0,975 = 1,960 je 2 · P(T ≥ 1,960) = 0,1216, ne 0,05. Monte Carlo
        # chyba podílu p při N = 20 000 je √(p(1 − p)/N) (0,0015 a 0,0023). Rozdělení t(4)
        # je symetrické kolem 0 s rozptylem 4/(4 − 2) = 2, chyba průměru T je tedy
        # √(2/N) = 0,0100. Tolerance 4 chyby, seed je pevný.
        n, repetitions = 5, 20_000
        values = extensions.simulate_t_statistics(np.random.default_rng(20261208), n,
                                                  repetitions)
        assert values.shape == (repetitions,)
        for threshold in (stats.t.ppf(0.975, n - 1), stats.norm.ppf(0.975)):
            expected = 2 * stats.t.sf(threshold, n - 1)
            share = np.mean(np.abs(values) >= threshold)
            assert abs(share - expected) <= 4 * math.sqrt(expected * (1 - expected) / repetitions)
        assert abs(values.mean()) <= 4 * math.sqrt(2 / repetitions)

    @extension_task
    def test_t_statistics_uses_injected_generator(self, extensions) -> None:
        first = extensions.simulate_t_statistics(np.random.default_rng(3), 4, 50)
        second = extensions.simulate_t_statistics(np.random.default_rng(3), 4, 50)
        np.testing.assert_array_equal(first, second)


class TestLibraryCheck:
    """utils/library_check.py: fáze Kontrola knihovny (scipy a uložená čísla jen ke
    kontrole, výsledek se dál nepoužívá)."""

    def test_difference(self, core) -> None:
        region = core.CriticalRegion
        assert difference(region(-math.inf, 2.0), region(-math.inf, 2.0), 0) == 0
        assert difference(region(-math.inf, 2.0), region(0.0, 2.0), 0) == math.inf
        assert difference(1000.5, 1000.0, 0.0) == pytest.approx(0.5 / 1000.5)
        assert difference(0.0, 0.0, 0.0) == 0.0 and difference(1e-310, 0.0, 1e-12) == 0.0

    @pytest.mark.parametrize("a, b", [
        (5.075535443662411e-15, 0.0), (1e-12, 0.0), (2e-12, 0.0), (1.0, 1.0 + 1e-10),
        (1.0, 1.0 + 1e-8), (8.189e-11, 1.638e-10), (1e-3, 1.0000000005e-3), (-2.0, 2.0),
    ])
    def test_difference_matches_isclose(self, a, b) -> None:
        # Po složkách: difference(a, b, atol) <= rtol právě tehdy, když math.isclose.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        assert (difference(a, b, atol) <= rtol) == math.isclose(a, b, rel_tol=rtol, abs_tol=atol)

    def test_noise_around_zero_matches(self) -> None:
        # Hodnota, která má být 0, nese zaokrouhlovací šum: shoda.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        assert difference(5.075535443662411e-15, 0.0, atol) == 0.0
        assert difference(5.075535443662411e-15, 0.0, 0.0) == 1.0       # bez atol rozdíl
        case = CheckCase("describe.mean", "scipy.stats.tmean",
                         lambda: 5.075535443662411e-15, lambda: stats.tmean([-1.0, 1.0]))
        assert check_library([case], rtol, atol)[0].status == "shoda"

    def test_small_pvalue_difference_detected(self, reference) -> None:
        # p-hodnoty BMI jsou řádu 1e-10: jednostranná (8,19e-11) a oboustranná (1,64e-10)
        # se liší dvakrát, absolutně o 8e-11 > check_atol. Relativní rozdíl 0,5 je nad
        # prahem diagnostics.check_rtol, chybná p-hodnota se tedy odhalí.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        one = float(reference["ttest_bmi_greater"][2])
        two = float(reference["ttest_bmi_two-sided"][2])
        assert two < 1e-9 and abs(two - one) > atol
        assert difference(two, one, atol) == pytest.approx(0.5, rel=1e-6)
        assert not math.isclose(two, one, rel_tol=rtol, abs_tol=atol)
        case = CheckCase("onesample.ttest_1samp", "scipy.stats.ttest_1samp",
                         lambda: two, lambda: one)
        assert check_library([case], rtol, atol)[0].status == "rozdíl"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"describe": ("mean", "var"), "intervals": ("mean_ci", "var_ci"),
                   "tables": ("critical_value", "p_value"),
                   "onesample": ("ttest_1samp", "chi2_var_test")}
        return SimpleNamespace(**{
            module: SimpleNamespace(**{name: functions.get(name, unfinished) for name in names})
            for module, names in modules.items()})

    def test_unfinished_and_faulty_reported(self, reference) -> None:
        def faulty(*_args):
            raise TypeError("chybný typ")

        results = check_library(library_cases(self.fake_lib(mean=faulty), reference),
                                1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        assert list(status) == ["describe.mean", "describe.var", "intervals.mean_ci",
                                "intervals.var_ci", "tables.critical_value",
                                "tables.p_value", "onesample.ttest_1samp",
                                "onesample.chi2_var_test"]
        assert status.pop("describe.mean") == "chyba"
        assert set(status.values()) == {"není hotová"}
        assert results[0].message == "TypeError: chybný typ"

    def test_wrong_function_detected(self, reference) -> None:
        # Medián místo průměru a rozptyl s ddof = 0 místo 1: kontrola je odhalí.
        lib = self.fake_lib(mean=lambda x: float(np.median(x)),
                            var=lambda x, ddof=1: float(np.var(x)))
        results = check_library(library_cases(lib, reference), 1e-9, 1e-12)
        assert [r.status for r in results[:2]] == ["rozdíl", "rozdíl"]
        assert results[0].reference == "scipy.stats.tmean"

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert {r.status for r in results} == {"shoda"}, results
        sources = {r.function: r.reference for r in results}
        assert sources["onesample.ttest_1samp"] == "scipy.stats.ttest_1samp"
        assert sources["tables.critical_value"].startswith("uloženým číslům")


class TestPipeline:
    """Vstupní skript cviceni_04.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    @pytest.mark.parametrize("source", ("public", "board"))
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys, source) -> None:
        require_tasks()
        entry.main(make_config({"data": {"source": source}}))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == 8                    # fáze 6: všech 8 funkcí
        assert (tmp_path / "graphs" / f"ttest_{source}.png").is_file()
        assert (tmp_path / "graphs" / "variance_test.png").is_file()

    def test_unfinished_run_has_no_traceback(self, entry, make_config, capsys) -> None:
        # Platí pro řešení i studentskou verzi: žádný traceback ani chyba implementace,
        # nedokončené úkoly jen hláškou „Úkol: …“, fáze 6 proběhne vždy.
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        for line in out.splitlines():
            if line.startswith("[NENI HOTOVO]"):
                assert line.startswith("[NENI HOTOVO] Úkol: ")
        assert "Tolerance: relativně" in phase_blocks(out)[6]

    @student_task
    @pytest.mark.parametrize("target, label, skipped", [
        ("spst_lib.onesample.chi2_var_test", "onesample.chi2_var_test", {4}),
        ("spst_lib.intervals.var_ci", "intervals.var_ci", {4}),
        ("spst_lib.intervals.mean_ci", "intervals.mean_ci", {3}),
        ("spst_lib.onesample.ttest_1samp", "onesample.ttest_1samp", {3, 5}),
        ("spst_lib.tables.critical_value", "tables.critical_value", {2, 3, 4}),
        ("cviceni_04.decide", None, {3, 4}),
        ("cviceni_04.simulate_pvalues", None, {5}),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, monkeypatch, capsys,
                                               target, label, skipped) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají, ostatní fáze doběhnou a fáze 6 ji vypíše jako nedokončenou.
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
            assert f"[PRESKOCENO] Fáze {phase}: výpočet nepokračuje" in blocks[phase]
        library = [line for line in blocks[6].splitlines() if " není hotová" in line]
        assert library == ([f"{label:<24} není hotová: testovací nedokončená funkce."]
                           if label else [])

    @student_task
    def test_library_phase_names_missing_function(self, entry, make_config, monkeypatch,
                                                  capsys) -> None:
        # Kontrola knihovny vypíše u nedokončené funkce text výjimky. Chybí-li jen
        # tables.p_value, nese stejný text i každá funkce, která ji volá, takže je vidět,
        # kterou funkci doplnit.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce p_value.")

        monkeypatch.setattr("spst_lib.tables.p_value", unfinished)
        entry.phase_6_library(load_config(make_config()), spst_lib_module())
        lines = [line for line in capsys.readouterr().out.splitlines()
                 if " není hotová" in line]
        assert f"{'tables.p_value':<24} není hotová: testovací nedokončená funkce p_value." in lines
        assert all(line.endswith(" není hotová: testovací nedokončená funkce p_value.")
                   for line in lines)

    @student_task
    def test_public_mean_test(self, entry, make_config, reference, capsys) -> None:
        require_tasks()
        cfg = load_config(make_config())
        mean_sample, _ = entry.phase_1_data(cfg)
        report = entry.phase_3_mean_test(cfg, mean_sample, spst_lib_module(), UnfinishedTasks())
        assert_close(report.result, reference["ttest_bmi_greater"])
        assert "H1: mu > 25 kg/m²" in capsys.readouterr().out
        assert report.effect_size == pytest.approx(
            (float(reference["mean_bmi"]) - 25.0) / math.sqrt(float(reference["var_bmi"])),
            rel=RTOL)

    @student_task
    def test_board_uses_example_with_notice(self, entry, make_config, reference, capsys) -> None:
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board"}}))
        mean_sample, throw_sample = entry.phase_1_data(cfg)
        assert "Upozornění" in capsys.readouterr().out
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        report = entry.phase_3_mean_test(cfg, mean_sample, lib, tasks)
        assert_close(report.result, reference["ttest_jump_two-sided"])
        report = entry.phase_4_variance_test(cfg, throw_sample, lib, tasks)
        assert_close(report.result, reference["chi2_throw_greater"], RTOL_INTEGRATED)

    @student_task
    def test_alternative_from_config(self, entry, make_config, reference) -> None:
        require_tasks()
        cfg = load_config(make_config({"mean_test": {"public": {"alternative": "two-sided"}}}))
        report = entry.phase_3_mean_test(cfg, entry.phase_1_data(cfg)[0], spst_lib_module(),
                                         UnfinishedTasks())
        assert_close(report.result, reference["ttest_bmi_two-sided"])
        assert_close(report.interval, reference["meanci_bmi_two-sided"])

    @student_task
    def test_simulation_threshold_from_config(self, entry, make_config, capsys) -> None:
        # Práh diagnostics.mc_tolerance se čte z konfigurace: s prahem 1e-6 násobku
        # Monte Carlo chyby je výsledek simulace mimo toleranci.
        require_tasks()
        cfg = load_config(make_config({"diagnostics": {"mc_tolerance": 1e-6}}))
        summary = entry.phase_5_simulation(cfg, np.random.default_rng(cfg.seed),
                                           spst_lib_module(), UnfinishedTasks())
        out = capsys.readouterr().out
        assert summary is not None, out
        assert "mimo toleranci" in out

    def test_broken_measurement_reports_error(self, entry, make_config, tmp_path: Path,
                                              capsys) -> None:
        # Chybný soubor hodu: fáze 1 ohlásí chybu dat a fáze 4 se přeskočí; ostatní fáze
        # na tom nezávisejí (ve studentské verzi se přeskakují kvůli úkolům, ne kvůli datům).
        own = tmp_path / "own" / "throw.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,throw,distance_cm\n1,1,abc\n", encoding="utf-8")
        entry.main(make_config())
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "[CHYBA DAT] Soubor throw.csv" in blocks[1]
        assert blocks[4].count("[PRESKOCENO]") == 1
        assert "[PRESKOCENO] Fáze 4 nemá data hodu na terč z fáze 1." in blocks[4]
        assert "Traceback" not in out

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"seed": -1}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] seed" in capsys.readouterr().out
