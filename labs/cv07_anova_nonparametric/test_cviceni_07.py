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
    Testy cvičení 7. Knihovna spst_lib se porovnává s hotovými funkcemi scipy.stats
    (f_oneway, rankdata, wilcoxon, mannwhitneyu, kruskal, binomtest) a s hodnotami
    uloženými v test_data/reference_cv07.npz (scipy.stats a statsmodels); testy
    nedokončených úkolů jsou označené xfail. Pipeline počítá vždy knihovnou spst_lib
    (záložní výpočet není): testy pipeline, které potřebují studentovy funkce, volají
    nejdřív require_tasks() a ve studentské verzi jsou xfail. Přeskočení přesně závislých
    fází se testuje v řešení s jednou funkcí nahrazenou nedokončenou. Vstupní skript, src
    a spst_lib se načítají až ve fixtures (lab_module), takže syntaktická chyba ve vašem
    souboru shodí jen testy, které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestDescribe, TestTables, TestOnesample,
    TestBinomtest, TestAnova, TestRanks, TestSignTest, TestWilcoxon, TestMannWhitney,
    TestKruskal, TestAnalysis, TestSimulation, TestExtensions (rozšiřující úkoly,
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
import scikit_posthocs
import yaml
from scipy import stats

from dataio import load_config, load_measurement, load_public, read_groups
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
METHODS = ("exact", "asymptotic")
SAMPLES = ("normal", "ties", "small")           # výběry v referenci
GROUP_SETS = ("unequal", "ties", "two")         # sady skupin v referenci
EXAMPLE = LAB / "data" / "measurement_example.csv"
# Vzorce, scipy.stats a statsmodels počítají stejné veličiny jiným pořadím operací;
# rozdíl je zaokrouhlovací chyba (řádově 1e-14 relativně). Tolerance 1e-12 ji pokryje
# s rezervou.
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
    """Vstupní skript cviceni_07.py."""
    return lab_module("cviceni_07")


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

    Klíče: x_<v>, y_<v> pro výběry <v> (normal, ties, small); sign_counts (počty kladných
    a nenulových rozdílů pro x_<v> a x_<v> − y_<v>), exact_allowed (bez shod: Wilcoxon
    x, Wilcoxon x − y, Mann–Whitney x, y); crit_<dist>_<alt> tvaru (alpha, 2)
    a pval_<dist>_<alt> pro dist norm, t (df_t), chi2 (df_chi2), f (df_f), statistics,
    statistics_positive, alphas; binom_cases (k, n, p); sady skupin <s> (unequal, ties,
    two): ngroups_<s>, g_<s>_<j>, nobs_<s>, means_<s>, vars_<s>, ss_<s> = (SS_A, SS_E),
    ftest_<s> = (F, df1, df2, p), eta_<s> (statsmodels anova_lm); samples, group_sets,
    source.
    """
    with np.load(LAB / "test_data" / "reference_cv07.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def groups_of(reference: dict[str, np.ndarray], name: str) -> list[np.ndarray]:
    return [reference[f"g_{name}_{j}"] for j in range(int(reference[f"ngroups_{name}"]))]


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


def pair(result) -> tuple[float, float]:
    return float(result.statistic), float(result.pvalue)


def scipy_ttest_1samp(x: np.ndarray, popmean: float, alternative: str):
    """Hotový jednovýběrový t-test ze scipy se signaturou úkolu ttest_1samp."""
    return stats.ttest_1samp(x, popmean, alternative=alternative)


def scipy_wilcoxon(x: np.ndarray, y: np.ndarray | None, alternative: str, method: str):
    """Hotový Wilcoxonův test ze scipy se signaturou úkolu wilcoxon."""
    return stats.wilcoxon(x, y, zero_method="wilcox", correction=True,
                          alternative=alternative, method=method)


def rejecting_test(*_args, **_kwargs):
    """Náhrada testu s pevnou p-hodnotou 0 (test vždy zamítá); bez výpočtu testu."""
    return SimpleNamespace(pvalue=0.0)


def require_tasks() -> None:
    """Zavolá všechny úkoly cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    x, y = np.array([1.0, 2.0, 4.0]), np.array([0.4, 2.7, 3.1])
    lib.describe.mean(x)
    lib.describe.var(x, 1)
    lib.tables.critical_value("f", 0.05, "greater", (2, 6))
    lib.tables.p_value("t", 1.0, "two-sided", 2)
    lib.onesample.ttest_1samp(x, 2.0, "two-sided")
    lib.power.binomtest(3, 10, 0.5, "two-sided")
    lib.anova.sum_of_squares([3, 3], [1.0, 2.0], [1.0, 2.0])
    lib.anova.f_test(1.0, 2.0, 2, 6)
    lib.anova.eta_squared(1.0, 2.0)
    lib.nonparametric.rankdata(x)
    lib.nonparametric.sign_test(x, y)
    lib.nonparametric.wilcoxon(x, y)
    lib.nonparametric.mannwhitneyu(x, y)
    lib.nonparametric.kruskal(x, y)
    study = src.LocationStudy(scipy_ttest_1samp, scipy_wilcoxon, rejecting_test, "normal",
                              5, 0.0, 0.05, "two-sided")
    study.replicate(np.random.default_rng(0))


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
    (neexistují), grafy do tmp_path/graphs s rozlišením 30 dpi a 20 replikací simulace
    (rychlost; přesnost simulace ověřuje třída TestSimulation)."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"simulation": {"repetitions": 20}, "plotting": {"dpi": 30},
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
        assert (cfg.data.source, cfg.data.dataset, cfg.data.variable) == \
            ("public", "penguins", "body_mass_g")
        assert (cfg.anova.alpha, cfg.rank_tests.alpha, cfg.rank_tests.method) == \
            (0.05, 0.05, "auto")
        sim = cfg.simulation
        assert (sim.nobs, sim.shifts, sim.distributions, sim.alternative, sim.repetitions) \
            == (18, (0.0, 0.5), ("normal", "laplace"), "two-sided", 2000)
        assert cfg.paths.own_file == LAB / "data" / "own" / "measurement.csv"
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv07.npz"
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"data": {"source": "own"}}, "data.source"),
        ({"data": {"dataset": "linnerud"}}, "data.dataset"),
        ({"data": {"variable": "sepal_width"}}, "data.variable"),     # sloupec Iris
        ({"data": {"dataset": "iris"}}, "data.variable"),             # body_mass_g u Iris
        ({"anova": {"alpha": 1.5}}, "anova.alpha"),
        ({"anova": {"alfa": 0.05}}, "anova.alfa"),
        ({"rank_tests": {"method": "approx"}}, "rank_tests.method"),
        ({"rank_tests": {"alpha": 0.0}}, "rank_tests.alpha"),
        ({"simulation": {"nobs": 1}}, "simulation.nobs"),
        ({"simulation": {"distributions": ["normal", "cauchy"]}},
         r"simulation.distributions\[1\]"),
        ({"simulation": {"shifts": [0.0, "x"]}}, r"simulation.shifts\[1\]"),
        ({"simulation": {"alternative": "left"}}, "simulation.alternative"),
        ({"simulation": {"repetitions": 0}}, "simulation.repetitions"),
        ({"seed": -1}, "seed"),
        ({"seed": 1.5}, "seed"),
        ({"diagnostics": {"mc_tolerance": 0}}, "diagnostics.mc_tolerance"),
        ({"plotting": {"figsize": [8.0]}}, "plotting.figsize"),
    ])
    def test_invalid_values_rejected(self, make_config, changes, key) -> None:
        with pytest.raises(ValueError, match=key.replace(".", r"\.")):
            load_config(make_config(changes))

    def test_missing_key_rejected(self, make_config) -> None:
        path = make_config()
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        del raw["rank_tests"]["method"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"rank_tests\.method"):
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
    """Veřejná data, dolet ve skupinách, ukázková data a šablona (dataio/loader.py)."""

    def test_example_matches_template_header(self) -> None:
        template = (LAB / "data" / "measurement_template.csv").read_text("utf-8")
        assert EXAMPLE.read_text("utf-8").splitlines()[0] == template.strip()

    def test_example_regenerates(self) -> None:
        # Ukázková data vyrobil skript data/make_example.py se seedem v hlavičce.
        spec = importlib.util.spec_from_file_location("make_example",
                                                      LAB / "data" / "make_example.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert module.make().to_csv(index=False, lineterminator="\n") == \
            EXAMPLE.read_text("utf-8")

    def test_fallback_to_example(self, tmp_path: Path) -> None:
        # Ukázka: tři skupiny A, B, C po 4 hodnotách (README, sekce Měření).
        data = load_measurement(tmp_path / "missing.csv", EXAMPLE)
        assert list(data.groups) == ["A", "B", "C"]
        assert [values.size for values in data.groups.values()] == [4, 4, 4]
        assert data.unit == "m" and data.notice is not None and "Upozornění" in data.notice

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,group,distance_m\n1,B,3.5\n2,A,4.1\n3,B,3.9\n"
                       "4,A,2.8\n", encoding="utf-8")
        data = load_measurement(own, EXAMPLE)
        np.testing.assert_array_equal(data.groups["A"], [4.1, 2.8])
        np.testing.assert_array_equal(data.groups["B"], [3.5, 3.9])
        assert data.notice is None

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError, match="aspoň dvě skupiny"):
            read_groups(LAB / "data" / "measurement_template.csv")

    @pytest.mark.parametrize("row", ("2,A,x", "2,A,-1.0", "2,A,0", "2,,4.0", "2,A,"))
    def test_invalid_row_rejected(self, tmp_path: Path, row) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text(f"measurement_id,group,distance_m\n1,A,4.0\n{row}\n3,B,5.0\n"
                       "4,B,5.5\n", encoding="utf-8")
        with pytest.raises(ValueError, match=r"řádcích \[3\]"):
            read_groups(own)

    def test_small_group_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,group,distance_m\n1,A,4.0\n2,A,4.5\n3,B,5.0\n",
                       encoding="utf-8")
        with pytest.raises(ValueError, match="B"):
            read_groups(own)

    def test_missing_column_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,design,distance_m\n1,A,4.0\n", encoding="utf-8")
        with pytest.raises(ValueError, match="group"):
            read_groups(own)

    def test_public_penguins(self) -> None:
        # palmerpenguins: 344 řádků, 2 bez hmotnosti.
        data = load_public("penguins", "body_mass_g")
        assert {name: values.size for name, values in data.groups.items()} == \
            {"Adelie": 151, "Chinstrap": 68, "Gentoo": 123}
        assert data.unit == "g" and "Vynecháno 2" in data.notice

    def test_public_iris(self) -> None:
        data = load_public("iris", "petal_length")
        assert list(data.groups) == ["setosa", "versicolor", "virginica"]
        assert [values.size for values in data.groups.values()] == [50, 50, 50]
        assert data.unit == "cm" and data.notice is None

    def test_public_unknown_variable(self) -> None:
        with pytest.raises(ValueError, match="data.variable"):
            load_public("iris", "body_mass_g")


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    def test_rejects_unknown_alternative(self, core) -> None:
        with pytest.raises(ValueError):
            core.check_alternative("left")

    def test_anova_table_properties(self, core) -> None:
        table = core.AnovaTable(30.0, 60.0, 2, 12, 3.0, 0.08)
        assert (table.ss_total, table.df_total) == (90.0, 14)
        assert (table.ms_between, table.ms_within) == (15.0, 5.0)

    def test_result_fields(self, core) -> None:
        assert astuple(core.RankTestResult(4.0, 0.25)) == (4.0, 0.25)
        assert astuple(core.FTestResult(2.0, 3, 10, 0.1)) == (2.0, 3, 10, 0.1)


class TestDescribe:
    """spst_lib/describe.py (modul ze cvičení 2): průměr a rozptyl."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_mean_and_var(self, spst_lib, reference, name) -> None:
        x = reference[f"x_{name}"]
        assert spst_lib.describe.mean(x) == pytest.approx(stats.tmean(x), rel=RTOL)
        assert spst_lib.describe.var(x, 1) == pytest.approx(stats.tvar(x), rel=RTOL)


class TestTables:
    """spst_lib/tables.py (modul ze cvičení 5): kritické hodnoty a p-hodnoty."""

    @staticmethod
    def df(reference, dist):
        return {"norm": None, "t": float(reference["df_t"]),
                "chi2": float(reference["df_chi2"]),
                "f": tuple(float(v) for v in reference["df_f"])}[dist]

    @student_task
    @pytest.mark.parametrize("dist", ("norm", "t", "chi2", "f"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_critical_value(self, spst_lib, reference, dist, alternative) -> None:
        for j, alpha in enumerate(reference["alphas"]):
            assert_close(spst_lib.tables.critical_value(dist, float(alpha), alternative,
                                                        self.df(reference, dist)),
                         reference[f"crit_{dist}_{alternative}"][j])

    @student_task
    @pytest.mark.parametrize("dist", ("norm", "t", "chi2", "f"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_p_value(self, spst_lib, reference, dist, alternative) -> None:
        key = "statistics" if dist in ("norm", "t") else "statistics_positive"
        values = [spst_lib.tables.p_value(dist, float(s), alternative, self.df(reference, dist))
                  for s in reference[key]]
        assert_close(values, reference[f"pval_{dist}_{alternative}"])


class TestOnesample:
    """spst_lib/onesample.py (modul ze cvičení 4): jednovýběrový t-test."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_ttest_1samp(self, spst_lib, reference, name, alternative) -> None:
        x = reference[f"x_{name}"]
        expected = stats.ttest_1samp(x, 0.5, alternative=alternative)
        assert_close(spst_lib.onesample.ttest_1samp(x, 0.5, alternative),
                     [expected.statistic, expected.df, expected.pvalue])


class TestBinomtest:
    """spst_lib/power.py (modul ze cvičení 6): binomický test."""

    @student_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_binomtest(self, spst_lib, reference, alternative) -> None:
        for k, n, p in reference["binom_cases"]:
            expected = stats.binomtest(int(k), int(n), float(p), alternative=alternative)
            assert_close(spst_lib.power.binomtest(int(k), int(n), float(p), alternative),
                         [k, n, k / n, expected.pvalue])


class TestAnova:
    """spst_lib/anova.py: tabulka analýzy rozptylu (reference statsmodels anova_lm
    a scipy.stats.f_oneway)."""

    @student_task
    @pytest.mark.parametrize("name", GROUP_SETS)
    def test_sum_of_squares(self, spst_lib, reference, name) -> None:
        summary = [reference[f"{key}_{name}"] for key in ("nobs", "means", "vars")]
        assert_close(spst_lib.anova.sum_of_squares(*summary), reference[f"ss_{name}"])

    @student_task
    @pytest.mark.parametrize("name", GROUP_SETS)
    def test_f_test(self, spst_lib, reference, name) -> None:
        ss = reference[f"ss_{name}"]
        k, n = int(reference[f"ngroups_{name}"]), int(reference[f"nobs_{name}"].sum())
        assert_close(spst_lib.anova.f_test(float(ss[0]), float(ss[1]), k, n),
                     reference[f"ftest_{name}"])

    @student_task
    @pytest.mark.parametrize("name", GROUP_SETS)
    def test_eta_squared(self, spst_lib, reference, name) -> None:
        ss = reference[f"ss_{name}"]
        assert spst_lib.anova.eta_squared(float(ss[0]), float(ss[1])) == pytest.approx(
            float(reference[f"eta_{name}"]), rel=RTOL)

    @student_task
    @pytest.mark.parametrize("name", GROUP_SETS)
    def test_f_oneway(self, spst_lib, reference, name) -> None:
        groups = groups_of(reference, name)
        table = spst_lib.anova.f_oneway(*groups)
        assert_close(pair(table), pair(stats.f_oneway(*groups)))
        assert table.df_between == len(groups) - 1
        assert table.df_total == sum(g.size for g in groups) - 1
        assert table.ss_total == pytest.approx(float(np.sum(reference[f"ss_{name}"])), rel=RTOL)

    @student_task
    def test_two_groups_match_t_test(self, spst_lib, reference) -> None:
        # Pro dvě skupiny je F = t² Studentova t-testu a p-hodnoty se shodují.
        x, y = groups_of(reference, "two")
        table = spst_lib.anova.f_oneway(x, y)
        t_test = stats.ttest_ind(x, y)
        assert table.statistic == pytest.approx(t_test.statistic**2, rel=1e-10)
        assert table.pvalue == pytest.approx(t_test.pvalue, rel=1e-10)

    @student_task
    def test_equal_means_give_zero_between(self, spst_lib) -> None:
        ss_between, ss_within = spst_lib.anova.sum_of_squares([4, 6, 5], [2.5, 2.5, 2.5],
                                                               [1.0, 2.0, 0.5])
        assert ss_between == pytest.approx(0.0, abs=1e-12)
        assert ss_within == pytest.approx(15.0, rel=RTOL)          # ruční výpočet

    @pytest.mark.parametrize("args", [([5], [1.0], [1.0]), ([1, 5], [1.0, 2.0], [1.0, 1.0]),
                                      ([5, 5], [1.0, 2.0], [1.0, -1.0]),
                                      ([5, 5, 5], [1.0, 2.0], [1.0, 1.0])])
    def test_sum_of_squares_rejects_invalid_input(self, spst_lib, args) -> None:
        with pytest.raises(ValueError):
            spst_lib.anova.sum_of_squares(*args)

    @pytest.mark.parametrize("args", [(1.0, 2.0, 1, 10), (1.0, 2.0, 3, 3), (-1.0, 2.0, 3, 9),
                                      (1.0, 0.0, 3, 9)])
    def test_f_test_rejects_invalid_input(self, spst_lib, args) -> None:
        with pytest.raises(ValueError):
            spst_lib.anova.f_test(*args)

    def test_format_anova_table(self, spst_lib, core) -> None:
        text = spst_lib.anova.format_anova_table(core.AnovaTable(30.0, 60.0, 2, 12, 3.0, 0.08))
        assert "mezi skupinami (A)" in text and "celkem (T)" in text
        assert "15.00" in text and "5.000" in text and "90.00" in text


class TestRanks:
    """spst_lib/nonparametric.py: pořadí se shodami (reference scipy.stats.rankdata)."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_rankdata(self, spst_lib, reference, name) -> None:
        for values in (reference[f"x_{name}"], reference[f"y_{name}"]):
            assert_close(spst_lib.nonparametric.rankdata(values), stats.rankdata(values))

    @student_task
    @pytest.mark.parametrize("values", ([3.0, 5.0, 5.0, 8.0], [2.0, 2.0, 2.0], [4.0],
                                        [1.5, -2.0, 1.5, 0.0, -2.0, 1.5]))
    def test_ties_get_average_rank(self, spst_lib, values) -> None:
        ranks = spst_lib.nonparametric.rankdata(np.array(values))
        assert_close(ranks, stats.rankdata(values))
        assert ranks.sum() == pytest.approx(len(values) * (len(values) + 1) / 2)

    def test_tie_term(self, spst_lib) -> None:
        assert spst_lib.nonparametric.tie_term(np.array([3.0, 5.0, 5.0, 8.0])) == 6.0
        assert spst_lib.nonparametric.tie_term(np.array([1.0, 1.0, 1.0, 1.0, 2.0, 2.0])) == 66.0
        assert spst_lib.nonparametric.tie_term(np.arange(5.0)) == 0.0

    @pytest.mark.parametrize("n", (1, 4, 9))
    def test_signed_rank_pmf(self, spst_lib, n) -> None:
        # Nezávislý výpočet: všech 2^n kombinací znamének pořadí 1, …, n.
        signs = (np.arange(2**n)[:, None] >> np.arange(n)) & 1
        counts = np.bincount(signs @ np.arange(1, n + 1), minlength=n * (n + 1) // 2 + 1)
        assert_close(spst_lib.nonparametric.signed_rank_pmf(n), counts / 2**n)

    @pytest.mark.parametrize("n1, n2", ((1, 3), (3, 4), (5, 2)))
    def test_rank_sum_pmf(self, spst_lib, n1, n2) -> None:
        # Nezávislý výpočet: U všech C(n1 + n2, n1) rozdělení pořadí do výběru x.
        from itertools import combinations
        values = [sum(ranks) - n1 * (n1 + 1) // 2
                  for ranks in combinations(range(1, n1 + n2 + 1), n1)]
        counts = np.bincount(values, minlength=n1 * n2 + 1)
        assert_close(spst_lib.nonparametric.rank_sum_pmf(n1, n2), counts / counts.sum())

    def test_exact_pvalue(self, spst_lib) -> None:
        pmf = np.array([0.1, 0.2, 0.4, 0.2, 0.1])
        exact = spst_lib.nonparametric.exact_pvalue
        assert exact(pmf, 1, "less") == pytest.approx(0.3)
        assert exact(pmf, 1, "greater") == pytest.approx(0.9)
        assert exact(pmf, 1, "two-sided") == pytest.approx(0.6)
        assert exact(pmf, 2, "two-sided") == 1.0
        with pytest.raises(ValueError):
            exact(pmf, 1.5, "less")


class TestSignTest:
    """spst_lib/nonparametric.py: znaménkový test (reference scipy.stats.binomtest)."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_sign_test(self, spst_lib, reference, name, alternative) -> None:
        i = SAMPLES.index(name)
        x, y = reference[f"x_{name}"], reference[f"y_{name}"]
        for j, other in enumerate((None, y)):
            k, n = (int(v) for v in reference["sign_counts"][2 * i + j])
            expected = stats.binomtest(k, n, 0.5, alternative=alternative)
            assert_close(spst_lib.nonparametric.sign_test(x, other, alternative),
                         [k, n, k / n, expected.pvalue])

    @student_task
    def test_zeros_are_dropped(self, spst_lib) -> None:
        with_zeros = spst_lib.nonparametric.sign_test(np.array([0.0, 1.5, -0.5, 0.0, 2.0]))
        assert (with_zeros.k, with_zeros.n) == (2, 3)

    def test_rejects_all_zero(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.nonparametric.sign_test(np.array([1.0, 2.0]), np.array([1.0, 2.0]))


class TestWilcoxon:
    """spst_lib/nonparametric.py: Wilcoxonův test (reference scipy.stats.wilcoxon
    se zero_method="wilcox" a correction=True)."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    @pytest.mark.parametrize("method", METHODS)
    def test_wilcoxon(self, spst_lib, reference, name, alternative, method) -> None:
        i = SAMPLES.index(name)
        x, y = reference[f"x_{name}"], reference[f"y_{name}"]
        for j, other in enumerate((None, y)):
            if method == "exact" and not reference["exact_allowed"][i, j]:
                with pytest.raises(ValueError):
                    spst_lib.nonparametric.wilcoxon(x, other, alternative, method)
                continue
            assert_close(pair(spst_lib.nonparametric.wilcoxon(x, other, alternative, method)),
                         pair(scipy_wilcoxon(x, other, alternative, method)))

    @student_task
    def test_statistic_convention(self, spst_lib) -> None:
        # T⁺ = 1 + 3 + 4 = 8, T⁻ = 2: oboustranně min(T⁺, T⁻), jednostranně T⁺.
        d = np.array([1.0, -2.0, 3.0, 4.0])
        assert spst_lib.nonparametric.wilcoxon(d).statistic == 2.0
        assert spst_lib.nonparametric.wilcoxon(d, alternative="less").statistic == 8.0
        assert spst_lib.nonparametric.wilcoxon(d, alternative="greater").statistic == 8.0

    @student_task
    def test_paired_equals_differences(self, spst_lib, reference) -> None:
        x, y = reference["x_normal"], reference["y_normal"]
        paired = spst_lib.nonparametric.wilcoxon(x, y, "greater", "asymptotic")
        single = spst_lib.nonparametric.wilcoxon(x - y, None, "greater", "asymptotic")
        assert pair(paired) == pair(single)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.nonparametric.wilcoxon(np.zeros(4))
        with pytest.raises(ValueError):
            spst_lib.nonparametric.wilcoxon(np.ones(4), np.zeros(3))
        with pytest.raises(ValueError):
            spst_lib.nonparametric.wilcoxon(np.ones(4), method="auto")


class TestMannWhitney:
    """spst_lib/nonparametric.py: Mannův–Whitneyův test (reference
    scipy.stats.mannwhitneyu s use_continuity=True)."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    @pytest.mark.parametrize("method", METHODS)
    def test_mannwhitneyu(self, spst_lib, reference, name, alternative, method) -> None:
        i = SAMPLES.index(name)
        x, y = reference[f"x_{name}"], reference[f"y_{name}"]
        if method == "exact" and not reference["exact_allowed"][i, 2]:
            with pytest.raises(ValueError):
                spst_lib.nonparametric.mannwhitneyu(x, y, alternative, method)
            return
        expected = stats.mannwhitneyu(x, y, use_continuity=True, alternative=alternative,
                                      method=method)
        assert_close(pair(spst_lib.nonparametric.mannwhitneyu(x, y, alternative, method)),
                     pair(expected))

    @student_task
    def test_u_of_first_sample(self, spst_lib, reference) -> None:
        # U₁ + U₂ = n₁·n₂; prohození výběrů dá U₂ a stejnou oboustrannou p-hodnotu.
        x, y = reference["x_small"], reference["y_small"]
        first = spst_lib.nonparametric.mannwhitneyu(x, y)
        second = spst_lib.nonparametric.mannwhitneyu(y, x)
        assert first.statistic + second.statistic == pytest.approx(x.size * y.size)
        assert first.pvalue == pytest.approx(second.pvalue, rel=RTOL)


class TestKruskal:
    """spst_lib/nonparametric.py: Kruskalův–Wallisův test (reference scipy.stats.kruskal)."""

    @student_task
    @pytest.mark.parametrize("name", GROUP_SETS)
    def test_kruskal(self, spst_lib, reference, name) -> None:
        groups = groups_of(reference, name)
        expected = stats.kruskal(*groups)
        assert_close(spst_lib.nonparametric.kruskal(*groups),
                     [expected.statistic, len(groups) - 1, expected.pvalue])

    @student_task
    def test_invariant_to_monotone_transform(self, spst_lib, reference) -> None:
        groups = groups_of(reference, "unequal")
        plain = spst_lib.nonparametric.kruskal(*groups)
        logged = spst_lib.nonparametric.kruskal(*[np.log(g) for g in groups])
        assert pair(logged) == pytest.approx(pair(plain), rel=RTOL)

    def test_rejects_invalid_input(self, spst_lib) -> None:
        with pytest.raises(ValueError):
            spst_lib.nonparametric.kruskal(np.array([1.0, 2.0]))
        with pytest.raises(ValueError):
            spst_lib.nonparametric.kruskal(np.ones(3), np.ones(2))


class TestAnalysis:
    """src/anova_analysis.py a src/rank_analysis.py: postup analýzy (předvyplněné;
    knihovnu zastupuje scipy, kde to jde)."""

    @staticmethod
    def example_groups() -> dict[str, np.ndarray]:
        return load_measurement(LAB / "missing.csv", EXAMPLE).groups

    def test_assumptions_and_tukey(self, src) -> None:
        groups = self.example_groups()
        lib = SimpleNamespace(describe=SimpleNamespace(mean=np.mean,
                                                       var=lambda x, d: np.var(x, ddof=d)))
        summary = src.summarize_groups(lib, groups)
        report = src.check_assumptions(lib, groups, summary)
        values = list(groups.values())
        assert_close(report.shapiro_groups, [stats.shapiro(v).pvalue for v in values])
        assert report.levene_pvalue == pytest.approx(
            stats.levene(*values, center="median").pvalue, rel=RTOL)
        pairs = src.tukey_comparisons(groups, 0.95)
        tukey = stats.tukey_hsd(*values)
        assert [(p.first, p.second) for p in pairs] == [("A", "B"), ("A", "C"), ("B", "C")]
        assert pairs[0].pvalue == pytest.approx(tukey.pvalue[0, 1], rel=RTOL)
        assert pairs[2].difference == pytest.approx(tukey.statistic[1, 2], rel=RTOL)

    def test_choose_method(self, src, spst_lib) -> None:
        assert src.choose_method(spst_lib, "auto", np.arange(10.0)) == "exact"
        assert src.choose_method(spst_lib, "auto", np.array([1.0, 2.0, 2.0])) == "asymptotic"
        assert src.choose_method(spst_lib, "auto", np.arange(51.0)) == "asymptotic"
        assert src.choose_method(spst_lib, "exact", np.array([1.0, 1.0])) == "exact"

    def test_pairwise_mannwhitney_with_scipy(self, src, spst_lib) -> None:
        # Mannův–Whitneyův test dodá scipy; Bonferroniho hladina α/3.
        def scipy_mwu(x, y, alternative, method):
            return stats.mannwhitneyu(x, y, alternative=alternative, method=method)

        lib = SimpleNamespace(nonparametric=SimpleNamespace(
            tie_term=spst_lib.nonparametric.tie_term, mannwhitneyu=scipy_mwu))
        pairs = src.pairwise_mannwhitney(lib, self.example_groups(), 0.05, "auto")
        # Skupina A má shodu (4,2 m dvakrát): dvojice s A aproximací, B – C přesně.
        assert [p.method for p in pairs] == ["asymptotic", "asymptotic", "exact"]
        assert [p.reject for p in pairs] == [p.pvalue <= 0.05 / 3 for p in pairs]

    @student_task
    def test_analyze_anova_and_ranks(self, src, spst_lib) -> None:
        require_tasks()
        groups = self.example_groups()
        values = list(groups.values())
        report = src.analyze_anova(spst_lib, groups, 0.05)
        assert_close(pair(report.table), pair(stats.f_oneway(*values)))
        assert report.critical == pytest.approx(stats.f.isf(0.05, 2, 9), rel=RTOL)
        ranks = src.analyze_ranks(spst_lib, groups, 0.05)
        pooled = stats.rankdata(np.concatenate(values))
        assert_close(ranks.rank_sums, [pooled[0:4].sum(), pooled[4:8].sum(), pooled[8:].sum()])
        assert_close(pair(ranks.result), pair(stats.kruskal(*values)))
        assert ranks.critical == pytest.approx(stats.chi2.isf(0.05, 2), rel=RTOL)
        assert ranks.ties > 0


class TestSimulation:
    """src/simulation.py: hladina a síla t-testu, Wilcoxonova a znaménkového testu
    (funkce testů jsou hotové ze scipy)."""

    @student_task
    def test_replicate_returns_three_decisions(self, src) -> None:
        study = src.LocationStudy(scipy_ttest_1samp, scipy_wilcoxon, rejecting_test,
                                  "laplace", 12, 2.0, 0.05, "greater")
        result = study.replicate(np.random.default_rng(1))
        np.testing.assert_array_equal(result, [1.0, 1.0, 1.0])   # posun o 2σ, n = 12
        results = study.run(np.random.default_rng(2), 30)
        assert results.shape == (30, 3) and set(np.unique(results)) <= {0.0, 1.0}

    @student_task
    def test_replicate_uses_one_sample(self, src) -> None:
        # Jeden výběr na replikaci (funkce draw): generátor se posune přesně o n hodnot
        # a všechny tři testy dostanou tentýž výběr.
        seen = []

        def record(x, *_args):
            seen.append(np.array(x))
            return SimpleNamespace(pvalue=1.0)

        study = src.LocationStudy(record, record, record, "normal", 7, 0.3, 0.05, "two-sided")
        rng, check = np.random.default_rng(4), np.random.default_rng(4)
        assert list(study.replicate(rng)) == [0.0, 0.0, 0.0]
        expected = src.draw(check, "normal", 0.3, 7)
        assert len(seen) == 3 and all(np.array_equal(s, expected) for s in seen)
        assert rng.normal() == check.normal()

    @student_task
    def test_level_under_null(self, src, spst_lib) -> None:
        # Při δ = 0 odhaduje podíl zamítnutí skutečnou hladinu (exact_levels). Monte Carlo
        # chyba podílu je √(p(1 − p)/N), N = 300; tolerance 4 chyby (správná
        # implementace ji překročí s pravděpodobností řádu 1e-4). Seed je pevný. Znaménkový
        # test je úkol 5 (spst_lib.nonparametric.sign_test), t-test a Wilcoxon ze scipy.
        repetitions = 300
        levels = src.exact_levels(spst_lib, 10, 0.05, "two-sided")
        study = src.LocationStudy(scipy_ttest_1samp, scipy_wilcoxon,
                                  spst_lib.nonparametric.sign_test,
                                  "normal", 10, 0.0, 0.05, "two-sided")
        rates = src.rejection_rates(study.run(np.random.default_rng(20261229), repetitions))
        for rate, level in zip(rates, levels):
            assert abs(rate - level) <= 4 * src.mc_standard_error(level, repetitions)

    @student_task
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_exact_levels(self, src, spst_lib, alternative) -> None:
        # Nezávislá reference: Wilcoxon z rozdělení T⁺ výčtem všech 2^n znamének a p-hodnot
        # scipy.stats.wilcoxon (method exact) na výběru 1, …, n s danými znaménky;
        # znaménkový test ze scipy.stats.binomtest a binom.pmf.
        require_tasks()
        n, alpha = 9, 0.05
        signs = (np.arange(2**n)[:, None] >> np.arange(n)) & 1
        level = 0.0
        for row in signs:
            d = np.where(row == 1, 1.0, -1.0) * np.arange(1, n + 1)
            if stats.wilcoxon(d, alternative=alternative, method="exact").pvalue <= alpha:
                level += 1.0 / 2**n
        region = [k for k in range(n + 1)
                  if stats.binomtest(k, n, 0.5, alternative=alternative).pvalue <= alpha]
        expected = [alpha, level, float(stats.binom.pmf(region, n, 0.5).sum())]
        assert_close(src.exact_levels(spst_lib, n, alpha, alternative), expected)

    def test_draw_scales(self, src) -> None:
        # Obě rozdělení mají střední hodnotu δ a rozptyl 1 (Laplace: 2b² = 1).
        rng = np.random.default_rng(9)
        for distribution in ("normal", "laplace"):
            sample = src.draw(rng, distribution, 0.5, 20000)
            assert abs(sample.mean() - 0.5) < 4 / math.sqrt(20000)
            assert sample.var() == pytest.approx(1.0, abs=0.05)
        with pytest.raises(ValueError):
            src.draw(rng, "cauchy", 0.0, 3)

    def test_mc_standard_error(self, src) -> None:
        assert src.mc_standard_error(0.05, 2000) == pytest.approx(0.004873397, rel=1e-6)


@pytest.fixture
def extensions():
    """Modul src/extensions.py (rozšiřující úkoly)."""
    return lab_module("src.extensions")


class TestExtensions:
    """src/extensions.py: rozšiřující úkoly (nepovinné)."""

    @extension_task
    @pytest.mark.parametrize("name", GROUP_SETS)
    def test_welch_anova(self, extensions, reference, name) -> None:
        groups = groups_of(reference, name)
        result = extensions.welch_anova(*groups)
        assert_close(pair(result), pair(stats.f_oneway(*groups, equal_var=False)), 1e-10)
        assert result.df1 == len(groups) - 1

    @extension_task
    @pytest.mark.parametrize("name", GROUP_SETS)
    def test_dunn(self, extensions, reference, name) -> None:
        groups = groups_of(reference, name)
        expected = scikit_posthocs.posthoc_dunn([list(g) for g in groups], p_adjust=None)
        assert_close(extensions.dunn(*groups), expected.to_numpy(), 1e-10)

    @extension_task
    def test_friedman(self, extensions, reference) -> None:
        # Tři podmínky, 13 subjektů; sada ties má shody uvnitř subjektů.
        for name in ("normal", "ties"):
            x, y = reference[f"x_{name}"], reference[f"y_{name}"]
            measurements = (x, y, np.round(x - y / 2, 0 if name == "ties" else 2))
            expected = stats.friedmanchisquare(*measurements)
            assert_close(pair(extensions.friedman(*measurements)), pair(expected), 1e-10)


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

    def test_statistic_difference_detected(self) -> None:
        # Stejná p-hodnota, jiná statistika (T⁺ místo min(T⁺, T⁻)): rozdíl.
        case = CheckCase("nonparametric.wilcoxon", "scipy.stats.wilcoxon",
                         lambda: (8.0, 0.625), lambda: (2.0, 0.625))
        assert check_library([case], 1e-9, 1e-12)[0].status == "rozdíl"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"describe": ("mean", "var"), "tables": ("critical_value", "p_value"),
                   "onesample": ("ttest_1samp",), "power": ("binomtest",),
                   "anova": ("sum_of_squares", "f_test", "eta_squared", "f_oneway"),
                   "nonparametric": ("rankdata", "sign_test", "wilcoxon", "mannwhitneyu",
                                     "kruskal")}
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
        # Jiné konvence ze scipy: pořadí bez průměrování shod (ordinal), Wilcoxon bez
        # korekce na spojitost, U druhého výběru (prohozené výběry), Kruskal s df = k
        # a konstantní η². Kontrola je odhalí.
        def rank_ordinal(x):
            return stats.rankdata(x, method="ordinal")

        def wilcoxon_plain(x, y, alternative, method):
            return stats.wilcoxon(x, y, correction=False, alternative=alternative,
                                  method=method)

        def mwu_swapped(x, y, alternative, method):
            return stats.mannwhitneyu(y, x, alternative=alternative, method=method)

        def kruskal_df(*groups):
            result = stats.kruskal(*groups)
            return (result.statistic, len(groups), result.pvalue)

        lib = self.fake_lib(rankdata=rank_ordinal, wilcoxon=wilcoxon_plain,
                            mannwhitneyu=mwu_swapped, kruskal=kruskal_df,
                            eta_squared=lambda a, b: 0.5)
        results = {r.function: r for r in check_library(library_cases(lib, reference),
                                                         1e-9, 1e-12)}
        for name in ("rankdata", "wilcoxon", "mannwhitneyu", "kruskal"):
            assert results[f"nonparametric.{name}"].status == "rozdíl", name
        assert results["anova.eta_squared"].status == "rozdíl"
        assert results["nonparametric.wilcoxon"].reference.startswith("scipy.stats.wilcoxon")

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert {r.status for r in results} == {"shoda"}, results
        assert [r.function for r in results] == list(ORDER)
        sources = {r.function: r.reference for r in results}
        assert sources["nonparametric.kruskal"].startswith("scipy.stats.kruskal")
        assert sources["anova.f_oneway"] == "scipy.stats.f_oneway"
        assert sources["anova.sum_of_squares"].startswith("uloženým číslům")


class TestPipeline:
    """Vstupní skript cviceni_07.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys) -> None:
        require_tasks()
        entry.main(make_config())
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == len(ORDER)          # fáze 6: všech 15 funkcí
        for name in ("groups", "residuals_qq", "rejection_rates"):
            assert (tmp_path / "graphs" / f"{name}.png").is_file(), name

    def test_unfinished_run_has_no_traceback(self, entry, make_config, capsys,
                                             monkeypatch) -> None:
        # Platí pro řešení i studentskou verzi: žádný traceback ani chyba implementace,
        # nedokončené úkoly jen hláškou „Úkol: …“, fáze 6 proběhne vždy.
        monkeypatch.setattr("dataio.plotting._save", _close_figure)
        entry.main(make_config())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        for line in out.splitlines():
            if line.startswith("[NENI HOTOVO]"):
                assert line.startswith("[NENI HOTOVO] Úkol: ")
        assert "Tolerance: relativně" in phase_blocks(out)[6]

    @student_task
    @pytest.mark.parametrize("target, label, skipped, line_only", [
        ("spst_lib.describe.mean", "describe.mean", {2, 3, 5}, set()),
        ("spst_lib.describe.var", "describe.var", {2, 3, 5}, set()),
        ("spst_lib.tables.critical_value", "tables.critical_value", {3, 4}, set()),
        ("spst_lib.tables.p_value", "tables.p_value", {3, 4, 5}, set()),
        ("spst_lib.onesample.ttest_1samp", "onesample.ttest_1samp", {5}, set()),
        ("spst_lib.power.binomtest", "power.binomtest", {5}, set()),
        ("spst_lib.anova.sum_of_squares", "anova.sum_of_squares", {3}, set()),
        ("spst_lib.anova.f_test", "anova.f_test", {3}, set()),
        ("spst_lib.anova.eta_squared", "anova.eta_squared", {3}, set()),
        ("spst_lib.nonparametric.rankdata", "nonparametric.rankdata", {4, 5}, set()),
        ("spst_lib.nonparametric.sign_test", "nonparametric.sign_test", {5}, set()),
        ("spst_lib.nonparametric.wilcoxon", "nonparametric.wilcoxon", {5}, set()),
        ("spst_lib.nonparametric.mannwhitneyu", "nonparametric.mannwhitneyu", set(), {4}),
        ("spst_lib.nonparametric.kruskal", "nonparametric.kruskal", {4}, set()),
        ("src.simulation.LocationStudy.replicate", None, {5}, set()),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, monkeypatch, capsys,
                                               target, label, skipped, line_only) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají, ostatní fáze doběhnou a fáze 6 ji vypíše jako nedokončenou. Bez úkolu
        # mannwhitneyu chybí jen řádky párových porovnání ve fázi 4.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        monkeypatch.setattr(target, unfinished)
        # Grafy se zde neukládají (rychlost); ukládání ověřuje test_main_runs.
        monkeypatch.setattr("dataio.plotting._save", _close_figure)
        entry.main(make_config({"simulation": {"repetitions": 5}}))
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
        library = [line for line in blocks[6].splitlines() if " není hotová" in line]
        if label:
            assert f"{label:<28} není hotová: testovací nedokončená funkce." in library
        else:
            assert library == []

    @student_task
    def test_board_phases(self, entry, make_config, capsys) -> None:
        # Ukázka měření (data.source: board): tabulka ANOVA a Kruskalův–Wallisův test
        # proti scipy; skupina A má shodu (rozlišení 0,1 m), dvojice s A proto aproximací.
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board"}}))
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        data = entry.phase_1_data(cfg)
        values = list(data.groups.values())
        anova = entry.phase_3_anova(cfg, data, lib, tasks)
        assert_close(pair(anova.table), pair(stats.f_oneway(*values)))
        ranks = entry.phase_4_ranks(cfg, data, lib, tasks)
        assert_close(pair(ranks.result), pair(stats.kruskal(*values)))
        out = capsys.readouterr().out
        assert "Upozornění" in out and out.count("(asymptotic)") == 2 and "(exact)" in out
        assert "s korekcí na shody" in out

    @student_task
    def test_exact_pairs_without_ties(self, entry, make_config, tmp_path: Path,
                                      capsys) -> None:
        # Vlastní data bez shod: volba auto použije přesné rozdělení U.
        require_tasks()
        own = tmp_path / "own" / "measurement.csv"
        own.parent.mkdir()
        rows = [("A", 3.1), ("A", 3.4), ("A", 2.9), ("B", 4.2), ("B", 3.8), ("B", 4.6),
                ("C", 3.3), ("C", 3.7), ("C", 3.0)]
        own.write_text("measurement_id,group,distance_m\n" + "".join(
            f"{i},{g},{v}\n" for i, (g, v) in enumerate(rows, 1)), encoding="utf-8")
        cfg = load_config(make_config({"data": {"source": "board"}}))
        data = entry.phase_1_data(cfg)
        entry.phase_4_ranks(cfg, data, spst_lib_module(), UnfinishedTasks())
        out = capsys.readouterr().out
        assert out.count("(exact)") == 3 and "bez shod" in out
        a, b = data.groups["A"], data.groups["B"]
        expected = stats.mannwhitneyu(a, b, method="exact").pvalue
        assert f"U1 = 0.000, p = {expected:#.4g}" in out

    @student_task
    def test_simulation_threshold_from_config(self, entry, make_config, capsys) -> None:
        # Práh diagnostics.mc_tolerance se čte z konfigurace: s prahem 1e-6 násobku
        # Monte Carlo chyby jsou podíly mimo toleranci (kromě přesné shody).
        require_tasks()
        cfg = load_config(make_config({"diagnostics": {"mc_tolerance": 1e-6},
                                       "simulation": {"shifts": [0.0],
                                                      "distributions": ["normal"]}}))
        rates = entry.phase_5_simulation(cfg, np.random.default_rng(cfg.seed),
                                         spst_lib_module(), UnfinishedTasks())
        out = capsys.readouterr().out
        assert rates is not None and list(rates) == [("normal", 0.0)], out
        assert out.count("mimo toleranci") + out.count("v toleranci") == 3
        assert out.count("mimo toleranci") >= 1

    def test_broken_measurement_reports_error(self, entry, make_config, tmp_path: Path,
                                              monkeypatch, capsys) -> None:
        # Chybný soubor: fáze 1 ohlásí chybu dat, fáze 2 až 4 se přeskočí; fáze 5 a 6
        # na datech nezávisejí (ve studentské verzi se přeskakují kvůli úkolům).
        own = tmp_path / "own" / "measurement.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,group,distance_m\n1,A,4.0\n2,A,abc\n",
                       encoding="utf-8")
        monkeypatch.setattr("dataio.plotting._save", _close_figure)   # grafy se neověřují
        entry.main(make_config({"data": {"source": "board"}, "simulation": {"repetitions": 5}}))
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "[CHYBA DAT] Soubor measurement.csv" in blocks[1]
        for phase in (2, 3, 4):
            assert f"[PRESKOCENO] Fáze {phase} nemá data z fáze 1." in blocks[phase]
        assert "Traceback" not in out

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"seed": -1}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] seed" in capsys.readouterr().out
