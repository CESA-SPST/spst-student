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
    Testy cvičení 10. Knihovna spst_lib a úkoly v src se porovnávají s hodnotami
    uloženými v test_data/reference_cv10.npz (scipy.stats.linregress, statsmodels OLS,
    get_prediction, compare_f_test, variance_inflation_factor, t_test); testy
    nedokončených úkolů jsou označené xfail. Pipeline počítá vždy knihovnou spst_lib
    (záložní výpočet není): testy pipeline, které potřebují studentovy funkce, volají
    nejdřív require_tasks() a ve studentské verzi jsou xfail. Přeskočení přesně závislých
    fází se testuje v řešení s jednou funkcí nahrazenou nedokončenou. Vstupní skript, src
    a spst_lib se načítají až ve fixtures (lab_module), takže syntaktická chyba ve vašem
    souboru shodí jen testy, které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestDescribe, TestTables, TestRegression,
    TestAnalysis, TestMultiple, TestCollinearity, TestPowerLaw, TestCoverage,
    TestExtensions (rozšiřující úkoly, nepovinné), TestLibraryCheck, TestPipeline.

    Spuštění z adresáře cvičení: python -m pytest -v
"""

from __future__ import annotations

import dataclasses
import importlib
import importlib.util
import math
import re
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import yaml
from scipy import stats

from dataio import load_config, load_longley, load_measurement, load_public, read_measurement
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
PAIRS = ("linear", "small", "negative", "runup", "pendulum", "loglog")
MEASUREMENTS = ("runup", "pendulum")
# Vzorce, scipy.stats.linregress a statsmodels (rozklad matice plánu) počítají stejné
# veličiny jiným pořadím operací; rozdíl je zaokrouhlovací chyba řádu 1e-14 relativně.
# Tolerance 1e-10 ji pokryje s rezervou i u dat Diabetes (n = 442) a u logaritmů.
RTOL = 1e-10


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
    """Vstupní skript cviceni_10.py."""
    return lab_module("cviceni_10")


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

    Klíče pro každou dvojici výběrů <p> (PAIRS): x_<p>, y_<p>, x0_<p> (body pro intervaly),
    mean_/var_/var0_<x|y>_<p>, fit_<p>_<alt> = [slope, intercept, r, p, SE(b1), SE(b0),
    p úseku, s, n, x̄, S_xx], mean_<p>_<alt> a pred_<p>_<alt> = meze intervalů v bodech x0,
    slopetest_<p>_<alt>_<k> = [t, df, p] pro slopes0[k], wh_<p>, cooks_<p>, bp_<p>,
    resid_<p>. Dále crit_t_<alt>, pval_t_<alt>, pval_f_greater, stat_t, stat_f, alphas,
    dfs_t, p_df_t, p_df_f, confidence; výsledky diabetes_* a longley_* (jen výsledky, ne
    data); vif_matrix, vif_synthetic; pairs, source.
    """
    with np.load(LAB / "test_data" / "reference_cv10.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def pair(reference, name: str) -> tuple[np.ndarray, np.ndarray]:
    return reference[f"x_{name}"], reference[f"y_{name}"]


def fit_numbers(fit) -> list[float]:
    """Jedenáct čísel výsledku linregress v pořadí reference fit_<p>_<alt>."""
    return [fit.slope, fit.intercept, fit.rvalue, fit.pvalue, fit.stderr, fit.intercept_stderr,
            fit.intercept_pvalue, fit.residual_sd, fit.n, fit.x_mean, fit.sxx]


def assert_close(actual, expected: np.ndarray, rtol: float = RTOL) -> None:
    """Shoda výsledku (dataclass, seznam nebo číslo) s referencí: konečné hodnoty relativně
    |a − b| ≤ rtol · max(1e-300, |b|) s absolutní tolerancí 1e-14 (rezidua kolem nuly),
    nekonečné meze a nan přesně."""
    if hasattr(actual, "__dataclass_fields__"):
        actual = [getattr(actual, name) for name in actual.__dataclass_fields__]
    values = np.asarray(actual, dtype=float)
    expected = np.asarray(expected, dtype=float)
    assert values.shape == expected.shape
    finite = np.isfinite(expected)
    np.testing.assert_array_equal(values[~finite], expected[~finite])
    assert np.all(np.abs(values[finite] - expected[finite])
                  <= rtol * np.abs(expected[finite]) + 1e-14), (values, expected)


def stored_fit(reference, name: str, alternative: str = "two-sided"):
    """Výsledek regrese z uložených čísel reference (``fit_<p>_<alt>``, u dat Diabetes
    ``diabetes_fit_<alt>``) pro testy funkcí s dependency injection. Regrese se v testech
    nepočítá."""
    key = f"diabetes_fit_{alternative}" if name == "diabetes" else f"fit_{name}_{alternative}"
    values = [float(v) for v in reference[key]]
    values[8] = int(values[8])
    return lab_module("spst_lib.core").LinregressResult(*values)


def stored_lib(reference) -> SimpleNamespace:
    """Podvržený balík knihovny pro testy funkcí v src: regrese a p-hodnoty se nepočítají,
    vyhledají se v uložených číslech reference podle vstupu (táž data dvojice; táž
    statistika, rozdělení, stupně volnosti a alternativa). Vstup, který reference nemá
    (například chybně spočtená statistika), je chyba testu. Testy src tak nezávisí na stavu
    knihovny a neobsahují její výpočet."""
    def linregress(x, y, alternative="two-sided"):
        for name in PAIRS:
            px, py = pair(reference, name)
            if np.array_equal(x, px) and np.array_equal(y, py):
                return stored_fit(reference, name, alternative)
        raise AssertionError("regrese na datech, která reference neobsahuje")

    rows = [("t", float(s), (float(d),), alt, float(p))
            for name in ("linear", "negative", "loglog") for alt in ALTERNATIVES
            for k in range(len(reference["slopes0"]))
            for s, d, p in [reference[f"slopetest_{name}_{alt}_{k}"]]]
    f, q, df2, p = reference["diabetes_ftest"]
    rows.append(("f", float(f), (float(q), float(df2)), "greater", float(p)))
    f, q, df2, p = reference["diabetes_ftest_bp"][:4]
    rows.append(("f", float(f), (float(q), float(df2)), "greater", float(p)))

    def p_value(dist, statistic, alternative="two-sided", df=None):
        key = tuple(float(v) for v in np.atleast_1d(df))
        for kind, stat, dfs, alt, value in rows:
            if (kind, dfs, alt) == (dist, key, alternative) and math.isclose(
                    statistic, stat, rel_tol=1e-9, abs_tol=1e-12):
                return value
        raise AssertionError(f"statistika {statistic!r} ({dist}, df {df}, {alternative}) "
                             "není v referenci")

    return SimpleNamespace(tables=SimpleNamespace(p_value=p_value),
                           regression=SimpleNamespace(linregress=linregress))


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
    fit = lib.regression.linregress(x, y)
    lib.regression.mean_interval(fit, 3.0)
    lib.regression.prediction_interval(fit, 3.0)
    src.partial_f_test(10.0, 5.0, 8.0, 4.0, lib)
    src.vif(np.column_stack([x, y]))
    src.slope_test(fit, 0.5, "two-sided", lib)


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
    (neexistují), grafy do tmp_path/graphs s rozlišením 40 dpi a 300 opakování simulace
    pokrytí (rychlost)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"plotting": {"dpi": 40}, "coverage": {"reps": 300},
                      "paths": {"runup_own_file": str(tmp_path / "own" / "runup.csv"),
                                "pendulum_own_file": str(tmp_path / "own" / "pendulum.csv"),
                                "runup_example_file": str(LAB / paths["runup_example_file"]),
                                "pendulum_example_file":
                                    str(LAB / paths["pendulum_example_file"]),
                                "reference_file": str(LAB / paths["reference_file"]),
                                "graphs_dir": str(tmp_path / "graphs")}})
        _update(raw, changes or {})
        path = tmp_path / "config.yaml"
        path.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
        return path
    return factory


@pytest.fixture
def no_plots(entry, monkeypatch):
    """Grafy se nekreslí (rychlost testů, které grafy nekontrolují); kreslení ověřuje
    test_main_runs."""
    def skip(*_args, **_kwargs):
        return Path("graphs/vynechano.png")
    for name in ("plot_band", "plot_residuals", "plot_loglog"):
        monkeypatch.setattr(entry, name, skip)


class TestConfig:
    """Načtení a kontrola config.yaml (dataio/config_manager.py)."""

    def test_default_loads(self) -> None:
        cfg = load_config(LAB / "config.yaml")
        assert (cfg.data.source, cfg.data.dataset, cfg.data.x_variable, cfg.data.y_variable) \
            == ("public", "diabetes", "bmi", "target")
        assert cfg.hypothesis.alternative == "two-sided" and cfg.hypothesis.x0 == (25.0, 45.0)
        assert cfg.data.measurement == "runup"
        assert cfg.measurement_files() == (LAB / "data" / "own" / "measurement_runup.csv",
                                           LAB / "data" / "measurement_runup_example.csv")
        assert cfg.measurement_files("pendulum")[1].name == "measurement_pendulum_example.csv"
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv10.npz"
        assert (cfg.multiple.reduced, cfg.multiple.added) == (("bmi",), ("bp", "sex"))
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)

    @pytest.mark.parametrize("measurement, alternative", [("runup", "greater"),
                                                          ("pendulum", "greater")])
    def test_board_hypothesis(self, make_config, measurement, alternative) -> None:
        # Přepnutí zdroje mění směr alternativy a body x0 podle měření, ne potichu.
        cfg = load_config(make_config({"data": {"source": "board",
                                                 "measurement": measurement}}))
        assert cfg.hypothesis.alternative == alternative
        assert cfg.hypothesis.x0 == {"runup": (5.0, 12.0), "pendulum": (0.5, 2.0)}[measurement]
        assert cfg.measurement_files()[1].name == f"measurement_{measurement}_example.csv"

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"data": {"source": "tabule"}}, "data.source"),
        ({"data": {"dataset": "penguins"}}, "data.dataset"),
        ({"data": {"x_variable": "sex"}}, "data.x_variable"),
        ({"data": {"y_variable": "bmi"}}, "data.x_variable, data.y_variable"),
        ({"data": {"measurement": "jump"}}, "data.measurement"),
        ({"regression": {"alpha": 1.5}}, "regression.alpha"),
        ({"regression": {"alfa": 0.05}}, "regression.alfa"),
        ({"regression": {"interval_alternative": "both"}}, "regression.interval_alternative"),
        ({"regression": {"public": {"alternative": "left"}}}, "regression.public.alternative"),
        ({"regression": {"public": {"x0": []}}}, "regression.public.x0"),
        ({"regression": {"board": {"pendulum": {"alternative": "up"}}}},
         "regression.board.pendulum.alternative"),
        ({"multiple": {"reduced": ["weight"]}}, "multiple.reduced"),
        ({"multiple": {"added": ["bmi"]}}, "multiple.added"),
        ({"multiple": {"added": ["bp", "bp"]}}, "multiple.added"),
        ({"collinearity": {"predictors": ["GNP"]}}, "collinearity.predictors"),
        ({"collinearity": {"focus": "TOTEMP"}}, "collinearity.focus"),
        ({"collinearity": {"vif_threshold": 1.0}}, "collinearity.vif_threshold"),
        ({"power_law": {"alternative": "right"}}, "power_law.alternative"),
        ({"power_law": {"g_reference": 0}}, "power_law.g_reference"),
        ({"coverage": {"reps": 10}}, "coverage.reps"),
        ({"coverage": {"reps": 500.5}}, "coverage.reps"),
        ({"coverage": {"levels": [1.0, 1.0]}}, "coverage.levels"),
        ({"coverage": {"repeats": 0}}, "coverage.repeats"),
        ({"coverage": {"sigma": -1.0}}, "coverage.sigma"),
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
        del raw["regression"]["board"]["pendulum"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"regression\.board\.pendulum"):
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
    """Měření, ukázková data a veřejná data (dataio/loader.py)."""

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

    @pytest.mark.parametrize("kind, size", [("runup", 15), ("pendulum", 6)])
    def test_fallback_to_example(self, tmp_path: Path, reference, kind, size) -> None:
        # Měření (README, sekce Měření): 15 skoků (5 délek rozběhu × 3), 6 délek kyvadla.
        sample = load_measurement(kind, tmp_path / "missing.csv",
                                  LAB / "data" / f"measurement_{kind}_example.csv")
        x, y = pair(reference, kind)
        np.testing.assert_array_equal(sample.x, x)
        np.testing.assert_array_equal(sample.y, y)
        assert sample.x.size == size
        assert sample.notice is not None and "Upozornění" in sample.notice

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "pendulum.csv"
        own.write_text("measurement_id,length_m,period_s\n1,0.3,1.10\n2,0.6,1.56\n"
                       "3,0.9,1.90\n", encoding="utf-8")
        sample = load_measurement("pendulum", own,
                                  LAB / "data" / "measurement_pendulum_example.csv")
        np.testing.assert_array_equal(sample.x, [0.3, 0.6, 0.9])
        np.testing.assert_array_equal(sample.y, [1.10, 1.56, 1.90])
        assert sample.notice is None and sample.units == ("m", "s")

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError):
            read_measurement(LAB / "data" / "measurement_runup_template.csv",
                             ("run_up_m", "jump_cm"))

    @pytest.mark.parametrize("content, match", [
        ("measurement_id,run_up_m,jump_cm\n1,0,180\n2,2,x\n3,4,220\n", "řádcích"),
        ("measurement_id,run_up_m,jump_cm\n1,4,180\n2,4,200\n3,4,220\n", "jedinou hodnotu"),
    ])
    def test_invalid_measurement_rejected(self, tmp_path: Path, content, match) -> None:
        own = tmp_path / "runup.csv"
        own.write_text(content, encoding="utf-8")
        with pytest.raises(ValueError, match=match):
            read_measurement(own, ("run_up_m", "jump_cm"))

    def test_public_loads(self, reference) -> None:
        # Diabetes (scikit-learn, scaled=False): 442 pacientů, BMI v rozsahu 18 až 42,2.
        sample = load_public("diabetes", "bmi", "target")
        assert sample.x.size == int(reference["diabetes_n"])
        np.testing.assert_array_equal([sample.x.min(), sample.x.max()],
                                      reference["diabetes_x_range"])
        assert sample.units == ("kg/m²", "") and sample.notice is None

    def test_public_rejects_unknown(self) -> None:
        with pytest.raises(ValueError):
            load_public("diabetes", "weight", "target")

    def test_longley(self) -> None:
        frame = load_longley()
        assert frame.shape == (16, 7) and frame["YEAR"].tolist() == list(range(1947, 1963))


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    def test_rejects_unknown_alternative(self, core) -> None:
        with pytest.raises(ValueError):
            core.check_alternative("left")

    @pytest.mark.parametrize("x", ([1.0], [1.0, np.nan], [[1.0, 2.0], [3.0, 4.0]]))
    def test_rejects_invalid_sample(self, core, x) -> None:
        with pytest.raises(ValueError):
            core.as_sample(np.array(x), 2)

    def test_linregress_result_properties(self, core) -> None:
        # Odvozené vlastnosti: df = n − 2, R² = r², t = b/SE, ŷ = b0 + b1·x0.
        fit = core.LinregressResult(2.0, 1.0, -0.5, 0.1, 0.5, 0.25, 0.2, 1.5, 10, 3.0, 20.0)
        assert (fit.df, fit.rsquared, fit.tvalue, fit.intercept_tvalue) == (8, 0.25, 4.0, 4.0)
        assert fit.predict(3.0) == 7.0
        np.testing.assert_array_equal(fit.predict(np.array([0.0, 1.0])), [1.0, 3.0])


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
    """spst_lib/tables.py: kritické hodnoty a p-hodnoty rozdělení t a F (funkce ze
    cvičení 4 a 5) a předvyplněný kvantil."""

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
        # Hodnoty ze statistických tabulek (3 desetinná místa): t_0,975(4) = 2,776,
        # t_0,975(13) = 2,160, t_0,95(13) = 1,771.
        tables = spst_lib.tables
        assert tables.critical_value("t", 0.05, "two-sided", 4).high == \
            pytest.approx(2.776, abs=5e-4)
        assert tables.critical_value("t", 0.05, "two-sided", 13).high == \
            pytest.approx(2.160, abs=5e-4)
        assert tables.critical_value("t", 0.05, "less", 13).low == \
            pytest.approx(-1.771, abs=5e-4)

    @student_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_p_value_t(self, spst_lib, reference, alternative) -> None:
        values = [spst_lib.tables.p_value("t", float(s), alternative, float(reference["p_df_t"]))
                  for s in reference["stat_t"]]
        assert_close(values, reference[f"pval_t_{alternative}"])

    @student_task
    def test_p_value_f(self, spst_lib, reference) -> None:
        # Rozdělení F se stupni volnosti jako dvojicí (df1, df2) (cvičení 5).
        df = tuple(float(d) for d in reference["p_df_f"])
        values = [spst_lib.tables.p_value("f", float(s), "greater", df)
                  for s in reference["stat_f"]]
        assert_close(values, reference["pval_f_greater"])

    def test_t_quantile(self, spst_lib) -> None:
        # Předvyplněné: t_0,975(13) = 2,160 (intervaly v bodě x0).
        assert spst_lib.tables.quantile("t", 0.975, 13) == pytest.approx(stats.t.ppf(0.975, 13),
                                                                         rel=1e-14)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.tables.critical_value("t", 0.05, "two-sided", None)     # chybí df
        with pytest.raises(ValueError):
            spst_lib.tables.p_value("f", 1.0, "greater", 5)                 # df není dvojice
        with pytest.raises(ValueError):
            spst_lib.tables.p_value("t", 1.0, "left", 5)


class TestRegression:
    """spst_lib/regression.py: přímka a testy koeficientů, interval spolehlivosti pro
    střední hodnotu a predikční interval (úkoly 1–3)."""

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_linregress(self, spst_lib, reference, name, alternative) -> None:
        # Reference: scipy.stats.linregress (šest atributů) a statsmodels OLS (p-hodnota
        # testu úseku, s); n, x̄ a S_xx z numpy.
        x, y = pair(reference, name)
        fit = spst_lib.regression.linregress(x, y, alternative)
        assert_close(fit_numbers(fit), reference[f"fit_{name}_{alternative}"])

    @student_task
    def test_linregress_default_two_sided(self, spst_lib, reference) -> None:
        x, y = pair(reference, "linear")
        assert_close(fit_numbers(spst_lib.regression.linregress(x, y)),
                     reference["fit_linear_two-sided"])

    @student_task
    def test_linregress_diabetes(self, spst_lib, reference) -> None:
        # Data Diabetes (n = 442, p-hodnota směrnice řádu 1e-42).
        sample = load_public("diabetes", "bmi", "target")
        fit = spst_lib.regression.linregress(sample.x, sample.y)
        assert_close(fit_numbers(fit), reference["diabetes_fit_two-sided"])

    @student_task
    def test_exact_values(self, spst_lib) -> None:
        # Ruční příklad: x = 1, 2, 3, 4, y = 2, 4, 5, 8: S_xx = 5, S_xy = 9.5, b1 = 1,9,
        # b0 = 4,75 − 1,9·2,5 = 0, SSE = 0,7, s² = 0,35, SE(b1)² = 0,35/5 = 0,07.
        fit = spst_lib.regression.linregress([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 5.0, 8.0])
        assert fit.slope == pytest.approx(1.9, rel=1e-14)
        assert fit.intercept == pytest.approx(0.0, abs=1e-14)
        assert fit.residual_sd**2 == pytest.approx(0.35, rel=1e-13)
        assert fit.stderr == pytest.approx(0.2645751311064591, rel=1e-13)   # √0,07

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_mean_interval(self, spst_lib, reference, name, alternative) -> None:
        # Reference: statsmodels get_prediction().summary_frame (mean_ci); jednostranná
        # mez = mez oboustranného intervalu se spolehlivostí 2γ − 1.
        x, y = pair(reference, name)
        fit = spst_lib.regression.linregress(x, y)
        for k, x0 in enumerate(reference[f"x0_{name}"]):
            interval = spst_lib.regression.mean_interval(fit, float(x0),
                                                         float(reference["confidence"]),
                                                         alternative)
            assert_close(interval, reference[f"mean_{name}_{alternative}"][k])

    @student_task
    @pytest.mark.parametrize("name", PAIRS)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_prediction_interval(self, spst_lib, reference, name, alternative) -> None:
        # Reference: statsmodels get_prediction().summary_frame (obs_ci).
        x, y = pair(reference, name)
        fit = spst_lib.regression.linregress(x, y)
        for k, x0 in enumerate(reference[f"x0_{name}"]):
            interval = spst_lib.regression.prediction_interval(fit, float(x0),
                                                               float(reference["confidence"]),
                                                               alternative)
            assert_close(interval, reference[f"pred_{name}_{alternative}"][k])

    @student_task
    def test_intervals_diabetes(self, spst_lib, reference) -> None:
        sample = load_public("diabetes", "bmi", "target")
        fit = spst_lib.regression.linregress(sample.x, sample.y)
        for k, x0 in enumerate(reference["diabetes_x0"]):
            assert_close(spst_lib.regression.mean_interval(fit, float(x0)),
                         reference["diabetes_mean_two-sided"][k])
            assert_close(spst_lib.regression.prediction_interval(fit, float(x0)),
                         reference["diabetes_pred_two-sided"][k])

    @student_task
    def test_interval_narrowest_at_mean(self, spst_lib, reference) -> None:
        # Šířka intervalu roste se vzdáleností x0 od x̄; v x̄ je nejmenší.
        x, y = pair(reference, "linear")
        fit = spst_lib.regression.linregress(x, y)
        widths = [spst_lib.regression.mean_interval(fit, fit.x_mean + d) for d in (0, 5, -10)]
        sizes = [w.high - w.low for w in widths]
        assert sizes[0] < sizes[1] < sizes[2]

    def test_rejects_invalid_input(self, spst_lib, core) -> None:
        regression = spst_lib.regression
        with pytest.raises(ValueError):
            regression.linregress([1.0, 2.0, 3.0], [1.0, 2.0])          # různé délky
        with pytest.raises(ValueError):
            regression.linregress([2.0, 2.0, 2.0], [1.0, 2.0, 3.0])     # konstantní x
        with pytest.raises(ValueError):
            regression.linregress([1.0, 2.0, 3.0], [1.0, 2.0, 4.0], "left")
        fit = core.LinregressResult(1.0, 0.0, 0.9, 0.01, 0.1, 0.2, 0.5, 1.0, 10, 2.0, 30.0)
        with pytest.raises(ValueError):
            regression.mean_interval(fit, 1.0, 1.2)
        with pytest.raises(ValueError):
            regression.prediction_interval(fit, math.inf)
        with pytest.raises(TypeError):
            regression.mean_interval((1.0, 0.0), 1.0)


class TestAnalysis:
    """src/analysis.py a src/diagnostics.py: postup regrese a diagnostika reziduí
    (předvyplněné; regrese z uložených čísel reference)."""

    def test_residuals_sum_to_zero(self, src, reference) -> None:
        x, y = pair(reference, "runup")
        errors = src.residuals(x, y, stored_fit(reference, "runup"))
        assert_close(errors, reference["resid_runup"])
        assert abs(errors.sum()) < 1e-10

    def test_diagnostics_diabetes(self, src, reference) -> None:
        # Reference: scipy.stats.shapiro a statsmodels het_breuschpagan na reziduích OLS.
        sample = load_public("diabetes", "bmi", "target")
        fit = stored_fit(reference, "diabetes")
        result = src.diagnose(sample.x, src.residuals(sample.x, sample.y, fit), fit.residual_sd)
        assert_close([result.shapiro_pvalue, result.bp_statistic, result.bp_pvalue],
                     reference["diabetes_diagnostics"], 1e-8)
        assert result.n == 442 and abs(result.mean) < 1e-10

    def test_band_uses_injected_interval(self, src) -> None:
        # Pás bere meze z předané funkce; jednostranné intervaly pás nepoužívá.
        def interval(fit, x0, level, alternative):
            assert alternative == "two-sided" and level == 0.9
            return SimpleNamespace(low=x0 - 1.0, high=x0 + 1.0)
        low, high = src.band(None, np.array([0.0, 2.0]), 0.9, interval)
        np.testing.assert_array_equal(low, [-1.0, 1.0])
        np.testing.assert_array_equal(high, [1.0, 3.0])


class TestMultiple:
    """src/multiple.py: modely ze statsmodels a F-test vnořených modelů (úkol 4)."""

    def test_models_diabetes(self, src, reference) -> None:
        frame = lab_module("dataio").load_diabetes_frame()
        full = src.fit_model(frame, "target", ("bmi", "bp", "sex"))
        assert full.formula == "target ~ bmi + bp + C(sex)"
        dummy = next(c for c in full.coefficients if c.name == "C(sex)[T.2.0]")
        assert_close([full.rsquared, full.rsquared_adj, dummy.estimate, full.sse, full.df_resid],
                     reference["diabetes_full"])

    @student_task
    def test_partial_f_test_diabetes(self, src, reference) -> None:
        # Reference: statsmodels compare_f_test (target ~ bmi + bp + C(sex) proti
        # target ~ bmi), p-hodnota z rozdělení F; knihovna nahrazena uloženými čísly.
        sse_r, df_r = reference["diabetes_reduced"]
        _, _, _, sse_f, df_f = reference["diabetes_full"]
        result = src.partial_f_test(float(sse_r), float(df_r), float(sse_f), float(df_f),
                                    stored_lib(reference))
        assert_close([result.statistic, result.df1, result.df2, result.pvalue],
                     reference["diabetes_ftest"], 1e-9)

    @student_task
    def test_partial_f_equals_t_squared(self, src, reference) -> None:
        # Jediná přidaná proměnná: F = t² jejího koeficientu (statsmodels).
        f, q, df, p, t, sse_f = reference["diabetes_ftest_bp"]
        sse_r, df_r = reference["diabetes_reduced"]
        result = src.partial_f_test(float(sse_r), float(df_r), float(sse_f), float(df),
                                    stored_lib(reference))
        assert result.statistic == pytest.approx(float(t) ** 2, rel=1e-9)
        assert result.pvalue == pytest.approx(float(p), rel=1e-9)

    def test_partial_f_rejects_invalid(self, src, reference) -> None:
        lib = stored_lib(reference)
        with pytest.raises(ValueError):
            src.partial_f_test(10.0, 5.0, 8.0, 5.0, lib)      # stejné df
        with pytest.raises(ValueError):
            src.partial_f_test(8.0, 5.0, 10.0, 4.0, lib)      # větší SSE většího modelu


class TestCollinearity:
    """src/collinearity.py: VIF (úkol 5) a modely Longley."""

    @student_task
    def test_vif_longley(self, src, reference) -> None:
        # Reference: statsmodels variance_inflation_factor s konstantou. Data Longley jsou
        # špatně podmíněná (číslo podmíněnosti 4,9e9), tolerance proto 1e-7.
        frame = load_longley()
        values = src.vif(frame[["GNPDEFL", "GNP", "UNEMP", "ARMED", "POP", "YEAR"]].to_numpy())
        assert_close(values, reference["longley_vif"], 1e-7)

    @student_task
    def test_vif_synthetic(self, src, reference) -> None:
        values = src.vif(reference["vif_matrix"])
        assert_close(values, reference["vif_synthetic"], 1e-9)
        assert np.all(values >= 1.0)

    @student_task
    def test_vif_two_columns(self, src, reference) -> None:
        # Dva sloupce: oba mají týž VIF (statsmodels variance_inflation_factor).
        assert_close(src.vif(reference["vif_matrix"][:, :2]), reference["vif_two_columns"], 1e-9)

    def test_vif_rejects_invalid(self, src) -> None:
        with pytest.raises(ValueError):
            src.vif(np.ones((10, 1)))
        with pytest.raises(ValueError):
            src.vif(np.ones((3, 2)))

    def test_longley_models(self, src, reference) -> None:
        # GNP: v jednoduché regresi kladná a významná směrnice, ve vícenásobné záporná
        # a nevýznamná (statsmodels).
        report = src.longley_models(load_longley(), ("GNPDEFL", "GNP", "UNEMP", "ARMED",
                                                     "POP", "YEAR"), "GNP")
        assert_close([report.simple.estimate, report.simple.pvalue, report.multiple.estimate,
                      report.multiple.pvalue], reference["longley_gnp"], 1e-8)
        assert report.strongest_pair[:2] == ("GNP", "YEAR")


class TestPowerLaw:
    """src/power_law.py: log–log model kyvadla a test směrnice (úkol 6)."""

    @student_task
    @pytest.mark.parametrize("name", ("linear", "negative", "loglog"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_slope_test(self, src, reference, name, alternative) -> None:
        # Reference: statsmodels t_test (statistika), p-hodnota z rozdělení t; regrese
        # a p-hodnota z uložených čísel (stored_lib).
        x, y = pair(reference, name)
        fit = stored_fit(reference, name)
        for k, slope0 in enumerate(reference["slopes0"]):
            result = src.slope_test(fit, float(slope0), alternative, stored_lib(reference))
            assert_close([result.statistic, result.df, result.pvalue],
                         reference[f"slopetest_{name}_{alternative}_{k}"], 1e-9)

    def test_g_from_intercept(self, src) -> None:
        # e^{b0} = 2π/√g: pro g = 9,81 je b0 = ln(2π) − ln(9,81)/2.
        power = lab_module("src.power_law")
        b0 = math.log(2 * math.pi) - 0.5 * math.log(9.81)
        assert power.g_from_intercept(b0) == pytest.approx(9.81, rel=1e-14)

    def test_fit_power_law_uses_logs(self, reference) -> None:
        power = lab_module("src.power_law")
        x, y = pair(reference, "pendulum")
        # Regrese logaritmů: uložená regrese dvojice loglog se najde jen pro ln L a ln T.
        fit = power.fit_power_law(x, y, stored_lib(reference))
        assert_close([fit.slope, fit.intercept], reference["fit_loglog_two-sided"][:2])
        with pytest.raises(ValueError):
            power.fit_power_law(np.array([0.0, 1.0, 2.0]), np.array([1.0, 2.0, 3.0]),
                                stored_lib(reference))


class TestCoverage:
    """src/coverage.py: simulace pokrytí intervalů (předvyplněná, s knihovnou)."""

    @student_task
    def test_coverage_near_nominal(self, src, spst_lib) -> None:
        # 2000 opakování: Monte Carlo chyba podílu √(0,95·0,05/2000) = 0,0049; tolerance
        # 4 chyby. IS pro střední hodnotu pokrývá nové pozorování zřetelně méně často.
        summary = src.simulate_coverage(np.random.default_rng(5), (0.0, 2.0, 4.0, 6.0, 8.0), 3,
                                        200.0, 12.0, 15.0, 5.0, 2000, 0.95, spst_lib)
        mean, prediction, mean_new = summary.rows
        assert mean.deviation <= 4 and prediction.deviation <= 4
        assert mean_new.fraction < 0.7 and summary.n == 15 and summary.mean_target == 260.0

    @student_task
    def test_uses_injected_generator(self, src, spst_lib) -> None:
        args = ((0.0, 1.0, 2.0), 2, 0.0, 1.0, 1.0, 1.0, 100, 0.9, spst_lib)
        first = src.simulate_coverage(np.random.default_rng(3), *args)
        second = src.simulate_coverage(np.random.default_rng(3), *args)
        assert first == second


@pytest.fixture
def extensions():
    """Modul src/extensions.py (rozšiřující úkoly)."""
    return lab_module("src.extensions")


class TestExtensions:
    """src/extensions.py: rozšiřující úkoly (nepovinné)."""

    @extension_task
    @pytest.mark.parametrize("name", PAIRS)
    def test_working_hotelling(self, extensions, spst_lib, reference, name) -> None:
        # Reference: statsmodels se_mean a scipy.stats.f.ppf.
        x, y = pair(reference, name)
        fit = stored_fit(reference, name)
        for k, x0 in enumerate(reference[f"x0_{name}"]):
            assert_close(extensions.working_hotelling(fit, float(x0)), reference[f"wh_{name}"][k])

    @extension_task
    @pytest.mark.parametrize("name", PAIRS)
    def test_cooks_distance(self, extensions, reference, name) -> None:
        # Reference: statsmodels OLSInfluence.cooks_distance.
        x, y = pair(reference, name)
        assert_close(extensions.cooks_distance(x, y), reference[f"cooks_{name}"], 1e-8)

    @extension_task
    @pytest.mark.parametrize("name", PAIRS)
    def test_breusch_pagan(self, extensions, reference, name) -> None:
        # Reference: statsmodels het_breuschpagan (robust=True, n·R²).
        x = reference[f"x_{name}"]
        assert_close(extensions.breusch_pagan(x, reference[f"resid_{name}"]),
                     reference[f"bp_{name}"], 1e-8)


class TestLibraryCheck:
    """utils/library_check.py: fáze Kontrola knihovny (scipy, statsmodels a uložená čísla
    jen ke kontrole, výsledek se dál nepoužívá)."""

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
        # p-hodnota směrnice ukázky skoku a rozběhu je řádu 1e-7: jednostranná
        # a oboustranná se liší dvakrát, chybná p-hodnota se tedy odhalí.
        cfg = load_config(LAB / "config.yaml")
        rtol, atol = cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol
        one = float(reference["fit_runup_greater"][3])
        two = float(reference["fit_runup_two-sided"][3])
        assert difference(two, one, atol) == pytest.approx(0.5, rel=1e-6)
        case = CheckCase("regression.linregress", "scipy.stats.linregress",
                         lambda: two, lambda: one)
        assert check_library([case], rtol, atol)[0].status == "rozdíl"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"describe": ("mean", "var"), "tables": ("critical_value", "p_value"),
                   "regression": ("linregress", "mean_interval", "prediction_interval")}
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
        # Medián místo průměru, regrese se směrnicí o 1 větší (uložená regrese) a konstantní
        # „interval“: kontrola je odhalí.
        stored = stored_lib(reference).regression.linregress

        def shifted(x, y, alternative="two-sided"):
            return dataclasses.replace(stored(x, y, alternative),
                                       slope=stored(x, y, alternative).slope + 1.0)

        lib = self.fake_lib(mean=lambda x: float(np.median(x)), linregress=shifted)
        results = {r.function: r for r in check_library(library_cases(lib, reference),
                                                        1e-9, 1e-12)}
        for name in ("describe.mean", "regression.linregress"):
            assert results[name].status == "rozdíl", name
        # Intervaly dostanou uloženou regresi, ne výsledek studentovy linregress:
        # konstantní „interval“ se odhalí, i když linregress není hotová.
        lib = self.fake_lib(
            mean_interval=lambda fit, x0, level, alternative: core.ConfidenceInterval(0.0, 1.0))
        results = {r.function: r for r in check_library(library_cases(lib, reference),
                                                        1e-9, 1e-12)}
        assert results["regression.linregress"].status == "není hotová"
        assert results["regression.mean_interval"].status == "rozdíl"
        assert results["regression.mean_interval"].reference.startswith("statsmodels")

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert {r.status for r in results} == {"shoda"}, results
        assert [r.function for r in results] == list(ORDER)
        sources = {r.function: r.reference for r in results}
        assert sources["regression.linregress"].startswith("scipy.stats.linregress")
        assert sources["tables.p_value"].startswith("uloženým číslům")


class TestPipeline:
    """Vstupní skript cviceni_10.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    @pytest.mark.parametrize("source, measurement", [("public", "runup"),
                                                     ("board", "runup"),
                                                     ("board", "pendulum")])
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys, source,
                       measurement) -> None:
        require_tasks()
        entry.main(make_config({"data": {"source": source, "measurement": measurement}}))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL", "mimo toleranci"):
            assert marker not in out
        assert out.count(" shoda, ") == len(ORDER)            # fáze 9: všech 7 funkcí
        for name in (f"band_{source}", f"residuals_{source}", "pendulum_loglog"):
            assert (tmp_path / "graphs" / f"{name}.png").is_file(), name

    def test_unfinished_run_has_no_traceback(self, entry, no_plots, make_config, capsys) -> None:
        # Platí pro řešení i studentskou verzi: žádný traceback ani chyba implementace,
        # nedokončené úkoly jen hláškou „Úkol: …“, fáze 9 proběhne vždy.
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        for line in out.splitlines():
            if line.startswith("[NENI HOTOVO]"):
                assert line.startswith("[NENI HOTOVO] Úkol: ")
        assert "Tolerance: relativně" in phase_blocks(out)[9]

    @student_task
    @pytest.mark.parametrize("target, label, skipped, line_only", [
        ("spst_lib.describe.mean", "describe.mean", {2, 3, 4, 7, 8}, set()),
        ("spst_lib.describe.var", "describe.var", {2, 3, 4, 7, 8}, set()),
        ("spst_lib.tables.critical_value", "tables.critical_value", set(), {2}),
        ("spst_lib.tables.p_value", "tables.p_value", {2, 3, 4, 7, 8}, {5}),
        ("spst_lib.regression.linregress", "regression.linregress", {2, 3, 4, 7, 8}, set()),
        ("spst_lib.regression.mean_interval", "regression.mean_interval", {3, 8}, set()),
        ("spst_lib.regression.prediction_interval", "regression.prediction_interval", {8},
         {3}),
        ("cviceni_10.partial_f_test", None, set(), {5}),
        ("cviceni_10.vif", None, set(), {6}),
        ("cviceni_10.slope_test", None, set(), {7}),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, no_plots, make_config, monkeypatch, capsys,
                                               target, label, skipped, line_only) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají, ostatní fáze doběhnou a fáze 9 ji vypíše jako nedokončenou. Nedokončený
        # kritický obor, predikční interval, F-test, VIF nebo test směrnice vynechají jen
        # svůj řádek.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")
        monkeypatch.setattr(target, unfinished)
        entry.main(make_config({"coverage": {"reps": 100}}))
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        assert out.count("[NENI HOTOVO] Úkol: testovací nedokončená funkce.") == 1
        blocks = phase_blocks(out)
        assert {phase for phase, text in blocks.items() if "[PRESKOCENO]" in text} \
            == skipped | line_only
        for phase in skipped:
            assert f"[PRESKOCENO] Fáze {phase}: výpočet nepokračuje" in blocks[phase]
        for phase in line_only - skipped:
            assert f"[PRESKOCENO] Fáze {phase}: " in blocks[phase]
            assert "výpočet nepokračuje" not in blocks[phase]
        library = [line for line in blocks[9].splitlines() if " není hotová" in line]
        if label:
            assert f"{label:<31} není hotová: testovací nedokončená funkce." in library
        else:
            assert library == []

    @student_task
    def test_public_results(self, entry, no_plots, make_config, reference, capsys) -> None:
        require_tasks()
        cfg = load_config(make_config())
        data = entry.phase_1_data(cfg)
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        report = entry.phase_2_regression(cfg, data.main, lib, tasks)
        assert_close(fit_numbers(report.fit), reference["diabetes_fit_two-sided"])
        rows = entry.phase_3_intervals(cfg, data.main, report, lib, tasks)
        assert [row.extrapolation for row in rows] == [False, True]
        for k, row in enumerate(rows):
            assert_close(row.mean, reference["diabetes_mean_two-sided"][k])
            assert_close(row.observation, reference["diabetes_pred_two-sided"][k])
        diagnostics = entry.phase_4_diagnostics(cfg, data.main, report)
        assert_close([diagnostics.shapiro_pvalue, diagnostics.bp_statistic,
                      diagnostics.bp_pvalue], reference["diabetes_diagnostics"], 1e-8)
        assert entry.phase_5_multiple(cfg, data.diabetes, lib, tasks) is not None
        out = capsys.readouterr().out
        assert "H1: beta1 ≠ 0" in out and "(EXTRAPOLACE: mimo naměřený rozsah x)" in out
        assert "F = 20.39, df = (2, 438)" in out

    @student_task
    @pytest.mark.parametrize("measurement", MEASUREMENTS)
    def test_board_uses_example_with_notice(self, entry, no_plots, make_config, reference, capsys,
                                            measurement) -> None:
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board",
                                                "measurement": measurement}}))
        data = entry.phase_1_data(cfg)
        assert "Upozornění" in capsys.readouterr().out
        report = entry.phase_2_regression(cfg, data.main, spst_lib_module(), UnfinishedTasks())
        assert report.alternative == "greater"
        assert_close(fit_numbers(report.fit), reference[f"fit_{measurement}_greater"])

    @student_task
    def test_power_law_phase(self, entry, no_plots, make_config, reference, capsys) -> None:
        require_tasks()
        cfg = load_config(make_config())
        data = entry.phase_1_data(cfg)
        report = entry.phase_7_power_law(cfg, data.pendulum, spst_lib_module(),
                                         UnfinishedTasks())
        assert_close(fit_numbers(report.fit), reference["fit_loglog_two-sided"])
        out = capsys.readouterr().out
        assert "H0: b = 0.5, H1: b ≠ 0.5" in out

    @student_task
    def test_coverage_threshold_from_config(self, entry, make_config, capsys) -> None:
        # Práh diagnostics.mc_tolerance se čte z konfigurace: s prahem 1e-6 násobku
        # Monte Carlo chyby jsou oba intervaly mimo toleranci.
        require_tasks()
        cfg = load_config(make_config({"diagnostics": {"mc_tolerance": 1e-6}}))
        summary = entry.phase_8_coverage(cfg, np.random.default_rng(cfg.seed),
                                         spst_lib_module(), UnfinishedTasks())
        out = capsys.readouterr().out
        assert summary is not None, out
        assert out.count("mimo toleranci") == 2

    def test_broken_measurement_reports_error(self, entry, no_plots, make_config, tmp_path: Path,
                                              capsys) -> None:
        # Chybný soubor měření: fáze 1 ohlásí chybu dat a fáze 2 až 4 se přeskočí; ostatní
        # fáze na tom nezávisejí (ve studentské verzi se přeskakují kvůli úkolům).
        own = tmp_path / "own" / "runup.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,run_up_m,jump_cm\n1,0,abc\n2,2,190\n3,4,210\n",
                       encoding="utf-8")
        entry.main(make_config({"data": {"source": "board"}, "coverage": {"reps": 100}}))
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "[CHYBA DAT] Soubor runup.csv" in blocks[1]
        assert "[PRESKOCENO] Fáze 2 nemá data z fáze 1." in blocks[2]
        assert "[PRESKOCENO] Fáze 3: výpočet nepokračuje" in blocks[3]
        assert "Traceback" not in out

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"seed": -1}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] seed" in capsys.readouterr().out
