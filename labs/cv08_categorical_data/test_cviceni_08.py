# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 16:30:00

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
    Testy cvičení 8. Knihovna spst_lib a funkce src se porovnávají s hodnotami uloženými
    v test_data/reference_cv08.npz (scipy.stats a statsmodels); testy nedokončených
    úkolů jsou označené xfail. Pipeline počítá vždy knihovnou spst_lib (záložní výpočet
    není): testy pipeline, které potřebují studentovy funkce, volají nejdřív
    require_tasks() a ve studentské verzi jsou xfail. Přeskočení přesně závislých fází se
    testuje v řešení s jednou funkcí nahrazenou nedokončenou. Vstupní skript, src
    a spst_lib se načítají až ve fixtures (lab_module), takže syntaktická chyba ve vašem
    souboru shodí jen testy, které ho potřebují.

    Třídy: TestConfig, TestData, TestCore, TestTables, TestIntervals, TestCategorical,
    TestPaired, TestExact, TestStratified, TestExtensions (rozšiřující úkoly, nepovinné),
    TestLibraryCheck, TestPipeline.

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
import pandas as pd
import pytest
import yaml
from scipy import stats

from dataio import (load_china_smoking, load_config, load_laterality, load_penguins,
                    load_throw, read_measurement)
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
TABLES = ("rxc", "small", "near", "species_island", "species_sex", "laterality")
# Vzorce a scipy/statsmodels počítají stejné veličiny jiným pořadím operací; rozdíl je
# zaokrouhlovací chyba (řádově 1e-15 relativně). Tolerance 1e-12 ji pokryje s rezervou.
RTOL = 1e-12
# Absolutní tolerance pro p-hodnoty blízké nule (statsmodels počítá p jako 1 − cdf,
# takže malé p-hodnoty zaokrouhlí na 0 nebo na násobek 1e-16).
ATOL = 1e-12
# Poloměr zásahu throw.hit_radius_cm z config.yaml [cm] a hlavička šablony hodů.
RADIUS = 10.0
HEADER = "measurement_id,dominant_hit,nondominant_hit,dominant_distance_cm,nondominant_distance_cm"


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
    """Vstupní skript cviceni_08.py."""
    return lab_module("cviceni_08")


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

    Klíče: t_<tabulka>, expected_<tabulka>, indep_<tabulka>_yates|pearson ([χ², df, p]),
    cramer_<tabulka>; gof_<jméno> ([χ², df, p]) s gof_<jméno>_observed, _expected, _ddof;
    gof_legacy_die (uložený výstup originálu); ratio_tables, relative_risk, odds_ratio
    (tabulka, spolehlivost levels, [odhad, dolní, horní]); fisher_tables, fisher_pvalue,
    table_probability, fisher_one_sided ([less, greater]); mcnemar_tables, mcnemar
    (tabulka, varianta exact/korekce, [statistika, p]); throw_pairs; prop_counts,
    prop_nobs, propci_<metoda>_<alt>; crit_<rozdělení>_<alt>, stat_/pval_<rozdělení>,
    alphas, dfs; china_or, china_mh, china_crude, china_cmh_plain|corr, strata_synthetic
    a výsledky; r1_probabilities, r1_n, r1_alpha, r1_exact; source.
    """
    with np.load(LAB / "test_data" / "reference_cv08.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def values_of(result) -> np.ndarray:
    """Výsledek (dataclass, číslo nebo pole) jako pole čísel."""
    if hasattr(result, "__dataclass_fields__"):
        result = astuple(result)
    return np.asarray(result, dtype=float)


def require_tasks() -> None:
    """Zavolá všech 16 povinných úkolů cvičení na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lib, src = lab_module("spst_lib"), lab_module("src")
    table = np.array([[3, 1], [2, 4]])
    lib.intervals.proportion_ci(1, 3, 0.95, "wilson", "two-sided")
    lib.tables.critical_value("chi2", 0.05, "greater", 1.0)
    lib.tables.p_value("chi2", 1.0, "greater", 1.0)
    lib.categorical.expected_frequencies(table)
    lib.categorical.chi2_gof(np.array([3, 5]))
    lib.categorical.chi2_independence(table)
    lib.categorical.cramers_v(table)
    lib.categorical.mcnemar(table, exact=True)
    lib.categorical.mcnemar(table, exact=False)
    lib.categorical.relative_risk(table)
    lib.categorical.odds_ratio(table)
    src.paired_table(np.array([1, 0]), np.array([1, 1]))
    src.table_probability(table)
    src.fisher_exact(table)
    src.mantel_haenszel_or(np.array([table, table]))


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
    (neexistují) a grafy do tmp_path/graphs."""
    def factory(changes: dict[str, Any] | None = None) -> Path:
        raw = yaml.safe_load((LAB / "config.yaml").read_text(encoding="utf-8"))
        paths = raw["paths"]
        _update(raw, {"paths": {
            "throw_own_file": str(tmp_path / "own" / "measurement_throw.csv"),
            "laterality_own_file": str(tmp_path / "own" / "measurement_laterality.csv"),
            "throw_example_file": str(LAB / paths["throw_example_file"]),
            "laterality_example_file": str(LAB / paths["laterality_example_file"]),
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
        assert (cfg.data.source, cfg.data.row, cfg.data.column) == ("public", "species",
                                                                    "island")
        assert cfg.goodness_of_fit.observed == (4, 18, 15, 11, 8, 17)
        assert cfg.goodness_of_fit.weights == (1.0,) * 6
        assert cfg.independence.correction is True
        assert cfg.mcnemar.exact is True and cfg.mcnemar.correction is True
        assert cfg.estimation.proportion_method == "wilson"
        assert cfg.paths.throw_example_file == LAB / "data" / "measurement_throw_example.csv"
        assert cfg.paths.reference_file == LAB / "test_data" / "reference_cv08.npz"
        assert (cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol) == (1e-9, 1e-12)
        assert cfg.diagnostics.min_expected == 5.0
        assert cfg.throw.hit_radius_cm == RADIUS

    @pytest.mark.parametrize("changes, key", [
        ({"backend": "scipy"}, "backend"),            # přepínač backend neexistuje
        ({"data": {"source": "synthetic"}}, "data.source"),
        ({"data": {"row": "bill_length_mm"}}, "data.row"),
        ({"data": {"column": "species"}}, "data.column"),     # stejná jako row
        ({"goodness_of_fit": {"observed": [5]}}, "goodness_of_fit.observed"),
        ({"goodness_of_fit": {"observed": [3, -1]}}, r"goodness_of_fit.observed\[1\]"),
        ({"goodness_of_fit": {"observed": [0, 0]}}, "goodness_of_fit.observed"),
        ({"goodness_of_fit": {"observed": [3.5, 2]}}, r"goodness_of_fit.observed\[0\]"),
        ({"goodness_of_fit": {"weights": [1, 1]}}, "goodness_of_fit.weights"),
        ({"goodness_of_fit": {"weights": [1, 1, 1, 1, 1, 0]}},
         r"goodness_of_fit.weights\[5\]"),
        ({"goodness_of_fit": {"alpha": 5}}, "goodness_of_fit.alpha"),
        ({"independence": {"correction": "yes"}}, "independence.correction"),
        ({"independence": {"alpha": 0.0}}, "independence.alpha"),
        ({"throw": {"hit_radius_cm": 0}}, "throw.hit_radius_cm"),
        ({"throw": {"hit_radius_cm": -10.0}}, "throw.hit_radius_cm"),
        ({"throw": {"hit_radius_cm": "10 cm"}}, "throw.hit_radius_cm"),
        ({"mcnemar": {"exact": 1}}, "mcnemar.exact"),
        ({"mcnemar": {"alpha": 1.0}}, "mcnemar.alpha"),
        ({"estimation": {"confidence_level": 95}}, "estimation.confidence_level"),
        ({"estimation": {"proportion_method": "exact"}}, "estimation.proportion_method"),
        ({"diagnostics": {"min_expected": 0}}, "diagnostics.min_expected"),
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
        del raw["mcnemar"]["correction"]
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        with pytest.raises(ValueError, match=r"mcnemar\.correction"):
            load_config(path)

    def test_invalid_yaml_reports_file(self, tmp_path: Path) -> None:
        path = tmp_path / "broken.yaml"
        path.write_text("data: [1, 2\n", encoding="utf-8")
        with pytest.raises(ValueError, match="broken.yaml"):
            load_config(path)

    def test_missing_file(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            load_config(tmp_path / "missing.yaml")


class TestData:
    """Měření, ukázková data a veřejná data (dataio/loader.py)."""

    @pytest.mark.parametrize("kind", ("throw", "laterality"))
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
        for kind, table in zip(("throw", "laterality"), module.make()):
            assert table.to_csv(index=False, lineterminator="\n") == \
                (LAB / "data" / f"measurement_{kind}_example.csv").read_text("utf-8")

    def test_fallback_to_example(self, tmp_path: Path, reference) -> None:
        data = load_laterality(tmp_path / "missing.csv",
                               LAB / "data" / "measurement_laterality_example.csv")
        np.testing.assert_array_equal(data.table, reference["t_laterality"])
        assert data.notice is not None and "Upozornění" in data.notice
        assert data.row_labels == data.column_labels == ("P", "L")
        throw = load_throw(tmp_path / "missing.csv",
                           LAB / "data" / "measurement_throw_example.csv", RADIUS)
        assert throw.first.size == throw.second.size == 20
        assert throw.notice is not None

    def test_own_file_preferred(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement_laterality.csv"
        own.write_text("measurement_id,hand,eye\n1,P,P\n2,P,L\n3,L,L\n4,P,P\n",
                       encoding="utf-8")
        data = load_laterality(own, LAB / "data" / "measurement_laterality_example.csv")
        np.testing.assert_array_equal(data.table, [[2, 1], [0, 1]])
        assert data.notice is None
        own = tmp_path / "measurement_throw.csv"
        own.write_text("measurement_id,dominant_hit,nondominant_hit\n1,1,0\n2,0,0\n",
                       encoding="utf-8")
        throw = load_throw(own, LAB / "data" / "measurement_throw_example.csv", RADIUS)
        np.testing.assert_array_equal(throw.first, [1, 0])
        np.testing.assert_array_equal(throw.second, [0, 0])

    @pytest.mark.parametrize("kind", ("throw", "laterality"))
    def test_empty_template_rejected(self, kind) -> None:
        with pytest.raises(ValueError):
            if kind == "throw":
                load_throw(LAB / "data" / "measurement_throw_template.csv", LAB, RADIUS)
            else:
                load_laterality(LAB / "data" / "measurement_laterality_template.csv", LAB)

    def test_invalid_value_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement_throw.csv"
        own.write_text("measurement_id,dominant_hit,nondominant_hit\n1,1,2\n",
                       encoding="utf-8")
        with pytest.raises(ValueError, match="řádcích"):
            load_throw(own, LAB, RADIUS)
        own = tmp_path / "measurement_laterality.csv"
        own.write_text("measurement_id,hand,eye\n1,P,P\n2,R,L\n", encoding="utf-8")
        with pytest.raises(ValueError, match="řádcích"):
            load_laterality(own, LAB)

    def test_example_hits_from_distance(self, tmp_path: Path) -> None:
        # Ukázka má vyplněné vzdálenosti a zásah jen u šipek mimo terč (0); se zmenšeným
        # poloměrem zásahů ubude, s poloměrem pod nejmenší vzdáleností nezbude žádný.
        example = LAB / "data" / "measurement_throw_example.csv"
        raw = pd.read_csv(example, dtype=str, keep_default_na=False)
        for hand in ("dominant", "nondominant"):
            filled = raw[f"{hand}_distance_cm"] != ""
            assert (raw.loc[filled, f"{hand}_hit"] == "").all()
            assert (raw.loc[~filled, f"{hand}_hit"] == "0").all()
        default = load_throw(tmp_path / "missing.csv", example, RADIUS)
        assert "vzdálenost nejvýše 10 cm" in default.label
        smaller = load_throw(tmp_path / "missing.csv", example, RADIUS - 2)
        assert np.all(smaller.first <= default.first)
        assert np.all(smaller.second <= default.second)
        assert smaller.first.sum() + smaller.second.sum() < \
            default.first.sum() + default.second.sum()
        nearest = min(float(v) for hand in ("dominant", "nondominant")
                      for v in raw[f"{hand}_distance_cm"] if v)
        none = load_throw(tmp_path / "missing.csv", example, nearest / 2)
        assert none.first.sum() == none.second.sum() == 0

    def test_hits_from_distance(self, tmp_path: Path) -> None:
        # Vzdálenost rovná poloměru je zásah; šipka mimo terč má zásah 0 bez vzdálenosti;
        # vyplněný zásah, který vzdálenosti odpovídá, projde.
        own = tmp_path / "measurement_throw.csv"
        own.write_text(f"{HEADER}\n1,,,3.5,12\n2,0,,,10.0\n3,1,0,10,11\n4,1,1,,\n",
                       encoding="utf-8")
        throw = load_throw(own, LAB, RADIUS)
        np.testing.assert_array_equal(throw.first, [1, 0, 1, 1])
        np.testing.assert_array_equal(throw.second, [0, 1, 0, 1])
        assert throw.notice is None
        # Při větším poloměru zapsaný zásah 0 u vzdálenosti 11 cm vzdálenosti neodpovídá.
        with pytest.raises(ValueError, match="řádek 4: nondominant_hit = 0 neodpovídá"):
            load_throw(own, LAB, 12.0)

    def test_file_without_distance_has_no_radius_in_label(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement_throw.csv"
        own.write_text("measurement_id,dominant_hit,nondominant_hit\n1,1,0\n",
                       encoding="utf-8")
        assert "vzdálenost" not in load_throw(own, LAB, RADIUS).label

    @pytest.mark.parametrize("row, match", [
        ("1,0,,3.5,4", r"řádek 2: dominant_hit = 0 neodpovídá dominant_distance_cm = 3\.5"),
        ("1,1,1,4,11", r"řádek 2: nondominant_hit = 1 neodpovídá"),
        ("1,,1,,4", r"prázdnou hodnotu na řádcích \[2\]: chybí dominant_hit "
                    r"i dominant_distance_cm"),
        ("1,,,4,-1", r"nondominant_distance_cm, řádek 2: vzdálenost musí být nezáporné"),
        ("1,,,4,abc", r"nondominant_distance_cm, řádek 2"),
        ("1,,,4,nan", r"nondominant_distance_cm, řádek 2"),
        ("1,,2,4,", r"povolené hodnoty jsou 0, 1"),
    ])
    def test_invalid_distance_rejected(self, tmp_path: Path, row, match) -> None:
        own = tmp_path / "measurement_throw.csv"
        own.write_text(f"{HEADER}\n{row}\n", encoding="utf-8")
        with pytest.raises(ValueError, match=match):
            load_throw(own, LAB, RADIUS)

    def test_one_distance_column_rejected(self, tmp_path: Path) -> None:
        own = tmp_path / "measurement_throw.csv"
        own.write_text("measurement_id,dominant_hit,nondominant_hit,dominant_distance_cm\n"
                       "1,,1,4\n", encoding="utf-8")
        with pytest.raises(ValueError, match="nondominant_distance_cm"):
            load_throw(own, LAB, RADIUS)
        own.write_text("measurement_id,hand,eye\n1,P,\n", encoding="utf-8")
        with pytest.raises(ValueError, match="prázdnou"):
            read_measurement(own, ("hand", "eye"))
        own.write_text("measurement_id,hand\n1,P\n", encoding="utf-8")
        with pytest.raises(ValueError, match="'eye'"):
            read_measurement(own, ("hand", "eye"))

    @pytest.mark.parametrize("row, column", [("species", "island"), ("species", "sex")])
    def test_penguins(self, reference, row, column) -> None:
        data = load_penguins(row, column)
        np.testing.assert_array_equal(data.table, reference[f"t_{row}_{column}"])
        assert data.row_labels == ("Adelie", "Chinstrap", "Gentoo")
        # Pohlaví chybí u 11 tučňáků (palmerpenguins 0.1.6), ostrov a druh nikdy.
        assert data.table.sum() == (333 if column == "sex" else 344)
        assert (data.notice is not None) == (column == "sex")

    def test_china_smoking(self, reference) -> None:
        data = load_china_smoking()
        assert data.tables.shape == (8, 2, 2) and data.names[0] == "Beijing"
        np.testing.assert_array_equal(data.tables[0], [[126, 100], [35, 61]])


class TestCore:
    """spst_lib/core.py: přepravky a kontroly vstupů (předvyplněné)."""

    @pytest.mark.parametrize("table", ([1, 2], [[1, 2]], [[1, -1], [2, 3]],
                                       [[1, np.nan], [2, 3]], [[1.5, 1], [2, 3]],
                                       [[0, 0], [0, 0]]))
    def test_rejects_invalid_table(self, core, table) -> None:
        with pytest.raises(ValueError):
            core.as_table(np.array(table))

    def test_table_options(self, core) -> None:
        with pytest.raises(ValueError, match="2 × 2"):
            core.as_table(np.ones((2, 3)), shape=(2, 2))
        with pytest.raises(ValueError, match="samými nulami"):
            core.as_table(np.array([[1, 0], [2, 0]]), positive_margins=True)
        np.testing.assert_array_equal(core.as_table([[0.5, 1], [2, 3]], integer=False),
                                      [[0.5, 1.0], [2.0, 3.0]])

    @pytest.mark.parametrize("counts", ([3], [3, -1], [2.5, 1], [0, 0], [1, np.inf]))
    def test_rejects_invalid_counts(self, core, counts) -> None:
        with pytest.raises(ValueError):
            core.as_counts(np.array(counts, dtype=float))


class TestTables:
    """spst_lib/tables.py (funkce ze cvičení 4): kritické hodnoty a p-hodnoty."""

    @student_task
    @pytest.mark.parametrize("dist", ("norm", "chi2"))
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_critical_value(self, spst_lib, reference, dist, alternative) -> None:
        dfs = [None] if dist == "norm" else list(reference["dfs"])
        for i, df in enumerate(dfs):
            for j, alpha in enumerate(reference["alphas"]):
                region = spst_lib.tables.critical_value(dist, float(alpha), alternative, df)
                expected = reference[f"crit_{dist}_{alternative}"][i, j]
                np.testing.assert_allclose(values_of(region), expected, rtol=RTOL)

    @student_task
    @pytest.mark.parametrize("dist, df", [("norm", None), ("chi2", 4.0)])
    @pytest.mark.parametrize("alternative", ALTERNATIVES)
    def test_p_value(self, spst_lib, reference, dist, df, alternative) -> None:
        pvalues = [spst_lib.tables.p_value(dist, float(s), alternative, df)
                   for s in reference[f"stat_{dist}"]]
        np.testing.assert_allclose(pvalues, reference[f"pval_{dist}_{alternative}"],
                                   rtol=RTOL)

    def test_quantile(self, spst_lib) -> None:
        # Předvyplněná funkce: kvantil normovaného normálního rozdělení (scipy.stats).
        assert spst_lib.tables.quantile("norm", 0.975) == pytest.approx(stats.norm.ppf(0.975),
                                                                        rel=RTOL)
        with pytest.raises(ValueError):
            spst_lib.tables.distribution("f", 3)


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


class TestCategorical:
    """spst_lib/categorical.py: očekávané četnosti, χ² testy, Cramérovo V, McNemarův test,
    poměr rizik a poměr šancí."""

    @student_task
    @pytest.mark.parametrize("name", TABLES)
    def test_expected_frequencies(self, spst_lib, reference, name) -> None:
        np.testing.assert_allclose(
            spst_lib.categorical.expected_frequencies(reference[f"t_{name}"]),
            reference[f"expected_{name}"], rtol=RTOL)

    @student_task
    @pytest.mark.parametrize("name", TABLES)
    @pytest.mark.parametrize("correction", (True, False))
    def test_chi2_independence(self, spst_lib, reference, name, correction) -> None:
        # U tabulky 2 × 2 se statistika s korekcí a bez ní liší, u větších tabulek ne
        # (Yatesova korekce jen pro df = 1, jako scipy.stats.chi2_contingency).
        res = spst_lib.categorical.chi2_independence(reference[f"t_{name}"], correction)
        key = f"indep_{name}_{'yates' if correction else 'pearson'}"
        np.testing.assert_allclose(values_of(res), reference[key], rtol=RTOL, atol=ATOL)

    @student_task
    def test_yates_does_not_overshoot(self, spst_lib, reference) -> None:
        # Tabulka near: |O − E| < 0,5 ve všech buňkách, korekce dá statistiku 0 a p = 1.
        res = spst_lib.categorical.chi2_independence(reference["t_near"], correction=True)
        assert res.statistic == 0.0 and res.pvalue == 1.0

    @student_task
    @pytest.mark.parametrize("name", TABLES)
    def test_cramers_v(self, spst_lib, reference, name) -> None:
        value = spst_lib.categorical.cramers_v(reference[f"t_{name}"])
        assert value == pytest.approx(float(reference[f"cramer_{name}"]), rel=RTOL, abs=ATOL)

    @student_task
    @pytest.mark.parametrize("name", ("die", "weighted", "ddof"))
    def test_chi2_gof(self, spst_lib, reference, name) -> None:
        expected = reference.get(f"gof_{name}_expected")
        res = spst_lib.categorical.chi2_gof(reference[f"gof_{name}_observed"], expected,
                                            int(reference[f"gof_{name}_ddof"]))
        np.testing.assert_allclose(values_of(res), reference[f"gof_{name}"], rtol=RTOL)

    @student_task
    def test_chi2_gof_matches_original(self, spst_lib, reference) -> None:
        # Originál (cvičení 7, hod kostkou): uložený výstup notebooku χ² a p (17 platných
        # číslic); stejný vzorec, rozdíl jen zaokrouhlovací chyba.
        res = spst_lib.categorical.chi2_gof(reference["gof_die_observed"])
        np.testing.assert_allclose([res.statistic, res.pvalue], reference["gof_legacy_die"],
                                   rtol=RTOL)

    def test_chi2_gof_rejects_invalid_expected(self, spst_lib) -> None:
        # Kontroly vstupů stojí před úkolem, platí i ve studentské verzi.
        with pytest.raises(ValueError, match="Součet"):
            spst_lib.categorical.chi2_gof(np.array([5, 5]), np.array([4.0, 4.0]))
        with pytest.raises(ValueError, match="ddof"):
            spst_lib.categorical.chi2_gof(np.array([5, 5]), None, 1)

    @student_task
    @pytest.mark.parametrize("variant", range(3))
    def test_mcnemar(self, spst_lib, reference, variant) -> None:
        # Varianty jako statsmodels: (exact, correction) = (True, True), (False, True),
        # (False, False); porovnává se statistika a p-hodnota.
        exact, correction = ((True, True), (False, True), (False, False))[variant]
        for table, expected in zip(reference["mcnemar_tables"], reference["mcnemar"]):
            res = spst_lib.categorical.mcnemar(table, exact, correction)
            np.testing.assert_allclose([res.statistic, res.pvalue], expected[variant],
                                       rtol=RTOL, atol=ATOL)
            assert (math.isnan(res.df) if exact else res.df == 1)

    def test_mcnemar_needs_discordant_pairs(self, spst_lib) -> None:
        with pytest.raises(ValueError, match="nesouhlasný"):
            spst_lib.categorical.mcnemar(np.array([[5, 0], [0, 3]]))

    @student_task
    @pytest.mark.parametrize("function, key", [("relative_risk", "relative_risk"),
                                               ("odds_ratio", "odds_ratio")])
    def test_ratios(self, spst_lib, reference, function, key) -> None:
        # Poslední tabulka má necelé četnosti (po korekci +0,5); reference ze statsmodels.
        for table, expected in zip(reference["ratio_tables"], reference[key]):
            for level, row in zip(reference["levels"], expected):
                res = getattr(spst_lib.categorical, function)(table, float(level))
                np.testing.assert_allclose(values_of(res), row, rtol=RTOL)

    def test_ratios_reject_zero_cells(self, spst_lib) -> None:
        with pytest.raises(ValueError, match="0,5"):
            spst_lib.categorical.odds_ratio(np.array([[3, 0], [2, 4]]))
        with pytest.raises(ValueError, match="0,5"):
            spst_lib.categorical.relative_risk(np.array([[0, 3], [2, 4]]))

    def test_rejects_zero_margin(self, spst_lib) -> None:
        # Kontrola vstupu stojí před úkolem, platí i ve studentské verzi.
        with pytest.raises(ValueError, match="samými nulami"):
            spst_lib.categorical.chi2_independence(np.array([[3, 0], [5, 0]]))


class TestPaired:
    """src/paired.py: tabulka párových výsledků."""

    @student_task
    def test_paired_table(self, src, reference) -> None:
        throw = load_throw(LAB / "missing.csv", LAB / "data" / "measurement_throw_example.csv",
                           RADIUS)
        table = src.paired_table(throw.first, throw.second)
        np.testing.assert_array_equal(table, reference["throw_pairs"])

    @student_task
    def test_paired_table_orientation(self, src) -> None:
        # Ruční příklad: osoba 1 zásah oběma, osoba 2 jen první, osoba 3 jen druhou rukou.
        table = src.paired_table(np.array([1, 1, 0]), np.array([1, 0, 1]))
        np.testing.assert_array_equal(table, [[1, 1], [1, 0]])

    def test_rejects_invalid_input(self, src) -> None:
        with pytest.raises(ValueError):
            src.paired_table(np.array([1, 2]), np.array([0, 1]))
        with pytest.raises(ValueError):
            src.paired_table(np.array([1, 0]), np.array([0, 1, 1]))


class TestExact:
    """src/exact.py: pravděpodobnost tabulky a Fisherův exaktní test."""

    @student_task
    def test_table_probability(self, src, reference) -> None:
        for table, expected in zip(reference["fisher_tables"], reference["table_probability"]):
            assert src.table_probability(table) == pytest.approx(float(expected), rel=RTOL)

    @student_task
    def test_fisher_exact(self, src, reference) -> None:
        # Obsahuje tabulky se stejně pravděpodobnými protějšky ([[4, 4], [4, 4]],
        # [[9, 1], [1, 9]]): tolerance 1 + 1e-7 je musí započítat jako scipy.
        for table, expected in zip(reference["fisher_tables"], reference["fisher_pvalue"]):
            assert src.fisher_exact(table) == pytest.approx(float(expected), rel=RTOL)

    def test_rejects_zero_margin(self, src) -> None:
        with pytest.raises(ValueError):
            src.fisher_exact(np.array([[0, 0], [3, 4]]))


class TestStratified:
    """src/stratified.py: souhrnná tabulka a Mantelův–Haenszelův odhad."""

    @student_task
    def test_mantel_haenszel_china(self, src, reference) -> None:
        tables = load_china_smoking().tables
        assert src.mantel_haenszel_or(tables) == pytest.approx(float(reference["china_mh"]),
                                                              rel=RTOL)

    @student_task
    def test_mantel_haenszel_synthetic(self, src, reference) -> None:
        value = src.mantel_haenszel_or(reference["strata_synthetic"])
        assert value == pytest.approx(float(reference["strata_synthetic_mh"]), rel=RTOL)

    def test_crude_table(self, src, reference) -> None:
        crude = src.crude_table(load_china_smoking().tables)
        np.testing.assert_array_equal(crude, [[2930, 2359], [1151, 1979]])
        with pytest.raises(ValueError):
            src.crude_table(np.ones((2, 3)))


@pytest.fixture
def extensions():
    """Modul rozšiřujících úkolů src/extensions.py (balík src ho nenačítá)."""
    return lab_module("src.extensions")


def scipy_p_value(dist: str, statistic: float, alternative: str, df: float) -> float:
    """Pravý chvost rozdělení χ² ze scipy.stats pro test R2 (hotová funkce, ne úkol)."""
    assert dist == "chi2" and alternative == "greater"
    return float(stats.chi2.sf(statistic, df))


class TestExtensions:
    """src/extensions.py: rozšiřující úkoly R1–R3 (nepovinné)."""

    @extension_task
    def test_gof_rejection_rate(self, extensions, reference) -> None:
        # R1 se scipy.stats.chisquare: podíl zamítnutí se porovná s přesnou hodnotou
        # (výčet všech výsledků, make_reference.py) v násobcích Monte Carlo chyby.
        repetitions = 4000
        exact = float(reference["r1_exact"])
        rate = extensions.simulate_gof_rejection(
            np.random.default_rng(20261214), lambda o, e: stats.chisquare(o, e),
            reference["r1_probabilities"], int(reference["r1_n"]), repetitions,
            float(reference["r1_alpha"]))
        standard_error = math.sqrt(exact * (1 - exact) / repetitions)
        assert abs(rate - exact) <= 4 * standard_error

    @extension_task
    @pytest.mark.parametrize("correction", (False, True))
    def test_cmh(self, extensions, reference, correction) -> None:
        res = extensions.cmh_test(load_china_smoking().tables, scipy_p_value, correction)
        expected = reference[f"china_cmh_{'corr' if correction else 'plain'}"]
        assert res.statistic == pytest.approx(float(expected[0]), rel=RTOL)
        assert res.pvalue == pytest.approx(float(expected[1]), abs=ATOL)
        res = extensions.cmh_test(reference["strata_synthetic"], scipy_p_value, True)
        np.testing.assert_allclose([res.statistic, res.pvalue],
                                   reference["strata_synthetic_cmh_corr"], rtol=RTOL)

    @extension_task
    def test_fisher_one_sided(self, extensions, reference) -> None:
        for table, expected in zip(reference["fisher_tables"], reference["fisher_one_sided"]):
            if 0 in table.sum(axis=0) or 0 in table.sum(axis=1):
                continue
            pvalues = [extensions.fisher_one_sided(table, alt) for alt in ("less", "greater")]
            np.testing.assert_allclose(pvalues, expected, rtol=RTOL)


class TestLibraryCheck:
    """utils/library_check.py: fáze Kontrola knihovny (scipy, statsmodels a uložená čísla
    jen ke kontrole, výsledek se dál nepoužívá)."""

    FUNCTIONS = ["intervals.proportion_ci", "tables.critical_value", "tables.p_value",
                 "categorical.expected_frequencies", "categorical.chi2_gof",
                 "categorical.chi2_independence", "categorical.cramers_v",
                 "categorical.mcnemar", "categorical.relative_risk",
                 "categorical.odds_ratio"]

    def test_difference(self) -> None:
        assert difference((-math.inf, 2.0), (-math.inf, 2.0), 0) == 0
        assert difference((-math.inf, 2.0), (0.0, 2.0), 0) == math.inf
        assert difference(1000.5, 1000.0, 0.0) == pytest.approx(0.5 / 1000.5)
        assert difference(0.0, 0.0, 0.0) == 0.0 and difference(1e-310, 0.0, 1e-12) == 0.0

    def test_noise_around_zero_matches(self) -> None:
        cfg = load_config(LAB / "config.yaml")
        case = CheckCase("tables.p_value", "npz", lambda: (4e-17, 0.3), lambda: (0.0, 0.3))
        assert check_library([case], cfg.diagnostics.check_rtol,
                             cfg.diagnostics.check_atol)[0].status == "shoda"

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržený balík spst_lib: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        modules = {"intervals": ("proportion_ci",),
                   "tables": ("critical_value", "p_value"),
                   "categorical": ("expected_frequencies", "chi2_gof", "chi2_independence",
                                   "cramers_v", "mcnemar", "relative_risk", "odds_ratio")}
        return SimpleNamespace(**{
            module: SimpleNamespace(**{name: functions.get(name, unfinished) for name in names})
            for module, names in modules.items()})

    def test_unfinished_and_faulty_reported(self, reference) -> None:
        def faulty(*_args, **_kwargs):
            raise TypeError("chybný typ")

        results = check_library(library_cases(self.fake_lib(mcnemar=faulty), reference),
                                1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        assert list(status) == self.FUNCTIONS
        assert status.pop("categorical.mcnemar") == "chyba"
        assert set(status.values()) == {"není hotová"}
        faulty_result = next(r for r in results if r.function == "categorical.mcnemar")
        assert faulty_result.message == "TypeError: chybný typ"

    def test_wrong_function_detected(self, reference, core) -> None:
        # Chybné funkce bez postupu úkolů (konstanty): kontrola je odhalí jako rozdíl.
        lib = self.fake_lib(
            cramers_v=lambda table: 0.5,
            chi2_gof=lambda observed, expected=None, ddof=0: core.HypothesisResult(1.0, 1, 0.5),
            mcnemar=lambda table, exact=True, correction=True: core.HypothesisResult(
                1.0, 1, 0.5),
            odds_ratio=lambda table, level=0.95: core.RatioEstimate(1.0, 0.5, 2.0))
        results = check_library(library_cases(lib, reference), 1e-9, 1e-12)
        status = {result.function: result.status for result in results}
        for name in ("cramers_v", "chi2_gof", "mcnemar", "odds_ratio"):
            assert status[f"categorical.{name}"] == "rozdíl"
        sources = {result.function: result.reference for result in results}
        assert sources["categorical.chi2_independence"] == "scipy.stats.chi2_contingency"
        assert sources["tables.p_value"].startswith("uloženým číslům")

    @student_task
    def test_solution_matches(self, spst_lib, reference) -> None:
        require_tasks()
        cfg = load_config(LAB / "config.yaml")
        results = check_library(library_cases(spst_lib, reference),
                                cfg.diagnostics.check_rtol, cfg.diagnostics.check_atol)
        assert [r.function for r in results] == self.FUNCTIONS
        assert {r.status for r in results} == {"shoda"}, results


class TestPipeline:
    """Vstupní skript cviceni_08.py: pipeline počítá vždy knihovnou spst_lib."""

    @student_task
    @pytest.mark.parametrize("source", ("public", "board"))
    def test_main_runs(self, entry, make_config, tmp_path: Path, capsys, source) -> None:
        require_tasks()
        entry.main(make_config({"data": {"source": source}}))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == 10                   # fáze 8: všech 10 funkcí
        for name in ("goodness_of_fit.png", f"profiles_{source}.png", "hits_by_hand.png",
                     "forest_china_smoking.png"):
            assert (tmp_path / "graphs" / name).is_file()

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
    @pytest.mark.parametrize("target, label, skipped", [
        ("spst_lib.categorical.chi2_gof", "categorical.chi2_gof", {2}),
        ("spst_lib.categorical.expected_frequencies", "categorical.expected_frequencies",
         {3, 4}),
        ("spst_lib.categorical.cramers_v", "categorical.cramers_v", {3}),
        ("spst_lib.categorical.mcnemar", "categorical.mcnemar", {5}),
        ("spst_lib.categorical.relative_risk", "categorical.relative_risk", {6}),
        ("spst_lib.categorical.odds_ratio", "categorical.odds_ratio", {6, 7}),
        ("spst_lib.intervals.proportion_ci", "intervals.proportion_ci", {5, 6}),
        ("spst_lib.tables.critical_value", "tables.critical_value", {2, 3, 4, 5}),
        ("cviceni_08.paired_table", None, {5}),
        ("cviceni_08.fisher_exact", None, {4}),
        ("cviceni_08.mantel_haenszel_or", None, {7}),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_config, monkeypatch, capsys,
                                               target, label, skipped) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # volají, ostatní fáze doběhnou a fáze 8 ji vypíše jako nedokončenou. Funkce
        # expected_frequencies volá i chi2_independence a cramers_v, proto je v kontrole
        # knihovny „není hotová“ u tří funkcí.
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
        library = [line.split()[0] for line in blocks[8].splitlines()
                   if " není hotová: testovací nedokončená funkce." in line]
        if label is None:
            assert library == []
        elif label == "categorical.expected_frequencies":
            assert library == [label, "categorical.chi2_independence",
                               "categorical.cramers_v"]
        else:
            assert library == [label]

    @student_task
    def test_phase_results_match_reference(self, entry, make_config, reference) -> None:
        require_tasks()
        cfg = load_config(make_config())
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        independence, laterality, throw, strata = entry.phase_1_data(cfg)
        gof = entry.phase_2_goodness_of_fit(cfg, lib, tasks)
        np.testing.assert_allclose(values_of(gof), reference["gof_die"], rtol=RTOL)
        result = entry.phase_3_independence(cfg, independence, lib, tasks)
        np.testing.assert_allclose(values_of(result), reference["indep_species_island_yates"],
                                   rtol=RTOL)
        summary = entry.phase_4_two_by_two(cfg, laterality, lib, tasks)
        np.testing.assert_allclose(values_of(summary.pearson),
                                   reference["indep_laterality_pearson"], rtol=RTOL)
        np.testing.assert_allclose(values_of(summary.yates),
                                   reference["indep_laterality_yates"], rtol=RTOL)
        assert summary.fisher_pvalue == pytest.approx(
            stats.fisher_exact(reference["t_laterality"]).pvalue, rel=RTOL)
        mc = entry.phase_5_mcnemar(cfg, throw, lib, tasks)
        np.testing.assert_array_equal(mc.table, reference["throw_pairs"])
        stratified = entry.phase_7_stratified(cfg, strata, lib, tasks)
        np.testing.assert_allclose([values_of(s) for s in stratified.strata],
                                   reference["china_or"], rtol=RTOL)
        np.testing.assert_allclose(values_of(stratified.crude), reference["china_crude"],
                                   rtol=RTOL)
        assert stratified.pooled == pytest.approx(float(reference["china_mh"]), rel=RTOL)

    @student_task
    def test_settings_from_config(self, entry, make_config, capsys) -> None:
        # Korekce a rozhodující varianta McNemarova testu se čtou z config.yaml.
        require_tasks()
        cfg = load_config(make_config({"data": {"source": "board"},
                                       "independence": {"correction": False},
                                       "mcnemar": {"exact": False, "correction": False}}))
        lib, tasks = spst_lib_module(), UnfinishedTasks()
        independence, _, throw, _ = entry.phase_1_data(cfg)
        result = entry.phase_3_independence(cfg, independence, lib, tasks)
        assert "(Yatesova korekce)" not in capsys.readouterr().out
        pearson = lib.categorical.chi2_independence(independence.table, correction=False)
        assert result.statistic == pearson.statistic
        mc = entry.phase_5_mcnemar(cfg, throw, lib, tasks)
        out = capsys.readouterr().out
        # Ukázková data: b = 7, c = 1; bez korekce (7 − 1)²/8 = 4,5 > 3,841, zamítá se.
        assert mc.asymptotic.statistic == pytest.approx(4.5, rel=RTOL)
        assert "Rozhoduje χ² aproximace: H0 zamítáme" in out
        assert "bez korekce" in out

    @student_task
    def test_zero_cell_uses_half_correction(self, entry, make_config, tmp_path: Path,
                                            capsys) -> None:
        require_tasks()
        own = tmp_path / "own" / "measurement_laterality.csv"
        own.parent.mkdir()
        own.write_text("measurement_id,hand,eye\n1,P,P\n2,P,L\n3,L,L\n4,P,P\n5,L,L\n",
                       encoding="utf-8")
        cfg = load_config(make_config())
        _, laterality, _, _ = entry.phase_1_data(cfg)
        rr, odds = entry.phase_6_ratios(cfg, laterality, spst_lib_module(), UnfinishedTasks())
        assert "korekce +0,5" in capsys.readouterr().out
        # Tabulka [[2, 1], [0, 2]] + 0,5: OR = 2,5 · 2,5 / (1,5 · 0,5) = 8,333...
        assert odds.estimate == pytest.approx(2.5 * 2.5 / (1.5 * 0.5), rel=RTOL)
        assert rr.estimate == pytest.approx((2.5 / 4.0) / (0.5 / 3.0), rel=RTOL)

    @pytest.mark.parametrize("content, message", [
        ("measurement_id,dominant_hit,nondominant_hit\n1,1,x\n", "povolené hodnoty"),
        (f"{HEADER}\n1,,,4,6\n2,1,,12.5,3\n", "řádek 3: dominant_hit = 1 neodpovídá"),
    ])
    def test_broken_measurement_reports_error(self, entry, make_config, tmp_path: Path,
                                              capsys, content, message) -> None:
        # Chybný vlastní soubor hodů (neplatná hodnota, zásah v rozporu se vzdáleností):
        # fáze 1 ohlásí chybu dat a fáze 5 se přeskočí; ostatní fáze na něm nezávisejí
        # (ve studentské verzi se přeskakují kvůli úkolům).
        own = tmp_path / "own" / "measurement_throw.csv"
        own.parent.mkdir()
        own.write_text(content, encoding="utf-8")
        entry.main(make_config())
        blocks = phase_blocks(capsys.readouterr().out)
        assert "[CHYBA DAT] Soubor measurement_throw.csv" in blocks[1]
        assert message in blocks[1]
        assert blocks[5].count("[PRESKOCENO]") == 1
        assert "[PRESKOCENO] Fáze 5 nemá data z fáze 1." in blocks[5]
        assert "Traceback" not in "\n".join(blocks.values())

    def test_invalid_config_exits(self, entry, make_config, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_config({"data": {"column": "species"}}))
        assert exit_info.value.code == 1
        assert "[CHYBA KONFIGURACE] data.column" in capsys.readouterr().out
