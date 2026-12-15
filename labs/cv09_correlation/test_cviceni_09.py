# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 18:40:00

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
    Testy cvičení 9. Knihovna spst_lib se porovnává s hodnotami uloženými
    v test_data/reference_cv09.npz (scipy.stats; test korelace nezávisle ze sklonu
    regresní přímky, parciální korelace z reziduí); testy nedokončených úkolů jsou
    označené xfail. Pipeline počítá vždy knihovnou spst_lib (záložní výpočet není): testy
    pipeline, které potřebují studentovy funkce, volají nejdřív require_tasks() a ve
    studentské verzi jsou xfail. Přeskočení přesně závislých fází se testuje v řešení
    s jednou funkcí nahrazenou nedokončenou. Vstupní skript, src a spst_lib se načítají až
    ve fixtures (lab_module), takže syntaktická chyba ve vašem souboru shodí jen testy,
    které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestDescribe, TestTables, TestNonparametric,
    TestCorrelation, TestAnalysis, TestInfluence, TestRegressionToMean, TestExtensions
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
from scipy import stats

from dataio import load_anscombe, load_config, load_measurement, load_public, read_measurement
from utils import UnfinishedTasks, check_library, library_cases
from utils.library_check import ORDER, CheckCase, difference

LAB = Path(__file__).resolve().parent
student_task = pytest.mark.xfail(raises=NotImplementedError, strict=False,
                                 reason="Studentský úkol zatím není doplněn.")
# Rozšiřující úkoly jsou nepovinné. Nedoplněný úkol skončí xfailed jako povinný úkol
# a výsledek testů neovlivní; doplněný, ale chybný úkol skončí FAILED, protože pokus
# o řešení má dostat stejnou zpětnou vazbu jako povinný úkol.
extension_task = pytest.mark.xfail(raises=NotImplementedError, strict=False,
                                   reason="Rozšiřující úkol (nepovinný) zatím není doplněn.")
ALTERNATIVES = ("two-sided", "less", "greater")
PAIRS = ("linear", "ties", "small", "sprint", "span")    # dvojice výběrů v referenci
MEASUREMENTS = ("sprint", "span")
# Vzorce a scipy.stats počítají stejné veličiny jiným pořadím operací (p-hodnota
# pearsonr z rozdělení beta, zde z rozdělení t); rozdíl je zaokrouhlovací chyba, nejvýš
# řádu 1e-14 relativně. Tolerance 1e-12 ji pokryje s rezervou.
RTOL = 1e-12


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
    """Vstupní skript cviceni_09.py."""
    return lab_module("cviceni_09")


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

    Klíče pro každou dvojici výběrů <p> (linear, ties, small, sprint, span): x_<p>, y_<p>,
    mean_/var_/var0_/rank_<x|y>_<p>, pearson_/spearman_<p>_<alt> = [statistic, pvalue],
    fisher_<p>_<alt> = [low, high], ttest_<p>_<alt> = [t, df, pvalue],
    fisherz_<p>_<alt>_<k> = [z, pvalue] pro rho0[k], kendall_<p>, spearformula_<p>. Dále
    crit_t_<alt> tvaru (df, alpha, 2), pval_t_<alt>, stat_t, alphas, dfs_t, p_df_t,
    confidence, výsledky penguins_* (jen výsledky, ne data), anscombe_<sada> = [x̄, ȳ, s_x²,
    s_y², r], anscombe_loo_<sada>, pairs, no_ties, source.
    """
    with np.load(LAB / "test_data" / "reference_cv09.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def pair(reference, name: str) -> tuple[np.ndarray, np.ndarray]:
    return reference[f"x_{name}"], reference[f"y_{name}"]


def assert_close(actual, expected: np.ndarray, rtol: float = RTOL) -> None:
    """Shoda výsledku (dataclass nebo číslo) s referencí: konečné hodnoty relativně
    |a − b| ≤ rtol · max(1, |b|), nekonečné meze a nan přesně."""
    values = np.asarray(astuple(actual) if hasattr(actual, "__dataclass_fields__")
                        else actual, dtype=float)
    expected = np.asarray(expected, dtype=float)
    assert values.shape == expected.shape
    finite = np.isfinite(expected)
    np.testing.assert_array_equal(values[~finite], expected[~finite])
    assert np.all(np.abs(values[finite] - expected[finite])
                  <= rtol * np.maximum(1.0, np.abs(expected[finite]))), (values, expected)


def scipy_pearsonr(x: np.ndarray, y: np.ndarray):
    """Hotový Pearsonův koeficient ze scipy pro testy funkcí s dependency injection.
    Konstantní výběr odmítne ValueError jako spst_lib.correlation.pearsonr (scipy by jen
    varoval a vrátil nan)."""
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        raise ValueError("Korelační koeficient konstantního výběru není definován.")
    return stats.pearsonr(x, y)


def require_tasks() -> None:
    """Zavolá všechny úkoly cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    x, y = np.array([1.0, 2.0, 4.0, 5.0]), np.array([2.0, 2.5, 5.0, 4.0])
    lib.describe.mean(x)
    lib.describe.var(x, 1)
    lib.tables.critical_value("t", 0.05, "two-sided", 3)
    lib.tables.p_value("t", 1.0, "two-sided", 3)
    lib.nonparametric.rankdata(x)
    lib.correlation.correlation_test(0.5, 10, "two-sided")
    lib.correlation.pearsonr(x, y)
    lib.correlation.spearmanr(x, y)
    lib.correlation.fisher_ci(0.5, 10)
    src.partial_correlation(0.5, 0.2, 0.3)
    src.leave_one_out(x, y, scipy_pearsonr)
    src.simulate_retest(np.random.default_rng(0), 5, 0.0, 1.0, 1.0)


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
    (neexistují), grafy do tmp_path/graphs s rozlišením 40 dpi (rychlost)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"plotting": {"dpi": 40},
                      "paths": {"sprint_own_file": str(tmp_path / "own" / "sprint.csv"),
                                "span_own_file": str(tmp_path / "own" / "span.csv"),
                                "sprint_example_file": str(LAB / paths["sprint_example_file"]),
                                "span_example_file": str(LAB / paths["span_example_file"]),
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
        assert (cfg.data.source, cfg.data.dataset, cfg.data.species) == \
            ("public", "penguins", "all")
        assert (cfg.data.x_variable, cfg.data.y_variable, cfg.data.control_variable) == \
            ("bill_length_mm", "bill_depth_mm", "body_mass_g")
        assert cfg.hypothesis.alternative == "two-sided"
        assert cfg.data.measurement == "sprint"
        assert cfg.measurement_files == (LAB / "data" / "own" / "measurement_sprint.csv",
                                         LAB / "data" / "measurement_sprint_example.csv")
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv09.npz"
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)

    @pytest.mark.parametrize("measurement, alternative", [("sprint", "less"),
                                                          ("span", "greater")])
    def test_board_hypothesis(self, make_config, measurement, alternative) -> None:
        # Přepnutí zdroje mění směr alternativy podle měření, ne potichu.
        cfg = load_config(make_config({"data": {"source": "board",
                                                 "measurement": measurement}}))
        assert cfg.hypothesis.alternative == alternative
        assert cfg.measurement_files[1].name == f"measurement_{measurement}_example.csv"

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"data": {"source": "tabule"}}, "data.source"),
        ({"data": {"species": "Emperor"}}, "data.species"),
        ({"data": {"x_variable": "sex"}}, "data.x_variable"),
        ({"data": {"control_variable": "bill_depth_mm"}}, "data.x_variable, data.y_variable"),
        ({"data": {"measurement": "jump"}}, "data.measurement"),
        ({"correlation_test": {"alpha": 1.5}}, "correlation_test.alpha"),
        ({"correlation_test": {"alfa": 0.05}}, "correlation_test.alfa"),
        ({"correlation_test": {"public": {"alternative": "left"}}},
         "correlation_test.public.alternative"),
        ({"correlation_test": {"board": {"span": {"alternative": "up"}}}},
         "correlation_test.board.span.alternative"),
        ({"regression_to_mean": {"n": 10}}, "regression_to_mean.n"),
        ({"regression_to_mean": {"n": 100.5}}, "regression_to_mean.n"),
        ({"regression_to_mean": {"sd_error": 0.0}}, "regression_to_mean.sd_error"),
        ({"regression_to_mean": {"top_fraction": 0.6}}, "regression_to_mean.top_fraction"),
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
        del raw["correlation_test"]["board"]["span"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"correlation_test\.board\.span"):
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
    """Měření, ukázková data, veřejná data a Anscombeho kvarteto (dataio/loader.py)."""

    @pytest.mark.parametrize("kind", MEASUREMENTS)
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
        for kind, table in zip(MEASUREMENTS, module.make()):
            assert table.to_csv(index=False, lineterminator="\n") == \
                (LAB / "data" / f"measurement_{kind}_example.csv").read_text("utf-8")

    @pytest.mark.parametrize("kind, size", [("sprint", 15), ("span", 10)])
    def test_fallback_to_example(self, tmp_path: Path, reference, kind, size) -> None:
        # Měření (README, sekce Měření): skok a sprint 15 osob, výška a rozpětí 10 osob.
        sample = load_measurement(kind, tmp_path / "missing.csv",
                                  LAB / "data" / f"measurement_{kind}_example.csv")
        x, y = pair(reference, kind)
        np.testing.assert_array_equal(sample.x, x)
        np.testing.assert_array_equal(sample.y, y)
        assert sample.x.size == size
        assert sample.notice is not None and "Upozornění" in sample.notice

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "span.csv"
        own.write_text("measurement_id,height_cm,arm_span_cm\n1,180,182\n2,170,168\n"
                       "3,165,166\n", encoding="utf-8")
        sample = load_measurement("span", own, LAB / "data" / "measurement_span_example.csv")
        np.testing.assert_array_equal(sample.x, [180.0, 170.0, 165.0])
        np.testing.assert_array_equal(sample.y, [182.0, 168.0, 166.0])
        assert sample.notice is None and sample.names == ("výška", "rozpětí paží")

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError):
            read_measurement(LAB / "data" / "measurement_sprint_template.csv",
                             ("jump_cm", "sprint_s"))

    def test_non_numeric_value_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "sprint.csv"
        own.write_text("measurement_id,jump_cm,sprint_s\n1,200,4.9\n2,210,x\n3,190,5.1\n",
                       encoding="utf-8")
        with pytest.raises(ValueError, match="řádcích"):
            read_measurement(own, ("jump_cm", "sprint_s"))

    def test_public_loads(self, reference) -> None:
        # Palmer Penguins (verze v requirements.txt): 342 tučňáků s oběma rozměry zobáku
        # a hmotností; dva řádky bez měření se vynechají.
        sample = load_public("penguins", "all", "bill_length_mm", "bill_depth_mm",
                             "body_mass_g")
        assert sample.x.size == int(reference["penguins_n"])
        assert sample.units == ("mm", "mm") and sample.control_name == "body_mass_g"
        assert sorted(set(sample.groups.tolist())) == reference["penguins_species"].tolist()
        assert sample.notice == ("Vynechané řádky bez hodnoty bill_length_mm, bill_depth_mm, "
                                 "body_mass_g: 2.")

    def test_public_one_species(self, reference) -> None:
        sample = load_public("penguins", "Chinstrap", "bill_length_mm", "bill_depth_mm",
                             "body_mass_g")
        assert sample.x.size == int(reference["penguins_groups"][1, 0])
        assert set(sample.groups.tolist()) == {"Chinstrap"} and sample.notice is None

    def test_anscombe(self, reference) -> None:
        # Čtyři sady po 11 bodech; průměry a rozptyly se shodují na 2–3 platné číslice.
        quartet = load_anscombe()
        assert list(quartet) == ["1", "2", "3", "4"]
        for name, (x, y) in quartet.items():
            assert x.size == y.size == 11
            assert_close([x.mean(), y.mean(), x.var(ddof=1), y.var(ddof=1)],
                         reference[f"anscombe_{name}"][:4])
            assert round(float(y.mean()), 2) == 7.50 and float(x.var(ddof=1)) == 11.0


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    def test_rejects_unknown_alternative(self, core) -> None:
        with pytest.raises(ValueError):
            core.check_alternative("left")

    @pytest.mark.parametrize("x", ([1.0], [1.0, np.nan], [[1.0, 2.0], [3.0, 4.0]]))
    def test_rejects_invalid_sample(self, core, x) -> None:
        with pytest.raises(ValueError):
            core.as_sample(np.array(x), 2)

    def test_correlation_result(self, core) -> None:
        result = core.CorrelationResult(-0.5, 0.03)
        assert astuple(result) == (-0.5, 0.03)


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


class TestTables:
    """spst_lib/tables.py: kritické hodnoty a p-hodnoty rozdělení t (funkce ze cvičení 4
    a 5) a předvyplněný kvantil normovaného normálního rozdělení."""

    @student_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_critical_value(self, spst_lib, reference, alternative) -> None:
        for i, df in enumerate(reference["dfs_t"]):
            for j, alpha in enumerate(reference["alphas"]):
                region = spst_lib.tables.critical_value("t", float(alpha), alternative,
                                                        float(df))
                assert_close(region, reference[f"crit_t_{alternative}"][i, j])

    @student_task
    def test_printed_table_values(self, spst_lib) -> None:
        # Hodnoty ze statistických tabulek (3 desetinná místa): t_0,975(8) = 2,306,
        # t_0,975(13) = 2,160, t_0,95(13) = 1,771.
        tables = spst_lib.tables
        assert tables.critical_value("t", 0.05, "two-sided", 8).high == \
            pytest.approx(2.306, abs=5e-4)
        assert tables.critical_value("t", 0.05, "two-sided", 13).high == \
            pytest.approx(2.160, abs=5e-4)
        assert tables.critical_value("t", 0.05, "less", 13).low == \
            pytest.approx(-1.771, abs=5e-4)

    @student_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_p_value(self, spst_lib, reference, alternative) -> None:
        values = [spst_lib.tables.p_value("t", float(s), alternative, float(reference["p_df_t"]))
                  for s in reference["stat_t"]]
        assert_close(values, reference[f"pval_t_{alternative}"])

    def test_normal_quantile(self, spst_lib) -> None:
        # Předvyplněné: z_0,975 = 1,960 (interval přes Fisherovu z).
        assert spst_lib.tables.quantile("norm", 0.975) == pytest.approx(stats.norm.ppf(0.975),
                                                                        rel=1e-14)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.tables.critical_value("t", 0.05, "two-sided", None)     # chybí df
        with pytest.raises(ValueError):
            spst_lib.tables.critical_value("norm", 1.2)
        with pytest.raises(ValueError):
            spst_lib.tables.p_value("t", 1.0, "left", 5)


class TestNonparametric:
    """spst_lib/nonparametric.py (modul ze cvičení 7): pořadí se shodami."""

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    def test_rankdata(self, spst_lib, reference, name) -> None:
        # Reference: scipy.stats.rankdata (průměrné pořadí shod).
        for side in ("x", "y"):
            assert_close(spst_lib.nonparametric.rankdata(reference[f"{side}_{name}"]),
                         reference[f"rank_{side}_{name}"])

    @student_task
    def test_rankdata_ties(self, spst_lib) -> None:
        # Příklad z docstringu: 3, 5, 5, 8 → 1; 2,5; 2,5; 4.
        assert_close(spst_lib.nonparametric.rankdata([3.0, 5.0, 5.0, 8.0]),
                     [1.0, 2.5, 2.5, 4.0])


class TestCorrelation:
    """spst_lib/correlation.py: Pearsonův a Spearmanův koeficient, test korelace
    a interval přes Fisherovu z (úkoly 1–4)."""

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_correlation_test(self, spst_lib, reference, name, alternative) -> None:
        # Reference: t = b/SE(b) ze scipy.stats.linregress (jiná cesta než vzorec s r).
        r = float(reference[f"pearson_{name}_{alternative}"][0])
        n = reference[f"x_{name}"].size
        assert_close(spst_lib.correlation.correlation_test(r, n, alternative),
                     reference[f"ttest_{name}_{alternative}"], 1e-10)

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_pearsonr(self, spst_lib, reference, name, alternative) -> None:
        x, y = pair(reference, name)
        result = spst_lib.correlation.pearsonr(x, y, alternative)
        assert_close(result, reference[f"pearson_{name}_{alternative}"])

    @student_task
    def test_pearsonr_default_two_sided(self, spst_lib, reference) -> None:
        x, y = pair(reference, "linear")
        assert_close(spst_lib.correlation.pearsonr(x, y), reference["pearson_linear_two-sided"])

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_spearmanr(self, spst_lib, reference, name, alternative) -> None:
        x, y = pair(reference, name)
        result = spst_lib.correlation.spearmanr(x, y, alternative)
        assert_close(result, reference[f"spearman_{name}_{alternative}"])

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_fisher_ci(self, spst_lib, reference, name, alternative) -> None:
        # Reference: scipy.stats.pearsonr(..., alternative).confidence_interval(0.95);
        # jednostranný interval má mez −1, nebo 1.
        r = float(reference[f"pearson_{name}_{alternative}"][0])
        n = reference[f"x_{name}"].size
        ci = spst_lib.correlation.fisher_ci(r, n, float(reference["confidence"]), alternative)
        assert_close(ci, reference[f"fisher_{name}_{alternative}"])

    @student_task
    def test_perfect_correlation(self, spst_lib) -> None:
        # Body přesně na přímce: r = −1, t = −∞ a p = 0 (předvyplněná větev).
        x = np.arange(5.0)
        result = spst_lib.correlation.pearsonr(x, 7.0 - 2.0 * x)
        assert (result.statistic, result.pvalue) == (-1.0, 0.0)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        correlation = spst_lib.correlation
        with pytest.raises(ValueError):
            correlation.pearsonr([1.0, 2.0, 3.0], [1.0, 2.0])         # různé délky
        with pytest.raises(ValueError):
            correlation.pearsonr([1.0, 1.0, 1.0], [1.0, 2.0, 3.0])    # konstantní x
        with pytest.raises(ValueError):
            correlation.correlation_test(1.2, 10)
        with pytest.raises(ValueError):
            correlation.correlation_test(0.5, 2)
        with pytest.raises(ValueError):
            correlation.fisher_ci(1.0, 10)
        with pytest.raises(ValueError):
            correlation.fisher_ci(0.5, 3)
        with pytest.raises(ValueError):
            correlation.spearmanr([1.0, 2.0, 3.0], [1.0, 2.0, 3.0], "left")


class TestAnalysis:
    """src/analysis.py: parciální korelace (úkol 5) a postup korelační analýzy."""

    @student_task
    def test_partial_correlation_penguins(self, src, reference) -> None:
        # Reference: korelace reziduí po regresi na hmotnost (make_reference.py), ne vzorec.
        r_xy, r_xz, r_yz = reference["penguins_pairwise"]
        partial = src.partial_correlation(float(r_xy), float(r_xz), float(r_yz))
        assert partial == pytest.approx(float(reference["penguins_partial"][0]), rel=1e-10)

    @student_task
    def test_partial_correlation_properties(self, src) -> None:
        # Bez vazby na z se nic nemění; při r_xy = r_xz · r_yz je parciální korelace nulová.
        assert src.partial_correlation(0.4, 0.0, 0.0) == pytest.approx(0.4, rel=RTOL)
        assert src.partial_correlation(0.3, 0.6, 0.5) == pytest.approx(0.0, abs=1e-15)

    def test_partial_rejects_perfect_control(self, src) -> None:
        with pytest.raises(ValueError):
            src.partial_correlation(0.5, 1.0, 0.2)

    def test_critical_r(self, src, core) -> None:
        # Tabulková hodnota |r| > 0,632 pro n = 10 a α = 0,05 (oboustranně).
        region = core.CriticalRegion(-stats.t.ppf(0.975, 8), stats.t.ppf(0.975, 8))
        assert src.critical_r(region, 10) == pytest.approx(0.632, abs=5e-4)
        one_sided = core.CriticalRegion(stats.t.ppf(0.05, 13), math.inf)
        assert src.critical_r(one_sided, 15) == pytest.approx(0.441, abs=5e-4)


class TestInfluence:
    """src/influence.py: koeficient bez jednoho bodu (úkol 6)."""

    @student_task
    @pytest.mark.parametrize("name", ("1", "2", "3", "4"))
    def test_leave_one_out(self, src, reference, name) -> None:
        # Reference: scipy.stats.pearsonr bez každého bodu; v sadě 4 je bez bodu 8
        # x konstantní a hodnota nan.
        x, y = load_anscombe()[name]
        assert_close(src.leave_one_out(x, y, scipy_pearsonr), reference[f"anscombe_loo_{name}"])

    @student_task
    def test_most_influential(self, src, reference) -> None:
        x, y = load_anscombe()["3"]
        r = float(reference["anscombe_3"][4])
        influence = src.most_influential(x, y, r, src.leave_one_out(x, y, scipy_pearsonr))
        assert influence.index == 2 and influence.point == (13.0, 12.74)
        assert influence.r_without > 0.9999


class TestRegressionToMean:
    """src/regression_to_mean.py: simulace dvou měření (úkol 7)."""

    @student_task
    def test_moments(self, src) -> None:
        # n = 20 000 osob, μ = 200, σ_T = 20, σ_e = 10. Monte Carlo chyby: průměr
        # σ/√n = 22,36/141,4 = 0,158; rozptyl prvního měření (σ² = 500) přibližně
        # σ²·√(2/n) = 5,0; rozptyl rozdílu měření (2σ_e² = 200) přibližně 2,0; korelace
        # (1 − ρ²)/√n = 0,0025. Tolerance 4 chyby, seed je pevný.
        n = 20000
        first, second = src.simulate_retest(np.random.default_rng(20270112), n, 200.0, 20.0,
                                            10.0)
        assert first.shape == second.shape == (n,)
        assert abs(first.mean() - 200.0) <= 4 * math.sqrt(500 / n)
        assert abs(first.var(ddof=1) - 500.0) <= 4 * 500 * math.sqrt(2 / n)
        assert abs((first - second).var(ddof=1) - 200.0) <= 4 * 200 * math.sqrt(2 / n)
        assert abs(np.corrcoef(first, second)[0, 1] - 0.8) <= 4 * (1 - 0.8**2) / math.sqrt(n)

    @student_task
    def test_uses_injected_generator(self, src) -> None:
        first = src.simulate_retest(np.random.default_rng(3), 50, 0.0, 1.0, 1.0)
        second = src.simulate_retest(np.random.default_rng(3), 50, 0.0, 1.0, 1.0)
        np.testing.assert_array_equal(first, second)

    @student_task
    def test_selected_groups_regress(self, src, spst_lib) -> None:
        # Nejlepší z prvního měření mají ve druhém měření průměr blíž μ, ale stále nad μ;
        # průměr druhého měření odpovídá μ + ρ(x̄₁ − μ) v toleranci 4 Monte Carlo chyb.
        first, second = src.simulate_retest(np.random.default_rng(11), 4000, 200.0, 20.0,
                                            10.0)
        summary = src.summarize_retest(first, second, 0.1, 200.0, 20.0, 10.0, spst_lib)
        top, bottom = summary.groups
        assert top.count == bottom.count == 400
        assert top.mean_first > top.mean_second > 200.0 > bottom.mean_second > bottom.mean_first
        assert top.deviation <= 4 and bottom.deviation <= 4
        assert summary.reliability == pytest.approx(0.8, rel=RTOL)


@pytest.fixture
def extensions():
    """Modul src/extensions.py (rozšiřující úkoly)."""
    return lab_module("src.extensions")


class TestExtensions:
    """src/extensions.py: rozšiřující úkoly (nepovinné)."""

    @extension_task
    @pytest.mark.parametrize("name", PAIRS)
    def test_kendall_tau(self, extensions, reference, name) -> None:
        # Reference: scipy.stats.kendalltau (τ_b se shodami).
        x, y = pair(reference, name)
        assert extensions.kendall_tau(x, y) == pytest.approx(float(reference[f"kendall_{name}"]),
                                                             rel=RTOL)

    @extension_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_fisher_z_test(self, extensions, reference, name, alternative) -> None:
        # Reference: uložené z a p (make_reference.py, numpy.arctanh a scipy.stats.norm).
        r = float(reference[f"pearson_{name}_{alternative}"][0])
        n = reference[f"x_{name}"].size
        for k, rho0 in enumerate(reference["rho0"]):
            result = extensions.fisher_z_test(r, float(rho0), n, alternative)
            assert_close(result, reference[f"fisherz_{name}_{alternative}_{k}"], 1e-10)

    @extension_task
    def test_fisher_z_test_matches_interval(self, extensions, reference) -> None:
        # Oboustranný test nezamítá právě hodnoty ρ0 uvnitř 95% intervalu (scipy).
        r = float(reference["pearson_linear_two-sided"][0])
        low, high = reference["fisher_linear_two-sided"]
        for rho0 in (low - 0.01, low + 0.01, high - 0.01, high + 0.01):
            _, p = extensions.fisher_z_test(r, float(rho0), 15)
            assert (p > 0.05) == (low < rho0 < high)

    @extension_task
    @pytest.mark.parametrize("name", PAIRS)
    def test_spearman_formula(self, extensions, reference, name) -> None:
        # Bez shod: přesně scipy.stats.spearmanr; se shodami uložená hodnota vzorce
        # (pořadí ze scipy.stats.rankdata), která se od spearmanr liší.
        x, y = pair(reference, name)
        value = extensions.spearman_formula(x, y)
        assert value == pytest.approx(float(reference[f"spearformula_{name}"]), rel=1e-10)
        if name in reference["no_ties"].tolist():
            assert value == pytest.approx(float(reference[f"spearman_{name}_two-sided"][0]),
                                          rel=1e-10)


class TestLibraryCheck:
    """utils/library_check.py: fáze Kontrola knihovny (scipy a uložená čísla jen ke
    kontrole, výsledek se dál nepoužívá)."""

    def test_difference(self, core) -> None:
        interval = core.ConfidenceInterval
        assert difference(interval(-1.0, 0.5), interval(-1.0, 0.5), 0) == 0
        assert difference(interval(-math.inf, 2.0), interval(0.0, 2.0), 0) == math.inf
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
        # p-hodnoty korelace ukázky skoku a sprintu jsou řádu 1e-5: jednostranná
        # a oboustranná se liší dvakrát, chybná p-hodnota se tedy odhalí.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        one = float(reference["pearson_sprint_less"][1])
        two = float(reference["pearson_sprint_two-sided"][1])
        assert difference(two, one, atol) == pytest.approx(0.5, rel=1e-6)
        case = CheckCase("correlation.pearsonr", "scipy.stats.pearsonr",
                         lambda: two, lambda: one)
        assert check_library([case], rtol, atol)[0].status == "rozdíl"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"describe": ("mean", "var"), "tables": ("critical_value", "p_value"),
                   "nonparametric": ("rankdata",),
                   "correlation": ("correlation_test", "pearsonr", "spearmanr", "fisher_ci")}
        return SimpleNamespace(**{
            module: SimpleNamespace(**{name: functions.get(name, unfinished) for name in names})
            for module, names in modules.items()})

    def test_unfinished_and_faulty_reported(self, reference) -> None:
        def faulty(*_args):
            raise TypeError("chybný typ")

        results = check_library(library_cases(self.fake_lib(mean=faulty), reference),
                                1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        assert list(status) == list(ORDER)
        assert status.pop("describe.mean") == "chyba"
        assert set(status.values()) == {"není hotová"}
        assert results[0].message == "TypeError: chybný typ"

    def test_wrong_function_detected(self, reference, core) -> None:
        # Medián místo průměru, pořadí bez průměrování shod (hotová funkce scipy s jinou
        # metodou shod) a konstantní „koeficient“: kontrola je odhalí.
        lib = self.fake_lib(mean=lambda x: float(np.median(x)),
                            rankdata=lambda x: stats.rankdata(x, method="ordinal"),
                            pearsonr=lambda x, y, alternative="two-sided":
                                core.CorrelationResult(0.5, 0.5))
        results = {r.function: r for r in check_library(library_cases(lib, reference),
                                                        1e-9, 1e-12)}
        for name in ("describe.mean", "nonparametric.rankdata", "correlation.pearsonr"):
            assert results[name].status == "rozdíl", name
        assert results["correlation.pearsonr"].reference == "scipy.stats.pearsonr"

    def test_fisher_reference_is_scipy_interval(self, reference) -> None:
        # Kontrola fisher_ci porovnává s metodou confidence_interval výsledku pearsonr.
        lib = self.fake_lib(fisher_ci=lambda r, n, level, alt: (0.0, 0.0))
        results = {r.function: r for r in check_library(library_cases(lib, reference),
                                                        1e-9, 1e-12)}
        assert results["correlation.fisher_ci"].status == "rozdíl"
        assert results["correlation.fisher_ci"].reference.startswith("scipy.stats.pearsonr")

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert {r.status for r in results} == {"shoda"}, results
        assert [r.function for r in results] == list(ORDER)
        sources = {r.function: r.reference for r in results}
        assert sources["correlation.pearsonr"] == "scipy.stats.pearsonr"
        assert sources["correlation.correlation_test"].startswith("uloženým číslům")


class TestPipeline:
    """Vstupní skript cviceni_09.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    @pytest.mark.parametrize("source, measurement", [("public", "sprint"),
                                                     ("board", "sprint"), ("board", "span")])
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys, source,
                       measurement) -> None:
        require_tasks()
        entry.main(make_config({"data": {"source": source, "measurement": measurement}}))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL", "mimo toleranci"):
            assert marker not in out
        assert out.count(" shoda, ") == len(ORDER)            # fáze 7: všech 9 funkcí
        for name in (f"scatter_{source}", f"correlation_{source}", "groups", "anscombe",
                     "regression_to_mean"):
            assert (tmp_path / "graphs" / f"{name}.png").is_file(), name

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
    @pytest.mark.parametrize("target, label, skipped, line_only", [
        ("spst_lib.describe.mean", "describe.mean", {2, 3, 4, 5, 6}, set()),
        ("spst_lib.tables.critical_value", "tables.critical_value", {2}, set()),
        ("spst_lib.tables.p_value", "tables.p_value", {2, 3, 4, 5, 6}, set()),
        ("spst_lib.nonparametric.rankdata", "nonparametric.rankdata", set(), {2}),
        ("spst_lib.correlation.correlation_test", "correlation.correlation_test",
         {2, 3, 4, 5, 6}, set()),
        ("spst_lib.correlation.pearsonr", "correlation.pearsonr", {2, 3, 4, 5, 6}, set()),
        ("spst_lib.correlation.spearmanr", "correlation.spearmanr", set(), {2}),
        ("spst_lib.correlation.fisher_ci", "correlation.fisher_ci", set(), {2}),
        ("src.analysis.partial_correlation", None, {4}, set()),
        ("cviceni_09.leave_one_out", None, set(), {5}),
        ("cviceni_09.simulate_retest", None, {6}, set()),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, monkeypatch, capsys,
                                               target, label, skipped, line_only) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají, ostatní fáze doběhnou a fáze 7 ji vypíše jako nedokončenou. Nedokončený
        # interval, Spearmanův koeficient nebo vlivné body vynechají jen svůj řádek.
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
            assert f"[PRESKOCENO] Fáze {phase}: " in blocks[phase]
            assert "výpočet nepokračuje" not in blocks[phase]
        library = [line for line in blocks[7].splitlines() if " není hotová" in line]
        if label:
            assert f"{label:<29} není hotová: testovací nedokončená funkce." in library
        else:
            assert library == []

    @student_task
    def test_public_results(self, entry, make_config, reference, capsys) -> None:
        require_tasks()
        cfg = load_config(make_config())
        data = entry.phase_1_data(cfg)
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        report = entry.phase_2_correlation(cfg, data.main, lib, tasks)
        assert_close(report.pearson, reference["penguins_pearson_two-sided"])
        assert_close(report.interval, reference["penguins_fisher_two-sided"])
        assert_close(report.spearman, reference["penguins_spearman_two-sided"])
        assert_close(report.kendall, reference["penguins_kendall_two-sided"])
        groups = entry.phase_3_groups(cfg, data.public, lib, tasks)
        assert [g.name for g in groups[1:]] == reference["penguins_species"].tolist()
        assert_close([[g.n, g.result.statistic, g.result.pvalue] for g in groups[1:]],
                     reference["penguins_groups"])
        partial = entry.phase_4_partial(cfg, data.public, lib, tasks)
        assert_close([partial.partial, partial.test.statistic, partial.test.df,
                      partial.test.pvalue], reference["penguins_partial"], 1e-10)
        out = capsys.readouterr().out
        assert "H1: rho ≠ 0" in out and "(Simpsonův paradox)" in out

    @student_task
    @pytest.mark.parametrize("measurement, alternative", [("sprint", "less"),
                                                          ("span", "greater")])
    def test_board_uses_example_with_notice(self, entry, make_config, reference, capsys,
                                            measurement, alternative) -> None:
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board",
                                                "measurement": measurement}}))
        data = entry.phase_1_data(cfg)
        assert "Upozornění" in capsys.readouterr().out
        report = entry.phase_2_correlation(cfg, data.main, spst_lib_module(), UnfinishedTasks())
        assert report.alternative == alternative
        assert_close(report.pearson, reference[f"pearson_{measurement}_{alternative}"])
        assert_close(report.test, reference[f"ttest_{measurement}_{alternative}"], 1e-10)
        assert_close(report.interval, reference[f"fisher_{measurement}_{alternative}"])

    @student_task
    def test_quartet_phase(self, entry, make_config, reference, capsys) -> None:
        require_tasks()
        cfg = load_config(make_config())
        rows = entry.phase_5_quartet(cfg, load_anscombe(), spst_lib_module(), UnfinishedTasks())
        for row in rows:
            assert_close([row.mean_x, row.mean_y, row.var_x, row.var_y, row.r],
                         reference[f"anscombe_{row.name}"])
        out = capsys.readouterr().out
        assert "sada 4: nejvlivnější bod 8 (19; 12.5); bez něj je x konstantní" in out

    @student_task
    def test_simulation_threshold_from_config(self, entry, make_config, capsys) -> None:
        # Práh diagnostics.mc_tolerance se čte z konfigurace: s prahem 1e-6 násobku
        # Monte Carlo chyby jsou obě skupiny mimo toleranci.
        require_tasks()
        cfg = load_config(make_config({"diagnostics": {"mc_tolerance": 1e-6}}))
        summary = entry.phase_6_regression_to_mean(cfg, np.random.default_rng(cfg.seed),
                                                   spst_lib_module(), UnfinishedTasks())
        out = capsys.readouterr().out
        assert summary is not None, out
        assert out.count("mimo toleranci") == 2

    def test_broken_measurement_reports_error(self, entry, make_config, tmp_path: Path,
                                              capsys) -> None:
        # Chybný soubor měření: fáze 1 ohlásí chybu dat a fáze 2 se přeskočí; ostatní fáze
        # na tom nezávisejí (ve studentské verzi se přeskakují kvůli úkolům, ne kvůli datům).
        own = tmp_path / "own" / "sprint.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,jump_cm,sprint_s\n1,200,abc\n2,210,4.9\n3,190,5.0\n",
                       encoding="utf-8")
        entry.main(make_config({"data": {"source": "board"}}))
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "[CHYBA DAT] Soubor sprint.csv" in blocks[1]
        assert blocks[2].count("[PRESKOCENO]") == 1
        assert "[PRESKOCENO] Fáze 2 nemá data z fáze 1." in blocks[2]
        assert "Traceback" not in out

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"seed": -1}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] seed" in capsys.readouterr().out
