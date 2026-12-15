# -*- coding: utf-8 -*-

"""
Created on 13. 12. 2026 at 10:00:00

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
    Testy cvičení 12. Zkopírované funkce knihovny spst_lib se porovnávají s hotovými
    funkcemi scipy.stats a statsmodels a s hodnotami uloženými
    v test_data/reference_cv12.npz; testy nedokončených úkolů jsou označené xfail.
    Pipeline počítá vždy knihovnou spst_lib (záložní výpočet není): testy pipeline,
    které potřebují studentovy funkce, volají nejdřív require_tasks() a ve studentské
    verzi jsou xfail. Přeskočení přesně závislých fází se testuje v řešení s jednou
    funkcí nahrazenou nedokončenou. Vstupní skript, src a spst_lib se načítají až ve
    fixtures (lab_module), takže syntaktická chyba ve vašem souboru shodí jen testy,
    které ho potřebují.

    Třídy: TestSettings, TestData, TestCore, TestDescribe, TestTables, TestOnesample,
    TestIntervals, TestTwosample, TestPower, TestNonparametric, TestPlan, TestChoice,
    TestAnalysis, TestReport, TestExtensions (rozšiřující úkoly, nepovinné),
    TestPipeline.

    Spuštění z adresáře cvičení: python -m pytest -v
"""

from __future__ import annotations

import dataclasses
import importlib
import math
import re
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from scipy import stats
from statsmodels.stats.power import NormalIndPower, TTestIndPower, TTestPower

from dataio import Settings, check_settings, load_study, read_study, write_report

LAB = Path(__file__).resolve().parent
student_task = pytest.mark.xfail(raises=NotImplementedError, strict=False,
                                 reason="Studentský úkol zatím není doplněn.")
# Rozšiřující úkoly jsou nepovinné. Nedoplněný úkol skončí xfailed jako povinný úkol
# a výsledek testů neovlivní; doplněný, ale chybný úkol skončí FAILED, protože pokus
# o řešení má dostat stejnou zpětnou vazbu jako povinný úkol.
extension_task = pytest.mark.xfail(raises=NotImplementedError, strict=False,
                                   reason="Rozšiřující úkol (nepovinný) zatím není doplněn.")
ALTERNATIVES = ("two-sided", "less", "greater")
SM_ALTERNATIVES = {"two-sided": "two-sided", "less": "smaller", "greater": "larger"}
SAMPLES = ("normal", "ties", "small")           # kontrolní výběry v referenci
PAIRED_EXAMPLE = LAB / "data" / "study_paired_example.csv"
INDEPENDENT_EXAMPLE = LAB / "data" / "study_independent_example.csv"
# Vzorce, scipy.stats a statsmodels počítají stejné veličiny jiným pořadím operací;
# rozdíl je zaokrouhlovací chyba (řádově 1e-14 relativně). Tolerance 1e-10 ji pokryje
# s rezervou (statsmodels řeší rozsah výběru numericky s přesností kolem 1e-12).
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
    """Vstupní skript cviceni_12.py."""
    return lab_module("cviceni_12")


@pytest.fixture
def src():
    """Balík src (plán, volba testu, analýza)."""
    return lab_module("src")


@pytest.fixture
def core():
    """Předvyplněný modul spst_lib/core.py (načte i balík spst_lib)."""
    return lab_module("spst_lib.core")


@pytest.fixture
def spst_lib():
    """Knihovna spst_lib se načítá až v testech, které ji volají (viz lab_module)."""
    return lab_module("spst_lib")


@pytest.fixture(scope="session")
def reference() -> dict[str, np.ndarray]:
    """Referenční hodnoty (test_data/make_reference.py, mimo studentskou verzi).

    Klíče: x_<v>, y_<v> pro výběry <v> (normal, ties, small); summary_<v> = (průměr,
    rozptyl, Q1, medián, Q3) výběru x_<v>; cohen_<v> = (Cohenovo d pro x_<v> a y_<v>,
    d_z rozdílů); plan_cases a plan_results (potřebný rozsah a síla, statsmodels);
    paired_example a independent_example (výsledky ukázkových dat, scipy); samples,
    source.
    """
    with np.load(LAB / "test_data" / "reference_cv12.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def sample(reference, name: str) -> tuple[np.ndarray, np.ndarray]:
    return reference[f"x_{name}"], reference[f"y_{name}"]


def assert_close(actual, expected, rtol: float = RTOL) -> None:
    """Shoda čísel s referencí: konečné hodnoty relativně |a − b| ≤ rtol · max(1, |b|),
    nekonečné meze přesně."""
    values = np.atleast_1d(np.asarray(actual, dtype=float))
    expected = np.atleast_1d(np.asarray(expected, dtype=float))
    assert values.shape == expected.shape
    finite = np.isfinite(expected)
    np.testing.assert_array_equal(values[~finite], expected[~finite])
    assert np.all(np.abs(values[finite] - expected[finite])
                  <= rtol * np.maximum(1.0, np.abs(expected[finite]))), (values, expected)


def pair(result) -> tuple[float, float]:
    return float(result.statistic), float(result.pvalue)


def settings(tmp_path: Path, **changes) -> Settings:
    """Výchozí nastavení vstupního skriptu s grafy do tmp_path a vlastními daty
    v tmp_path/own (soubor neexistuje)."""
    cfg = lab_module("cviceni_12").settings_from_constants()
    cfg = dataclasses.replace(cfg, own_file=tmp_path / "own" / "study.csv",
                              graphs_dir=tmp_path / "graphs")
    return dataclasses.replace(cfg, **changes)


INDEPENDENT = {"design": "independent", "conditions": ("counting", "silent"),
               "question": "Liší se odhad 30 s mezi skupinami?",
               "value_label": "odhad 30 s", "value_unit": "s"}


def statsmodels_lib() -> SimpleNamespace:
    """Náhrada knihovny pro testy plánu: hotové funkce statsmodels se signaturou
    spst_lib.power (ratio = 0 je jednovýběrový z-test)."""
    solver = NormalIndPower()

    def z_power(effect_size, nobs1, alpha=0.05, ratio=1.0, alternative="two-sided"):
        return solver.power(effect_size, nobs1, alpha, ratio, SM_ALTERNATIVES[alternative])

    def z_sample_size(effect_size, power, alpha=0.05, ratio=1.0, alternative="two-sided"):
        return float(solver.solve_power(effect_size, None, alpha, power, ratio,
                                        SM_ALTERNATIVES[alternative]))

    return SimpleNamespace(power=SimpleNamespace(z_power=z_power,
                                                 z_sample_size=z_sample_size))


def require_tasks() -> None:
    """Zavolá všechny úkoly cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    x, y = np.array([1.0, 2.0, 4.0, 3.5]), np.array([0.4, 2.7, 3.1, 1.5])
    lib.describe.mean(x)
    lib.describe.var(x, 1)
    lib.describe.quantile(x, 0.5)
    lib.tables.critical_value("t", 0.05, "two-sided", 3)
    lib.tables.p_value("t", 1.0, "two-sided", 3)
    lib.onesample.ttest_1samp(x, 2.0, "two-sided")
    lib.intervals.mean_ci(x, 0.95, "two-sided")
    lib.twosample.ttest_ind(x, y, False, "two-sided")
    lib.twosample.ttest_rel(x, y, "two-sided")
    lib.twosample.cohen_d(x, y, True)
    lib.power.z_power(0.5, 10, 0.05, 1.0, "two-sided")
    lib.power.z_sample_size(0.5, 0.8, 0.05, 1.0, "two-sided")
    lib.nonparametric.rankdata(x)
    lib.nonparametric.wilcoxon(x, y, "two-sided", "exact")
    lib.nonparametric.mannwhitneyu(x, y, "two-sided", "exact")
    src.required_sample_size(lib, "paired", 0.8, 0.8, 0.05, "two-sided")
    src.planned_power(lib, "paired", 0.8, (10,), 0.05, "two-sided")
    src.choose_test("paired", (0.5,), (10,), 0.05)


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


def no_plot(data, path: Path) -> Path:
    """Náhrada dataio.plot_study bez kreslení (rychlost); graf ověřuje test_main_runs."""
    return Path(path)


def write_csv(path: Path, rows: list[tuple]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("measurement_id,condition,value\n"
                    + "".join(",".join(map(str, row)) + "\n" for row in rows),
                    encoding="utf-8")
    return path


class TestSettings:
    """Konstanty na začátku vstupního skriptu a jejich kontrola (dataio/settings.py)."""

    def test_default_is_valid(self, tmp_path: Path) -> None:
        cfg = settings(tmp_path)
        check_settings(cfg)
        assert cfg.source == "example" and cfg.design == "paired"
        assert cfg.alpha == 0.05 and cfg.alternative == "two-sided"
        assert cfg.test_rule == "auto"

    @pytest.mark.parametrize("changes, constant", [
        ({"source": "board"}, "DATA_SOURCE"),
        ({"design": "crossover"}, "DESIGN"),
        ({"alternative": "both"}, "ALTERNATIVE"),
        ({"test_rule": "parametric"}, "TEST_RULE"),
        ({"conditions": ("a",)}, "CONDITIONS"),
        ({"conditions": ("a", "a")}, "CONDITIONS"),
        ({"conditions": ("a", " ")}, "CONDITIONS"),
        ({"question": ""}, "QUESTION"),
        ({"value_label": 3}, "VALUE_LABEL"),
        ({"value_unit": ""}, "VALUE_UNIT"),
        ({"alpha": 0.0}, "ALPHA"),
        ({"alpha": 1.5}, "ALPHA"),
        ({"target_power": 0.04}, "TARGET_POWER"),
        ({"target_power": 1.0}, "TARGET_POWER"),
        ({"planned_effect": 0.0}, "PLANNED_EFFECT"),
        ({"planned_effect": True}, "PLANNED_EFFECT"),
    ])
    def test_invalid_values_rejected(self, tmp_path: Path, changes, constant) -> None:
        with pytest.raises(ValueError, match=constant):
            check_settings(settings(tmp_path, **changes))

    def test_main_reports_invalid_settings(self, entry, tmp_path: Path, capsys) -> None:
        with pytest.raises(SystemExit) as exc:
            entry.main(settings(tmp_path, alpha=2.0))
        assert exc.value.code == 1
        assert "[CHYBA NASTAVENI] ALPHA" in capsys.readouterr().out


class TestData:
    """Šablona, syntetické ukázky a načtení dat studie (dataio/loader.py)."""

    def test_template_header(self) -> None:
        template = (LAB / "data" / "study_template.csv").read_text(encoding="utf-8")
        assert template == "measurement_id,condition,value\n"
        for path in (PAIRED_EXAMPLE, INDEPENDENT_EXAMPLE):
            assert path.read_text(encoding="utf-8").splitlines()[0] == template.strip()

    def test_examples_regenerate(self) -> None:
        spec = importlib.util.spec_from_file_location("make_example",
                                                      LAB / "data" / "make_example.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        paired, independent = module.make()
        pd.testing.assert_frame_equal(paired, pd.read_csv(PAIRED_EXAMPLE))
        pd.testing.assert_frame_equal(independent, pd.read_csv(INDEPENDENT_EXAMPLE))

    def test_paired_example_is_sorted_by_id(self) -> None:
        x, y = read_study(PAIRED_EXAMPLE, "paired", ("dominant", "nondominant"))
        frame = pd.read_csv(PAIRED_EXAMPLE)
        expected = frame[frame.condition == "nondominant"].sort_values("measurement_id")
        np.testing.assert_array_equal(y, expected["value"].to_numpy())
        assert x.size == y.size == 10

    def test_paired_rows_in_any_order(self, tmp_path: Path) -> None:
        path = write_csv(tmp_path / "s.csv", [(2, "a", 5.0), (1, "b", 2.0), (1, "a", 4.0),
                                              (2, "b", 1.0)])
        x, y = read_study(path, "paired", ("a", "b"))
        np.testing.assert_array_equal(x, [4.0, 5.0])
        np.testing.assert_array_equal(y, [2.0, 1.0])

    @pytest.mark.parametrize("rows, design, message", [
        ([(1, "a", "x"), (2, "a", 1.0), (3, "b", 1.0), (4, "b", 2.0)], "independent",
         "nečíselná"),
        ([(1, "a", 1.0), (2, "a", 1.0), (3, "c", 1.0), (4, "b", 2.0), (5, "b", 2.0)],
         "independent", "nejsou v CONDITIONS"),
        ([(1, "a", 1.0), (2, "a", 1.0), (3, "b", 2.0)], "independent", "aspoň dvě"),
        ([(1, "a", 1.0), (2, "a", 1.0), (2, "b", 2.0), (4, "b", 2.0)], "independent",
         "opakuje"),
        ([(1, "a", 1.0), (2, "a", 1.0), (1, "b", 2.0), (3, "b", 2.0)], "paired",
         "nemá hodnotu"),
        ([(1, "a", 1.0), (1, "a", 1.0), (1, "b", 2.0), (2, "b", 2.0)], "paired",
         "opakuje"),
    ])
    def test_invalid_file_rejected(self, tmp_path: Path, rows, design, message) -> None:
        path = write_csv(tmp_path / "s.csv", rows)
        with pytest.raises(ValueError, match=message):
            read_study(path, design, ("a", "b"))

    def test_missing_column_rejected(self, tmp_path: Path) -> None:
        path = tmp_path / "s.csv"
        path.write_text("id,condition,value\n1,a,1\n", encoding="utf-8")
        with pytest.raises(ValueError, match="sloupce"):
            read_study(path, "independent", ("a", "b"))

    def test_empty_template_rejected(self) -> None:
        with pytest.raises(ValueError, match="aspoň dvě"):
            read_study(LAB / "data" / "study_template.csv", "paired", ("a", "b"))

    def test_own_file_missing_uses_example(self, tmp_path: Path) -> None:
        # Bez data/own/study.csv: ukázka náhradního tématu zvoleného designu
        # s upozorněním, že výsledky nejsou z dat skupiny.
        data = load_study(settings(tmp_path, source="own"))
        x, y = read_study(PAIRED_EXAMPLE, "paired", ("dominant", "nondominant"))
        np.testing.assert_array_equal(data.x, x)
        np.testing.assert_array_equal(data.y, y)
        assert data.notice.startswith("Upozornění: soubor data/own/study.csv neexistuje")
        assert "ne z dat skupiny" in data.notice and "study_paired_example.csv" in data.notice
        assert "syntetická ukázka" in data.label

    @pytest.mark.parametrize("content", ["", "measurement_id,condition,value\n",
                                         "\ufeffmeasurement_id, condition, value\r\n\n",
                                         '"measurement_id","condition","value"\r\n',
                                         "measurement_id,condition,value\n,,\n"])
    def test_own_file_without_rows_uses_example(self, tmp_path: Path, content) -> None:
        # Prázdný soubor nebo zkopírovaná nevyplněná šablona (i s BOM a CRLF z Excelu,
        # s hlavičkou v uvozovkách nebo s prázdným řádkem z oddělovačů).
        path = tmp_path / "own" / "study.csv"
        path.parent.mkdir()
        path.write_text(content, encoding="utf-8")
        data = load_study(settings(tmp_path, source="own"))
        assert "nemá žádný datový řádek" in data.notice and data.x.size == 10

    def test_example_replaces_own_topic(self, tmp_path: Path) -> None:
        # Vlastní téma má jiné podmínky, veličinu a jednotku než ukázka: náhrada se čte
        # s podmínkami náhradního tématu B a upozornění je uvede.
        data = load_study(settings(tmp_path, source="own", design="independent",
                                   conditions=("cold", "warm"), value_label="délka",
                                   value_unit="mm"))
        assert data.conditions == ("counting", "silent") and data.value_unit == "s"
        assert data.value_label == "odhad 30 s" and data.x.size == data.y.size == 8
        assert "náhradní téma B" in data.notice and "counting a silent" in data.notice

    def test_example_topics_match_files_and_readme(self, entry) -> None:
        # Podmínky, veličina a jednotka náhradních témat odpovídají ukázkovým souborům,
        # výchozím konstantám vstupního skriptu (téma A) a nastavení tématu B v README.
        topics = lab_module("dataio.loader").EXAMPLE_TOPICS
        assert topics["paired"][1:] == (entry.CONDITIONS, entry.VALUE_LABEL, entry.VALUE_UNIT)
        assert topics["independent"][1:] == (INDEPENDENT["conditions"],
                                             INDEPENDENT["value_label"],
                                             INDEPENDENT["value_unit"])
        for design, path in (("paired", PAIRED_EXAMPLE), ("independent", INDEPENDENT_EXAMPLE)):
            labels = pd.read_csv(path)["condition"].unique()
            assert tuple(labels) == topics[design][1]

    def test_own_file_with_error_is_not_replaced(self, tmp_path: Path) -> None:
        # Soubor s daty a chybou se ukázkou nenahrazuje: chyba se ohlásí.
        write_csv(tmp_path / "own" / "study.csv", [(1, "dominant", "x")])
        with pytest.raises(ValueError, match="nečíselná"):
            load_study(settings(tmp_path, source="own"))
        # Jediný řádek bez hlavičky šablony není nevyplněná šablona: chyba, ne ukázka.
        path = tmp_path / "own" / "study.csv"
        path.write_text("1,dominant,3.5\n", encoding="utf-8")
        with pytest.raises(ValueError):
            load_study(settings(tmp_path, source="own"))

    def test_own_file_used(self, tmp_path: Path) -> None:
        write_csv(tmp_path / "own" / "study.csv", [(1, "L", 3.0), (2, "L", 4.0),
                                                   (3, "R", 6.0), (4, "R", 8.0)])
        data = load_study(settings(tmp_path, source="own", design="independent",
                                   conditions=("L", "R")))
        assert "vlastní data" in data.label
        np.testing.assert_array_equal(data.y, [6.0, 8.0])
        with pytest.raises(ValueError, match="párového"):
            data.differences

    def test_example_by_design(self, tmp_path: Path) -> None:
        data = load_study(settings(tmp_path, **INDEPENDENT))
        assert data.x.size == data.y.size == 8 and "syntetická ukázka" in data.label
        assert data.notice is None      # ukázka zvolená konstantou, ne náhrada


class TestCore:
    """Předvyplněný modul spst_lib/core.py."""

    def test_rejects_unknown_alternative(self, core) -> None:
        with pytest.raises(ValueError):
            core.check_alternative("both")

    def test_as_sample(self, core) -> None:
        np.testing.assert_array_equal(core.as_sample([1, 2], 2), [1.0, 2.0])
        for bad in ([1.0], [1.0, np.nan], [[1.0, 2.0]]):
            with pytest.raises(ValueError):
                core.as_sample(bad, 2)


class TestDescribe:
    """spst_lib/describe.py (zkopírované funkce ze cvičení 2)."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_summary(self, spst_lib, reference, name) -> None:
        x = reference[f"x_{name}"]
        actual = [spst_lib.describe.mean(x), spst_lib.describe.var(x, 1),
                  *(spst_lib.describe.quantile(x, q) for q in (0.25, 0.5, 0.75))]
        assert_close(actual, reference[f"summary_{name}"])


class TestTables:
    """spst_lib/tables.py (zkopírované funkce ze cvičení 5) proti scipy.stats."""

    @student_task
    @pytest.mark.parametrize("dist, df", [("norm", None), ("t", 7.5), ("chi2", 4)])
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_critical_value(self, spst_lib, dist, df, alternative) -> None:
        frozen = getattr(stats, dist)(*(() if df is None else (df,)))
        expected = {"two-sided": (frozen.ppf(0.025), frozen.ppf(0.975)),
                    "less": (frozen.ppf(0.05), math.inf),
                    "greater": (-math.inf, frozen.ppf(0.95))}[alternative]
        region = spst_lib.tables.critical_value(dist, 0.05, alternative, df)
        assert_close((region.low, region.high), expected)

    @student_task
    @pytest.mark.parametrize("statistic", (-2.4, 0.3, 1.9))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_p_value_t(self, spst_lib, statistic, alternative) -> None:
        df = 9.0
        expected = {"two-sided": 2 * stats.t.sf(abs(statistic), df),
                    "less": stats.t.cdf(statistic, df),
                    "greater": stats.t.sf(statistic, df)}[alternative]
        assert_close(spst_lib.tables.p_value("t", statistic, alternative, df), expected)

    def test_quantile_prefilled(self, spst_lib) -> None:
        assert_close(spst_lib.tables.quantile("t", 0.975, 9), stats.t.ppf(0.975, 9))


class TestOnesample:
    """spst_lib/onesample.py (zkopírovaná funkce ze cvičení 4) proti scipy.stats."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_ttest_1samp(self, spst_lib, reference, name, alternative) -> None:
        x = reference[f"x_{name}"]
        result = spst_lib.onesample.ttest_1samp(x, 3.0, alternative)
        assert_close(pair(result), pair(stats.ttest_1samp(x, 3.0, alternative=alternative)))
        assert result.df == x.size - 1


class TestIntervals:
    """spst_lib/intervals.py (zkopírovaná funkce ze cvičení 3) proti scipy.stats."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_mean_ci(self, spst_lib, reference, name, alternative) -> None:
        x = reference[f"x_{name}"]
        expected = stats.ttest_1samp(x, 0.0, alternative=alternative).confidence_interval(0.9)
        interval = spst_lib.intervals.mean_ci(x, 0.9, alternative)
        assert_close((interval.low, interval.high), (expected.low, expected.high))


class TestTwosample:
    """spst_lib/twosample.py (zkopírované funkce ze cvičení 5) proti scipy.stats."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("equal_var", (True, False))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_ttest_ind(self, spst_lib, reference, name, equal_var, alternative) -> None:
        x, y = sample(reference, name)
        result = spst_lib.twosample.ttest_ind(x, y, equal_var, alternative)
        expected = stats.ttest_ind(x, y, equal_var=equal_var, alternative=alternative)
        assert_close((*pair(result), result.df), (*pair(expected), expected.df))

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_ttest_rel(self, spst_lib, reference, name, alternative) -> None:
        x, y = sample(reference, name)
        result = spst_lib.twosample.ttest_rel(x, y, alternative)
        assert_close(pair(result), pair(stats.ttest_rel(x, y, alternative=alternative)))

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_cohen_d(self, spst_lib, reference, name) -> None:
        x, y = sample(reference, name)
        actual = [spst_lib.twosample.cohen_d(x, y, False), spst_lib.twosample.cohen_d(x, y, True)]
        assert_close(actual, reference[f"cohen_{name}"])


class TestPower:
    """spst_lib/power.py (zkopírované funkce ze cvičení 6) proti statsmodels."""

    @student_task
    @pytest.mark.parametrize("effect, nobs, ratio", [(0.5, 20, 1.0), (0.8, 10, 0.0),
                                                     (-0.3, 40, 1.5)])
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_z_power(self, spst_lib, effect, nobs, ratio, alternative) -> None:
        expected = NormalIndPower().power(effect, nobs, 0.05, ratio,
                                          SM_ALTERNATIVES[alternative])
        assert_close(spst_lib.power.z_power(effect, nobs, 0.05, ratio, alternative), expected)

    @student_task
    @pytest.mark.parametrize("effect, power, ratio, alternative", [
        (0.5, 0.8, 1.0, "two-sided"), (0.8, 0.9, 0.0, "two-sided"),
        (0.4, 0.8, 2.0, "greater"), (-0.6, 0.85, 0.0, "less")])
    def test_z_sample_size(self, spst_lib, effect, power, ratio, alternative) -> None:
        # Kontrola dosazením: síla ze statsmodels při vráceném (reálném) rozsahu je rovna
        # požadované síle. (solve_power ze statsmodels řeší rovnici jen na 1e-6.)
        n = spst_lib.power.z_sample_size(effect, power, 0.05, ratio, alternative)
        reached = NormalIndPower().power(effect, n, 0.05, ratio, SM_ALTERNATIVES[alternative])
        assert_close(reached, power)


class TestNonparametric:
    """spst_lib/nonparametric.py (zkopírované funkce ze cvičení 7) proti scipy.stats."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_rankdata(self, spst_lib, reference, name) -> None:
        x = reference[f"x_{name}"]
        np.testing.assert_allclose(spst_lib.nonparametric.rankdata(x), stats.rankdata(x))

    @student_task
    @pytest.mark.parametrize("name, method", [("normal", "exact"), ("normal", "asymptotic"),
                                              ("ties", "asymptotic"), ("small", "exact")])
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_wilcoxon(self, spst_lib, reference, name, method, alternative) -> None:
        x, y = sample(reference, name)
        result = spst_lib.nonparametric.wilcoxon(x, y, alternative, method)
        expected = stats.wilcoxon(x, y, zero_method="wilcox", correction=True,
                                  alternative=alternative, method=method)
        assert_close(pair(result), pair(expected))

    @student_task
    @pytest.mark.parametrize("name, method", [("normal", "exact"), ("normal", "asymptotic"),
                                              ("ties", "asymptotic"), ("small", "exact")])
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_mannwhitneyu(self, spst_lib, reference, name, method, alternative) -> None:
        x, y = sample(reference, name)
        result = spst_lib.nonparametric.mannwhitneyu(x, y, alternative, method)
        expected = stats.mannwhitneyu(x, y, use_continuity=True, alternative=alternative,
                                      method=method)
        assert_close(pair(result), pair(expected))


class TestPlan:
    """src/plan.py: potřebný rozsah a síla pro plánovaný účinek. Knihovnu zde nahrazují
    hotové funkce statsmodels, takže testy nezávisejí na zkopírovaném modulu power."""

    @staticmethod
    def case(row: np.ndarray) -> tuple:
        design = ("paired", "independent")[int(row[0])]
        sizes = (int(row[5]),) if design == "paired" else (int(row[5]), int(row[6]))
        return design, float(row[1]), float(row[2]), float(row[3]), \
            ALTERNATIVES[int(row[4])], sizes

    @student_task
    @pytest.mark.parametrize("index", range(6))
    def test_required_sample_size(self, src, reference, index) -> None:
        design, effect, power, alpha, alternative, _ = self.case(reference["plan_cases"][index])
        n = src.required_sample_size(statsmodels_lib(), design, effect, power, alpha,
                                     alternative)
        assert isinstance(n, int)
        assert n == int(reference["plan_results"][index, 0])

    @student_task
    @pytest.mark.parametrize("index", range(6))
    def test_planned_power(self, src, reference, index) -> None:
        design, effect, _, alpha, alternative, sizes = self.case(reference["plan_cases"][index])
        actual = src.planned_power(statsmodels_lib(), design, effect, sizes, alpha, alternative)
        assert_close(actual, reference["plan_results"][index, 1])

    @student_task
    def test_larger_effect_needs_fewer(self, src) -> None:
        lib = statsmodels_lib()
        sizes = [src.required_sample_size(lib, "independent", d, 0.8, 0.05, "two-sided")
                 for d in (0.3, 0.5, 0.8, 1.2)]
        assert sizes == sorted(sizes, reverse=True) and sizes[-1] >= 2

    @pytest.mark.parametrize("design, effect, sizes", [("crossover", 0.5, (10,)),
                                                       ("paired", 0.0, (10,)),
                                                       ("paired", 0.5, (10, 10))])
    def test_rejects_invalid_input(self, src, design, effect, sizes) -> None:
        with pytest.raises(ValueError):
            if len(sizes) == 2 or design == "crossover":
                src.planned_power(statsmodels_lib(), design, effect, sizes, 0.05, "two-sided")
            else:
                src.required_sample_size(statsmodels_lib(), design, effect, 0.8, 0.05,
                                         "two-sided")


class TestChoice:
    """src/choice.py: pravidlo volby testu (README, sekce 5.3)."""

    @student_task
    @pytest.mark.parametrize("design, pvalues, sizes, expected", [
        ("paired", (0.40,), (12,), "paired-t"),
        ("paired", (0.01,), (12,), "wilcoxon"),
        ("paired", (0.05,), (12,), "wilcoxon"),        # p = alfa: předpoklad nesplněn
        ("paired", (0.001,), (30,), "paired-t"),       # n ≥ 30: CLV
        ("paired", (math.nan,), (2,), "wilcoxon"),     # normalitu nelze posoudit
        ("independent", (0.3, 0.6), (8, 9), "welch"),
        ("independent", (0.3, 0.02), (8, 9), "mann-whitney"),
        ("independent", (0.3, 0.02), (8, 31), "welch"),
        ("independent", (0.01, 0.02), (29, 31), "mann-whitney"),
        ("independent", (math.nan, 0.5), (2, 9), "mann-whitney"),
    ])
    def test_rule(self, src, design, pvalues, sizes, expected) -> None:
        assert src.choose_test(design, pvalues, sizes, 0.05) == expected

    @student_task
    def test_alpha_is_used(self, src) -> None:
        assert src.choose_test("paired", (0.03,), (10,), 0.01) == "paired-t"
        assert src.choose_test("paired", (0.03,), (10,), 0.05) == "wilcoxon"

    @pytest.mark.parametrize("design, pvalues, sizes", [("paired", (0.5, 0.5), (8, 8)),
                                                        ("independent", (0.5,), (8,)),
                                                        ("crossover", (0.5,), (8,))])
    def test_rejects_invalid_input(self, src, design, pvalues, sizes) -> None:
        with pytest.raises(ValueError):
            src.choose_test(design, pvalues, sizes, 0.05)

    def test_rank_test(self, src) -> None:
        # Předvyplněná funkce (TEST_RULE = "rank"): pořadový test uspořádání.
        assert src.rank_test("paired") == "wilcoxon"
        assert src.rank_test("independent") == "mann-whitney"
        with pytest.raises(ValueError):
            src.rank_test("crossover")

    def test_counterpart(self, src) -> None:
        pairs = {src.counterpart(t): t for t in src.TEST_NAMES}
        assert pairs == {"wilcoxon": "paired-t", "paired-t": "wilcoxon",
                         "mann-whitney": "welch", "welch": "mann-whitney"}


class TestAnalysis:
    """src/analysis.py (předvyplněné): popis dat, normalita, provedení testů."""

    @staticmethod
    def data(tmp_path: Path, **changes):
        return load_study(settings(tmp_path, **changes))

    def test_shapiro_and_sizes(self, tmp_path: Path) -> None:
        analysis = lab_module("src.analysis")
        assert math.isnan(analysis.shapiro_pvalue(np.array([1.0, 2.0])))
        assert math.isnan(analysis.shapiro_pvalue(np.array([3.0, 3.0, 3.0, 3.0])))
        data = self.data(tmp_path, **INDEPENDENT)
        expected = (stats.shapiro(data.x).pvalue, stats.shapiro(data.y).pvalue)
        assert_close(analysis.normality_pvalues(data), expected)
        assert analysis.sizes(data) == (8, 8)

    def test_rank_method(self, spst_lib) -> None:
        analysis = lab_module("src.analysis")
        assert analysis.rank_method(spst_lib, np.arange(1.0, 51.0)) == "exact"
        assert analysis.rank_method(spst_lib, np.arange(1.0, 52.0)) == "asymptotic"
        assert analysis.rank_method(spst_lib, np.array([1.0, 2.0, 2.0])) == "asymptotic"

    @student_task
    def test_paired_example(self, src, spst_lib, reference, tmp_path: Path) -> None:
        data = self.data(tmp_path)
        expected = reference["paired_example"]
        summaries = src.describe_study(spst_lib, data)
        assert [s.n for s in summaries] == [10, 10, 10]
        assert_close([summaries[2].mean, summaries[2].median], expected[[5, 9]])
        primary = src.run_test(spst_lib, "paired-t", data, "two-sided", 0.05)
        assert_close([primary.statistic, primary.df, primary.pvalue, primary.ci.low,
                      primary.ci.high, primary.estimate, primary.effect], expected[:7])
        secondary = src.run_test(spst_lib, "wilcoxon", data, "two-sided", 0.05)
        assert_close([secondary.statistic, secondary.pvalue, secondary.estimate],
                     expected[7:10])
        assert secondary.ci is None and math.isnan(secondary.df)
        assert "9 z 10" in secondary.method          # jeden nulový rozdíl se vynechá
        assert primary.reject and secondary.reject

    @student_task
    def test_independent_example(self, src, spst_lib, reference, tmp_path: Path) -> None:
        data = self.data(tmp_path, **INDEPENDENT)
        expected = reference["independent_example"]
        primary = src.run_test(spst_lib, "mann-whitney", data, "two-sided", 0.05)
        assert_close([primary.statistic, primary.pvalue, primary.estimate, primary.effect],
                     expected[:4])
        secondary = src.run_test(spst_lib, "welch", data, "two-sided", 0.05)
        assert_close([secondary.statistic, secondary.df, secondary.pvalue, secondary.ci.low,
                      secondary.ci.high, secondary.estimate, secondary.effect],
                     expected[4:11])
        assert primary.reject and not secondary.reject

    @student_task
    @pytest.mark.parametrize("alternative", ("less", "greater"))
    def test_one_sided_interval(self, src, spst_lib, tmp_path: Path, alternative) -> None:
        data = self.data(tmp_path, **INDEPENDENT)
        welch = src.run_test(spst_lib, "welch", data, alternative, 0.05)
        expected = stats.ttest_ind(data.x, data.y, equal_var=False,
                                   alternative=alternative).confidence_interval(0.95)
        assert_close((welch.ci.low, welch.ci.high), (expected.low, expected.high))

    def test_rejects_test_of_other_design(self, src, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="designu"):
            src.run_test(lab_module("spst_lib"), "welch", self.data(tmp_path), "two-sided",
                         0.05)


class TestReport:
    """dataio/report.py: kostra zprávy v Markdownu."""

    def test_formatting(self) -> None:
        report = lab_module("dataio.report")
        assert report.cz(0.008383214) == "0{,}008383"
        assert report.cz(-2.2587817) == "-2{,}259"
        assert report.cz(1.5874e-05) == "1{,}587 \\cdot 10^{-5}"
        assert report.cz(math.inf) == "\\infty"
        assert report.setting(0.05) == "0{,}05"

    def test_skeleton_without_results(self, tmp_path: Path) -> None:
        cfg = settings(tmp_path)
        data = load_study(cfg)
        path = write_report(tmp_path / "r.md", cfg, data, {}, [], None, (0.5,), None, None,
                            lab_module("src").TEST_NAMES)
        text = path.read_text(encoding="utf-8")
        assert text.startswith("# Zpráva mini-studie\n")
        assert text.count("_(doplňte)_") == 7
        assert cfg.question in text and "$\\alpha = 0{,}05$" in text
        assert "Upozornění" not in text

    def test_skeleton_from_replacement_example(self, tmp_path: Path) -> None:
        # Ukázka místo chybějících dat skupiny: zpráva začíná upozorněním a hypotézy
        # uvádějí podmínky ukázky, ze které jsou čísla.
        cfg = settings(tmp_path, source="own", design="independent",
                       conditions=("cold", "warm"))
        data = load_study(cfg)
        path = write_report(tmp_path / "r.md", cfg, data, {}, [], None, (0.5, 0.5), None,
                            None, lab_module("src").TEST_NAMES)
        text = path.read_text(encoding="utf-8")
        assert text.startswith(f"# Zpráva mini-studie\n\n> **{data.notice}** Zprávu studie")
        assert "podmínkami counting a silent" in text and "cold" not in text


@pytest.fixture
def extensions():
    """Rozšiřující úkoly (src/extensions.py)."""
    return lab_module("src.extensions")


class TestExtensions:
    """Rozšiřující úkoly R1 a R2 (nepovinné): python -m pytest -v -k Extensions."""

    @extension_task
    @pytest.mark.parametrize("design, sizes, effect", [("paired", (12,), 0.8),
                                                       ("independent", (10, 14), 1.0)])
    def test_simulated_power(self, extensions, design, sizes, effect) -> None:
        # Přesná síla t-testu (necentrální t, statsmodels); tolerance 4 Monte Carlo chyby
        # sqrt(p(1 − p)/R).
        repetitions = 2000
        if design == "paired":
            exact = TTestPower().power(effect, sizes[0], 0.05)

            def pvalue(x, y):
                return stats.ttest_rel(x, y).pvalue
        else:
            exact = TTestIndPower().power(effect, sizes[0], 0.05, sizes[1] / sizes[0])

            def pvalue(x, y):
                return stats.ttest_ind(x, y).pvalue
        rate = extensions.simulated_power(np.random.default_rng(1), pvalue, design, effect,
                                          sizes, 0.05, repetitions)
        assert abs(rate - exact) <= 4 * math.sqrt(exact * (1 - exact) / repetitions)

    @extension_task
    def test_simulated_power_uses_data(self, extensions) -> None:
        # Náhrada testu, která zamítá jen při průměru x nad 0,5 (bez výpočtu testu):
        # při účinku 3 zamítá skoro vždy, při účinku 0 skoro nikdy.
        def pvalue(x, y):
            return 0.0 if np.mean(x) > 0.5 else 1.0
        rng = np.random.default_rng(2)
        assert extensions.simulated_power(rng, pvalue, "paired", 3.0, (10,), 0.05, 50) == 1.0
        assert extensions.simulated_power(rng, pvalue, "paired", 0.0, (30,), 0.05, 50) == 0.0

    @extension_task
    @pytest.mark.parametrize("design", ("paired", "independent"))
    def test_bootstrap_median_ci(self, extensions, reference, design) -> None:
        # scipy.stats.bootstrap (percentilová metoda) se stejně nastaveným generátorem
        # vybírá stejné indexy; meze se proto shodují na zaokrouhlovací chybu.
        x, y = sample(reference, "normal")
        if design == "paired":
            data, statistic = (x - y,), np.median
        else:
            data = (x, y)

            def statistic(a, b, axis=-1):
                return np.median(a, axis=axis) - np.median(b, axis=axis)
        expected = stats.bootstrap(data, statistic, method="percentile", n_resamples=999,
                                   rng=np.random.default_rng(3)).confidence_interval
        actual = extensions.bootstrap_median_ci(np.random.default_rng(3), x, y, design, 0.95,
                                                999)
        assert_close((actual.low, actual.high), (expected.low, expected.high))

    def test_rejects_invalid_input(self, extensions) -> None:
        rng = np.random.default_rng(0)
        with pytest.raises(ValueError):
            extensions.simulated_power(rng, lambda x, y: 1.0, "paired", 0.5, (10, 10))
        with pytest.raises(ValueError):
            extensions.bootstrap_median_ci(rng, np.ones(3), np.ones(4), "paired")


class TestPipeline:
    """Vstupní skript cviceni_12.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    def test_main_runs(self, entry, tmp_path: Path, capsys) -> None:
        require_tasks()
        entry.main(settings(tmp_path))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]"):
            assert marker not in out
        assert "13 párů" in out and "Síla pro plánovaný účinek" in out
        assert "Hlavní test podle pravidla z plánu: párový t-test" in out
        assert "t = -3.360, df = 9.000, p = 0.008383" in out
        assert (tmp_path / "graphs" / "study.png").is_file()
        report = (tmp_path / "graphs" / "study_report.md").read_text(encoding="utf-8")
        assert "$t = -3{,}360$" in report and report.count("_(doplňte)_") == 3

    @student_task
    def test_independent_design(self, entry, tmp_path: Path, monkeypatch, capsys) -> None:
        require_tasks()
        monkeypatch.setattr(entry, "plot_study", no_plot)
        entry.main(settings(tmp_path, **INDEPENDENT))
        out = capsys.readouterr().out
        assert "[PRESKOCENO]" not in out and "[CHYBA" not in out
        assert "25 osob v každé skupině" in out
        assert "Hlavní test podle pravidla z plánu: Mannův–Whitneyův test" in out
        assert "liší se od hlavního testu" in out

    @student_task
    def test_rank_rule(self, entry, tmp_path: Path, monkeypatch, capsys, reference) -> None:
        # TEST_RULE = "rank": hlavní je Wilcoxonův párový test (čísla z reference, scipy),
        # citlivostní analýzou párový t-test; zpráva uvede pravidlo z plánu.
        require_tasks()
        monkeypatch.setattr(entry, "plot_study", no_plot)
        entry.main(settings(tmp_path, test_rule="rank"))
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        fmt = lab_module("dataio").fmt
        statistic, pvalue = reference["paired_example"][7:9]
        assert "Citlivostní analýza: párový t-test" in blocks[4]
        assert "Hlavní test: Wilcoxonův párový test" in blocks[5]
        assert f"T = {fmt(statistic)}, p = {fmt(pvalue)}" in blocks[5]
        report = (tmp_path / "graphs" / "study_report.md").read_text(encoding="utf-8")
        assert 'TEST_RULE = \"rank\"' in report

    def test_rank_rule_needs_no_choose_test(self, entry, tmp_path: Path, monkeypatch,
                                            capsys) -> None:
        # Platí pro řešení i studentskou verzi: s TEST_RULE = "rank" fáze 4 funkci
        # choose_test (úkol 3) nevolá, a proto se nepřeskočí (nedokončená funkce nemá
        # záložní výpočet; přeskočí se jen fáze, které ji volají, a fáze na nich závislé).
        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        monkeypatch.setattr(entry, "choose_test", unfinished)
        monkeypatch.setattr(entry, "plot_study", no_plot)
        entry.main(settings(tmp_path, test_rule="rank"))
        out = capsys.readouterr().out
        block = phase_blocks(out)[4]
        assert "testovací nedokončená funkce" not in out and "[PRESKOCENO]" not in block
        assert ('Hlavní test předepsaný plánem (TEST_RULE = "rank"): Wilcoxonův párový test'
                in block)

    def test_unfinished_run_has_no_traceback(self, entry, tmp_path: Path, monkeypatch,
                                             capsys) -> None:
        # Platí pro řešení i studentskou verzi: žádný traceback ani chyba implementace,
        # nedokončené úkoly jen hláškou „Úkol: …“, fáze 2 a 6 proběhnou vždy.
        monkeypatch.setattr(entry, "plot_study", no_plot)
        entry.main(settings(tmp_path))
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        for line in out.splitlines():
            if line.startswith("[NENI HOTOVO]"):
                assert line.startswith("[NENI HOTOVO] Úkol: ")
        assert "Kostra zprávy uložena" in phase_blocks(out)[6]

    @student_task
    @pytest.mark.parametrize("target, design, skipped", [
        ("spst_lib.power.z_sample_size", "paired", {1}),
        ("spst_lib.power.z_power", "paired", {3}),
        ("spst_lib.describe.mean", "paired", {3, 5}),
        ("spst_lib.describe.var", "paired", {3, 5}),
        ("spst_lib.describe.quantile", "paired", {3, 5}),
        ("spst_lib.tables.critical_value", "paired", {1, 3}),
        ("spst_lib.tables.p_value", "paired", {5}),
        ("spst_lib.onesample.ttest_1samp", "paired", {5}),
        ("spst_lib.intervals.mean_ci", "paired", {5}),
        ("spst_lib.twosample.ttest_rel", "paired", {5}),
        ("spst_lib.twosample.cohen_d", "paired", {5}),
        ("spst_lib.nonparametric.rankdata", "paired", {5}),
        ("spst_lib.nonparametric.wilcoxon", "paired", {5}),
        ("spst_lib.twosample.ttest_ind", "independent", {5}),
        ("spst_lib.nonparametric.mannwhitneyu", "independent", {5}),
        ("src.plan.required_sample_size", "paired", {1}),
        ("src.plan.planned_power", "paired", {3}),
        ("src.choice.choose_test", "paired", {4, 5}),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, tmp_path: Path, monkeypatch,
                                               capsys, target, design, skipped) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze (nebo
        # řádky fází 1 a 3), které ji volají; ostatní fáze doběhnou.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        module, name = target.rsplit(".", 1)
        monkeypatch.setattr(lab_module(module), name, unfinished)
        if target.startswith("src."):
            monkeypatch.setattr(entry, name, unfinished)
        monkeypatch.setattr(entry, "plot_study", no_plot)
        changes = INDEPENDENT if design == "independent" else {}
        entry.main(settings(tmp_path, **changes))
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        assert out.count("[NENI HOTOVO] Úkol: testovací nedokončená funkce.") == 1
        blocks = phase_blocks(out)
        assert {phase for phase, text in blocks.items() if "[PRESKOCENO]" in text} == skipped
        assert "Kostra zprávy uložena" in blocks[6]
        # Síla při skutečném rozsahu (fáze 3) nezávisí na popisu dat: chybí jen tehdy,
        # když chybí funkce, kterou výpočet síly sám volá.
        power_needs = ("spst_lib.power.z_power", "spst_lib.tables.critical_value",
                       "src.plan.planned_power")
        assert ("Síla pro plánovaný účinek" in blocks[3]) == (target not in power_needs)

    def test_missing_own_data(self, entry, tmp_path: Path, monkeypatch, capsys) -> None:
        # Platí pro řešení i studentskou verzi: bez data/own/study.csv pokračuje pipeline
        # na ukázce zvoleného designu; fáze 2 a 6 to zřetelně ohlásí, zpráva také.
        monkeypatch.setattr(entry, "plot_study", no_plot)
        entry.main(settings(tmp_path, source="own"))
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "Traceback" not in out and "[CHYBA" not in out
        assert "Upozornění: soubor data/own/study.csv neexistuje" in blocks[2]
        assert "ne z dat skupiny" in blocks[2]
        assert "Zdroj: study_paired_example.csv, syntetická ukázka" in blocks[2]
        assert "kostra zprávy je ze syntetické ukázky" in blocks[6]
        assert "Doplňte měření" not in blocks[6]
        report = (tmp_path / "graphs" / "study_report.md").read_text(encoding="utf-8")
        assert report.startswith("# Zpráva mini-studie\n\n> **Upozornění: soubor")

    @student_task
    def test_missing_own_data_results(self, entry, tmp_path: Path, monkeypatch,
                                      capsys) -> None:
        # Vlastní téma (jiné podmínky) bez souboru: výsledky ukázky tématu B se stejnými
        # čísly jako při DATA_SOURCE = "example", s upozorněním i ve fázi 5.
        require_tasks()
        monkeypatch.setattr(entry, "plot_study", no_plot)
        entry.main(settings(tmp_path, source="own", design="independent",
                            conditions=("cold", "warm"), value_unit="mm"))
        replaced = phase_blocks(capsys.readouterr().out)
        entry.main(settings(tmp_path, **INDEPENDENT))
        chosen = phase_blocks(capsys.readouterr().out)
        assert "H0: odhad 30 s se mezi podmínkami cold a warm" not in replaced[1]
        assert "podmínkami cold a warm neliší" in replaced[1]      # plán skupiny
        assert "[PRESKOCENO]" not in "\n".join(replaced.values())
        for phase in (3, 4):
            assert replaced[phase] == chosen[phase]
        # Blok končí oddělovačem banneru další fáze; upozornění je navíc před ním.
        assert replaced[5].startswith(chosen[5].rsplit("\n", 1)[0])
        assert "Mannův–Whitneyův test (counting − silent)" in replaced[5]
        assert "Upozornění: výsledek je ze syntetické ukázky" in replaced[5]

    def test_wrong_conditions_reported(self, entry, tmp_path: Path, capsys) -> None:
        entry.main(settings(tmp_path, design="independent"))
        out = capsys.readouterr().out
        assert "[CHYBA DAT]" in out and "nastavte CONDITIONS" in out
