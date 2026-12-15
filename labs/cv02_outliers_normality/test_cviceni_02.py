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
    Testy cvičení 2. Knihovna spst_lib se porovnává s hotovými funkcemi numpy a scipy,
    a kde je nemají, s hodnotami uloženými v test_data/reference_cv02.npz (meze pravidel
    z numpy, kritické hodnoty Grubbsova testu jinou cestou než vzorcem s kvantilem t,
    winsorizované výběry a míry polohy a variability z make_reference.py);
    testy nedokončených úkolů jsou označené xfail. Pipeline počítá vždy knihovnou
    spst_lib (záložní výpočet není): testy pipeline, které potřebují studentovy funkce,
    volají nejdřív require_tasks() a ve studentské verzi jsou xfail. Přeskočení přesně
    závislých fází se testuje v řešení s jednou funkcí nahrazenou nedokončenou.
    Vstupní skript, src a spst_lib se načítají až ve fixtures (lab_module), takže
    syntaktická chyba ve vašem souboru shodí jen testy, které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestDescribe, TestOutliers, TestReaction,
    TestGrubbsProcedure, TestRobust, TestNormality, TestTransform, TestRules, TestSimulation,
    TestExtensions (rozšiřující úkoly, nepovinné), TestLibraryCheck, TestPipeline.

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
from statsmodels.stats.diagnostic import lilliefors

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
METHODS = ("linear", "weibull")
SAMPLES = ("sprint", "ruler", "mask", "skew")
W = "4 (winsorizace)"                      # přeskočení winsorizace ve fázi 4
# Vzorce a numpy/scipy počítají stejné veličiny jiným pořadím operací; rozdíl je
# zaokrouhlovací chyba (řádově 1e-15 relativně). Tolerance 1e-12 ji pokryje s rezervou.
RTOL = 1e-12
# Kritická hodnota Grubbsova testu je v referenci kořenem rovnice (scipy.optimize.brentq
# s xtol 1e-15); proti vzorci s kvantilem t se liší nejvýš o 1e-14 relativně.
RTOL_ROOT = 1e-10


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
    """Vstupní skript cviceni_02.py."""
    return lab_module("cviceni_02")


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

    Klíče: x_<výběr>; sigma_<výběr> tvaru (k, ddof, 2), iqr_<výběr> tvaru (k, konvence, 2),
    grubbs_<výběr> = [G, G_krit, index] pro každou alternativu; grubbs_critical tvaru
    (n, alpha, alternativa); ruler_t; outside_sigma, outside_iqr; esd_mask, esd_skew;
    rules_counts; n_area, grubbs_area; parametry vstupů a source.
    """
    with np.load(LAB / "test_data" / "reference_cv02.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


@pytest.fixture(scope="session")
def area() -> np.ndarray:
    """Sloupec mean area z balíku scikit-learn (data se v repozitáři nešíří)."""
    return load_public("breast_cancer", "mean area").values


def assert_close(actual, expected, rtol: float = RTOL) -> None:
    """Shoda výsledku (dataclass, n-tice nebo číslo) s referencí:
    |a − b| ≤ rtol · max(1, |b|) po složkách."""
    if hasattr(actual, "__dataclass_fields__"):
        actual = astuple(actual)
    values = np.concatenate([np.ravel(np.asarray(v, dtype=float)) for v in
                             (actual if isinstance(actual, tuple) else (actual,))])
    expected = np.ravel(np.asarray(expected, dtype=float))
    assert values.shape == expected.shape
    assert np.all(np.abs(values - expected) <= rtol * np.maximum(1.0, np.abs(expected))), \
        (values, expected)


def require_tasks() -> None:
    """Zavolá všech 16 úkolů cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    x = np.array([1.0, 2.0, 4.0, 7.0])
    lib.describe.mean(x)
    lib.describe.var(x, 1)
    lib.describe.quantile(x, 0.5)
    lib.describe.iqr(x)
    lib.describe.mad(x)
    lib.outliers.sigma_fences(x)
    lib.outliers.iqr_fences(x)
    lib.outliers.grubbs_critical(4)
    lib.outliers.grubbs_test(x)
    lib.outliers.qq_points(x)
    lib.outliers.winsorize(x, 1)
    src.reaction_time(x)
    src.boxcox(x, 0.5)
    src.boxcox_llf(x, 0.5)
    src.normal_outside_probability("sigma", 1.0)
    src.simulate_pvalues(np.random.default_rng(0), stats_shapiro, "normal", 5, 2)


def stats_shapiro(x: np.ndarray) -> float:
    """p-hodnota Shapirova-Wilkova testu (funkce testu pro simulaci)."""
    return float(stats.shapiro(x).pvalue)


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
    (neexistují), grafy do tmp_path/graphs a simulace s 50 replikacemi pro n = 10 a 20
    (rychlost; přesnost simulace ověřuje TestSimulation)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"simulation": {"repetitions": 50, "sizes": [10, 20]},
                      "paths": {"sprint_own_file": str(tmp_path / "own" / "sprint.csv"),
                                "ruler_own_file": str(tmp_path / "own" / "ruler.csv"),
                                "sprint_example_file": str(LAB / paths["sprint_example_file"]),
                                "ruler_example_file": str(LAB / paths["ruler_example_file"]),
                                "reference_file": str(LAB / paths["reference_file"]),
                                "graphs_dir": str(tmp_path / "graphs")}})
        _update(raw, changes or {})
        path = tmp_path / "config.yaml"
        path.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
        return path
    return factory


@pytest.fixture
def no_plots(monkeypatch) -> None:
    """Grafy pipeline se nekreslí, jen se vrátí cesta souboru (poslední argument): testy,
    které kontrolují výpis, tím ušetří čas vykreslení. Grafy kontroluje test_main_runs."""
    def skip_plot(*args, **_kwargs) -> Path:
        return Path(args[-1])

    for name in ("plot_outliers", "plot_qq", "plot_transform", "plot_rejection"):
        monkeypatch.setattr(f"cviceni_02.{name}", skip_plot)


class TestConfig:
    """Načtení a kontrola config.yaml (dataio/config_manager.py)."""

    def test_default_loads(self) -> None:
        cfg = load_config(LAB / "config.yaml")
        assert (cfg.data.source, cfg.data.board, cfg.data.variable) == \
            ("public", "sprint", "mean area")
        assert cfg.seed == 1
        assert cfg.outliers.sigma_factors == (2.0, 3.0) and cfg.outliers.iqr_factor == 1.5
        assert cfg.grubbs.alternative == "two-sided"
        assert cfg.winsorize.proportion == 0.05
        assert cfg.paths.ruler_example_file == LAB / "data" / "measurement_ruler_example.csv"
        assert cfg.paths.graphs_dir == LAB / "graphs"
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv02.npz"
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"data": {"source": "own"}}, "data.source"),
        ({"data": {"board": "jump"}}, "data.board"),
        ({"data": {"variable": "mean_area"}}, "data.variable"),
        ({"data": {"variable": "target"}}, "data.variable"),
        ({"ruler": {"g": 0}}, "ruler.g"),
        ({"outliers": {"sigma_factors": []}}, "outliers.sigma_factors"),
        ({"outliers": {"sigma_factors": [2.0, -1.0]}}, r"outliers.sigma_factors\[1\]"),
        ({"outliers": {"ddof": 2}}, "outliers.ddof"),
        ({"outliers": {"quantile_method": "hazen"}}, "outliers.quantile_method"),
        ({"grubbs": {"alpha": 1.5}}, "grubbs.alpha"),
        ({"grubbs": {"alternative": "left"}}, "grubbs.alternative"),
        ({"grubbs": {"max_steps": 0}}, "grubbs.max_steps"),
        ({"grubbs": {"alfa": 0.05}}, "grubbs.alfa"),
        ({"winsorize": {"proportion": 0.5}}, "winsorize.proportion"),
        ({"winsorize": {"proportion": -0.01}}, "winsorize.proportion"),
        ({"normality": {"alpha": 0}}, "normality.alpha"),
        ({"rules_simulation": {"sd": 0.0}}, "rules_simulation.sd"),
        ({"rules_simulation": {"n": 3}}, "rules_simulation.n"),
        ({"simulation": {"test": "ks"}}, "simulation.test"),
        ({"simulation": {"distribution": "uniform"}}, "simulation.distribution"),
        ({"simulation": {"sizes": [10, 4]}}, r"simulation.sizes\[1\]"),
        ({"simulation": {"repetitions": "100"}}, "simulation.repetitions"),
        ({"seed": -1}, "seed"),
        ({"seed": 1.5}, "seed"),
        ({"diagnostics": {"lambda_atol": 0}}, "diagnostics.lambda_atol"),
        ({"diagnostics": {"check_atol": -1e-12}}, "diagnostics.check_atol"),
        ({"plotting": {"figsize": [8.0]}}, "plotting.figsize"),
    ])
    def test_invalid_values_rejected(self, make_config, changes, key) -> None:
        with pytest.raises(ValueError, match=key.replace(".", r"\.")):
            load_config(make_config(changes))

    def test_missing_key_rejected(self, make_config) -> None:
        path = make_config()
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        del raw["grubbs"]["max_steps"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"grubbs\.max_steps"):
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

    @pytest.mark.parametrize("kind", ("sprint", "ruler"))
    def test_example_matches_template_header(self, kind) -> None:
        template = (LAB / "data" / f"measurement_{kind}_template.csv").read_text("utf-8")
        example = (LAB / "data" / f"measurement_{kind}_example.csv").read_text("utf-8")
        assert example.splitlines()[0] == template.strip()

    def test_example_regenerates(self) -> None:
        # Ukázková data vyrobil skript data/make_example.py se seedem v hlavičce.
        spec = importlib.util.spec_from_file_location("make_example",
                                                      LAB / "data" / "make_example.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sprints, rulers = module.make()
        assert sprints.to_csv(index=False, lineterminator="\n") == \
            (LAB / "data" / "measurement_sprint_example.csv").read_text("utf-8")
        assert rulers.to_csv(index=False, lineterminator="\n") == \
            (LAB / "data" / "measurement_ruler_example.csv").read_text("utf-8")

    def test_fallback_to_example(self, tmp_path: Path, reference) -> None:
        sample = load_measurement("sprint", tmp_path / "missing.csv",
                                  LAB / "data" / "measurement_sprint_example.csv")
        np.testing.assert_array_equal(sample.values, reference["x_sprint"])
        assert sample.notice is not None and "Upozornění" in sample.notice

    def test_ruler_missing_trial_dropped(self, tmp_path: Path, reference) -> None:
        # Ukázka pravítka má 10 pokusů, jeden nechycený (prázdná hodnota).
        sample = load_measurement("ruler", tmp_path / "missing.csv",
                                  LAB / "data" / "measurement_ruler_example.csv")
        np.testing.assert_array_equal(sample.values, reference["x_ruler"])
        assert sample.values.size == 9 and "1 z 10 pokusů" in sample.notice

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "sprint.csv"
        own.write_text("measurement_id,time_s\n1,4.81\n2,5.12\n3,4.97\n", encoding="utf-8")
        sample = load_measurement("sprint", own,
                                  LAB / "data" / "measurement_sprint_example.csv")
        np.testing.assert_array_equal(sample.values, [4.81, 5.12, 4.97])
        assert sample.notice is None

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError):
            read_measurement(LAB / "data" / "measurement_sprint_template.csv", "time_s")

    def test_missing_value_rejected_for_sprint(self, tmp_path: Path) -> None:
        # Prázdná hodnota je chybějící měření jen u pravítka; u sprintu je to chyba zápisu.
        own = tmp_path / "sprint.csv"
        own.write_text("measurement_id,time_s\n1,4.8\n2,\n3,5.0\n4,5.1\n", encoding="utf-8")
        with pytest.raises(ValueError, match=r"řádcích \[3\]"):
            read_measurement(own, "time_s")

    def test_non_numeric_value_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "ruler.csv"
        own.write_text("measurement_id,trial,drop_cm\n1,1,12\n1,2,x\n1,3,\n1,4,15\n1,5,17\n",
                       encoding="utf-8")
        with pytest.raises(ValueError, match=r"řádcích \[3\]"):
            read_measurement(own, "drop_cm", allow_missing=True)

    def test_public_loads(self, reference, area) -> None:
        # Wisconsin Breast Cancer ze scikit-learn (verze v requirements.txt): 569 vzorků.
        assert area.size == int(reference["n_area"])
        assert np.all(area > 0)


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
    """spst_lib/describe.py (modul ze cvičení 1): průměr, rozptyl, kvantil, IQR, MAD.
    Reference jsou hotové funkce numpy a scipy."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_mean_and_var(self, spst_lib, reference, name) -> None:
        x = reference[f"x_{name}"]
        assert_close(spst_lib.describe.mean(x), np.mean(x))
        assert_close(spst_lib.describe.var(x, 1), np.var(x, ddof=1))
        assert_close(spst_lib.describe.var(x, 0), np.var(x))

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("method", METHODS)
    def test_quantile_and_iqr(self, spst_lib, reference, name, method) -> None:
        x = reference[f"x_{name}"]
        for q in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
            assert_close(spst_lib.describe.quantile(x, q, method),
                         np.quantile(x, q, method=method))
        q1, q3 = np.quantile(x, [0.25, 0.75], method=method)
        assert_close(spst_lib.describe.iqr(x, method), q3 - q1)

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_mad(self, spst_lib, reference, name) -> None:
        x = reference[f"x_{name}"]
        assert_close(spst_lib.describe.mad(x), stats.median_abs_deviation(x))


class TestOutliers:
    """spst_lib/outliers.py: meze pravidel, Grubbsův test, body Q-Q grafu a winsorizace."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_sigma_fences(self, spst_lib, reference, name) -> None:
        x = reference[f"x_{name}"]
        for i, k in enumerate(reference["sigma_factors"]):
            for ddof in (0, 1):
                assert_close(spst_lib.outliers.sigma_fences(x, float(k), ddof),
                             reference[f"sigma_{name}"][i, ddof])

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_iqr_fences(self, spst_lib, reference, name) -> None:
        x = reference[f"x_{name}"]
        for i, k in enumerate(reference["iqr_factors"]):
            for j, method in enumerate(METHODS):
                assert_close(spst_lib.outliers.iqr_fences(x, float(k), method),
                             reference[f"iqr_{name}"][i, j])

    def test_outside_is_strict(self, spst_lib, core) -> None:
        # Hodnota rovná mezi odlehlá není (předvyplněná funkce outside).
        flags = spst_lib.outliers.outside(np.array([1.0, 2.0, 5.0, 9.0]),
                                          core.Fences(2.0, 5.0))
        assert flags.tolist() == [True, False, False, True]

    @student_task
    def test_grubbs_critical(self, spst_lib, reference) -> None:
        for i, n in enumerate(reference["grubbs_n"]):
            for j, alpha in enumerate(reference["grubbs_alphas"]):
                for k, alt in enumerate(reference["alternatives"]):
                    value = spst_lib.outliers.grubbs_critical(int(n), float(alpha), str(alt))
                    assert_close(value, reference["grubbs_critical"][i, j, k], RTOL_ROOT)

    @student_task
    def test_grubbs_critical_table_values(self, spst_lib) -> None:
        # Hodnoty z tabulek Grubbsova testu (3 desetinná místa, oboustranně, α = 0,05):
        # n = 10: 2,290; n = 20: 2,708.
        critical = spst_lib.outliers.grubbs_critical
        assert critical(10, 0.05) == pytest.approx(2.290, abs=5e-4)
        assert critical(20, 0.05) == pytest.approx(2.708, abs=5e-4)

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_grubbs_test(self, spst_lib, reference, name, alternative) -> None:
        result = spst_lib.outliers.grubbs_test(reference[f"x_{name}"], 0.05, alternative)
        expected = reference[f"grubbs_{name}"][ALTERNATIVES.index(alternative)]
        assert result.index == int(expected[2])
        assert_close((result.statistic, result.critical), expected[:2], RTOL_ROOT)

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_qq_points(self, spst_lib, reference, name) -> None:
        x = reference[f"x_{name}"]
        osm, osr = stats.probplot(x, dist="norm", fit=False)
        points = spst_lib.outliers.qq_points(x)
        assert_close(points.theoretical, osm)
        np.testing.assert_array_equal(points.ordered, osr)

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_winsorize(self, spst_lib, reference, name) -> None:
        # Reference: make_reference.py (přepsání podle pořadí, ověřené proti scipy).
        x = reference[f"x_{name}"].copy()
        for m, expected in zip(reference["winsor_counts"], reference[f"winsor_{name}"]):
            np.testing.assert_array_equal(spst_lib.outliers.winsorize(x, int(m)), expected)
        np.testing.assert_array_equal(x, reference[f"x_{name}"])   # vstup se nemění

    @student_task
    def test_winsorize_small_sample(self, spst_lib) -> None:
        # Pořadí hodnot zůstává, nahrazují se jen krajní hodnoty, shody se počítají zvlášť.
        x = np.array([3.0, 9.0, 1.0, 5.0, 5.0, 2.0, 7.0])
        np.testing.assert_array_equal(spst_lib.outliers.winsorize(x, 2),
                                      [3.0, 5.0, 3.0, 5.0, 5.0, 3.0, 5.0])
        np.testing.assert_array_equal(spst_lib.outliers.winsorize(x[:3], 1), [3.0, 3.0, 3.0])

    def test_rejects_invalid_input(self, spst_lib) -> None:
        outliers = spst_lib.outliers
        with pytest.raises(ValueError):
            outliers.sigma_fences(np.array([1.0, 2.0, 3.0]), k=0.0)
        with pytest.raises(ValueError):
            outliers.grubbs_critical(2)
        with pytest.raises(ValueError):
            outliers.grubbs_critical(10, alternative="left")
        with pytest.raises(ValueError):
            outliers.grubbs_test(np.full(5, 3.0))
        x = np.arange(6.0)
        for m in (-1, 3, 1.5, True):
            with pytest.raises(ValueError, match="2m < n"):
                outliers.winsorize(x, m)


class TestReaction:
    """src/reaction.py: reakční doba z dráhy pádu pravítka."""

    @student_task
    def test_reaction_time(self, src, reference) -> None:
        times = src.reaction_time(reference["x_ruler"], 9.81)
        assert times.shape == reference["x_ruler"].shape
        assert_close(times, reference["ruler_t"])

    @student_task
    def test_round_trip(self, src) -> None:
        # Doba z dráhy, kterou pravítko urazí za danou dobu, je zpět tatáž doba.
        for t in (0.05, 0.17, 0.31):
            assert src.reaction_time(np.array([src.drop_for_time(t, 9.81)]), 9.81)[0] == \
                pytest.approx(t, rel=RTOL)

    def test_rejects_negative_drop(self, src) -> None:
        with pytest.raises(ValueError):
            src.reaction_time(np.array([10.0, -1.0]))


class TestGrubbsProcedure:
    """src/grubbs.py: opakovaný Grubbsův test (předvyplněný; volá úkoly spst_lib)."""

    @student_task
    def test_masking(self, src, spst_lib) -> None:
        # Dvě stejné odlehlé hodnoty se maskují: první krok H0 nezamítá a postup skončí.
        steps = src.iterative_grubbs(np.array([10.0, 10.2, 9.8, 10.1, 9.9, 10.0, 10.3, 9.7,
                                               15.0, 15.0]), 0.05, "two-sided", 5, spst_lib)
        assert len(steps) == 1 and not steps[0].rejected and steps[0].value == 15.0

    @student_task
    def test_public_data(self, src, spst_lib, reference, area) -> None:
        steps = src.iterative_grubbs(area, 0.05, "two-sided", 5, spst_lib)
        expected = reference["grubbs_area"]
        assert len(steps) == len(expected)
        for step, row in zip(steps, expected):
            assert_close((step.value, step.statistic, step.critical), row, RTOL_ROOT)
        assert [step.rejected for step in steps] == list(expected[:, 1] >= expected[:, 2])

    @student_task
    def test_stops_at_limit(self, src, spst_lib, area) -> None:
        steps = src.iterative_grubbs(area, 0.05, "two-sided", 2, spst_lib)
        assert len(steps) == 2 and all(step.rejected for step in steps)


class TestRobust:
    """src/robust.py: počet m z podílu a srovnání měr polohy (předvyplněné; volá spst_lib)."""

    @pytest.mark.parametrize("n, proportion, m", [
        (569, 0.05, 28), (20, 0.05, 1), (9, 0.05, 0), (100, 0.29, 29), (100, 0.14, 14),
        (10, 0.0, 0), (10, 0.49, 4), (21, 0.1, 2),
    ])
    def test_winsor_count(self, src, n, proportion, m) -> None:
        # m = ⌊γ·n⌋ z desetinného zápisu γ; 0,29 · 100 je v plovoucí čárce 28,999…
        assert src.winsor_count(n, proportion) == m

    @pytest.mark.parametrize("proportion", [-0.1, 0.5, 0.7])
    def test_winsor_count_rejects_invalid(self, src, proportion) -> None:
        with pytest.raises(ValueError):
            src.winsor_count(20, proportion)

    @student_task
    @pytest.mark.parametrize("name", ["sprint", "area"])
    def test_summary(self, src, spst_lib, reference, area, name) -> None:
        # Reference: make_reference.py, pořadí [průměr, s, medián, useknutý průměr,
        # winsorizovaný průměr, winsorizovaná s] pro m = robust_m (podíl 0,05).
        x = area if name == "area" else reference["x_sprint"]
        m = int(reference["robust_m"][["sprint", "area"].index(name)])
        res = src.robust_summary(x, m, spst_lib)
        assert (res.n, res.m) == (x.size, m)
        assert_close((res.mean, res.sd, res.median, res.trimmed_mean, res.winsorized_mean,
                      res.winsorized_sd), reference[f"robust_{name}"])
        # Meze náhrady x₍ₘ₊₁₎ a x₍ₙ₋ₘ₎ jsou hodnoty výběru, porovnávají se přesně.
        bounds = reference["robust_bounds"][["sprint", "area"].index(name)]
        assert (res.low, res.high) == tuple(bounds)
        assert res.winsorized_sd <= res.sd

    @student_task
    def test_summary_without_replacement(self, src, spst_lib, reference) -> None:
        # m = 0: winsorizovaný i useknutý průměr jsou rovny průměru.
        # Useknutý průměr se počítá ze seřazených hodnot (jiné pořadí sčítání).
        res = src.robust_summary(reference["x_ruler"], 0, spst_lib)
        assert (res.winsorized_mean, res.winsorized_sd) == (res.mean, res.sd)
        assert_close(res.trimmed_mean, res.mean)


class TestNormality:
    """src/normality.py: testy normality (scipy, statsmodels) a slovní závěr."""

    def test_verdict_wording(self, src) -> None:
        # Nezamítnutí se formuluje jako „nelze zamítnout“, ne „data jsou normální“.
        assert src.normality_verdict(0.30, 0.05) == "normalitu nelze zamítnout"
        assert src.normality_verdict(0.05, 0.05) == "normalitu zamítáme"

    def test_table_bounds_reported(self, src) -> None:
        assert src.format_pvalue("lilliefors", 0.0009999999999998899) == \
            "p <= 0.001 (mez tabulky)"
        assert src.format_pvalue("anderson", 0.15) == "p >= 0.15 (mez tabulky)"
        assert src.format_pvalue("shapiro", 0.2345) == "p = 0.2345"

    def test_anderson_without_warning(self, src, reference) -> None:
        # Andersonův-Darlingův test se volá ve tvaru bez FutureWarning (method=...).
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            pvalues = src.normality_pvalues(reference["x_sprint"])
        assert set(pvalues) == {"shapiro", "lilliefors", "anderson"}
        assert all(0.0 <= p <= 1.0 for p in pvalues.values())


class TestTransform:
    """src/transform.py: Box-Coxova transformace a její věrohodnost. Reference
    scipy.stats.boxcox a scipy.stats.boxcox_llf."""

    @student_task
    @pytest.mark.parametrize("name", ("sprint", "skew"))
    def test_boxcox(self, src, reference, name) -> None:
        x = reference[f"x_{name}"]
        for lmbda in (-1.0, -0.4, 0.0, 0.7, 1.0, 2.0):
            assert_close(src.boxcox(x, lmbda), stats.boxcox(x, lmbda))

    @student_task
    @pytest.mark.parametrize("name", ("sprint", "skew"))
    def test_boxcox_llf(self, src, reference, name) -> None:
        x = reference[f"x_{name}"]
        for lmbda in (-1.0, -0.4, 0.0, 0.7, 1.0, 2.0):
            assert_close(src.boxcox_llf(x, lmbda), stats.boxcox_llf(lmbda, x), 1e-10)

    @student_task
    def test_lambda_matches_scipy(self, src, reference, area) -> None:
        # scipy hledá maximum Brentovou metodou s relativní tolerancí 1,48e-8, zde
        # minimize_scalar s xatol 1e-10; rozdíl λ je řádu 1e-8. Tolerance 1e-6 je práh
        # diagnostics.lambda_atol z config.yaml.
        for x in (reference["x_skew"], area):
            assert abs(src.boxcox_lambda(x) - stats.boxcox(x)[1]) <= 1e-6

    def test_rejects_nonpositive(self, src) -> None:
        with pytest.raises(ValueError):
            src.boxcox_lambda(np.array([1.0, 0.0, 2.0]))


class TestRules:
    """src/rules.py: pravděpodobnost hodnoty za mezemi pravidla u normálního rozdělení.
    Reference: integrace hustoty N(0; 1) (test_data/make_reference.py)."""

    @student_task
    @pytest.mark.parametrize("rule", ("sigma", "iqr"))
    def test_probability(self, src, reference, rule) -> None:
        values = [src.normal_outside_probability(rule, float(k))
                  for k in reference["outside_factors"]]
        assert_close(values, reference[f"outside_{rule}"], 1e-10)

    def test_rejects_unknown_rule(self, src) -> None:
        with pytest.raises(ValueError):
            src.normal_outside_probability("mad", 2.0)


class TestSimulation:
    """src/simulation.py: p-hodnoty testu normality z replikací."""

    @student_task
    def test_level_under_normality(self, src) -> None:
        # Data z N(0; 1): Shapirův-Wilkův test má hladinu přibližně α = 0,05 (aproximace
        # p-hodnoty v scipy; podíl zamítnutí pro n = 20 je 0,050 s Monte Carlo chybou pod
        # 0,001 podle simulace s 400 000 replikacemi). Monte Carlo chyba podílu při N = 1000 je
        # √(0,05 · 0,95/1000) = 0,0069, tolerance 4 chyby; seed je pevný.
        rng = np.random.default_rng(20261210)
        pvalues = src.simulate_pvalues(rng, stats_shapiro, "normal", 20, 1000)
        assert pvalues.shape == (1000,) and np.all((pvalues >= 0) & (pvalues <= 1))
        assert abs(src.rejection_rate(pvalues, 0.05) - 0.05) <= 4 * src.mc_standard_error(0.05, 1000)

    @student_task
    def test_ks_with_estimated_parameters_is_conservative(self, src) -> None:
        # K-S test s parametry odhadnutými ze stejného výběru zamítá normální data
        # mnohem méně často než α: skutečná hladina pro n = 30 je řádu 1e-4. Při
        # N = 400 je pravděpodobnost podílu nad 0,01 (aspoň 5 zamítnutí) zanedbatelná.
        rng = np.random.default_rng(20261210)
        pvalues = src.simulate_pvalues(rng, src.TESTS["ks_estimated"][1], "normal", 30, 400)
        assert src.rejection_rate(pvalues, 0.05) <= 0.01

    @student_task
    def test_uses_injected_generator(self, src) -> None:
        first = src.simulate_pvalues(np.random.default_rng(3), stats_shapiro, "t5", 8, 20)
        second = src.simulate_pvalues(np.random.default_rng(3), stats_shapiro, "t5", 8, 20)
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
    @pytest.mark.parametrize("name", ("mask", "skew"))
    def test_generalized_esd(self, extensions, reference, name) -> None:
        statistics, critical = extensions.generalized_esd(reference[f"x_{name}"], 3, 0.05)
        assert_close(statistics, reference[f"esd_{name}"][:, 0])
        assert_close(critical, reference[f"esd_{name}"][:, 1], 1e-10)

    @extension_task
    def test_esd_finds_masked_pair(self, extensions, reference) -> None:
        # Opakovaný Grubbsův test dvojici odlehlých hodnot nenajde (maskování), ESD ano.
        statistics, critical = extensions.generalized_esd(reference["x_mask"], 3, 0.05)
        assert extensions.esd_count(statistics, critical) == 2

    @extension_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_jarque_bera(self, extensions, reference, name) -> None:
        x = reference[f"x_{name}"]
        result = stats.jarque_bera(x)
        assert_close(extensions.jarque_bera(x), (result.statistic, result.pvalue), 1e-10)

    @extension_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_ks_statistic(self, extensions, reference, name) -> None:
        x = reference[f"x_{name}"]
        assert_close(extensions.ks_statistic(x), lilliefors(x, dist="norm")[0])


class TestLibraryCheck:
    """utils/library_check.py: fáze Kontrola knihovny (scipy, numpy a uložená čísla jen
    ke kontrole, výsledek se dál nepoužívá)."""

    def test_difference(self, core) -> None:
        fences = core.Fences
        assert difference(fences(1.0, 2.0), fences(1.0, 2.0), 0) == 0
        assert difference(1000.5, 1000.0, 0.0) == pytest.approx(0.5 / 1000.5)
        assert difference(5e-15, 0.0, 1e-12) == 0.0 and difference(5e-15, 0.0, 0.0) == 1.0
        assert difference(np.array([1.0, 2.0]), np.array([1.0, 2.0, 3.0]), 0) == math.inf

    @pytest.mark.parametrize("a, b", [
        (5.075535443662411e-15, 0.0), (1e-12, 0.0), (2e-12, 0.0), (1.0, 1.0 + 1e-10),
        (1.0, 1.0 + 1e-8), (1e-3, 1.0000000005e-3), (-2.0, 2.0),
    ])
    def test_difference_matches_isclose(self, a, b) -> None:
        # Po složkách: difference(a, b, atol) <= rtol právě tehdy, když math.isclose.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        assert (difference(a, b, atol) <= rtol) == math.isclose(a, b, rel_tol=rtol, abs_tol=atol)

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"describe": ("mean", "var", "quantile", "iqr", "mad"),
                   "outliers": ("sigma_fences", "iqr_fences", "grubbs_critical",
                                "grubbs_test", "qq_points", "winsorize")}
        return SimpleNamespace(**{
            module: SimpleNamespace(**{name: functions.get(name, unfinished) for name in names})
            for module, names in modules.items()})

    def test_unfinished_and_faulty_reported(self, reference) -> None:
        def faulty(*_args):
            raise TypeError("chybný typ")

        results = check_library(library_cases(self.fake_lib(mean=faulty), reference),
                                1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        assert list(status) == ["describe.mean", "describe.var", "describe.quantile",
                                "describe.iqr", "describe.mad", "outliers.sigma_fences",
                                "outliers.iqr_fences", "outliers.grubbs_critical",
                                "outliers.grubbs_test", "outliers.qq_points",
                                "outliers.winsorize"]
        assert status.pop("describe.mean") == "chyba"
        assert set(status.values()) == {"není hotová"}
        assert results[0].message == "TypeError: chybný typ"

    def test_wrong_function_detected(self, reference, core) -> None:
        # Konstantní výsledky a prohozené meze: kontrola je odhalí.
        def swapped(x, k=1.5, method="linear"):
            fence = reference["iqr_sprint"][0, 0]
            return core.Fences(float(fence[1]), float(fence[0]))

        lib = self.fake_lib(mean=lambda x: 0.0, quantile=lambda x, q, method="linear": 1.0,
                            iqr_fences=swapped)
        results = {r.function: r for r in check_library(library_cases(lib, reference),
                                                        1e-9, 1e-12)}
        assert results["describe.mean"].status == "rozdíl"
        assert results["describe.mean"].reference == "scipy.stats.tmean"
        assert results["describe.quantile"].status == "rozdíl"
        assert results["outliers.iqr_fences"].status == "rozdíl"

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert {r.status for r in results} == {"shoda"}, results
        sources = {r.function: r.reference for r in results}
        assert sources["outliers.qq_points"] == "scipy.stats.probplot"
        assert sources["outliers.grubbs_critical"].startswith("uloženým číslům")
        assert sources["outliers.winsorize"] == "scipy.stats.mstats.winsorize"


class TestPipeline:
    """Vstupní skript cviceni_02.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    @pytest.mark.parametrize("source, board", [("public", "sprint"), ("board", "sprint"),
                                               ("board", "ruler")])
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys, source,
                       board) -> None:
        require_tasks()
        entry.main(make_config({"data": {"source": source, "board": board}}))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == 11                   # fáze 9: všech 11 funkcí
        for name in ("outliers.png", "qq_plot.png", "transform.png",
                     "rejection_shapiro_t5.png"):
            assert (tmp_path / "graphs" / name).is_file()

    def test_unfinished_run_has_no_traceback(self, entry, make_config, capsys) -> None:
        # Platí pro řešení i studentskou verzi: žádný traceback ani chyba implementace,
        # nedokončené úkoly jen hláškou „Úkol: …“, fáze 9 proběhne vždy. Grafy se kreslí
        # (bez fixture no_plots): ve studentské verzi i po přeskočených fázích.
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        for line in out.splitlines():
            if line.startswith("[NENI HOTOVO]"):
                assert line.startswith("[NENI HOTOVO] Úkol: ")
        assert "Tolerance: relativně" in phase_blocks(out)[9]

    @student_task
    @pytest.mark.parametrize("target, label, skipped", [
        ("spst_lib.describe.mean", "describe.mean", {"2", "3", "4", W, "7"}),
        ("spst_lib.describe.var", "describe.var", {"3", "4", W, "7"}),
        ("spst_lib.describe.quantile", "describe.quantile", {"3", W, "7"}),
        ("spst_lib.describe.iqr", "describe.iqr", {"3"}),
        ("spst_lib.describe.mad", "describe.mad", {"3"}),
        ("spst_lib.outliers.sigma_fences", "outliers.sigma_fences", {"3", "7"}),
        ("spst_lib.outliers.iqr_fences", "outliers.iqr_fences", {"3", "7"}),
        ("spst_lib.outliers.grubbs_critical", "outliers.grubbs_critical", {"4"}),
        ("spst_lib.outliers.grubbs_test", "outliers.grubbs_test", {"4"}),
        ("spst_lib.outliers.winsorize", "outliers.winsorize", {W}),
        ("spst_lib.outliers.qq_points", "outliers.qq_points", {"5"}),
        ("cviceni_02.reaction_time", None, {"2"}),
        ("cviceni_02.boxcox", None, {"6"}),
        ("cviceni_02.boxcox_llf", None, {"6"}),
        ("cviceni_02.normal_outside_probability", None, {"7"}),
        ("cviceni_02.simulate_pvalues", None, {"8"}),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, no_plots,
                                               monkeypatch, capsys, target, label,
                                               skipped) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze (u fáze 4
        # zvlášť Grubbsův test a winsorizace), které ji volají, ostatní fáze doběhnou a fáze 9
        # ji vypíše jako nedokončenou.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        monkeypatch.setattr(target, unfinished)
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        assert out.count("[NENI HOTOVO] Úkol: testovací nedokončená funkce.") == 1
        blocks = phase_blocks(out)
        assert {phase for phase, text in blocks.items() if "[PRESKOCENO]" in text} == \
            {int(phase[0]) for phase in skipped}
        assert set(re.findall(r"\[PRESKOCENO\] (Fáze \d(?: \(winsorizace\))?): výpočet "
                              r"nepokračuje", out)) == {f"Fáze {phase}" for phase in skipped}
        library = [line.split()[0] for line in blocks[9].splitlines() if " není hotová" in line]
        assert (label in library) if label else library == []

    @student_task
    def test_library_phase_names_missing_function(self, entry, make_config, monkeypatch,
                                                  capsys) -> None:
        # Chybí-li jen describe.quantile, nese stejný text i každá funkce, která ji volá
        # (iqr, mad, iqr_fences), takže je vidět, kterou funkci doplnit.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce quantile.")

        monkeypatch.setattr("spst_lib.describe.quantile", unfinished)
        entry.phase_9_library(load_config(make_config()), spst_lib_module())
        lines = [line for line in capsys.readouterr().out.splitlines()
                 if " není hotová" in line]
        assert [line.split()[0] for line in lines] == [
            "describe.quantile", "describe.iqr", "describe.mad", "outliers.iqr_fences"]
        assert all(line.endswith(" není hotová: testovací nedokončená funkce quantile.")
                   for line in lines)

    @student_task
    def test_rules_on_normal_data(self, entry, make_config, reference) -> None:
        # Se seedem 1 z config.yaml: počty hodnot za mezemi x̄ ± 2s, x̄ ± 3s a 1,5·IQR
        # (reference: numpy se stejným generátorem).
        require_tasks()
        cfg = load_config(make_config())
        counts = entry.phase_7_rules_normal(cfg, np.random.default_rng(cfg.seed),
                                            spst_lib_module(), UnfinishedTasks())
        assert [c.count for c in counts] == reference["rules_counts"].tolist()

    def test_rules_phase_keeps_generator_state(self, entry, make_config, monkeypatch,
                                               capsys) -> None:
        # Fáze 7 vygeneruje výběr vždy, i když úkol chybí: fáze 8 pak dostane generátor
        # ve stejném stavu jako v úplném běhu a výsledky simulace se nemění.
        cfg = load_config(make_config())
        rng_full, rng_skip = np.random.default_rng(cfg.seed), np.random.default_rng(cfg.seed)
        lib = spst_lib_module()
        try:
            entry.phase_7_rules_normal(cfg, rng_full, lib, UnfinishedTasks())
        finally:
            def unfinished(*_args, **_kwargs):
                raise NotImplementedError("Úkol: testovací nedokončená funkce.")

            monkeypatch.setattr("cviceni_02.normal_outside_probability", unfinished)
            monkeypatch.setattr("spst_lib.outliers.sigma_fences", unfinished)
            entry.phase_7_rules_normal(cfg, rng_skip, lib, UnfinishedTasks())
        assert rng_full.random() == rng_skip.random()

    @student_task
    def test_board_ruler_uses_reaction_times(self, entry, make_config, reference,
                                             capsys) -> None:
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board", "board": "ruler"}}))
        main_sample, ruler = entry.phase_1_data(cfg)
        assert main_sample is None and "Upozornění" in capsys.readouterr().out
        times = entry.phase_2_reaction(cfg, ruler, spst_lib_module(), UnfinishedTasks())
        assert times.unit == "s"
        assert_close(times.values, reference["ruler_t"])

    @student_task
    def test_grubbs_alternative_from_config(self, entry, make_config, reference) -> None:
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board"},
                                       "grubbs": {"alternative": "less"}}))
        sample, _ = entry.phase_1_data(cfg)
        steps = entry.phase_4_grubbs(cfg, sample, spst_lib_module(), UnfinishedTasks())
        expected = reference["grubbs_sprint"][ALTERNATIVES.index("less")]
        assert_close((steps[0].statistic, steps[0].critical), expected[:2], RTOL_ROOT)
        assert steps[0].value == float(np.min(reference["x_sprint"]))

    @student_task
    def test_winsorize_proportion_from_config(self, entry, make_config, reference,
                                              capsys) -> None:
        # Podíl winsorize.proportion se čte z konfigurace: 0,1 · 20 = 2 hodnoty na straně.
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board"},
                                       "winsorize": {"proportion": 0.1}}))
        sample, _ = entry.phase_1_data(cfg)
        res = entry.phase_4_winsorize(cfg, sample, spst_lib_module(), UnfinishedTasks())
        assert res.m == 2 and "m = 2" in capsys.readouterr().out
        expected = reference["winsor_sprint"][list(reference["winsor_counts"]).index(2)]
        assert (res.low, res.high) == (expected.min(), expected.max())
        assert_close(res.winsorized_mean, np.mean(expected))

    @student_task
    def test_simulation_threshold_from_config(self, entry, make_config, capsys) -> None:
        # Práh diagnostics.mc_tolerance se čte z konfigurace: s prahem 1e-6 násobku
        # Monte Carlo chyby je podíl zamítnutí pro normální data mimo toleranci.
        require_tasks()
        cfg = load_config(make_config({"simulation": {"distribution": "normal"},
                                       "diagnostics": {"mc_tolerance": 1e-6}}))
        summary = entry.phase_8_simulation(cfg, np.random.default_rng(cfg.seed),
                                           UnfinishedTasks())
        out = capsys.readouterr().out
        assert summary is not None, out
        assert "mimo toleranci" in out

    def test_nonpositive_data_skip_transform(self, entry, make_config, capsys) -> None:
        cfg = load_config(make_config())
        sample = SimpleNamespace(values=np.array([-1.0, 2.0, 3.0]), label="test", unit="")
        assert entry.phase_6_transform(cfg, sample, UnfinishedTasks()) is None
        assert "vyžadují kladná data" in capsys.readouterr().out

    def test_broken_measurement_reports_error(self, entry, make_config, no_plots,
                                              tmp_path: Path, capsys) -> None:
        # Chybný soubor pravítka: fáze 1 ohlásí chybu dat a fáze 2 se přeskočí; ostatní
        # fáze na tom nezávisejí (ve studentské verzi se přeskakují kvůli úkolům).
        own = tmp_path / "own" / "ruler.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,trial,drop_cm\n1,1,abc\n", encoding="utf-8")
        entry.main(make_config())
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "[CHYBA DAT] Soubor ruler.csv" in blocks[1]
        assert "[PRESKOCENO] Fáze 2 nemá data pravítka z fáze 1." in blocks[2]
        assert "Traceback" not in out

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"seed": -1}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] seed" in capsys.readouterr().out
