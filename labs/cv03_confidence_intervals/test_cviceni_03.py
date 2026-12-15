# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 11:40:00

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
    Testy cvičení 3. Knihovna spst_lib se porovnává s hodnotami uloženými
    v test_data/reference_cv03.npz (scipy.stats a statsmodels; interval pro rozptyl
    nezávisle inverzí χ² testu s integrovanou hustotou); testy nedokončených úkolů jsou
    označené xfail. Simulace se posuzují v násobcích Monte Carlo chyby. Pipeline počítá
    vždy knihovnou spst_lib (záložní výpočet není): testy pipeline, které potřebují
    studentovy funkce, volají nejdřív require_tasks() a ve studentské verzi jsou xfail.
    Přeskočení přesně závislých fází se testuje v řešení s jednou funkcí nahrazenou
    nedokončenou. Vstupní skript, src a spst_lib se načítají až ve fixtures
    (lab_module), takže syntaktická chyba ve vašem souboru shodí jen testy, které ho
    potřebují.

    Třídy: TestConfig, TestData, TestCore, TestDescribe, TestIntervals, TestSampling,
    TestCoverage, TestExtensions (rozšiřující úkoly, nepovinné), TestLibraryCheck,
    TestPipeline.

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
from statsmodels.stats.proportion import proportion_confint

from dataio import load_config, load_measurement, read_measurement
from utils import CoverageSummary, UnfinishedTasks, check_library, library_cases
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
SAMPLES = ("example", "small", "skew")
# Vzorce a scipy/statsmodels počítají stejné veličiny jiným pořadím operací; rozdíl je
# zaokrouhlovací chyba (řádově 1e-15 relativně). Tolerance 1e-12 ji pokryje s rezervou.
RTOL = 1e-12
# Interval pro rozptyl je v referenci spočítaný inverzí testu s integrovanou hustotou χ²
# (scipy.integrate.quad, brentq); relativní rozdíl proti kvantilům scipy.stats je řádu
# 1e-14, tolerance 1e-10 ho pokryje.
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
    """Vstupní skript cviceni_03.py."""
    return lab_module("cviceni_03")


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

    Klíče: x_<výběr>, mean_/var_/var0_<výběr>, meanci_/varci_<výběr>_<alt> tvaru
    (spolehlivost, 2) pro spolehlivosti levels, propci_<metoda>_<alt> tvaru (dvojice
    prop_counts/prop_nobs, spolehlivost, 2), bootci_<statistika>_<alt> (výběr example,
    seed boot_seed, boot_resamples výběrů), exactcov_<metoda> (přesné pokrytí pro
    exact_nobs, exact_p), samples, source.
    """
    with np.load(LAB / "test_data" / "reference_cv03.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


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


def scipy_interval(sigma: float, confidence_level: float):
    """Hotový oboustranný interval pro μ při známém σ ze scipy.stats (norm.interval) pro
    testy simulace pokrytí; vrací přepravku ConfidenceInterval."""
    core = lab_module("spst_lib.core")

    def interval(x: np.ndarray):
        low, high = stats.norm.interval(confidence_level, loc=float(np.mean(x)),
                                        scale=sigma / math.sqrt(len(x)))
        return core.ConfidenceInterval(float(low), float(high))
    return interval


def statsmodels_interval(nobs: int, method: str):
    """Hotový oboustranný 95% interval pro podíl ze statsmodels (proportion_confint)."""
    core = lab_module("spst_lib.core")

    def interval(count: int):
        low, high = proportion_confint(count, nobs, 0.05, method)
        return core.ConfidenceInterval(float(low), float(high))
    return interval


def require_tasks() -> None:
    """Zavolá všech 9 úkolů cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    x = np.array([1.0, 2.0, 4.0])
    lib.describe.mean(x)
    lib.describe.var(x, 1)
    lib.intervals.mean_ci(x, 0.95, "two-sided")
    lib.intervals.var_ci(x, 0.95, "two-sided")
    lib.intervals.proportion_ci(1, 3, 0.95, "wilson", "two-sided")
    lib.intervals.bootstrap_ci(x, np.mean, np.random.default_rng(0), 0.95, "two-sided", 9)
    src.simulate_means(np.random.default_rng(0), "normal", 2, 3, 0.0, 1.0)
    src.simulate_intervals(np.random.default_rng(0), lambda rng: rng.normal(size=3),
                           scipy_interval(1.0, 0.95), 2)
    src.covers(0.0, 1.0, 0.5)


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
    (neexistují), grafy do tmp_path/graphs a malé simulace (200 replikací, 199
    bootstrapových výběrů; rychlost: žádný test pipeline nepotřebuje přesnost simulace,
    tu ověřují TestSampling a TestCoverage)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"bootstrap": {"n_resamples": 199},
                      "clt": {"repetitions": 200}, "coverage": {"repetitions": 200},
                      "paths": {"own_file": str(tmp_path / "own" / "measurement.csv"),
                                "example_file": str(LAB / paths["example_file"]),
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
        assert cfg.data.source == "synthetic"
        assert cfg.reference_value == cfg.data.population.mean == 30.0
        assert cfg.estimation.confidence_level == 0.95
        assert cfg.estimation.alternative == "two-sided"
        assert cfg.paths.example_file == LAB / "data" / "measurement_example.csv"
        assert cfg.paths.graphs_dir == LAB / "graphs"
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv03.npz"
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)
        assert cfg.clt.sizes == (1, 2, 5, 30)

    def test_board_reference(self, make_config) -> None:
        cfg = load_config(make_config({"data": {"source": "board", "board_reference": 29.5}}))
        assert cfg.reference_value == 29.5
        cfg = load_config(make_config({"data": {"source": "board", "board_reference": None}}))
        assert cfg.reference_value is None

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"data": {"source": "public"}}, "data.source"),
        ({"data": {"n": 1}}, "data.n"),
        ({"data": {"population": {"distribution": "gamma"}}}, "data.population.distribution"),
        ({"data": {"population": {"sd": 0.0}}}, "data.population.sd"),
        ({"data": {"board_reference": "30"}}, "data.board_reference"),
        ({"estimation": {"confidence_level": 95}}, "estimation.confidence_level"),
        ({"estimation": {"alternative": "left"}}, "estimation.alternative"),
        ({"estimation": {"alpha": 0.05}}, "estimation.alpha"),
        ({"bootstrap": {"statistic": "mode"}}, "bootstrap.statistic"),
        ({"bootstrap": {"n_resamples": 0}}, "bootstrap.n_resamples"),
        ({"clt": {"population": {"sd": 2.0}}}, "clt.population.sd"),   # exponential: sd = mean
        ({"clt": {"sizes": []}}, "clt.sizes"),
        ({"clt": {"sizes": [1, 0]}}, r"clt.sizes\[1\]"),
        ({"coverage": {"n": 1}}, "coverage.n"),
        ({"coverage": {"proportion_p": 1.0}}, "coverage.proportion_p"),
        ({"seed": -1}, "seed"),
        ({"seed": 1.5}, "seed"),
        ({"diagnostics": {"mc_tolerance": 0}}, "diagnostics.mc_tolerance"),
        ({"diagnostics": {"check_atol": -1e-12}}, "diagnostics.check_atol"),
        ({"plotting": {"figsize": [8.0]}}, "plotting.figsize"),
    ])
    def test_invalid_values_rejected(self, make_config, changes, key) -> None:
        with pytest.raises(ValueError, match=key.replace(".", r"\.")):
            load_config(make_config(changes))

    def test_missing_key_rejected(self, make_config) -> None:
        path = make_config()
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        del raw["coverage"]["proportion_p"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"coverage\.proportion_p"):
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
    """Měření z tabule a ukázková data (dataio/loader.py)."""

    def test_example_matches_template_header(self) -> None:
        template = (LAB / "data" / "measurement_template.csv").read_text("utf-8")
        example = (LAB / "data" / "measurement_example.csv").read_text("utf-8")
        assert example.splitlines()[0] == template.strip()

    def test_example_size(self, reference) -> None:
        # Náhradní měření (README, sekce Měření): 10 dobrovolníků.
        assert reference["x_example"].size == 10

    def test_example_regenerates(self) -> None:
        # Ukázková data vyrobil skript data/make_example.py se seedem v hlavičce.
        spec = importlib.util.spec_from_file_location("make_example",
                                                      LAB / "data" / "make_example.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert module.make().to_csv(index=False, lineterminator="\n") == \
            (LAB / "data" / "measurement_example.csv").read_text("utf-8")

    def test_fallback_to_example(self, tmp_path: Path, reference) -> None:
        sample = load_measurement(tmp_path / "missing.csv",
                                  LAB / "data" / "measurement_example.csv")
        np.testing.assert_array_equal(sample.values, reference["x_example"])
        assert sample.notice is not None and "Upozornění" in sample.notice

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,time_s\n1,28.4\n2,31.0\n3,29.9\n", encoding="utf-8")
        sample = load_measurement(own, LAB / "data" / "measurement_example.csv")
        np.testing.assert_array_equal(sample.values, [28.4, 31.0, 29.9])
        assert sample.notice is None and sample.unit == "s"

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError):
            read_measurement(LAB / "data" / "measurement_template.csv")

    def test_non_numeric_value_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,time_s\n1,29.5\n2,30,1\n", encoding="utf-8")
        with pytest.raises(ValueError):
            read_measurement(own)
        own.write_text("measurement_id,time_s\n1,29.5\n2,x\n", encoding="utf-8")
        with pytest.raises(ValueError, match="řádcích"):
            read_measurement(own)


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    def test_rejects_unknown_alternative(self, core) -> None:
        with pytest.raises(ValueError):
            core.check_alternative("left")

    @pytest.mark.parametrize("x", ([1.0], [1.0, np.nan], [[1.0, 2.0], [3.0, 4.0]]))
    def test_rejects_invalid_sample(self, core, x) -> None:
        with pytest.raises(ValueError):
            core.as_sample(np.array(x), 2)


class TestDescribe:
    """spst_lib/describe.py (modul ze cvičení 2): průměr a rozptyl."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_mean(self, spst_lib, reference, name) -> None:
        assert_close(spst_lib.describe.mean(reference[f"x_{name}"]), reference[f"mean_{name}"])

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("ddof", (0, 1))
    def test_var(self, spst_lib, reference, name, ddof) -> None:
        key = "var" if ddof == 1 else "var0"
        assert_close(spst_lib.describe.var(reference[f"x_{name}"], ddof),
                     reference[f"{key}_{name}"])


class TestIntervals:
    """spst_lib/intervals.py: intervaly spolehlivosti (nový modul, úkoly 1–4)."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_mean_ci(self, spst_lib, reference, name, alternative) -> None:
        for i, level in enumerate(reference["levels"]):
            ci = spst_lib.intervals.mean_ci(reference[f"x_{name}"], float(level), alternative)
            assert_close(ci, reference[f"meanci_{name}_{alternative}"][i])

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_var_ci(self, spst_lib, reference, name, alternative) -> None:
        for i, level in enumerate(reference["levels"]):
            ci = spst_lib.intervals.var_ci(reference[f"x_{name}"], float(level), alternative)
            assert_close(ci, reference[f"varci_{name}_{alternative}"][i], RTOL_INTEGRATED)

    @student_task
    def test_textbook_mean_interval(self, spst_lib) -> None:
        # Ze souhrnu: n = 16, x̄ = 50, s = 8, t_0,975(15) = 2,1314 → 95% IS (45,74; 54,26).
        # Výběr se zadaným průměrem a s: 50 ± 8·√(15/16)·(±1) po osmi hodnotách.
        x = 50.0 + 8.0 * math.sqrt(15 / 16) * np.repeat([-1.0, 1.0], 8)
        ci = spst_lib.intervals.mean_ci(x, 0.95, "two-sided")
        assert (ci.low, ci.high) == pytest.approx((45.74, 54.26), abs=0.005)

    @student_task
    @pytest.mark.parametrize("method", ("normal", "wilson"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_proportion_ci(self, spst_lib, reference, method, alternative) -> None:
        table = reference[f"propci_{method}_{alternative}"]
        for i, (count, nobs) in enumerate(zip(reference["prop_counts"], reference["prop_nobs"])):
            for j, level in enumerate(reference["levels"]):
                ci = spst_lib.intervals.proportion_ci(int(count), int(nobs), float(level),
                                                      method, alternative)
                assert_close(ci, table[i, j])

    @student_task
    def test_textbook_proportion(self, spst_lib) -> None:
        # 18 z 90 (kontrola úkolu 3 v README): Wald (0,1174; 0,2826), Wilson (0,1304; 0,2941).
        wald = spst_lib.intervals.proportion_ci(18, 90, 0.95, "normal")
        wilson = spst_lib.intervals.proportion_ci(18, 90, 0.95, "wilson")
        assert (wald.low, wald.high) == pytest.approx((0.1174, 0.2826), abs=5e-5)
        assert (wilson.low, wilson.high) == pytest.approx((0.1304, 0.2941), abs=5e-5)

    @student_task
    @pytest.mark.parametrize("statistic", ("mean", "median"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_bootstrap_ci(self, spst_lib, reference, statistic, alternative) -> None:
        # Reference: scipy.stats.bootstrap(method="percentile") se stejným seedem, tedy
        # se stejnými bootstrapovými výběry (README, sekce 5.7, úkol 4).
        function = {"mean": np.mean, "median": np.median}[statistic]
        ci = spst_lib.intervals.bootstrap_ci(
            reference["x_example"], function, np.random.default_rng(int(reference["boot_seed"])),
            0.95, alternative, int(reference["boot_resamples"]))
        assert_close(ci, reference[f"bootci_{statistic}_{alternative}"])

    @student_task
    def test_bootstrap_uses_injected_generator(self, spst_lib, reference) -> None:
        x = reference["x_small"]
        first = spst_lib.intervals.bootstrap_ci(x, np.mean, np.random.default_rng(5), 0.9,
                                                "two-sided", 99)
        second = spst_lib.intervals.bootstrap_ci(x, np.mean, np.random.default_rng(5), 0.9,
                                                 "two-sided", 99)
        assert first == second

    def test_rejects_invalid_input(self, spst_lib) -> None:
        intervals = spst_lib.intervals
        with pytest.raises(ValueError):
            intervals.proportion_ci(5, 4)                      # count > nobs
        with pytest.raises(ValueError):
            intervals.proportion_ci(1.5, 4)                    # necelé číslo
        with pytest.raises(ValueError):
            intervals.proportion_ci(1, 4, 0.95, "exact")       # neznámá metoda
        with pytest.raises(ValueError):
            intervals.proportion_ci(1, 4, 0.95, "normal", "left")
        with pytest.raises(ValueError):
            intervals.mean_ci(np.array([1.0, 2.0]), 95)
        with pytest.raises(ValueError):
            intervals.bootstrap_ci(np.array([1.0, 2.0]), np.mean, np.random.default_rng(0),
                                   0.95, "two-sided", 0)


class TestSampling:
    """src/sampling.py: generování výběrů a výběrové rozdělení průměru (úkol 5)."""

    @pytest.mark.parametrize("distribution", ("normal", "exponential", "uniform"))
    def test_draw_sample_moments(self, src, distribution) -> None:
        # N = 40 000 hodnot s μ = 2, σ = 2 (exponenciální: σ = μ). Chyba průměru σ/√N = 0,01;
        # chyba výběrového rozptylu √((μ₄ − σ⁴)/N), μ₄/σ⁴ = 3 (normální), 9 (exponenciální),
        # 1,8 (rovnoměrné): nejvýš σ²·√8/√N = 0,057. Tolerance 4 chyby, seed je pevný.
        n, mean, sd = 40_000, 2.0, 2.0
        x = src.draw_sample(np.random.default_rng(1), distribution, mean, sd, n)
        assert x.shape == (n,)
        assert abs(x.mean() - mean) <= 4 * sd / math.sqrt(n)
        assert abs(x.var(ddof=1) - sd**2) <= 4 * sd**2 * math.sqrt(8 / n)
        assert src.population_sd(distribution, mean, sd) == sd

    def test_skewness(self, src) -> None:
        x = np.array([1.0, 2.0, 2.0, 3.0, 9.0])
        assert src.skewness(x) == pytest.approx(stats.skew(x), rel=1e-12)

    @student_task
    def test_simulate_means(self, src) -> None:
        # Průměry N = 4000 výběrů rozsahu n = 5 z N(10; 3²): střední hodnota 10, rozptyl
        # σ²/n = 1,8. Chyba průměru √(1,8/N) = 0,021, chyba výběrového rozptylu
        # 1,8·√(2/(N − 1)) = 0,040. Tolerance 4 chyby, seed je pevný.
        repetitions, n, sd = 4000, 5, 3.0
        means = src.simulate_means(np.random.default_rng(2), "normal", n, repetitions, 10.0, sd)
        assert means.shape == (repetitions,)
        variance = sd**2 / n
        assert abs(means.mean() - 10.0) <= 4 * math.sqrt(variance / repetitions)
        assert abs(means.var(ddof=1) - variance) <= 4 * variance * math.sqrt(2 / (repetitions - 1))

    @student_task
    def test_means_skewness_decreases(self, src) -> None:
        # Exponenciální rozdělení: šikmost průměru n hodnot je 2/√n (2 pro n = 1, 0,4 pro
        # n = 25). Při N = 20 000 je rozdíl mnohem větší než výběrová chyba šikmosti.
        rng = np.random.default_rng(4)
        single = src.skewness(src.simulate_means(rng, "exponential", 1, 20_000, 1.0, 1.0))
        pooled = src.skewness(src.simulate_means(rng, "exponential", 25, 20_000, 1.0, 1.0))
        assert single > 1.5 and pooled < 0.7

    @student_task
    def test_simulate_means_uses_injected_generator(self, src) -> None:
        first = src.simulate_means(np.random.default_rng(3), "uniform", 4, 20, 0.0, 1.0)
        second = src.simulate_means(np.random.default_rng(3), "uniform", 4, 20, 0.0, 1.0)
        np.testing.assert_array_equal(first, second)


class TestCoverage:
    """src/coverage.py: pokrytí intervalů simulací (úkoly 6 a 7)."""

    @student_task
    def test_covers(self, src) -> None:
        # Meze se počítají do intervalu; jednostranný interval má nekonečnou mez.
        assert src.covers(1.0, 2.0, 2.0) is True
        assert src.covers(1.0, 2.0, 3.0) is False
        assert src.covers(-math.inf, 2.0, -1e9) is True
        np.testing.assert_array_equal(
            src.covers(np.array([0.0, 1.0, 2.5]), np.array([1.0, 3.0, 4.0]), 1.0),
            [True, True, False])

    @student_task
    def test_simulate_intervals_mean(self, src) -> None:
        # Interval pro μ při známém σ ze scipy (norm.interval) má přesné pokrytí 0,95.
        # N = 2000 replikací: Monte Carlo chyba √(0,95 · 0,05/2000) = 0,0049, tolerance
        # 4 chyby, seed je pevný.
        repetitions = 2000
        low, high = src.simulate_intervals(
            np.random.default_rng(6), src.sample_drawer("normal", 8, 5.0, 2.0),
            scipy_interval(2.0, 0.95), repetitions)
        assert low.shape == high.shape == (repetitions,)
        assert np.all(low < high)
        rate = src.coverage_rate(src.covers(low, high, 5.0))
        assert abs(rate - 0.95) <= 4 * src.mc_standard_error(0.95, repetitions)

    @student_task
    def test_simulate_intervals_proportion(self, src, reference) -> None:
        # Waldův interval ze statsmodels pro n = 20, p = 0,1: přesné pokrytí z reference
        # (0,8760). N = 2000, Monte Carlo chyba nejvýš √(0,25/2000) = 0,011, tolerance
        # 4 chyby √(c(1 − c)/N) s přesným c.
        nobs, p, repetitions = int(reference["exact_nobs"]), float(reference["exact_p"]), 2000
        exact = float(reference["exactcov_normal"])
        low, high = src.simulate_intervals(np.random.default_rng(7), src.count_drawer(nobs, p),
                                           statsmodels_interval(nobs, "normal"), repetitions)
        rate = src.coverage_rate(src.covers(low, high, p))
        assert abs(rate - exact) <= 4 * src.mc_standard_error(exact, repetitions)

    @student_task
    @pytest.mark.parametrize("method", ("normal", "wilson"))
    def test_exact_proportion_coverage(self, src, reference, method) -> None:
        nobs, p = int(reference["exact_nobs"]), float(reference["exact_p"])
        exact = src.exact_proportion_coverage(statsmodels_interval(nobs, method), nobs, p)
        assert exact == pytest.approx(float(reference[f"exactcov_{method}"]), rel=1e-12)

    @student_task
    def test_simulate_intervals_uses_injected_generator(self, src) -> None:
        draw, interval = src.sample_drawer("exponential", 5, 1.0, 1.0), scipy_interval(1.0, 0.9)
        first = src.simulate_intervals(np.random.default_rng(8), draw, interval, 30)
        second = src.simulate_intervals(np.random.default_rng(8), draw, interval, 30)
        np.testing.assert_array_equal(first[0], second[0])

    def test_summary_against_nominal_or_exact(self) -> None:
        # Bez přesného pokrytí: odchylka od 0,95 v chybách √(0,95 · 0,05/N). S přesným
        # pokrytím c: rozdíl c − 0,95 bez Monte Carlo chyby a simulace proti c s chybou
        # √(c(1 − c)/N). Přesné pokrytí 1 má nulovou chybu (shoda = 0, jinak nekonečno).
        plain = CoverageSummary("mu", 0.9478, 0.95, 10_000)
        assert plain.standard_error == pytest.approx(math.sqrt(0.95 * 0.05 / 10_000))
        assert plain.deviation == pytest.approx(0.0022 / plain.standard_error)
        assert plain.exact_difference is None
        exact = CoverageSummary("p", 0.88, 0.95, 10_000, exact=0.875)
        assert exact.standard_error == pytest.approx(math.sqrt(0.875 * 0.125 / 10_000))
        assert exact.deviation == pytest.approx(0.005 / exact.standard_error)
        assert exact.exact_difference == pytest.approx(-0.075)
        assert CoverageSummary("p", 1.0, 0.95, 50, exact=1.0).deviation == 0.0
        assert CoverageSummary("p", 0.98, 0.95, 50, exact=1.0).deviation == math.inf

    def test_coverage_rate_and_error(self, src) -> None:
        assert src.coverage_rate(np.array([True, False, True, True])) == 0.75
        assert src.mc_standard_error(0.95, 2000) == pytest.approx(0.004873397, rel=1e-6)


@pytest.fixture
def extensions():
    """Modul src/extensions.py (rozšiřující úkoly)."""
    return lab_module("src.extensions")


class TestExtensions:
    """src/extensions.py: rozšiřující úkoly (nepovinné)."""

    @extension_task
    def test_sample_size(self, extensions) -> None:
        # (z·σ/E)² s z = z_0,975 = 1,95996: σ = 5, E = 2 → 24,01 → 25 (kontrola R1 v README);
        # z_0,995 = 2,57583: σ = 10, E = 2 → 165,87 → 166; σ = 1, E = 1 při 95 % → 3,84 → 4.
        assert extensions.sample_size_for_margin(5.0, 2.0, 0.95) == 25
        assert extensions.sample_size_for_margin(10.0, 2.0, 0.99) == 166
        assert extensions.sample_size_for_margin(1.0, 1.0) == 4

    @extension_task
    @pytest.mark.parametrize("count, nobs", [(0, 25), (3, 10), (18, 90), (10, 10)])
    def test_clopper_pearson(self, extensions, count, nobs) -> None:
        # Reference: scipy.stats.binomtest(...).proportion_ci(method="exact").
        expected = stats.binomtest(count, nobs).proportion_ci(0.95, method="exact")
        ci = extensions.clopper_pearson_ci(count, nobs, 0.95)
        assert (ci.low, ci.high) == pytest.approx((expected.low, expected.high), abs=1e-12)

    @extension_task
    def test_bootstrap_standard_error(self, extensions, reference) -> None:
        # Bootstrapová chyba průměru má očekávanou hodnotu přibližně √(s0²/n), kde s0² je
        # rozptyl s dělitelem n. Relativní Monte Carlo chyba směrodatné odchylky z B = 4000
        # hodnot je přibližně 1/√(2(B − 1)) = 0,011; tolerance 4 chyby, seed je pevný.
        x, resamples = reference["x_example"], 4000
        value = extensions.bootstrap_standard_error(x, np.mean, np.random.default_rng(9),
                                                    resamples)
        expected = math.sqrt(float(reference["var0_example"]) / x.size)
        assert abs(value / expected - 1) <= 4 / math.sqrt(2 * (resamples - 1))


class TestLibraryCheck:
    """utils/library_check.py: fáze Kontrola knihovny (scipy, statsmodels a uložená čísla
    jen ke kontrole, výsledek se dál nepoužívá)."""

    def test_difference(self, core) -> None:
        interval = core.ConfidenceInterval
        assert difference(interval(-math.inf, 2.0), interval(-math.inf, 2.0), 0) == 0
        assert difference(interval(-math.inf, 2.0), interval(0.0, 2.0), 0) == math.inf
        assert difference(1000.5, 1000.0, 0.0) == pytest.approx(0.5 / 1000.5)
        assert difference(0.0, 0.0, 0.0) == 0.0 and difference(1e-310, 0.0, 1e-12) == 0.0

    @pytest.mark.parametrize("a, b", [
        (5.075535443662411e-15, 0.0), (1e-12, 0.0), (2e-12, 0.0), (1.0, 1.0 + 1e-10),
        (1.0, 1.0 + 1e-8), (1e-3, 1.0000000005e-3), (-2.0, 2.0),
    ])
    def test_difference_matches_isclose(self, a, b) -> None:
        # Po složkách: difference(a, b, atol) <= rtol právě tehdy, když math.isclose.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        assert (difference(a, b, atol) <= rtol) == math.isclose(a, b, rel_tol=rtol, abs_tol=atol)

    def test_noise_around_zero_matches(self) -> None:
        # Mez, která má být 0 (Waldův interval pro 0 úspěchů), nese zaokrouhlovací šum.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        case = CheckCase("intervals.proportion_ci", "statsmodels", lambda: (4e-17, 0.3),
                         lambda: (0.0, 0.3))
        assert check_library([case], rtol, atol)[0].status == "shoda"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"describe": ("mean", "var"),
                   "intervals": ("mean_ci", "var_ci", "proportion_ci", "bootstrap_ci")}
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
                                "intervals.var_ci", "intervals.proportion_ci",
                                "intervals.bootstrap_ci"]
        assert status.pop("describe.mean") == "chyba"
        assert set(status.values()) == {"není hotová"}
        assert results[0].message == "TypeError: chybný typ"

    def test_wrong_function_detected(self, reference, core) -> None:
        # Chybné funkce bez postupu úkolů (konstanty): kontrola je odhalí jako rozdíl.
        def whole_range(count, nobs, confidence_level=0.95, method="normal",
                        alternative="two-sided"):
            return core.ConfidenceInterval(0.0, 1.0)

        lib = self.fake_lib(mean=lambda x: 0.0, var=lambda x, ddof=1: 1.0,
                            proportion_ci=whole_range)
        results = check_library(library_cases(lib, reference), 1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        assert status["describe.mean"] == status["describe.var"] == "rozdíl"
        assert status["intervals.proportion_ci"] == "rozdíl"
        assert results[0].reference == "scipy.stats.tmean"

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert {r.status for r in results} == {"shoda"}, results
        sources = {r.function: r.reference for r in results}
        assert sources["intervals.var_ci"].startswith("uloženým číslům")
        assert sources["intervals.bootstrap_ci"] == "scipy.stats.bootstrap (percentile)"


class TestPipeline:
    """Vstupní skript cviceni_03.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    @pytest.mark.parametrize("source", ("synthetic", "board"))
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys, source) -> None:
        require_tasks()
        entry.main(make_config({"data": {"source": source}}))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == 6                    # fáze 7: všech 6 funkcí
        for name in (f"interval_{source}.png", "means_exponential.png", "coverage_mean.png"):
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
        ("spst_lib.intervals.var_ci", "intervals.var_ci", {2, 6}),
        ("spst_lib.intervals.mean_ci", "intervals.mean_ci", {2, 4, 6}),
        ("spst_lib.intervals.proportion_ci", "intervals.proportion_ci", {3, 6}),
        ("spst_lib.intervals.bootstrap_ci", "intervals.bootstrap_ci", {4}),
        ("cviceni_03.simulate_means", None, {5}),
        ("cviceni_03.simulate_intervals", None, {6}),
        ("cviceni_03.covers", None, {2, 6}),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, monkeypatch, capsys,
                                               target, label, skipped) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají, ostatní fáze doběhnou a fáze 7 ji vypíše jako nedokončenou.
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
        library = [line for line in blocks[7].splitlines() if " není hotová" in line]
        assert library == ([f"{label:<24} není hotová: testovací nedokončená funkce."]
                           if label else [])

    @student_task
    def test_phase_results_independent_of_other_phases(self, entry, make_config, monkeypatch,
                                                       capsys) -> None:
        # Každá fáze se simulací má vlastní generátor odvozený ze seedu: výsledek fází 5 a 6
        # je stejný, ať fáze 4 (bootstrap) proběhla, nebo ne.
        require_tasks()
        path = make_config()
        entry.main(path)
        full = phase_blocks(capsys.readouterr().out)

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        monkeypatch.setattr("spst_lib.intervals.bootstrap_ci", unfinished)
        entry.main(path)
        partial = phase_blocks(capsys.readouterr().out)
        assert full[5] == partial[5] and full[6] == partial[6]

    @student_task
    def test_board_uses_example_with_notice(self, entry, make_config, reference,
                                            capsys) -> None:
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board"}}))
        sample = entry.phase_1_data(cfg, np.random.default_rng(0))
        assert "Upozornění" in capsys.readouterr().out
        report = entry.phase_2_estimation(cfg, sample, spst_lib_module(), UnfinishedTasks())
        assert_close(report.mean_interval, reference["meanci_example_two-sided"][0])
        assert_close(report.var_interval, reference["varci_example_two-sided"][0],
                     RTOL_INTEGRATED)
        assert report.standard_error == pytest.approx(
            math.sqrt(float(reference["var_example"]) / 10), rel=RTOL)
        out = capsys.readouterr().out
        assert "Skutečná hodnota 30 s: interval pro mu ji obsahuje." in out

    @student_task
    def test_alternative_from_config(self, entry, make_config, reference) -> None:
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board"},
                                       "estimation": {"alternative": "greater"}}))
        sample = entry.phase_1_data(cfg, np.random.default_rng(0))
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        report = entry.phase_2_estimation(cfg, sample, lib, tasks)
        assert_close(report.mean_interval, reference["meanci_example_greater"][0])
        wald, wilson = entry.phase_3_proportion(cfg, sample, lib, tasks)
        assert wald.high == wilson.high == 1.0

    @student_task
    def test_unknown_reference_skips_proportion(self, entry, make_config, capsys) -> None:
        require_tasks()
        entry.main(make_config({"data": {"source": "board", "board_reference": None}}))
        blocks = phase_blocks(capsys.readouterr().out)
        assert "nelze posoudit" in blocks[2]
        assert "[PRESKOCENO] Fáze 3 nemá skutečnou hodnotu" in blocks[3]
        assert all("[PRESKOCENO]" not in blocks[k] for k in (2, 4, 5, 6))

    @student_task
    def test_coverage_threshold_from_config(self, entry, make_config, capsys) -> None:
        # Práh diagnostics.mc_tolerance se čte z konfigurace: s prahem 1e-6 násobku
        # Monte Carlo chyby je pokrytí intervalu pro mu mimo toleranci (199 replikací:
        # podíl k/199 se nikdy nerovná přesně 0,95).
        require_tasks()
        cfg = load_config(make_config({"diagnostics": {"mc_tolerance": 1e-6},
                                       "coverage": {"repetitions": 199}}))
        summaries = entry.phase_6_coverage(cfg, np.random.default_rng(cfg.seed),
                                           spst_lib_module(), UnfinishedTasks())
        out = capsys.readouterr().out
        assert summaries is not None and len(summaries) == 4, out
        line = next(line for line in out.splitlines() if line.startswith("IS pro mu"))
        assert line.endswith("mimo toleranci")

    def test_coverage_text(self, entry) -> None:
        # Interval pro podíl: přesné pokrytí proti spolehlivosti, simulace proti přesnému.
        line = entry.coverage_text(CoverageSummary("Waldův IS pro p", 0.8771, 0.95, 10_000,
                                                   exact=0.876), "v toleranci")
        assert "přesné pokrytí 0.8760, o 0.07400 nižší než 0.95" in line
        assert line.endswith("simulace v toleranci")
        line = entry.coverage_text(CoverageSummary("IS pro mu", 0.9489, 0.95, 10_000),
                                   "v toleranci")
        assert "pokrytí 0.9489; odchylka od 0.95 je 0.50 násobku" in line

    def test_broken_measurement_reports_error(self, entry, make_config, tmp_path: Path,
                                              capsys) -> None:
        # Chybný vlastní soubor: fáze 1 ohlásí chybu dat a fáze 2–4 se přeskočí; fáze 5–7
        # na datech nezávisejí (ve studentské verzi se přeskakují kvůli úkolům).
        own = tmp_path / "own" / "measurement.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,time_s\n1,abc\n", encoding="utf-8")
        entry.main(make_config({"data": {"source": "board"}}))
        blocks = phase_blocks(capsys.readouterr().out)
        assert "[CHYBA DAT] Soubor measurement.csv" in blocks[1]
        for phase in (2, 3, 4):
            assert blocks[phase].count("[PRESKOCENO]") == 1
            assert f"[PRESKOCENO] Fáze {phase} nemá data z fáze 1." in blocks[phase]
        assert "Traceback" not in "\n".join(blocks.values())

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"seed": -1}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] seed" in capsys.readouterr().out
