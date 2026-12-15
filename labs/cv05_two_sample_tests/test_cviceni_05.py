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
    Testy cvičení 5. Knihovna spst_lib se porovnává s hodnotami uloženými
    v test_data/reference_cv05.npz (scipy.stats; F-test nezávisle integrací hustoty F);
    testy nedokončených úkolů jsou označené xfail. Pipeline počítá vždy knihovnou
    spst_lib (záložní výpočet není): testy pipeline, které potřebují studentovy funkce,
    volají nejdřív require_tasks() a ve studentské verzi jsou xfail. Přeskočení přesně
    závislých fází se testuje v řešení s jednou funkcí nahrazenou nedokončenou.
    Vstupní skript, src a spst_lib se načítají až ve fixtures (lab_module), takže
    syntaktická chyba ve vašem souboru shodí jen testy, které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestDescribe, TestIntervals, TestOnesample,
    TestTables, TestTwosample, TestSimulation, TestExtensions (rozšiřující úkoly,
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
PAIRS = ("groups", "small", "jump", "pulse")        # dvojice výběrů v referenci
PAIRED = ("jump", "pulse")                          # párové dvojice
# Vzorce a scipy.stats počítají stejné veličiny jiným pořadím operací; rozdíl je
# zaokrouhlovací chyba (řádově 1e-15 relativně). Tolerance 1e-12 ji pokryje s rezervou.
RTOL = 1e-12
# F-test je v referenci spočítaný integrací hustoty F (scipy.integrate.quad); relativní
# rozdíl proti distribuční funkci scipy.stats.f je nejvýš 4e-15, tolerance 1e-10 ho pokryje.
RTOL_INTEGRATED = 1e-10
# Rozdělení, která zná soubor tables.py ze cvičení 4 (bez rozdělení F).
CV04_DISTRIBUTIONS = ("norm", "t", "chi2")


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
    """Vstupní skript cviceni_05.py."""
    return lab_module("cviceni_05")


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

    Klíče pro každou dvojici výběrů <p> (groups, small, jump, pulse): x_<p>, y_<p>,
    mean_/var_/var0_<x|y>_<p>, student_/welch_<p>_<alt> = [statistic, df, pvalue],
    studentci_/welchci_<p>_<alt> = [low, high], ftest_<p>_<alt> = [F, df1, df2, pvalue],
    perm_<p>_<alt> = [statistic, pvalue], cohen_<p>; u párových dvojic paired_<p>_<alt>,
    pairedci_<p>_<alt>, cohenz_<p>. Dále crit_<t|f>_<alt> tvaru (df, alpha, 2),
    pval_<t|f>_<alt>, stat_<t|f>, alphas, dfs_t, dfs_f, p_df_t, p_df_f, perm_seed,
    perm_resamples, výsledky penguins (jen výsledky, ne data), pairs, paired, source.
    """
    with np.load(LAB / "test_data" / "reference_cv05.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def pair(reference, name: str) -> tuple[np.ndarray, np.ndarray]:
    return reference[f"x_{name}"], reference[f"y_{name}"]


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


def scipy_ttest_ind(x: np.ndarray, y: np.ndarray, equal_var: bool, alternative: str):
    """Hotový dvouvýběrový t-test ze scipy se signaturou úkolu ttest_ind pro testy
    simulace. ``scipy.stats.ttest_ind_from_stats`` dává tytéž výsledky jako
    ``scipy.stats.ttest_ind`` (``TestSimulation.test_scipy_helper``) a je asi desetkrát
    rychlejší; simulace v testech ho volá tisíckrát."""
    return stats.ttest_ind_from_stats(np.mean(x), np.std(x, ddof=1), x.size,
                                      np.mean(y), np.std(y, ddof=1), y.size,
                                      equal_var=equal_var, alternative=alternative)


def without_f(monkeypatch) -> None:
    """Napodobí soubor spst_lib/tables.py celý zkopírovaný ze cvičení 4: rozdělení F
    v DISTRIBUTIONS chybí a distribution("f", …) vyvolá ValueError."""
    tables = spst_lib_module().tables
    original = tables.distribution

    def distribution_cv04(dist, df=None):
        if dist not in CV04_DISTRIBUTIONS:
            raise ValueError(f"Rozdělení musí být jedno z {CV04_DISTRIBUTIONS}, "
                             f"zadáno {dist!r}.")
        return original(dist, df)

    monkeypatch.setattr(tables, "DISTRIBUTIONS", CV04_DISTRIBUTIONS)
    monkeypatch.setattr(tables, "distribution", distribution_cv04)


def require_tasks() -> None:
    """Zavolá všechny úkoly cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    x, y = np.array([1.0, 2.0, 4.0]), np.array([2.0, 2.5, 5.0])
    lib.describe.mean(x)
    lib.describe.var(x, 1)
    lib.intervals.mean_ci(x, 0.95, "two-sided")
    lib.tables.critical_value("f", 0.05, "two-sided", (2, 2))
    lib.tables.p_value("f", 1.0, "two-sided", (2, 2))
    lib.onesample.ttest_1samp(x, 2.0, "two-sided")
    lib.twosample.ttest_ind(x, y, False, "two-sided")
    lib.twosample.ttest_rel(x, y, "two-sided")
    lib.twosample.f_test(x, y, "two-sided")
    lib.twosample.cohen_d(x, y)
    lib.twosample.permutation_test(x, y, np.random.default_rng(0), 5, "two-sided")
    src.simulate_pvalues(np.random.default_rng(0), scipy_ttest_ind, 3, 3, 1.0, 1.0, 2,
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
    (neexistují), grafy do tmp_path/graphs s rozlišením 40 dpi, 100 replikací simulace
    a 199 permutací (rychlost; přesnost simulace a permutačního testu ověřují jiné
    třídy)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"simulation": {"repetitions": 100},
                      "permutation_test": {"n_resamples": 199}, "plotting": {"dpi": 40},
                      "paths": {"jump_own_file": str(tmp_path / "own" / "jump.csv"),
                                "pulse_own_file": str(tmp_path / "own" / "pulse.csv"),
                                "jump_example_file": str(LAB / paths["jump_example_file"]),
                                "pulse_example_file": str(LAB / paths["pulse_example_file"]),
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
        assert (cfg.data.dataset, cfg.data.species, cfg.data.variable) == \
            ("penguins", "Chinstrap", "body_mass_g")
        assert cfg.data.measurement == "jump"
        assert cfg.paired_hypothesis.alternative == "greater"
        assert cfg.measurement_files == (LAB / "data" / "own" / "measurement_jump.csv",
                                         LAB / "data" / "measurement_jump_example.csv")
        assert cfg.mean_test.alternative == cfg.variance_test.alternative == "two-sided"
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv05.npz"
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)
        assert cfg.tables.dfs[1] == (9, 11)

    def test_pulse_measurement(self, make_config) -> None:
        cfg = load_config(make_config({"data": {"measurement": "pulse"}}))
        assert cfg.paired_hypothesis == cfg.paired_test.pulse
        assert cfg.measurement_files[1].name == "measurement_pulse_example.csv"

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"data": {"species": "Emperor"}}, "data.species"),
        ({"data": {"variable": "sex"}}, "data.variable"),
        ({"data": {"measurement": "sprint"}}, "data.measurement"),
        ({"mean_test": {"alpha": 1.5}}, "mean_test.alpha"),
        ({"mean_test": {"alfa": 0.05}}, "mean_test.alfa"),
        ({"variance_test": {"alternative": "left"}}, "variance_test.alternative"),
        ({"permutation_test": {"n_resamples": 0}}, "permutation_test.n_resamples"),
        ({"permutation_test": {"n_resamples": 99.5}}, "permutation_test.n_resamples"),
        ({"paired_test": {"jump": {"alternative": "up"}}}, "paired_test.jump.alternative"),
        ({"tables": {"dfs": []}}, "tables.dfs"),
        ({"tables": {"dfs": [[5, 5], [9]]}}, r"tables.dfs\[1\]"),
        ({"tables": {"dfs": [[5, 0]]}}, r"tables.dfs\[0\]"),
        ({"tables": {"alphas": [0.05, 1.0]}}, r"tables.alphas\[1\]"),
        ({"simulation": {"n2": 1}}, "simulation.n1, simulation.n2"),
        ({"simulation": {"sigma2": 0.0}}, "simulation.sigma2"),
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
        del raw["paired_test"]["pulse"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"paired_test\.pulse"):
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
    """Párové měření, ukázková data a veřejná data (dataio/loader.py)."""

    @pytest.mark.parametrize("kind", ("jump", "pulse"))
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
        for kind, table in zip(("jump", "pulse"), module.make()):
            assert table.to_csv(index=False, lineterminator="\n") == \
                (LAB / "data" / f"measurement_{kind}_example.csv").read_text("utf-8")

    @pytest.mark.parametrize("kind", PAIRED)
    def test_fallback_to_example(self, tmp_path: Path, reference, kind) -> None:
        # Náhradní měření (README, sekce Měření): 8 osob; rozdíl x − y je se švihem −
        # bez švihu, resp. po dřepech − vsedě.
        sample = load_measurement(kind, tmp_path / "missing.csv",
                                  LAB / "data" / f"measurement_{kind}_example.csv")
        x, y = pair(reference, kind)
        np.testing.assert_array_equal(sample.x, x)
        np.testing.assert_array_equal(sample.y, y)
        assert sample.x.size == 8
        assert sample.notice is not None and "Upozornění" in sample.notice

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "jump.csv"
        own.write_text("measurement_id,jump_no_swing_cm,jump_swing_cm\n1,180,190\n"
                       "2,200,214\n", encoding="utf-8")
        sample = load_measurement("jump", own, LAB / "data" / "measurement_jump_example.csv")
        np.testing.assert_array_equal(sample.x, [190.0, 214.0])
        np.testing.assert_array_equal(sample.y, [180.0, 200.0])
        assert sample.notice is None and sample.names == ("se švihem", "bez švihu")

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError):
            read_measurement(LAB / "data" / "measurement_jump_template.csv",
                             ("jump_swing_cm", "jump_no_swing_cm"))

    def test_non_numeric_value_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "pulse.csv"
        own.write_text("measurement_id,pulse_rest_bpm,pulse_after_bpm\n1,72,96\n2,x,100\n",
                       encoding="utf-8")
        with pytest.raises(ValueError, match="řádcích"):
            read_measurement(own, ("pulse_after_bpm", "pulse_rest_bpm"))

    def test_public_loads(self, reference) -> None:
        # Palmer Penguins (verze v requirements.txt): Chinstrap, 34 samců a 34 samic.
        sample = load_public("penguins", "Chinstrap", "body_mass_g")
        assert (sample.x.size, sample.y.size) == tuple(reference["penguins_n"])
        assert sample.unit == "g" and sample.names == ("samci", "samice")
        assert_close([sample.x.mean(), sample.y.mean()], reference["penguins_mean"])

    def test_public_drops_missing_rows(self) -> None:
        # V celých datech chybí pohlaví u 11 tučňáků (z toho 2 bez měření); 333 zbývá.
        sample = load_public("penguins", "all", "flipper_length_mm")
        assert (sample.x.size, sample.y.size) == (168, 165)
        assert sample.notice == ("Vynecháno 11 řádků bez pohlaví nebo bez hodnoty "
                                 "flipper_length_mm.")


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    def test_rejects_unknown_alternative(self, core) -> None:
        with pytest.raises(ValueError):
            core.check_alternative("left")

    @pytest.mark.parametrize("x", ([1.0], [1.0, np.nan], [[1.0, 2.0], [3.0, 4.0]]))
    def test_rejects_invalid_sample(self, core, x) -> None:
        with pytest.raises(ValueError):
            core.as_sample(np.array(x), 2)

    def test_f_result_df_pair(self, core) -> None:
        result = core.FTestResult(2.0, 9.0, 11.0, 0.3)
        assert result.df == (9.0, 11.0) and astuple(result) == (2.0, 9.0, 11.0, 0.3)


class TestDescribe:
    """spst_lib/describe.py (modul ze cvičení 2): průměr a rozptyl."""

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("side", ("x", "y"))
    def test_mean(self, spst_lib, reference, name, side) -> None:
        values = reference[f"{side}_{name}"]
        assert_close(spst_lib.describe.mean(values), reference[f"mean_{side}_{name}"])

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("ddof", (0, 1))
    def test_var(self, spst_lib, reference, name, ddof) -> None:
        key = "var" if ddof == 1 else "var0"
        assert_close(spst_lib.describe.var(reference[f"x_{name}"], ddof),
                     reference[f"{key}_x_{name}"])


class TestIntervals:
    """spst_lib/intervals.py (modul ze cvičení 3): interval pro střední hodnotu."""

    @student_task
    @pytest.mark.parametrize("name", PAIRED)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_mean_ci_of_differences(self, spst_lib, reference, name, alternative) -> None:
        # Interval pro μ_d z rozdílů je interval párového t-testu (scipy ttest_rel).
        x, y = pair(reference, name)
        ci = spst_lib.intervals.mean_ci(x - y, 0.95, alternative)
        assert_close(ci, reference[f"pairedci_{name}_{alternative}"])


class TestOnesample:
    """spst_lib/onesample.py (modul ze cvičení 4): jednovýběrový t-test."""

    @student_task
    @pytest.mark.parametrize("name", PAIRED)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_ttest_of_differences(self, spst_lib, reference, name, alternative) -> None:
        x, y = pair(reference, name)
        result = spst_lib.onesample.ttest_1samp(x - y, 0.0, alternative)
        assert_close(result, reference[f"paired_{name}_{alternative}"])

    def test_rejects_constant_sample(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.onesample.ttest_1samp(np.full(5, 2.0), 1.0)


class TestTables:
    """spst_lib/tables.py: kritické hodnoty a p-hodnoty rozdělení t a F (funkce ze
    cvičení 4), rozdělení F a tabulka kritických hodnot."""

    @staticmethod
    def dfs(reference, dist: str) -> list:
        if dist == "t":
            return [float(df) for df in reference["dfs_t"]]
        return [tuple(float(d) for d in df) for df in reference["dfs_f"]]

    @student_task
    @pytest.mark.parametrize("dist", ("t", "f"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_critical_value(self, spst_lib, reference, dist, alternative) -> None:
        for i, df in enumerate(self.dfs(reference, dist)):
            for j, alpha in enumerate(reference["alphas"]):
                region = spst_lib.tables.critical_value(dist, float(alpha), alternative, df)
                assert_close(region, reference[f"crit_{dist}_{alternative}"][i, j])

    @student_task
    def test_printed_table_values(self, spst_lib) -> None:
        # Hodnoty ze statistických tabulek (3 desetinná místa): F_0,975(9, 11) = 3,588,
        # F_0,025(9, 11) = 0,256 = 1/F_0,975(11, 9) = 1/3,912, F_0,95(5, 5) = 5,050.
        tables = spst_lib.tables
        region = tables.critical_value("f", 0.05, "two-sided", (9, 11))
        assert (region.low, region.high) == pytest.approx((0.256, 3.588), abs=5e-4)
        upper = tables.critical_value("f", 0.05, "two-sided", (11, 9)).high
        assert region.low == pytest.approx(1 / upper, rel=1e-12)
        assert tables.critical_value("f", 0.05, "greater", (5, 5)).high == \
            pytest.approx(5.050, abs=5e-4)

    @student_task
    @pytest.mark.parametrize("dist", ("t", "f"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_p_value(self, spst_lib, reference, dist, alternative) -> None:
        df = float(reference["p_df_t"]) if dist == "t" else tuple(reference["p_df_f"])
        values = [spst_lib.tables.p_value(dist, float(s), alternative, df)
                  for s in reference[f"stat_{dist}"]]
        assert_close(values, reference[f"pval_{dist}_{alternative}"])

    @student_task
    def test_critical_table_f(self, spst_lib, reference) -> None:
        alphas, dfs = reference["alphas"], self.dfs(reference, "f")
        table = spst_lib.tables.critical_table("f", alphas, dfs, "two-sided")
        assert table.shape == (len(dfs), len(alphas), 2)
        assert_close(table.ravel(), reference["crit_f_two-sided"].ravel())
        text = spst_lib.tables.format_critical_table(table, "f", alphas, dfs, "two-sided")
        assert "9, 11" in text and "0.256; 3.588" in text

    def test_f_distribution(self, spst_lib) -> None:
        # Rozšíření tables o rozdělení F (předvyplněné): df je dvojice (df1, df2).
        tables = spst_lib.tables
        assert "f" in tables.DISTRIBUTIONS
        assert tables.quantile("f", 0.975, (9, 11)) == pytest.approx(stats.f.ppf(0.975, 9, 11),
                                                                     rel=1e-14)
        for df in (None, 5, (5,), (5, 0), (5, 5, 5)):
            with pytest.raises(ValueError):
                tables.distribution("f", df)
        with pytest.raises(ValueError):
            tables.distribution("t", (5, 5))             # dvojice jen u rozdělení F

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.tables.critical_value("t", 0.05, "two-sided", None)     # chybí df
        with pytest.raises(ValueError):
            spst_lib.tables.critical_value("norm", 1.2)
        with pytest.raises(ValueError):
            spst_lib.tables.p_value("f", 1.0, "left", (5, 5))


class TestTwosample:
    """spst_lib/twosample.py: Studentův a Welchův t-test, párový t-test, F-test,
    Cohenovo d a permutační test."""

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    @pytest.mark.parametrize("equal_var, label", [(True, "student"), (False, "welch")])
    def test_ttest_ind(self, spst_lib, reference, name, alternative, equal_var,
                       label) -> None:
        x, y = pair(reference, name)
        result = spst_lib.twosample.ttest_ind(x, y, equal_var, alternative)
        assert_close(result, reference[f"{label}_{name}_{alternative}"])

    @student_task
    def test_ttest_ind_default_is_student(self, spst_lib, reference) -> None:
        x, y = pair(reference, "groups")
        assert_close(spst_lib.twosample.ttest_ind(x, y), reference["student_groups_two-sided"])

    @student_task
    @pytest.mark.parametrize("name", PAIRED)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_ttest_rel(self, spst_lib, reference, name, alternative) -> None:
        x, y = pair(reference, name)
        result = spst_lib.twosample.ttest_rel(x, y, alternative)
        assert_close(result, reference[f"paired_{name}_{alternative}"])

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_f_test(self, spst_lib, reference, name, alternative) -> None:
        x, y = pair(reference, name)
        result = spst_lib.twosample.f_test(x, y, alternative)
        assert_close(result, reference[f"ftest_{name}_{alternative}"], RTOL_INTEGRATED)

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    def test_cohen_d(self, spst_lib, reference, name) -> None:
        x, y = pair(reference, name)
        assert_close(spst_lib.twosample.cohen_d(x, y), reference[f"cohen_{name}"])
        if name in PAIRED:
            assert_close(spst_lib.twosample.cohen_d(x, y, paired=True),
                         reference[f"cohenz_{name}"])

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_permutation_test(self, spst_lib, reference, name, alternative) -> None:
        # Se stejným seedem a postupem (rng.permutation spojeného výběru v každé
        # replikaci) vyjde stejné rozdělení permutací jako ve scipy.stats.permutation_test,
        # p-hodnota tedy přesně (shody statistik ošetřuje tolerance γ jako ve scipy).
        x, y = pair(reference, name)
        n_resamples = int(reference["perm_resamples"])
        result = spst_lib.twosample.permutation_test(
            x, y, np.random.default_rng(int(reference["perm_seed"])), n_resamples,
            alternative)
        assert_close([result.statistic, result.pvalue], reference[f"perm_{name}_{alternative}"])
        assert result.null_distribution.shape == (n_resamples,)
        assert result.pvalue >= 1 / (n_resamples + 1)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        twosample = spst_lib.twosample
        with pytest.raises(ValueError):
            twosample.ttest_rel(np.arange(4.0), np.arange(5.0))     # páry různé délky
        with pytest.raises(ValueError):
            twosample.ttest_ind(np.full(3, 1.0), np.full(4, 2.0))   # oba výběry konstantní
        with pytest.raises(ValueError):
            twosample.f_test(np.arange(4.0), np.full(4, 2.0))       # s2² = 0
        with pytest.raises(ValueError):
            twosample.permutation_test(np.arange(4.0), np.arange(4.0),
                                       np.random.default_rng(0), 0)

    def test_f_test_requires_f_in_tables(self, spst_lib, monkeypatch) -> None:
        # Soubor tables.py celý ze cvičení 4: F-test vyvolá úkol s pokynem, jak tables.py
        # opravit (předvyplněná kontrola, platí i ve studentské verzi).
        without_f(monkeypatch)
        with pytest.raises(NotImplementedError, match="pochází ze cvičení 4"):
            spst_lib.twosample.f_test(np.arange(4.0), np.array([1.0, 3.0, 2.0, 6.0]))


class TestSimulation:
    """src/level_simulation.py: hladina Studentova a Welchova testu při platné H0."""

    @student_task
    def test_levels(self, src) -> None:
        # Platí-li H0 a mají-li výběry stejné rozptyly, drží oba testy hladinu
        # (Welch přibližně). Při n1 = 20, σ1 = 1, n2 = 10, σ2 = 3 je skutečná hladina
        # Studentova testu kolem 0,15 (menší výběr má větší rozptyl), Welchova 0,05.
        # Monte Carlo chyba podílu α = 0,05 při N = 600 replikacích je
        # √(0,05 · 0,95/600) = 0,0089, podílu 0,15 je 0,0146; tolerance 4 chyby
        # (správná implementace ji v jednom porovnání překročí s pravděpodobností
        # řádu 1e-4). Seed je pevný.
        repetitions, alpha = 600, 0.05
        rng = np.random.default_rng(20261215)
        equal = src.simulate_pvalues(rng, scipy_ttest_ind, 10, 10, 1.0, 1.0, repetitions,
                                     "two-sided")
        assert equal.shape == (repetitions, 2)
        assert np.all((equal >= 0.0) & (equal <= 1.0))
        bound = 4 * src.mc_standard_error(alpha, repetitions)
        for column in (0, 1):
            assert abs(src.rejection_rate(equal[:, column], alpha) - alpha) <= bound
        unequal = src.simulate_pvalues(rng, scipy_ttest_ind, 20, 10, 1.0, 3.0, repetitions,
                                       "two-sided")
        assert abs(src.rejection_rate(unequal[:, 1], alpha) - alpha) <= bound
        assert src.rejection_rate(unequal[:, 0], alpha) > alpha + 4 * src.mc_standard_error(
            0.15, repetitions)

    def test_scipy_helper(self) -> None:
        # Pomocný test scipy_ttest_ind (ze souhrnů) se shoduje s scipy.stats.ttest_ind.
        rng = np.random.default_rng(7)
        for n1, n2, sigma2 in ((10, 10, 1.0), (20, 10, 3.0), (5, 4, 0.5)):
            x, y = rng.normal(0.0, 1.0, n1), rng.normal(0.3, sigma2, n2)
            for equal_var in (True, False):
                for alternative in ("two-sided", "less", "greater"):
                    fast = scipy_ttest_ind(x, y, equal_var, alternative)
                    full = stats.ttest_ind(x, y, equal_var=equal_var, alternative=alternative)
                    assert fast.statistic == pytest.approx(full.statistic, rel=1e-12)
                    assert fast.pvalue == pytest.approx(full.pvalue, rel=1e-12)

    @student_task
    def test_same_samples_for_both_tests(self, src) -> None:
        # Oba sloupce pocházejí z téže dvojice výběrů: při n1 = n2 mají oba testy stejnou
        # statistiku t a Welchovy df jsou nejvýš n1 + n2 − 2, proto je Welchova p-hodnota
        # v každém řádku aspoň Studentova. U různých dvojic výběrů by to neplatilo.
        pvalues = src.simulate_pvalues(np.random.default_rng(5), scipy_ttest_ind, 8, 8,
                                       1.0, 2.0, 200, "two-sided")
        assert np.all(pvalues[:, 1] >= pvalues[:, 0] * (1 - 1e-12))

    @student_task
    def test_uses_injected_generator(self, src) -> None:
        first = src.simulate_pvalues(np.random.default_rng(3), scipy_ttest_ind, 5, 4, 1.0,
                                     2.0, 30, "less")
        second = src.simulate_pvalues(np.random.default_rng(3), scipy_ttest_ind, 5, 4, 1.0,
                                      2.0, 30, "less")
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
    @pytest.mark.parametrize("name", PAIRS)
    def test_hedges_g(self, extensions, reference, name) -> None:
        # Reference: uložené Hedgesovo g (test_data/make_reference.py, z Cohenova d
        # ze statistiky scipy.stats.ttest_ind).
        x, y = pair(reference, name)
        assert extensions.hedges_g(x, y) == pytest.approx(float(reference[f"hedges_{name}"]),
                                                          rel=RTOL)

    @extension_task
    @pytest.mark.parametrize("name", PAIRS)
    def test_var_ratio_ci(self, extensions, reference, name) -> None:
        # Reference: uložený interval (test_data/make_reference.py, kvantily
        # scipy.stats.f.ppf); interval obsahuje výběrový poměr s1²/s2².
        x, y = pair(reference, name)
        ci = extensions.var_ratio_ci(x, y, 0.95)
        assert_close([ci.low, ci.high], reference[f"varratioci_{name}"])
        assert ci.low < float(reference[f"ftest_{name}_two-sided"][0]) < ci.high

    @extension_task
    @pytest.mark.parametrize("name", PAIRED)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_paired_permutation(self, extensions, reference, name, alternative) -> None:
        # Reference: přesný test scipy (všech 2^8 = 256 kombinací znamének). Náhodných
        # permutací je N = 4000; odchylka p-hodnoty od přesné má Monte Carlo chybu
        # nejvýš 2·√(p(1 − p)/N) (oboustranně dvojnásobek), k tomu 1/(N + 1) za
        # započtení pozorovaného výběru. Tolerance 4 chyby, seed je pevný.
        x, y = pair(reference, name)
        n_resamples = 4000
        exact = stats.permutation_test((x, y), lambda a, b, axis: np.mean(a - b, axis=axis),
                                       permutation_type="samples", vectorized=True,
                                       n_resamples=np.inf, alternative=alternative)
        statistic, pvalue = extensions.paired_permutation_test(
            x, y, np.random.default_rng(20261215), n_resamples, alternative)
        assert statistic == pytest.approx(float(np.mean(x - y)), rel=RTOL)
        p = float(exact.pvalue)
        tolerance = 4 * 2 * math.sqrt(max(p * (1 - p), 1 / n_resamples) / n_resamples)
        assert abs(pvalue - p) <= tolerance + 1 / (n_resamples + 1)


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
        (1.0, 1.0 + 1e-8), (1.0219782357e-06, 2.0439564714e-06), (-2.0, 2.0),
    ])
    def test_difference_matches_isclose(self, a, b) -> None:
        # Po složkách: difference(a, b, atol) <= rtol právě tehdy, když math.isclose.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        assert (difference(a, b, atol) <= rtol) == math.isclose(a, b, rel_tol=rtol, abs_tol=atol)

    def test_small_pvalue_difference_detected(self, reference) -> None:
        # p-hodnoty Studentova testu hmotnosti tučňáků jsou řádu 1e-6: jednostranná
        # a oboustranná se liší dvakrát, chybná p-hodnota se tedy odhalí.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        one = float(reference["student_penguins_greater"][2])
        two = float(reference["student_penguins_two-sided"][2])
        assert difference(two, one, atol) == pytest.approx(0.5, rel=1e-6)
        case = CheckCase("twosample.ttest_ind", "scipy.stats.ttest_ind",
                         lambda: two, lambda: one)
        assert check_library([case], rtol, atol)[0].status == "rozdíl"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené; rozdělení F
        v tables je k dispozici, pokud není zadané require_f_distribution."""
        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"describe": ("mean", "var"), "intervals": ("mean_ci",),
                   "tables": ("critical_value", "p_value"), "onesample": ("ttest_1samp",),
                   "twosample": ("ttest_ind", "ttest_rel", "f_test", "cohen_d",
                                 "permutation_test")}
        lib = SimpleNamespace(**{
            module: SimpleNamespace(**{name: functions.get(name, unfinished) for name in names})
            for module, names in modules.items()})
        lib.twosample.require_f_distribution = functions.get("require_f_distribution",
                                                             lambda: None)
        return lib

    ORDER = ["describe.mean", "describe.var", "intervals.mean_ci", "tables.critical_value",
             "tables.p_value", "onesample.ttest_1samp", "twosample.ttest_ind",
             "twosample.ttest_rel", "twosample.f_test", "twosample.cohen_d",
             "twosample.permutation_test"]

    def test_unfinished_and_faulty_reported(self, reference) -> None:
        def faulty(*_args):
            raise TypeError("chybný typ")

        results = check_library(library_cases(self.fake_lib(mean=faulty), reference),
                                1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        assert list(status) == self.ORDER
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

    def test_tables_without_f_reported(self, reference, spst_lib) -> None:
        # tables.py ze cvičení 4: porovnání s rozdělením F hlásí „není hotová“ s pokynem.
        def no_f():
            raise NotImplementedError(spst_lib.twosample.TABLES_WITHOUT_F)

        lib = self.fake_lib(require_f_distribution=no_f,
                            critical_value=lambda *args: (-math.inf, math.inf),
                            p_value=lambda *args: 0.5)
        results = {r.function: r for r in check_library(library_cases(lib, reference),
                                                        1e-9, 1e-12)}
        for function in ("tables.critical_value", "tables.p_value", "twosample.f_test"):
            assert results[function].status == "není hotová"
            assert "pochází ze cvičení 4" in results[function].message

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert {r.status for r in results} == {"shoda"}, results
        assert [r.function for r in results] == self.ORDER
        sources = {r.function: r.reference for r in results}
        assert sources["twosample.ttest_ind"] == "scipy.stats.ttest_ind"
        assert sources["twosample.permutation_test"].startswith("scipy.stats.permutation_test")
        assert sources["twosample.f_test"].startswith("uloženým číslům")


class TestPipeline:
    """Vstupní skript cviceni_05.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    @pytest.mark.parametrize("measurement", ("jump", "pulse"))
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys, measurement) -> None:
        require_tasks()
        entry.main(make_config({"data": {"measurement": measurement}}))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == 11                   # fáze 8: všech 11 funkcí
        for name in ("groups_Chinstrap_body_mass_g", f"paired_{measurement}", "ftest",
                     "permutation"):
            assert (tmp_path / "graphs" / f"{name}.png").is_file(), name

    def test_unfinished_run_has_no_traceback(self, entry, make_config, capsys) -> None:
        # Platí pro řešení i studentskou verzi: žádný traceback ani chyba implementace,
        # nedokončené úkoly jen hláškou „Úkol: …“, fáze 8 proběhne vždy.
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        for line in out.splitlines():
            if line.startswith("[NENI HOTOVO]"):
                assert line.startswith("[NENI HOTOVO] Úkol: ")
        assert "Tolerance: relativně" in phase_blocks(out)[8]

    @student_task
    @pytest.mark.parametrize("target, label, skipped, line_only", [
        ("spst_lib.twosample.f_test", "twosample.f_test", {3}, set()),
        ("spst_lib.twosample.ttest_ind", "twosample.ttest_ind", {4, 6, 7}, set()),
        ("spst_lib.twosample.ttest_rel", "twosample.ttest_rel", {6}, set()),
        ("spst_lib.twosample.cohen_d", "twosample.cohen_d", set(), {4, 6}),
        ("spst_lib.twosample.permutation_test", "twosample.permutation_test", {5}, set()),
        ("spst_lib.intervals.mean_ci", "intervals.mean_ci", {6}, set()),
        ("spst_lib.onesample.ttest_1samp", "onesample.ttest_1samp", {6}, set()),
        ("spst_lib.tables.critical_value", "tables.critical_value", {2, 3, 4, 6}, set()),
        ("spst_lib.tables.p_value", "tables.p_value", {3, 4, 6, 7}, set()),
        ("cviceni_05.simulate_pvalues", None, {7}, set()),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, monkeypatch, capsys,
                                               target, label, skipped, line_only) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají, ostatní fáze doběhnou a fáze 8 ji vypíše jako nedokončenou. Nedokončené
        # cohen_d vynechá jen řádek míry účinku (line_only); t-testy se vypíšou.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        monkeypatch.setattr(target, unfinished)
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        assert out.count("[NENI HOTOVO] Úkol: testovací nedokončená funkce.") == 1
        blocks = phase_blocks(out)
        assert {phase for phase, text in blocks.items() if "[PRESKOCENO]" in text} \
            == skipped | line_only
        for phase in skipped:
            assert f"[PRESKOCENO] Fáze {phase}: výpočet nepokračuje" in blocks[phase]
        for phase in line_only:
            assert f"[PRESKOCENO] Fáze {phase}: míra účinku" in blocks[phase]
            assert "t-test: t = " in blocks[phase] and "míra účinku:" not in blocks[phase]
        library = [line for line in blocks[8].splitlines() if " není hotová" in line]
        if label:
            assert f"{label:<28} není hotová: testovací nedokončená funkce." in library
        else:
            assert library == []

    @student_task
    def test_tables_from_cv04_skips_only_f_phases(self, entry, make_config, monkeypatch,
                                                  capsys) -> None:
        # Soubor tables.py celý zkopírovaný ze cvičení 4 (bez rozdělení F): pipeline vypíše
        # úkol s pokynem jednou, přeskočí fáze 2 a 3 (rozdělení F) a ostatní fáze
        # doběhnou; kontrola knihovny ohlásí funkce s rozdělením F jako nedokončené.
        require_tasks()
        without_f(monkeypatch)
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        assert out.count("[NENI HOTOVO] Úkol: Soubor spst_lib/tables.py pochází ze "
                         "cvičení 4") == 1
        blocks = phase_blocks(out)
        assert {phase for phase, text in blocks.items() if "[PRESKOCENO]" in text} == {2, 3}
        library = [line.split()[0] for line in blocks[8].splitlines() if " není hotová" in line]
        assert library == ["tables.critical_value", "tables.p_value", "twosample.f_test"]

    @student_task
    def test_public_results(self, entry, make_config, reference, capsys) -> None:
        require_tasks()
        cfg = load_config(make_config())
        groups, _ = entry.phase_1_data(cfg)
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        report = entry.phase_3_variance_test(cfg, groups, lib, tasks)
        assert_close(report.result, reference["ftest_penguins_two-sided"], RTOL_INTEGRATED)
        assert report.levene_pvalue == pytest.approx(float(reference["penguins_levene"]),
                                                     rel=RTOL)
        report = entry.phase_4_mean_test(cfg, groups, lib, tasks)
        assert_close(report.student.result, reference["student_penguins_two-sided"])
        assert_close(report.welch.result, reference["welch_penguins_two-sided"])
        assert_close(report.student.interval, reference["studentci_penguins_two-sided"])
        assert_close(report.welch.interval, reference["welchci_penguins_two-sided"])
        assert report.effect_size == pytest.approx(float(reference["cohen_penguins"]), rel=RTOL)
        out = capsys.readouterr().out
        assert "H1: mu1 ≠ mu2" in out and "míra účinku: Cohenovo d = " in out

    @student_task
    def test_permutation_phase_uses_config(self, entry, make_config, reference) -> None:
        # Fáze 5 bere alternativu a počet permutací z konfigurace a generátor zvenku.
        require_tasks()
        cfg = load_config(make_config({"permutation_test": {"alternative": "greater"}}))
        groups, _ = entry.phase_1_data(cfg)
        result = entry.phase_5_permutation(
            cfg, groups, np.random.default_rng(int(reference["perm_seed"])),
            spst_lib_module(), UnfinishedTasks())
        assert_close([result.statistic, result.pvalue], reference["perm_penguins_greater"])

    @student_task
    @pytest.mark.parametrize("measurement", PAIRED)
    def test_paired_uses_example_with_notice(self, entry, make_config, reference, capsys,
                                             measurement) -> None:
        require_tasks()
        cfg = load_config(make_config({"data": {"measurement": measurement}}))
        _, pairs = entry.phase_1_data(cfg)
        assert "Upozornění" in capsys.readouterr().out
        report = entry.phase_6_paired_test(cfg, pairs, spst_lib_module(), UnfinishedTasks())
        assert_close(report.paired.result, reference[f"paired_{measurement}_greater"])
        assert_close(report.paired.interval, reference[f"pairedci_{measurement}_greater"])
        assert_close(report.unpaired, reference[f"student_{measurement}_greater"])
        assert report.effect_size == pytest.approx(float(reference[f"cohenz_{measurement}"]),
                                                   rel=RTOL)

    @student_task
    def test_simulation_threshold_from_config(self, entry, make_config, capsys) -> None:
        # Práh diagnostics.mc_tolerance se čte z konfigurace: s prahem 1e-6 násobku
        # Monte Carlo chyby jsou oba podíly mimo toleranci.
        require_tasks()
        cfg = load_config(make_config({"diagnostics": {"mc_tolerance": 1e-6}}))
        summary = entry.phase_7_simulation(cfg, np.random.default_rng(cfg.seed),
                                           spst_lib_module(), UnfinishedTasks())
        out = capsys.readouterr().out
        assert summary is not None, out
        assert out.count("mimo toleranci") == 2

    def test_broken_measurement_reports_error(self, entry, make_config, tmp_path: Path,
                                              capsys) -> None:
        # Chybný soubor skoku: fáze 1 ohlásí chybu dat a fáze 6 se přeskočí; ostatní fáze
        # na tom nezávisejí (ve studentské verzi se přeskakují kvůli úkolům, ne kvůli datům).
        own = tmp_path / "own" / "jump.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,jump_no_swing_cm,jump_swing_cm\n1,180,abc\n",
                       encoding="utf-8")
        entry.main(make_config())
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "[CHYBA DAT] Soubor jump.csv" in blocks[1]
        assert blocks[6].count("[PRESKOCENO]") == 1
        assert "[PRESKOCENO] Fáze 6 nemá párová data z fáze 1." in blocks[6]
        assert "Traceback" not in out

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"seed": -1}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] seed" in capsys.readouterr().out
