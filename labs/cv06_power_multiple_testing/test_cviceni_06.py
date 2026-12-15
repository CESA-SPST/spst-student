# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 09:12:40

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
    Testy cvičení 6. Knihovna spst_lib se porovnává s hodnotami uloženými
    v test_data/reference_cv06.npz (scipy.stats a statsmodels); testy nedokončených
    úkolů jsou označené xfail. Pipeline počítá vždy knihovnou spst_lib (záložní výpočet
    není): testy pipeline, které potřebují studentovy funkce, volají nejdřív
    require_tasks() a ve studentské verzi jsou xfail. Přeskočení přesně závislých fází
    se testuje v řešení s jednou funkcí nahrazenou nedokončenou. Vstupní skript, src
    a spst_lib se načítají až ve fixtures (lab_module), takže syntaktická chyba ve vašem
    souboru shodí jen testy, které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestDescribe, TestTables, TestOnesample,
    TestPower, TestBinomtest, TestMultiple, TestGroup, TestSimulation, TestExtensions
    (rozšiřující úkoly, nepovinné), TestLibraryCheck, TestPipeline.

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
from statsmodels.stats.multitest import multipletests as statsmodels_multipletests
from statsmodels.stats.power import NormalIndPower, TTestPower

from dataio import load_config, load_measurement, read_successes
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
STATSMODELS = {"two-sided": "two-sided", "greater": "larger", "less": "smaller"}
METHODS = ("bonferroni", "holm", "fdr_bh")
SAMPLES = ("normal", "small")                   # výběry v referenci
PVALUE_SETS = ("uniform", "signal", "ties")     # sady p-hodnot v referenci
# Vzorce, scipy.stats a statsmodels počítají stejné veličiny jiným pořadím operací;
# rozdíl je zaokrouhlovací chyba (řádově 1e-14 relativně). Tolerance 1e-12 ji pokryje
# s rezervou.
RTOL = 1e-12
# Rozsah výběru v referenci je kořen rovnice síla(n) = požadovaná síla (brentq,
# xtol 1e-13); rozsah je přitom citlivý na zaokrouhlení síly (dn/dsíla je řádově
# 1e3), proto tolerance 1e-10.
RTOL_SOLVED = 1e-10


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
    """Vstupní skript cviceni_06.py."""
    return lab_module("cviceni_06")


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

    Klíče: x_<v>, mean_<v>, var_<v>, var0_<v>, ttest_<v>_<alt> = [statistic, df, pvalue]
    pro výběry <v> (normal, small; H0: μ = 0,5); crit_<norm|t>_<alt> tvaru (alpha, 2),
    pval_<norm|t>_<alt>, statistics, alphas, df_t; power_cases (d, n1, alpha, ratio)
    a power_<alt>; nobs_cases (|d|, síla, alpha, ratio) a nobs_<alt>; binom_cases
    (k, n, p) a binom_<alt>; fwer_cases (alpha, m) a fwer; pvals_<s>, adj_<metoda>_<s>,
    reject_<metoda>_<s> pro sady <s> (uniform, signal, ties) a metody bonferroni, holm,
    fdr_bh, sidak; multiple_alpha; binom_power_cases, binom_power_alternatives,
    binom_power; effect_cases, effect_<alt>; samples, pvalue_sets, source.
    """
    with np.load(LAB / "test_data" / "reference_cv06.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def assert_close(actual, expected, rtol: float = RTOL) -> None:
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


def scipy_ttest_1samp(x: np.ndarray, popmean: float, alternative: str):
    """Hotový jednovýběrový t-test ze scipy se signaturou úkolu ttest_1samp."""
    return stats.ttest_1samp(x, popmean, alternative=alternative)


def statsmodels_tests(pvals: np.ndarray, alpha: float, method: str) -> SimpleNamespace:
    """Hotové korekce ze statsmodels se signaturou funkce multiple.multipletests."""
    reject, corrected = statsmodels_multipletests(pvals, alpha, method)[:2]
    return SimpleNamespace(reject=reject, pvals_corrected=corrected)


def require_tasks() -> None:
    """Zavolá všechny úkoly cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    x = np.array([1.0, 2.0, 4.0])
    lib.describe.mean(x)
    lib.describe.var(x, 1)
    lib.tables.critical_value("norm", 0.05, "two-sided")
    lib.tables.p_value("t", 1.0, "two-sided", 2)
    lib.onesample.ttest_1samp(x, 2.0, "two-sided")
    lib.power.z_power(0.5, 10, 0.05, 0.0, "two-sided")
    lib.power.z_sample_size(0.5, 0.8, 0.05, 0.0, "two-sided")
    lib.power.binomtest(3, 10, 0.5, "two-sided")
    lib.multiple.fwer(0.05, 3)
    for method in METHODS:
        getattr(lib.multiple, method)(np.array([0.01, 0.2, 0.04]))
    rng = np.random.default_rng(0)
    src.PowerStudy(scipy_ttest_1samp, 3, 0.0, 1.0, 0.05, "two-sided").replicate(rng)
    src.OptionalStoppingStudy(scipy_ttest_1samp, 3, 1, 4, 0.05).replicate(rng)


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


def _close_figure(fig, path: Path, dpi: int) -> Path:
    """Náhrada dataio.plotting._save, která graf zavře bez uložení."""
    import matplotlib.pyplot as plt
    plt.close(fig)
    return Path(path)


@pytest.fixture
def make_config(tmp_path: Path):
    """Vrátí funkci, která zapíše kopii config.yaml se změnami do tmp_path. Výchozí změny:
    absolutní cesty k ukázkovým datům a k referenci, vlastní data v tmp_path/own
    (neexistují), grafy do tmp_path/graphs s rozlišením 30 dpi, jedna křivka síly (n = 20),
    simulace síly jen pro δ = 0 a 6 cm a 20 replikací všech simulací (rychlost; přesnost
    simulací ověřuje třída TestSimulation)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"power": {"curve_nobs": [20]},
                      "simulation": {"deltas": [0.0, 6.0], "repetitions": 20},
                      "multiple_testing": {"repetitions": 20},
                      "p_hacking": {"repetitions": 20}, "plotting": {"dpi": 30},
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
        meas = cfg.measurement
        assert (meas.trials, meas.p0, meas.alternative, meas.alpha) == \
            (20, 0.5, "two-sided", 0.05)
        assert cfg.paths.own_file == LAB / "data" / "own" / "measurement.csv"
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv06.npz"
        assert cfg.power.effect_size == pytest.approx(0.4)
        assert cfg.multiple_testing.methods == METHODS
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)
        assert cfg.plotting.curve_points == 31

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"measurement": {"trials": 0}}, "measurement.trials"),
        ({"measurement": {"p0": 1.0}}, "measurement.p0"),
        ({"measurement": {"alternative": "left"}}, "measurement.alternative"),
        ({"power": {"alpha": 1.5}}, "power.alpha"),
        ({"power": {"alfa": 0.05}}, "power.alfa"),
        ({"power": {"target_power": 0.01}}, "power.target_power"),
        ({"power": {"delta": 0.0}}, "power.delta"),
        ({"power": {"alternative": "less"}}, "power.delta"),   # δ > 0 proti less
        ({"power": {"nobs": 1}}, "power.nobs"),
        ({"power": {"curve_nobs": []}}, "power.curve_nobs"),
        ({"power": {"sigma": 0.0}}, "power.sigma"),
        ({"simulation": {"repetitions": 0}}, "simulation.repetitions"),
        ({"simulation": {"deltas": [0.0, "x"]}}, r"simulation.deltas\[1\]"),
        ({"multiple_testing": {"methods": ["holm", "hommel"]}},
         r"multiple_testing.methods\[1\]"),
        ({"multiple_testing": {"m_false": 21}}, "multiple_testing.m_false"),
        ({"p_hacking": {"n_max": 5}}, "p_hacking.n_max"),
        ({"p_hacking": {"n_step": 0}}, "p_hacking.n_step"),
        ({"seed": -1}, "seed"),
        ({"seed": 1.5}, "seed"),
        ({"diagnostics": {"mc_tolerance": 0}}, "diagnostics.mc_tolerance"),
        ({"plotting": {"figsize": [8.0]}}, "plotting.figsize"),
        ({"plotting": {"curve_points": 1}}, "plotting.curve_points"),
        ({"plotting": {"curve_points": 20.5}}, "plotting.curve_points"),
    ])
    def test_invalid_values_rejected(self, make_config, changes, key) -> None:
        with pytest.raises(ValueError, match=key.replace(".", r"\.")):
            load_config(make_config(changes))

    def test_missing_key_rejected(self, make_config) -> None:
        path = make_config()
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        del raw["p_hacking"]["n_step"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"p_hacking\.n_step"):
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
    """Počty úspěchů, ukázková data a šablona (dataio/loader.py)."""

    def test_example_matches_template_header(self) -> None:
        template = (LAB / "data" / "measurement_template.csv").read_text("utf-8")
        example = (LAB / "data" / "measurement_example.csv").read_text("utf-8")
        assert example.splitlines()[0] == template.strip()

    def test_example_regenerates(self) -> None:
        # Ukázková data vyrobil skript data/make_example.py se seedem v hlavičce.
        spec = importlib.util.spec_from_file_location("make_example",
                                                      LAB / "data" / "make_example.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert module.make().to_csv(index=False, lineterminator="\n") == \
            (LAB / "data" / "measurement_example.csv").read_text("utf-8")

    def test_fallback_to_example(self, tmp_path: Path) -> None:
        # Ukázka: 16 osob, každá 20 pokusů (README, sekce Data).
        data = load_measurement(tmp_path / "missing.csv",
                                LAB / "data" / "measurement_example.csv", 20)
        assert data.counts.size == 16 and data.counts.dtype.kind == "i"
        assert np.all((data.counts >= 0) & (data.counts <= 20))
        assert data.notice is not None and "Upozornění" in data.notice

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,successes\n1,7\n2,16\n3,11\n", encoding="utf-8")
        data = load_measurement(own, LAB / "data" / "measurement_example.csv", 20)
        np.testing.assert_array_equal(data.counts, [7, 16, 11])
        assert data.notice is None and data.trials == 20

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError, match="žádný řádek"):
            read_successes(LAB / "data" / "measurement_template.csv", 20)

    @pytest.mark.parametrize("value", ("x", "21", "-1", "3.5", ""))
    def test_invalid_count_rejected(self, tmp_path: Path, value) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text(f"measurement_id,successes\n1,12\n2,{value}\n", encoding="utf-8")
        with pytest.raises(ValueError, match=r"řádcích \[3\]"):
            read_successes(own, 20)

    def test_missing_column_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,heads\n1,12\n", encoding="utf-8")
        with pytest.raises(ValueError, match="successes"):
            read_successes(own, 20)


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    def test_rejects_unknown_alternative(self, core) -> None:
        with pytest.raises(ValueError):
            core.check_alternative("left")

    @pytest.mark.parametrize("pvals", ([], [0.1, 1.2], [0.1, np.nan], [[0.1, 0.2]]))
    def test_rejects_invalid_pvalues(self, core, pvals) -> None:
        with pytest.raises(ValueError):
            core.as_pvalues(np.array(pvals))

    def test_result_fields(self, core) -> None:
        result = core.BinomTestResult(3, 10, 0.3, 0.34)
        assert astuple(result) == (3, 10, 0.3, 0.34)
        multiple = core.MultipleTestResult(np.array([True]), np.array([0.01]))
        assert multiple.reject[0] and multiple.pvals_corrected[0] == 0.01


class TestDescribe:
    """spst_lib/describe.py (modul ze cvičení 2): průměr a rozptyl."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_mean(self, spst_lib, reference, name) -> None:
        assert spst_lib.describe.mean(reference[f"x_{name}"]) == pytest.approx(
            float(reference[f"mean_{name}"]), rel=RTOL)

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("ddof", (0, 1))
    def test_var(self, spst_lib, reference, name, ddof) -> None:
        key = f"var_{name}" if ddof == 1 else f"var0_{name}"
        assert spst_lib.describe.var(reference[f"x_{name}"], ddof) == pytest.approx(
            float(reference[key]), rel=RTOL)


class TestTables:
    """spst_lib/tables.py (modul ze cvičení 5): kritické hodnoty a p-hodnoty."""

    @student_task
    @pytest.mark.parametrize("dist", ("norm", "t"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_critical_value(self, spst_lib, reference, dist, alternative) -> None:
        df = float(reference["df_t"]) if dist == "t" else None
        for j, alpha in enumerate(reference["alphas"]):
            assert_close(spst_lib.tables.critical_value(dist, float(alpha), alternative, df),
                         reference[f"crit_{dist}_{alternative}"][j])

    @student_task
    @pytest.mark.parametrize("dist", ("norm", "t"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_p_value(self, spst_lib, reference, dist, alternative) -> None:
        df = float(reference["df_t"]) if dist == "t" else None
        values = [spst_lib.tables.p_value(dist, float(s), alternative, df)
                  for s in reference["statistics"]]
        assert_close(values, reference[f"pval_{dist}_{alternative}"])


class TestOnesample:
    """spst_lib/onesample.py (modul ze cvičení 4): jednovýběrový t-test."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_ttest_1samp(self, spst_lib, reference, name, alternative) -> None:
        assert_close(spst_lib.onesample.ttest_1samp(reference[f"x_{name}"], 0.5, alternative),
                     reference[f"ttest_{name}_{alternative}"])


class TestPower:
    """spst_lib/power.py: síla z-testu a rozsah výběru."""

    @student_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_z_power(self, spst_lib, reference, alternative) -> None:
        # Reference: statsmodels NormalIndPower (ratio = 0 jeden výběr; make_reference.py
        # ověřilo jednovýběrové hodnoty přímým vzorcem).
        values = [spst_lib.power.z_power(d, n, a, r, alternative)
                  for d, n, a, r in reference["power_cases"]]
        assert_close(values, reference[f"power_{alternative}"])

    @student_task
    @pytest.mark.parametrize("alpha", (0.01, 0.05, 0.2))
    def test_no_effect_gives_alpha(self, spst_lib, alpha) -> None:
        for alternative in ALTERNATIVES:
            assert spst_lib.power.z_power(0.0, 17, alpha, 0.0, alternative) == \
                pytest.approx(alpha, rel=RTOL)

    @student_task
    def test_two_sided_counts_both_tails(self, spst_lib) -> None:
        # Oboustranná síla je v d symetrická a pro d ≠ 0 je větší než síla jednostranného
        # testu na hladině α/2 ve směru účinku (ten počítá jen jeden chvost).
        power = spst_lib.power
        for d in (0.1, 0.35):
            two = power.z_power(d, 12, 0.10, 0.0, "two-sided")
            assert two == pytest.approx(power.z_power(-d, 12, 0.10, 0.0, "two-sided"),
                                        rel=RTOL)
            assert two > power.z_power(d, 12, 0.05, 0.0, "greater")
            assert power.z_power(d, 12, 0.05, 0.0, "greater") == pytest.approx(
                power.z_power(-d, 12, 0.05, 0.0, "less"), rel=RTOL)

    @student_task
    def test_two_samples_use_effective_size(self, spst_lib) -> None:
        # Dva výběry po n1 mají n_ef = n1/2; n2 = 3·n1 dává n_ef = 3·n1/4.
        power = spst_lib.power
        assert power.z_power(0.3, 40, 0.05, 1.0, "two-sided") == pytest.approx(
            power.z_power(0.3, 20, 0.05, 0.0, "two-sided"), rel=RTOL)
        assert power.z_power(0.3, 40, 0.05, 3.0, "less") == pytest.approx(
            power.z_power(0.3, 30, 0.05, 0.0, "less"), rel=RTOL)

    @student_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_z_sample_size(self, spst_lib, reference, alternative) -> None:
        # Reference: kořen rovnice síla(n) = požadovaná síla (brentq na síle ze
        # statsmodels); jednostranně ho make_reference.py ověřilo přímým vzorcem.
        for (d, pw, a, r), expected in zip(reference["nobs_cases"],
                                           reference[f"nobs_{alternative}"]):
            effect = -d if alternative == "less" else d
            n = spst_lib.power.z_sample_size(effect, pw, a, r, alternative)
            assert n == pytest.approx(float(expected), rel=RTOL_SOLVED)

    @student_task
    def test_sample_size_reaches_power(self, spst_lib) -> None:
        power = spst_lib.power
        for d, target, ratio in ((0.22, 0.9, 0.0), (0.7, 0.55, 1.0), (-0.4, 0.8, 2.0)):
            n = power.z_sample_size(d, target, 0.05, ratio, "two-sided")
            assert power.z_power(d, n, 0.05, ratio, "two-sided") == pytest.approx(target,
                                                                                  rel=1e-12)

    @pytest.mark.parametrize("args", [
        (0.0, 0.8, 0.05, 0.0, "two-sided"),         # nulový účinek
        (-0.3, 0.8, 0.05, 0.0, "greater"),          # účinek proti směru alternativy
        (0.3, 0.03, 0.05, 0.0, "two-sided"),        # síla menší než alpha
        (0.3, 0.8, 0.05, -1.0, "two-sided"),        # záporný poměr rozsahů
        (0.3, 1.0, 0.05, 0.0, "two-sided"),         # síla 1
    ])
    def test_sample_size_rejects_invalid_input(self, spst_lib, args) -> None:
        with pytest.raises(ValueError):
            spst_lib.power.z_sample_size(*args)

    def test_power_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.power.z_power(0.3, 0, 0.05, 0.0, "two-sided")
        with pytest.raises(ValueError):
            spst_lib.power.z_power(0.3, 10, 0.05, 0.0, "larger")

    def test_effective_nobs(self, spst_lib) -> None:
        assert spst_lib.power.effective_nobs(30, 0.0) == 30.0
        assert spst_lib.power.effective_nobs(30, 2.0) == pytest.approx(20.0, rel=RTOL)


class TestBinomtest:
    """spst_lib/power.py: binomický test (konvence scipy.stats.binomtest)."""

    @student_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_binomtest(self, spst_lib, reference, alternative) -> None:
        for (k, n, p), expected in zip(reference["binom_cases"],
                                       reference[f"binom_{alternative}"]):
            result = spst_lib.power.binomtest(int(k), int(n), float(p), alternative)
            assert_close(result, [k, n, k / n, expected])

    @student_task
    def test_two_sided_sums_equally_likely_outcomes(self, spst_lib) -> None:
        # Při p = 0,5 je rozdělení symetrické: k a n − k mají stejnou p-hodnotu a výsledek
        # k = n/2 má p-hodnotu 1. Při p ≠ 0,5 není oboustranná p-hodnota dvojnásobkem
        # menšího chvostu.
        binomtest = spst_lib.power.binomtest
        for k in range(0, 9):
            assert binomtest(k, 16, 0.5).pvalue == pytest.approx(
                binomtest(16 - k, 16, 0.5).pvalue, rel=1e-9)
        assert binomtest(8, 16, 0.5).pvalue == pytest.approx(1.0, rel=RTOL)
        two = binomtest(13, 30, 0.3, "two-sided").pvalue
        assert two != pytest.approx(2 * binomtest(13, 30, 0.3, "greater").pvalue, rel=1e-3)

    @student_task
    def test_one_sided_tails(self, spst_lib) -> None:
        # P(X ≤ k) + P(X ≥ k) = 1 + P(X = k) > 1.
        binomtest = spst_lib.power.binomtest
        total = binomtest(4, 11, 0.35, "less").pvalue + binomtest(4, 11, 0.35, "greater").pvalue
        assert 1.0 < total < 2.0

    @pytest.mark.parametrize("args", [(5, 4, 0.5), (-1, 4, 0.5), (2.0, 4, 0.5), (2, 4, 1.0),
                                      (2, 0, 0.5)])
    def test_rejects_invalid_input(self, spst_lib, args) -> None:
        with pytest.raises(ValueError):
            spst_lib.power.binomtest(*args)


class TestMultiple:
    """spst_lib/multiple.py: FWER a korekce Bonferroni, Holm, Benjamini–Hochberg."""

    @student_task
    def test_fwer(self, spst_lib, reference) -> None:
        values = [spst_lib.multiple.fwer(float(a), int(m)) for a, m in reference["fwer_cases"]]
        assert_close(values, reference["fwer"])

    @student_task
    @pytest.mark.parametrize("name", PVALUE_SETS)
    @pytest.mark.parametrize("method", METHODS)
    def test_corrections(self, spst_lib, reference, name, method) -> None:
        # Reference: statsmodels multipletests (u fdr_bh shodně i
        # scipy.stats.false_discovery_control).
        adjusted = getattr(spst_lib.multiple, method)(reference[f"pvals_{name}"])
        assert_close(adjusted, reference[f"adj_{method}_{name}"])

    @student_task
    @pytest.mark.parametrize("name", PVALUE_SETS)
    @pytest.mark.parametrize("method", METHODS)
    def test_multipletests_decisions(self, spst_lib, reference, name, method) -> None:
        result = spst_lib.multiple.multipletests(reference[f"pvals_{name}"],
                                                 float(reference["multiple_alpha"]), method)
        np.testing.assert_array_equal(result.reject, reference[f"reject_{method}_{name}"])
        assert_close(result.pvals_corrected, reference[f"adj_{method}_{name}"])

    @student_task
    def test_order_and_strictness(self, spst_lib, reference) -> None:
        # Upravené p-hodnoty nezávisí na pořadí testů (permutace vstupu permutuje
        # výstup) a platí p ≤ BH ≤ Holm ≤ Bonferroni.
        multiple = spst_lib.multiple
        pvals = reference["pvals_signal"]
        order = np.random.default_rng(1).permutation(pvals.size)
        adjusted = {method: getattr(multiple, method)(pvals) for method in METHODS}
        for method in METHODS:
            assert_close(getattr(multiple, method)(pvals[order]), adjusted[method][order])
        assert np.all(pvals <= adjusted["fdr_bh"] + 1e-15)
        assert np.all(adjusted["fdr_bh"] <= adjusted["holm"] + 1e-15)
        assert np.all(adjusted["holm"] <= adjusted["bonferroni"] + 1e-15)

    def test_unknown_method_rejected(self, spst_lib) -> None:
        with pytest.raises(ValueError, match="hommel"):
            spst_lib.multiple.multipletests(np.array([0.01, 0.2]), 0.05, "hommel")

    def test_fwer_rejects_invalid_input(self, spst_lib) -> None:
        for args in ((0.05, 0), (0.05, 2.5), (1.2, 3)):
            with pytest.raises(ValueError):
                spst_lib.multiple.fwer(*args)


class TestGroup:
    """src/binomial.py: kritický obor a skutečná hladina binomického testu."""

    @staticmethod
    def scipy_lib() -> SimpleNamespace:
        """Podvržená knihovna: binomický test a pravděpodobnosti ze scipy."""
        def binomtest(k, n, p, alternative):
            return stats.binomtest(k, n, p, alternative=alternative)
        return SimpleNamespace(power=SimpleNamespace(
            binomtest=binomtest, binom_pmf=lambda n, p: stats.binom.pmf(np.arange(n + 1), n, p)))

    @pytest.mark.parametrize("trials, p0, alternative", [
        (12, 0.5, "two-sided"), (30, 0.3, "greater"), (25, 0.6, "less"), (16, 0.5, "less")])
    def test_region_and_level(self, src, trials, p0, alternative) -> None:
        lib = self.scipy_lib()
        region = src.rejection_set(lib.power.binomtest, trials, p0, 0.05, alternative)
        pvalues = [stats.binomtest(k, trials, p0, alternative=alternative).pvalue
                   for k in range(trials + 1)]
        assert list(region) == [k for k, p in enumerate(pvalues) if p <= 0.05]
        level = src.actual_level(lib.power.binom_pmf(trials, p0), region)
        assert 0.0 < level <= 0.05
        assert level == pytest.approx(float(np.sum(stats.binom.pmf(region, trials, p0))),
                                      rel=RTOL)

    def test_analyze_group(self, src) -> None:
        counts = np.array([3, 10, 17, 9])
        report = src.analyze_group(self.scipy_lib(), counts, 20, 0.5, 0.05, "two-sided")
        assert report.rejections == 2
        assert report.pvalues[1] == pytest.approx(1.0)


class TestSimulation:
    """src/monte_carlo.py: síla t-testu, korekce a p-hacking simulací (generátor a funkce
    testu jsou hotové ze scipy a statsmodels)."""

    def test_exact_t_power(self, src) -> None:
        # Přesná síla t-testu proti statsmodels TTestPower (také necentrální t).
        for delta, alternative in ((1.5, "two-sided"), (2.0, "greater"), (-1.0, "less")):
            expected = TTestPower().power(delta / 4.0, 15, 0.05,
                                          alternative=STATSMODELS[alternative])
            assert src.exact_t_power(delta, 4.0, 15, 0.05, alternative) == pytest.approx(
                float(expected), rel=1e-9)

    @student_task
    def test_power_study(self, src) -> None:
        # Podíl zamítnutí odhaduje sílu: při δ = 0 hladinu α, při δ = 2, σ = 4, n = 15
        # přesnou sílu t-testu (necentrální t, exact_t_power). Monte Carlo chyba
        # podílu je √(p(1 − p)/N), N = 500; tolerance 4 chyby (správná implementace ji
        # překročí s pravděpodobností řádu 1e-4). Seed je pevný.
        repetitions = 500
        rng = np.random.default_rng(20261222)
        for delta in (0.0, 2.0):
            study = src.PowerStudy(scipy_ttest_1samp, 15, delta, 4.0, 0.05, "two-sided")
            results = study.run(rng, repetitions)
            assert results.shape == (repetitions,) and set(np.unique(results)) <= {0.0, 1.0}
            exact = src.exact_t_power(delta, 4.0, 15, 0.05, "two-sided")
            assert abs(src.rejection_rate(results) - exact) <= \
                4 * src.mc_standard_error(exact, repetitions)

    @student_task
    def test_power_study_uses_injected_generator(self, src) -> None:
        study = src.PowerStudy(scipy_ttest_1samp, 6, 1.0, 1.0, 0.1, "greater")
        first = study.run(np.random.default_rng(3), 40)
        second = study.run(np.random.default_rng(3), 40)
        np.testing.assert_array_equal(first, second)
        # Jeden výběr na replikaci: generátor se posune přesně o n hodnot.
        rng, check = np.random.default_rng(4), np.random.default_rng(4)
        study.replicate(rng)
        check.normal(size=6)
        assert rng.normal() == check.normal()

    def test_multiple_outcomes_exact(self, src) -> None:
        # Pět nezávislých veličin, H0 platí u všech: P(aspoň jedno p ≤ α) = 1 − (1 − α)^5.
        # Tolerance 4 Monte Carlo chyby, N = 200.
        repetitions = 200
        study = src.MultipleOutcomesStudy(scipy_ttest_1samp, 10, 5, 0.05)
        rate = src.rejection_rate(study.run(np.random.default_rng(11), repetitions))
        exact = 1 - 0.95 ** 5
        assert abs(rate - exact) <= 4 * src.mc_standard_error(exact, repetitions)

    @student_task
    def test_optional_stopping(self, src) -> None:
        # Jediné nahlédnutí (n_start = n_max) je obyčejný test s hladinou α; víc
        # nahlédnutí podíl zamítnutí zvýší (na stejných datech nemůže klesnout, a protože
        # všechna data vznikají najednou, jsou při stejném seedu stejná). Tolerance
        # 4 Monte Carlo chyby; hladina jednoho testu z N = 200, srovnání nahlížení z N = 400.
        repetitions = 400
        single = src.OptionalStoppingStudy(scipy_ttest_1samp, 30, 5, 30, 0.05)
        rate = src.rejection_rate(single.run(np.random.default_rng(12), 200))
        assert abs(rate - 0.05) <= 4 * src.mc_standard_error(0.05, 200)
        last_only = src.OptionalStoppingStudy(scipy_ttest_1samp, 30, 30, 30, 0.05)
        looks = src.OptionalStoppingStudy(scipy_ttest_1samp, 6, 4, 30, 0.05)
        final = last_only.run(np.random.default_rng(13), repetitions)
        many = looks.run(np.random.default_rng(13), repetitions)
        assert set(np.unique(many)) <= {0.0, 1.0}
        assert np.all(many >= final)
        assert src.rejection_rate(many) > 0.05 + 4 * src.mc_standard_error(0.05, repetitions)

    @student_task
    def test_optional_stopping_draws_n_max_values(self, src) -> None:
        study = src.OptionalStoppingStudy(scipy_ttest_1samp, 5, 5, 20, 0.05)
        rng, check = np.random.default_rng(14), np.random.default_rng(14)
        study.replicate(rng)
        check.normal(size=20)
        assert rng.normal() == check.normal()

    def test_correction_study(self, src) -> None:
        # Korekci Benjaminiho–Hochberga dodá scipy.stats.false_discovery_control. FWER
        # a síla bez korekce a FDR metody BH mají přesné hodnoty (correction_reference).
        # Tolerance 4 Monte Carlo chyby (směrodatná chyba průměru replikací), N = 400.
        def scipy_bh(pvals, alpha, method):
            assert method == "fdr_bh"
            return SimpleNamespace(reject=stats.false_discovery_control(pvals) <= alpha)

        study = src.CorrectionStudy(scipy_bh, ("fdr_bh",), 12, 4, 2.5, 0.05)
        results = study.run(np.random.default_rng(15), 400)
        assert results.shape == (400, 2, 3)
        keys, columns = ("none", "fdr_bh"), {"fwer": 0, "fdr": 1, "power": 2}
        checked = 0
        for (method, quantity), exact in src.correction_reference(12, 4, 2.5, 0.05).items():
            if method not in keys:
                continue
            values = results[:, keys.index(method), columns[quantity]]
            error = values.std(ddof=1) / math.sqrt(values.size)
            assert abs(values.mean() - exact) <= 4 * error, (method, quantity)
            checked += 1
        assert checked == 3
        fwer, power = results[:, :, 0].mean(axis=0), results[:, :, 2].mean(axis=0)
        assert fwer[1] < fwer[0] and power[1] < power[0]

    def test_mc_standard_error(self, src) -> None:
        assert src.mc_standard_error(0.05, 2000) == pytest.approx(0.004873397, rel=1e-6)


@pytest.fixture
def extensions():
    """Modul src/extensions.py (rozšiřující úkoly)."""
    return lab_module("src.extensions")


class TestExtensions:
    """src/extensions.py: rozšiřující úkoly (nepovinné)."""

    @extension_task
    def test_binom_power(self, extensions, reference) -> None:
        # Reference: součet scipy.stats.binom.pmf přes kritický obor ze
        # scipy.stats.binomtest (test_data/make_reference.py).
        for (n, p0, p1, a), alt, expected in zip(reference["binom_power_cases"],
                                                 reference["binom_power_alternatives"],
                                                 reference["binom_power"]):
            assert extensions.binom_power(int(n), float(p0), float(p1), float(a), str(alt)) \
                == pytest.approx(float(expected), rel=RTOL)

    @extension_task
    @pytest.mark.parametrize("name", PVALUE_SETS)
    def test_sidak(self, extensions, reference, name) -> None:
        assert_close(extensions.sidak(reference[f"pvals_{name}"]),
                     reference[f"adj_sidak_{name}"], 1e-10)

    @extension_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_z_min_effect(self, extensions, reference, alternative) -> None:
        # Reference: kořen rovnice síla(d) = požadovaná síla (brentq na síle ze
        # statsmodels); tolerance jako u rozsahu výběru.
        for (n, pw, a, r), expected in zip(reference["effect_cases"],
                                           reference[f"effect_{alternative}"]):
            d = extensions.z_min_effect(float(n), float(pw), float(a), float(r), alternative)
            assert d == pytest.approx(float(expected), rel=RTOL_SOLVED)
            power = NormalIndPower().power(d, n, a, ratio=r,
                                           alternative=STATSMODELS[alternative])
            assert power == pytest.approx(float(pw), rel=1e-12)


class TestLibraryCheck:
    """utils/library_check.py: fáze Kontrola knihovny (scipy, statsmodels a uložená čísla
    jen ke kontrole, výsledek se dál nepoužívá)."""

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

    def test_decision_difference_detected(self) -> None:
        # Jiné rozhodnutí u jednoho testu (True místo False) je rozdíl, i když upravené
        # p-hodnoty souhlasí.
        corrected = np.array([0.01, 0.3])
        ours = SimpleNamespace(reject=np.array([True, True]), pvals_corrected=corrected)
        case = CheckCase("multiple.multipletests", "statsmodels multipletests",
                         lambda: (ours.reject, ours.pvals_corrected),
                         lambda: (np.array([True, False]), corrected))
        assert check_library([case], 1e-9, 1e-12)[0].status == "rozdíl"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"describe": ("mean", "var"), "tables": ("critical_value", "p_value"),
                   "onesample": ("ttest_1samp",),
                   "power": ("z_power", "z_sample_size", "binomtest"),
                   "multiple": ("fwer", "bonferroni", "holm", "fdr_bh", "multipletests")}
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

    def test_wrong_function_detected(self, reference) -> None:
        # Jednostranná síla místo oboustranné (jen jeden chvost na hladině α) a
        # Bonferroni bez ořezání na 1: kontrola je odhalí.
        def one_tail(d, n, a, r, alt):
            return float(NormalIndPower().power(abs(d), n, a, ratio=r, alternative="larger"))

        lib = self.fake_lib(z_power=one_tail, bonferroni=lambda p: p.size * np.asarray(p))
        results = {r.function: r for r in check_library(library_cases(lib, reference),
                                                         1e-9, 1e-12)}
        assert results["power.z_power"].status == "rozdíl"
        assert results["multiple.bonferroni"].status == "rozdíl"
        assert results["power.z_power"].reference.startswith("statsmodels NormalIndPower")

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert {r.status for r in results} == {"shoda"}, results
        assert [r.function for r in results] == list(ORDER)
        sources = {r.function: r.reference for r in results}
        assert sources["power.binomtest"] == "scipy.stats.binomtest"
        assert sources["multiple.fdr_bh"].endswith("scipy.stats.false_discovery_control")
        assert sources["multiple.fwer"].startswith("uloženým číslům")


class TestPipeline:
    """Vstupní skript cviceni_06.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys) -> None:
        require_tasks()
        entry.main(make_config())
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == len(ORDER)          # fáze 8: všech 13 funkcí
        for name in ("power_curves", "power_simulation", "successes", "corrections"):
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
        ("spst_lib.power.z_power", "power.z_power", {2, 3}, set()),
        ("spst_lib.power.z_sample_size", "power.z_sample_size", set(), {2}),
        ("spst_lib.power.binomtest", "power.binomtest", {4, 5}, set()),
        ("spst_lib.multiple.fwer", "multiple.fwer", set(), {5}),
        ("spst_lib.multiple.holm", "multiple.holm", {6}, {5}),
        ("spst_lib.onesample.ttest_1samp", "onesample.ttest_1samp", {3, 7}, set()),
        ("spst_lib.tables.critical_value", "tables.critical_value", {2, 3}, set()),
        ("spst_lib.tables.p_value", "tables.p_value", {3, 7}, set()),
        ("src.monte_carlo.PowerStudy.replicate", None, {3}, set()),
        ("src.monte_carlo.OptionalStoppingStudy.replicate", None, set(), {7}),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, monkeypatch, capsys,
                                               target, label, skipped, line_only) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají (fáze 5 také bez výsledků fáze 4), ostatní fáze doběhnou a fáze 8 ji
        # vypíše jako nedokončenou. Úkol, bez kterého chybí jen část výpisu (rozsah
        # výběru, FWER, jedna korekce, průběžné nahlížení), vynechá jen tu část.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        monkeypatch.setattr(target, unfinished)
        # Grafy se zde neukládají (rychlost); ukládání ověřuje test_main_runs.
        monkeypatch.setattr("dataio.plotting._save", _close_figure)
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        assert out.count("[NENI HOTOVO] Úkol: testovací nedokončená funkce.") == 1
        blocks = phase_blocks(out)
        assert {phase for phase, text in blocks.items() if "[PRESKOCENO]" in text} \
            == skipped | line_only
        for phase in skipped:
            assert re.search(rf"\[PRESKOCENO\] Fáze {phase}( nemá|: výpočet nepokračuje)",
                             blocks[phase])
        for phase in line_only - skipped:
            assert f"[PRESKOCENO] Fáze {phase}: " in blocks[phase]
            assert "se nevypíše" in blocks[phase]
        library = [line for line in blocks[8].splitlines() if " není hotová" in line]
        if label:
            assert f"{label:<28} není hotová: testovací nedokončená funkce." in library
        else:
            assert library == []

    @student_task
    def test_power_phase(self, entry, make_config) -> None:
        # Výchozí scénář (δ = 6 cm, σ = 15 cm, n = 20, oboustranně, α = 0,05) proti
        # statsmodels; rozsah výběru zpětně: při vráceném rozsahu má test požadovanou sílu.
        require_tasks()
        cfg = load_config(make_config())
        report = entry.phase_2_power(cfg, spst_lib_module(), UnfinishedTasks())
        power = NormalIndPower()
        assert report.power_one == pytest.approx(power.power(0.4, 20, 0.05, ratio=0), rel=RTOL)
        assert report.power_two == pytest.approx(power.power(0.4, 20, 0.05, ratio=1), rel=RTOL)
        for n, ratio in ((report.nobs_one, 0), (report.nobs_two, 1)):
            assert power.power(0.4, n, 0.05, ratio=ratio) == pytest.approx(0.8, rel=1e-12)
        assert report.needed[1] == 2 * report.needed[0] - 1 or \
            report.needed[1] == 2 * report.needed[0]

    @student_task
    def test_binomial_phase(self, entry, make_config, capsys) -> None:
        require_tasks()
        cfg = load_config(make_config())
        data = entry.phase_1_data(cfg)
        report = entry.phase_4_binomial(cfg, data, spst_lib_module(), UnfinishedTasks())
        expected = [stats.binomtest(int(k), 20, 0.5).pvalue for k in data.counts]
        assert_close(report.pvalues, expected, 1e-12)
        region = [k for k in range(21) if stats.binomtest(k, 20, 0.5).pvalue <= 0.05]
        assert list(report.region) == region
        assert report.level == pytest.approx(float(stats.binom.pmf(region, 20, 0.5).sum()),
                                             rel=RTOL)
        assert "Upozornění" in capsys.readouterr().out

    @student_task
    def test_group_phase_counts_rejections(self, entry, make_config, tmp_path: Path) -> None:
        # Vlastní data se dvěma extrémními výsledky: korekce zamítají méně často než
        # nekorigované testy a FDR nejvýš tolik jako bez korekce.
        require_tasks()
        own = tmp_path / "own" / "measurement.csv"
        own.parent.mkdir()
        rows = [0, 1, 4, 10, 11, 9, 12, 8, 10, 10]
        own.write_text("measurement_id,successes\n" + "".join(
            f"{i},{k}\n" for i, k in enumerate(rows, 1)), encoding="utf-8")
        cfg = load_config(make_config())
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        group = entry.phase_4_binomial(cfg, entry.phase_1_data(cfg), lib, tasks)
        rejections = entry.phase_5_group(cfg, group, lib, tasks)
        pvalues = [stats.binomtest(k, 20, 0.5).pvalue for k in rows]
        assert group.rejections == sum(p <= 0.05 for p in pvalues) == 3
        for method in METHODS:
            expected = statsmodels_multipletests(pvalues, 0.05, method)[0].sum()
            assert rejections[method] == expected

    @student_task
    def test_simulation_threshold_from_config(self, entry, make_config, capsys) -> None:
        # Práh diagnostics.mc_tolerance se čte z konfigurace: s prahem 1e-6 násobku
        # Monte Carlo chyby jsou podíly mimo toleranci (kromě přesné shody).
        require_tasks()
        cfg = load_config(make_config({"diagnostics": {"mc_tolerance": 1e-6},
                                       "simulation": {"deltas": [3.0, 9.0]}}))
        checks = entry.phase_3_simulation(cfg, np.random.default_rng(cfg.seed),
                                          spst_lib_module(), UnfinishedTasks())
        out = capsys.readouterr().out
        assert checks is not None, out
        assert out.count("mimo toleranci") == sum(c.deviation > 1e-6 for c in checks) >= 1

    def test_broken_measurement_reports_error(self, entry, make_config, tmp_path: Path,
                                              monkeypatch, capsys) -> None:
        # Chybný soubor: fáze 1 ohlásí chybu dat, fáze 4 a 5 se přeskočí; ostatní fáze
        # na datech nezávisejí (ve studentské verzi se přeskakují kvůli úkolům).
        own = tmp_path / "own" / "measurement.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,successes\n1,12\n2,abc\n", encoding="utf-8")
        monkeypatch.setattr("dataio.plotting._save", _close_figure)   # grafy se neověřují
        entry.main(make_config())
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "[CHYBA DAT] Soubor measurement.csv" in blocks[1]
        assert "[PRESKOCENO] Fáze 4 nemá data z fáze 1." in blocks[4]
        assert "[PRESKOCENO] Fáze 5 nemá výsledky" in blocks[5]
        assert "Traceback" not in out

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"seed": -1}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] seed" in capsys.readouterr().out
