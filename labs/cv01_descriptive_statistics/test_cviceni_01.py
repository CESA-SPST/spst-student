# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 15:20:00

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
    Testy cvičení 1. Funkce se porovnávají s hodnotami uloženými
    v test_data/reference_cv01.npz (přesný výpočet v racionální aritmetice podle vzorců
    z README, ověřený proti numpy a scipy); testy nedokončených úkolů jsou označené
    xfail. Pipeline počítá vždy vašimi funkcemi (záložní výpočet není): testy pipeline,
    které je potřebují, volají nejdřív require_tasks() a ve studentské verzi jsou xfail.
    Přeskočení přesně závislých fází se testuje v řešení s jednou funkcí nahrazenou
    nedokončenou. Soubor cviceni_01.py se načítá až ve fixture (lab_module), takže
    syntaktická chyba v něm shodí jen testy, které ho potřebují.

    Třídy: TestSettings, TestData, TestClean, TestDescribe, TestExtensions (rozšiřující
    úkoly, nepovinné), TestFunctionCheck, TestPipeline.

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

import numpy as np
import pytest
from palmerpenguins import load_penguins

LAB = Path(__file__).resolve().parent
EXAMPLE_FILE = LAB / "data" / "measurement_example.csv"
TEMPLATE_FILE = LAB / "data" / "measurement_template.csv"
student_task = pytest.mark.xfail(raises=NotImplementedError, strict=False,
                                 reason="Studentský úkol zatím není doplněn.")
# Rozšiřující úkoly jsou nepovinné. Nedoplněný úkol skončí xfailed jako povinný úkol
# a výsledek testů neovlivní; doplněný, ale chybný úkol skončí FAILED, protože pokus
# o řešení má dostat stejnou zpětnou vazbu jako povinný úkol.
extension_task = pytest.mark.xfail(raises=NotImplementedError, strict=False,
                                   reason="Rozšiřující úkol (nepovinný) zatím není doplněn.")
NUMERIC = ("bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g")
SAMPLES = ("foot", "siblings", "waiting", "even", "odd", "pair", "single") + tuple(
    f"adelie_{column}" for column in NUMERIC)
METHODS = ("linear", "weibull")
# Reference je přesná hodnota vzorce zaokrouhlená na float. Výpočet ve floatech (vaše
# funkce, numpy) se od ní liší zaokrouhlením, nejvýš o několik jednotek v posledním
# řádu (relativně ~1e-15). Tolerance 1e-12 · max(1, |reference|) to pokryje s rezervou
# i u hodnot, které jsou přesně 0 (např. MAD počtu sourozenců).
RTOL = 1e-12


def lab_module(name: str):
    """Načte modul cvičení až v testu, který ho používá.

    Chyba ve vašem souboru (např. SyntaxError) tak shodí jen testy, které modul
    potřebují; ostatní testy proběhnou. Vstupní skript při chybě importu vypíše
    [CHYBA IMPORTU] a skončí (SystemExit); test to ohlásí jako chybu."""
    try:
        return importlib.import_module(name)
    except SystemExit:
        pytest.fail(f"{name} se nenačetl, viz hlášku [CHYBA IMPORTU] ve výpisu testu.",
                    pytrace=False)


@pytest.fixture
def entry():
    """Vstupní skript cviceni_01.py (studentské funkce i pipeline)."""
    return lab_module("cviceni_01")


@pytest.fixture(scope="session")
def reference() -> dict[str, np.ndarray]:
    """Referenční hodnoty (test_data/make_reference.py, mimo studentskou verzi).

    Klíče: x_<výběr> (kromě tučňáků), n_/mean_/var0_/var1_/mad_<výběr>,
    quantile_<konvence>_<výběr> (řády v orders), iqr_<konvence>_<výběr>,
    trim10_/trim20_/skew_<výběr>, rows_/missing_<all|adelie>, numeric, samples, source.
    """
    with np.load(LAB / "test_data" / "reference_cv01.npz", allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


@pytest.fixture(scope="session")
def samples(reference) -> dict[str, np.ndarray]:
    """Výběry k referenci; tučňáci Adelie z balíku palmerpenguins bez chybějících hodnot."""
    values = {name: reference[f"x_{name}"] for name in SAMPLES if not name.startswith("adelie")}
    penguins = load_penguins()
    adelie = penguins[penguins["species"] == "Adelie"]
    for column in NUMERIC:
        values[f"adelie_{column}"] = adelie[column].dropna().to_numpy(dtype=float)
    return values


def assert_close(actual, expected, rtol: float = RTOL) -> None:
    """|a − b| ≤ rtol · max(1, |b|) po složkách."""
    values = np.asarray(actual, dtype=float)
    expected = np.asarray(expected, dtype=float)
    assert values.shape == expected.shape
    assert np.all(np.abs(values - expected) <= rtol * np.maximum(1.0, np.abs(expected))), \
        (values, expected)


def require_tasks() -> None:
    """Zavolá všech 6 povinných úkolů na malém vstupu; výsledky nekontroluje.

    Ve studentské verzi vyvolá NotImplementedError prvního nedokončeného úkolu, takže
    test pipeline označený student_task je xfail; v řešení projde. Testy pipeline ho volají
    jako první, protože pipeline nedokončenou funkci zachytí a fázi jen přeskočí."""
    lab = lab_module("cviceni_01")
    x = np.array([1.0, 2.0, 4.0])
    lab.clean_values(x, 0.0, 10.0)
    lab.mean(x)
    lab.var(x, 1)
    lab.quantile(x, 0.25, "linear")
    lab.iqr(x, "weibull")
    lab.mad(x)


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


@pytest.fixture
def make_settings(entry, tmp_path: Path):
    """Vrátí funkci, která vytvoří nastavení z konstant souboru se změnami. Výchozí
    změny: vlastní měření v tmp_path/own (neexistuje) a grafy do tmp_path/graphs."""
    def factory(**changes):
        base = entry.settings_from_constants()
        return dataclasses.replace(base, own_file=tmp_path / "own" / "measurement.csv",
                                   graphs_dir=tmp_path / "graphs", **changes)
    return factory


class TestSettings:
    """Konstanty na začátku cviceni_01.py a jejich kontrola."""

    def test_defaults(self, entry) -> None:
        cfg = entry.settings_from_constants()
        entry.check_settings(cfg)
        assert (cfg.source, cfg.species, cfg.quantile_method) == ("public", "Adelie", "linear")
        assert cfg.outlier_factor == 1.5
        assert cfg.example_file == EXAMPLE_FILE

    @pytest.mark.parametrize("field, value, constant", [
        ("source", "tabule", "DATA_SOURCE"), ("species", "adelie", "PUBLIC_SPECIES"),
        ("quantile_method", "nearest", "QUANTILE_METHOD"),
        ("outlier_factor", 0, "OUTLIER_FACTOR"), ("outlier_factor", True, "OUTLIER_FACTOR"),
        ("hist_bins", 0, "HIST_BINS"), ("hist_bins", "many", "HIST_BINS"),
        ("check_rtol", 0.0, "CHECK_RTOL"),
    ])
    def test_invalid_values_rejected(self, make_settings, entry, field, value,
                                     constant) -> None:
        with pytest.raises(ValueError, match=constant):
            entry.check_settings(make_settings(**{field: value}))

    @pytest.mark.parametrize("changes", [
        {"source": "board"}, {"species": None}, {"species": "Gentoo"},
        {"quantile_method": "weibull"}, {"outlier_factor": 3}, {"hist_bins": 12},
        {"hist_bins": "sturges"},
    ])
    def test_valid_values_accepted(self, make_settings, entry, changes) -> None:
        entry.check_settings(make_settings(**changes))


class TestData:
    """Měření z hodiny, ukázková data a Palmer Penguins (předvyplněné načítání)."""

    def test_example_matches_template_header(self) -> None:
        template = TEMPLATE_FILE.read_text("utf-8")
        example = EXAMPLE_FILE.read_text("utf-8")
        assert example.splitlines()[0] == template.strip()

    def test_example_regenerates(self) -> None:
        # Ukázková data vyrobil skript data/make_example.py se seedem v hlavičce.
        spec = importlib.util.spec_from_file_location("make_example",
                                                      LAB / "data" / "make_example.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert module.make().to_csv(index=False, lineterminator="\n") == \
            EXAMPLE_FILE.read_text("utf-8")

    def test_example_values(self, entry, reference) -> None:
        # 10 dobrovolníků; u jednoho chybí počet sourozenců (odmítnutá odpověď).
        frame = entry.read_measurement(EXAMPLE_FILE)
        assert len(frame) == 10
        np.testing.assert_array_equal(frame["foot_length_cm"].to_numpy(), reference["x_foot"])
        siblings = frame["siblings"].to_numpy(dtype=float)
        assert int(np.isnan(siblings).sum()) == 1
        np.testing.assert_array_equal(siblings[~np.isnan(siblings)], reference["x_siblings"])
        assert set(frame["dominant_hand"]) <= {"L", "P"}

    def test_fallback_to_example(self, entry, tmp_path: Path) -> None:
        data = entry.load_measurement(tmp_path / "missing.csv", EXAMPLE_FILE)
        assert data.notice is not None and "Upozornění" in data.notice
        assert len(data.frame) == 10

    def test_own_file_preferred(self, entry, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,foot_length_cm,dominant_hand,siblings\n"
                       "1,24.5,L,0\n2,27,P,\n",
                       encoding="utf-8")
        data = entry.load_measurement(own, EXAMPLE_FILE)
        assert data.notice is None
        np.testing.assert_array_equal(data.frame["foot_length_cm"].to_numpy(), [24.5, 27.0])
        assert data.frame["siblings"].isna().tolist() == [False, True]

    def test_empty_template_rejected(self, entry) -> None:
        with pytest.raises(ValueError, match="žádné měření"):
            entry.read_measurement(TEMPLATE_FILE)

    def test_decimal_comma_rejected(self, entry, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text('measurement_id,foot_length_cm,dominant_hand,siblings\n1,25.5,P,1\n'
                       '2,"26,5",L,0\n', encoding="utf-8")
        with pytest.raises(ValueError, match=r"řádcích \[3\]"):
            entry.read_measurement(own)

    def test_missing_column_rejected(self, entry, tmp_path: Path) -> None:
        own = tmp_path / "measurement.csv"
        own.write_text("measurement_id,foot_length_cm,dominant_hand\n1,25.5,P\n", encoding="utf-8")
        with pytest.raises(ValueError, match="siblings"):
            entry.read_measurement(own)

    def test_public_loads(self, entry, reference) -> None:
        # Palmer Penguins (palmerpenguins 0.1.6): 344 tučňáků, z toho 152 druhu Adelie;
        # u každé numerické proměnné chybějí 2 hodnoty, u druhu Adelie 1.
        everything, adelie = entry.load_public(None), entry.load_public("Adelie")
        assert len(everything.frame) == int(reference["rows_all"])
        assert len(adelie.frame) == int(reference["rows_adelie"])
        assert set(adelie.frame["species"]) == {"Adelie"}
        missing = adelie.frame[list(NUMERIC)].isna().sum().to_numpy()
        np.testing.assert_array_equal(missing, reference["missing_adelie"])

    def test_variables_described(self, entry) -> None:
        # Každá proměnná má typ a škálu; numerické mají přípustný rozsah pro čištění.
        for variables in (entry.PUBLIC_VARIABLES, entry.BOARD_VARIABLES):
            for v in variables:
                assert v.kind in ("kategoriální", "diskrétní", "spojitá", "identifikátor")
                assert v.scale in ("nominální", "ordinální", "intervalová", "poměrová", "—")
                if v.limits is not None:
                    assert v.limits[0] < v.limits[1]
        frame = entry.load_public(None).frame
        assert [v.column for v in entry.PUBLIC_VARIABLES] == list(frame.columns)


class TestClean:
    """Úkol clean_values: chybějící a nemožné hodnoty (README, sekce 5.7)."""

    @student_task
    def test_missing_and_impossible(self, entry) -> None:
        # Délka chodidla v cm s rozsahem [10; 40]: 2,6 a 265 jsou chyby zápisu (posunutá
        # desetinná čárka), 41 je mimo rozsah; meze samotné jsou přípustné.
        values = np.array([25.0, np.nan, 2.6, 265.0, 24.5, np.nan, 41.0, 10.0, 40.0])
        result = entry.clean_values(values, 10.0, 40.0)
        np.testing.assert_array_equal(result.values, [25.0, 24.5, 10.0, 40.0])
        assert result.missing == 2
        np.testing.assert_array_equal(result.impossible, [2.6, 265.0, 41.0])

    @student_task
    def test_integer_counts(self, entry) -> None:
        # Počet sourozenců: jen celá čísla v [0; 20].
        values = np.array([0.0, 1.0, 2.5, -1.0, 21.0, 3.0, np.nan])
        result = entry.clean_values(values, 0.0, 20.0, integer=True)
        np.testing.assert_array_equal(result.values, [0.0, 1.0, 3.0])
        assert result.missing == 1
        np.testing.assert_array_equal(result.impossible, [2.5, -1.0, 21.0])

    @student_task
    def test_outlier_is_kept(self, entry, reference) -> None:
        # Odlehlá doba čekání 112 min je možná: čištění ji ponechá (odlehlé se jen označí).
        result = entry.clean_values(reference["x_waiting"], 0.0, math.inf)
        np.testing.assert_array_equal(result.values, reference["x_waiting"])
        assert result.missing == 0 and result.impossible.size == 0

    @student_task
    def test_public_counts(self, entry, reference, samples) -> None:
        frame = entry.load_public("Adelie").frame
        for column, missing in zip(NUMERIC, reference["missing_adelie"]):
            result = entry.clean_values(frame[column].to_numpy(dtype=float), 0.0, math.inf)
            assert result.missing == int(missing)
            np.testing.assert_array_equal(result.values, samples[f"adelie_{column}"])

    def test_rejects_invalid_input(self, entry) -> None:
        with pytest.raises(ValueError):
            entry.clean_values(np.ones((2, 2)), 0.0, 1.0)
        with pytest.raises(ValueError):
            entry.clean_values(np.ones(3), 5.0, 1.0)


class TestDescribe:
    """Úkoly mean, var, quantile, iqr a mad (README, sekce 5.2 až 5.5)."""

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_mean(self, entry, reference, samples, name) -> None:
        assert_close(entry.mean(samples[name]), reference[f"mean_{name}"])

    @student_task
    @pytest.mark.parametrize("ddof", (0, 1))
    @pytest.mark.parametrize("name", [n for n in SAMPLES if n != "single"])
    def test_var(self, entry, reference, samples, name, ddof) -> None:
        assert_close(entry.var(samples[name], ddof), reference[f"var{ddof}_{name}"])

    @student_task
    def test_var_default_is_sample_variance(self, entry, reference) -> None:
        # Výchozí ddof = 1 (na rozdíl od numpy.var s ddof = 0).
        assert_close(entry.var(reference["x_foot"]), reference["var1_foot"])

    @student_task
    @pytest.mark.parametrize("method", METHODS)
    @pytest.mark.parametrize("name", SAMPLES)
    def test_quantile(self, entry, reference, samples, name, method) -> None:
        values = [entry.quantile(samples[name], float(q), method) for q in reference["orders"]]
        assert_close(values, reference[f"quantile_{method}_{name}"])

    @student_task
    def test_quantile_by_hand(self, entry, reference) -> None:
        # Doba čekání (README, sekce 5.4): n = 9, medián 70 v obou konvencích;
        # linear h = 8·q + 1 → Q1 = x(3) = 66, Q3 = x(7) = 75; weibull h = 10·q →
        # Q1 = x(2) + 0,5·(x(3) − x(2)) = 64, Q3 = x(7) + 0,5·(x(8) − x(7)) = 78.
        x = reference["x_waiting"]
        assert [entry.quantile(x, q, "linear") for q in (0.25, 0.5, 0.75)] == [66, 70, 75]
        assert [entry.quantile(x, q, "weibull") for q in (0.25, 0.5, 0.75)] == \
            [64, 70, 78]

    @student_task
    def test_quantile_keeps_input(self, entry) -> None:
        x = np.array([3.0, 1.0, 2.0])
        entry.quantile(x, 0.5)
        np.testing.assert_array_equal(x, [3.0, 1.0, 2.0])

    @student_task
    @pytest.mark.parametrize("method", METHODS)
    @pytest.mark.parametrize("name", SAMPLES)
    def test_iqr(self, entry, reference, samples, name, method) -> None:
        assert_close(entry.iqr(samples[name], method), reference[f"iqr_{method}_{name}"])

    @student_task
    @pytest.mark.parametrize("name", SAMPLES)
    def test_mad(self, entry, reference, samples, name) -> None:
        assert_close(entry.mad(samples[name]), reference[f"mad_{name}"])

    @student_task
    def test_robust_to_outlier(self, entry, reference) -> None:
        # Desetkrát větší největší hodnota (112 → 1120) nezmění medián, IQR ani MAD.
        x = reference["x_waiting"]
        y = np.where(x == x.max(), 10 * x.max(), x)
        assert entry.quantile(y, 0.5) == entry.quantile(x, 0.5)
        assert entry.iqr(y) == entry.iqr(x) and entry.mad(y) == entry.mad(x)
        assert entry.mean(y) > entry.mean(x) + 100

    def test_rejects_invalid_input(self, entry) -> None:
        # Kontroly vstupu jsou předvyplněné, platí i ve studentské verzi.
        for call in (lambda: entry.mean(np.array([])),
                     lambda: entry.mean(np.array([1.0, np.nan])),
                     lambda: entry.var(np.array([1.0]), 1),
                     lambda: entry.var(np.array([1.0, 2.0]), 2),
                     lambda: entry.quantile(np.array([1.0, 2.0]), 1.5),
                     lambda: entry.quantile(np.array([1.0, 2.0]), 0.5, "nearest"),
                     lambda: entry.iqr(np.ones((2, 2))),
                     lambda: entry.mad(np.array([np.inf]))):
            with pytest.raises(ValueError):
                call()


class TestExtensions:
    """Rozšiřující úkoly R1 až R3 (nepovinné)."""

    @extension_task
    @pytest.mark.parametrize("proportion", (0.1, 0.2))
    @pytest.mark.parametrize("name", SAMPLES)
    def test_trimmed_mean(self, entry, reference, samples, name, proportion) -> None:
        assert_close(entry.trimmed_mean(samples[name], proportion),
                     reference[f"trim{int(100 * proportion)}_{name}"])

    @extension_task
    def test_trimmed_mean_without_trimming(self, entry, reference) -> None:
        assert_close(entry.trimmed_mean(reference["x_foot"], 0.0), reference["mean_foot"])

    @extension_task
    @pytest.mark.parametrize("name", [n for n in SAMPLES if n != "single"])
    def test_skewness(self, entry, reference, samples, name) -> None:
        assert_close(entry.skewness(samples[name]), reference[f"skew_{name}"])

    @extension_task
    @pytest.mark.parametrize("ddof", (0, 1))
    def test_frequency_mean_var(self, entry, reference, ddof) -> None:
        # Tabulka četností počtu sourozenců z ukázkových dat: 0 → 1, 1 → 5, 2 → 1, 3 → 2.
        values, counts = np.unique(reference["x_siblings"], return_counts=True)
        np.testing.assert_array_equal(counts, [1, 5, 1, 2])
        centre, spread = entry.frequency_mean_var(values, counts, ddof)
        assert_close(centre, reference["mean_siblings"])
        assert_close(spread, reference[f"var{ddof}_siblings"])

    def test_rejects_invalid_input(self, entry) -> None:
        for call in (lambda: entry.trimmed_mean(np.ones(4), 0.5),
                     lambda: entry.skewness(np.ones(4)),
                     lambda: entry.frequency_mean_var(np.array([0.0, 1.0]),
                                                      np.array([2.0, -1.0])),
                     lambda: entry.frequency_mean_var(np.array([0.0, 1.0]),
                                                      np.array([1.0, 1.5])),
                     lambda: entry.frequency_mean_var(np.array([1.0]), np.array([1.0]), 1)):
            with pytest.raises(ValueError):
                call()


class TestFunctionCheck:
    """Fáze 6: kontrola funkcí proti numpy a scipy (výsledek se dál nepoužívá)."""

    def test_difference(self, entry) -> None:
        assert entry.difference(1000.5, 1000.0, 0.0) == pytest.approx(0.5 / 1000.5)
        assert entry.difference([1.0, 2.0], [1.0, 2.0], 0.0) == 0.0
        assert entry.difference([1.0, 2.0], [1.0], 0.0) == math.inf
        assert entry.difference(math.nan, 1.0, 0.0) == math.inf

    @pytest.mark.parametrize("a, b", [
        (5.551115123125783e-17, 0.0), (1e-12, 0.0), (2e-12, 0.0), (1.0, 1.0 + 1e-10),
        (1.0, 1.0 + 1e-8), (24.625, 24.5), (-2.0, 2.0),
    ])
    def test_difference_matches_isclose(self, entry, a, b) -> None:
        # Po složkách: difference(a, b, atol) <= rtol právě tehdy, když math.isclose.
        rtol, atol = entry.CHECK_RTOL, entry.CHECK_ATOL
        assert (entry.difference(a, b, atol) <= rtol) == \
            math.isclose(a, b, rel_tol=rtol, abs_tol=atol)

    @staticmethod
    def fake_lib(**functions) -> SimpleNamespace:
        """Podvržená sada funkcí: zadané funkce, ostatní nedokončené."""
        def unfinished(*_args):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        names = ("mean", "var", "quantile", "iqr", "mad")
        return SimpleNamespace(**{name: functions.get(name, unfinished) for name in names})

    @pytest.fixture
    def check(self, entry):
        """Spustí kontrolu funkcí ``lib`` na vstupech fáze 6 s tolerancemi souboru."""
        samples = entry.check_samples(EXAMPLE_FILE)
        return lambda lib: entry.check_functions(entry.function_cases(lib, samples),
                                                 entry.CHECK_RTOL, entry.CHECK_ATOL)

    def test_unfinished_and_faulty_reported(self, check) -> None:
        def faulty(*_args):
            raise TypeError("chybný typ")

        results = check(self.fake_lib(mean=faulty))
        status = {result.function: result.status for result in results}
        assert list(status) == ["mean", "var", "quantile", "iqr", "mad"]
        assert status.pop("mean") == "chyba"
        assert set(status.values()) == {"není hotová"}
        assert results[0].message == "TypeError: chybný typ"

    def test_wrong_functions_detected(self, check) -> None:
        # Typické chyby: medián místo průměru, rozptyl vždy s ddof = 0, kvantil vždy
        # v konvenci linear, IQR jako rozpětí max − min, MAD se škálovací konstantou.
        lib = self.fake_lib(
            mean=lambda x: float(np.median(x)),
            var=lambda x, ddof=1: float(np.var(x)),
            quantile=lambda x, q, method="linear": float(np.quantile(x, q)),
            iqr=lambda x, method="linear": float(np.ptp(x)),
            mad=lambda x: 1.4826 * float(np.median(np.abs(x - np.median(x)))))
        assert [r.status for r in check(lib)] == ["rozdíl"] * 5

    def test_correct_functions_match(self, check) -> None:
        # Hotové funkce numpy se stejnou signaturou projdou: kontrola nehlásí falešný rozdíl.
        from scipy import stats

        lib = self.fake_lib(
            mean=lambda x: float(np.mean(x)),
            var=lambda x, ddof=1: float(np.var(x, ddof=ddof)),
            quantile=lambda x, q, method="linear": float(np.quantile(x, q, method=method)),
            iqr=lambda x, method="linear": float(stats.iqr(x, interpolation=method)),
            mad=lambda x: float(stats.median_abs_deviation(x)))
        results = check(lib)
        assert {r.status for r in results} == {"shoda"}
        assert [r.cases for r in results] == [4, 8, 8, 8, 4]

    @student_task
    def test_solution_matches(self, entry, check) -> None:
        require_tasks()
        results = check(entry)
        assert {r.status for r in results} == {"shoda"}, results


class TestPipeline:
    """Vstupní skript cviceni_01.py: pipeline počítá vždy vašimi funkcemi."""

    @student_task
    @pytest.mark.parametrize("source", ("public", "board"))
    def test_main_runs(self, entry, make_settings, tmp_path: Path, capsys, source) -> None:
        require_tasks()
        entry.main(make_settings(source=source))
        out = capsys.readouterr().out
        for marker in ("Traceback", "[CHYBA", "[PRESKOCENO]", "[NENI HOTOVO]",
                       "není hotová", "ROZDÍL"):
            assert marker not in out
        assert out.count(" shoda, ") == 5                    # fáze 6: všech 5 funkcí
        assert (tmp_path / "graphs" / f"describe_{source}.png").is_file()

    def test_unfinished_run_has_no_traceback(self, entry, make_settings, capsys) -> None:
        # Platí pro řešení i studentskou verzi: žádný traceback ani chyba implementace,
        # nedokončené úkoly jen hláškou „Úkol: …“, fáze 1 a 6 proběhnou vždy.
        entry.main(make_settings())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        for line in out.splitlines():
            if line.startswith("[NENI HOTOVO]"):
                assert line.startswith("[NENI HOTOVO] Úkol: ")
        blocks = phase_blocks(out)
        assert "Četnosti species" in blocks[1]
        assert "Tolerance: relativně" in blocks[6]

    @student_task
    @pytest.mark.parametrize("target, skipped, unfinished_in_check", [
        ("clean_values", {2, 3, 4, 5}, []),
        ("mean", {3}, ["mean"]),
        ("var", {3}, ["var"]),
        ("quantile", {4}, ["quantile", "iqr", "mad"]),
        ("iqr", {4}, ["iqr"]),
        ("mad", {4}, ["mad"]),
    ])
    def test_unfinished_skips_dependent_phases(self, entry, make_settings, monkeypatch, capsys,
                                               target, skipped, unfinished_in_check) -> None:
        # V řešení se jedna funkce nahradí nedokončenou: přeskočí se přesně fáze, které ji
        # potřebují, ostatní fáze doběhnou a fáze 6 ji vypíše jako nedokončenou. Funkce
        # iqr a mad volají quantile, nedokončený kvantil je tedy zastaví také.
        require_tasks()

        def unfinished(*_args, **_kwargs):
            raise NotImplementedError("Úkol: testovací nedokončená funkce.")

        monkeypatch.setattr(f"cviceni_01.{target}", unfinished)
        entry.main(make_settings())
        out = capsys.readouterr().out
        assert "Traceback" not in out and "[CHYBA" not in out
        assert out.count("[NENI HOTOVO] Úkol: testovací nedokončená funkce.") == 1
        blocks = phase_blocks(out)
        assert {phase for phase, text in blocks.items() if "[PRESKOCENO]" in text} == skipped
        first = min(skipped)
        assert f"[PRESKOCENO] Fáze {first}: výpočet nepokračuje" in blocks[first]
        for phase in skipped - {first}:
            assert f"[PRESKOCENO] Fáze {phase} nemá vyčištěná data z fáze 2." in blocks[phase]
        lines = [line for line in blocks[6].splitlines() if " není hotová" in line]
        assert lines == [f"{name:<10} není hotová: testovací nedokončená funkce."
                         for name in unfinished_in_check]

    @student_task
    def test_public_values(self, entry, make_settings, reference, samples, capsys) -> None:
        # Adelie: po čištění 151 hodnot každé proměnné; průměr a rozptyl jako reference;
        # odlehlé hodnoty (1,5·IQR, konvence linear): hloubka zobáku 21,5 mm, délka
        # ploutve 172 a 210 mm.
        require_tasks()
        cfg, tasks = make_settings(), entry.UnfinishedTasks()
        data = entry.phase_1_data(cfg)
        cleaned = entry.phase_2_cleaning(data, entry, tasks)
        for column in NUMERIC:
            np.testing.assert_array_equal(cleaned[column], samples[f"adelie_{column}"])
        moments = entry.phase_3_moments(data, cleaned, entry, tasks)
        for column in NUMERIC:
            assert_close(moments[column], [reference[f"mean_adelie_{column}"],
                                           reference[f"var1_adelie_{column}"]])
        flagged = entry.phase_4_robust(cfg, data, cleaned, entry, tasks)
        expected = {"bill_length_mm": [], "bill_depth_mm": [21.5],
                    "flipper_length_mm": [172.0, 210.0], "body_mass_g": []}
        assert {c: sorted(v.tolist()) for c, v in flagged.items()} == expected
        assert "(konvence linear)" in capsys.readouterr().out

    @student_task
    @pytest.mark.parametrize("method, factor, expected", [
        # Délka chodidla z ukázky: linear Q1 = 24,625, Q3 = 27,875 (IQR 3,25);
        # weibull Q1 = 24,5, Q3 = 28,5 (IQR 4). Při k = 0,2 jsou meze linear
        # [23,975; 28,525], 29 cm je mimo; meze weibull [23,7; 29,3], nic není mimo.
        ("linear", 1.5, []), ("weibull", 1.5, []), ("linear", 0.2, [29.0]),
        ("weibull", 0.2, []),
    ])
    def test_outlier_settings(self, entry, make_settings, reference, capsys, method, factor,
                              expected) -> None:
        require_tasks()
        cfg = make_settings(source="board", quantile_method=method, outlier_factor=factor)
        tasks = entry.UnfinishedTasks()
        data = entry.phase_1_data(cfg)
        assert "Upozornění" in capsys.readouterr().out
        cleaned = entry.phase_2_cleaning(data, entry, tasks)
        np.testing.assert_array_equal(cleaned["foot_length_cm"], reference["x_foot"])
        np.testing.assert_array_equal(cleaned["siblings"], reference["x_siblings"])
        flagged = entry.phase_4_robust(cfg, data, cleaned, entry, tasks)
        assert flagged["foot_length_cm"].tolist() == expected
        assert f"(konvence {method})" in capsys.readouterr().out

    def test_frequencies_printed(self, entry, make_settings, capsys) -> None:
        # Fáze 1 je předvyplněná: četnosti kategoriálních proměnných včetně chybějících.
        entry.phase_1_data(make_settings(source="board"))
        out = capsys.readouterr().out
        assert "Četnosti dominant_hand: L 2 (20.0 %), P 8 (80.0 %); chybí 0" \
            in out
        assert "Četnosti siblings: 0 1 (10.0 %), 1 5 (50.0 %), 2 1 (10.0 %), " \
            "3 2 (20.0 %); chybí 1" in out

    def test_broken_measurement_reports_error(self, entry, make_settings, tmp_path: Path,
                                              capsys) -> None:
        # Desetinná čárka ve vlastním souboru: fáze 1 ohlásí chybu dat, fáze 2 až 5 se
        # přeskočí a fáze 6 (pevné vstupy) proběhne.
        own = tmp_path / "own" / "measurement.csv"
        own.parent.mkdir()
        own.write_text('measurement_id,foot_length_cm,dominant_hand,siblings\n1,"25,5",P,1\n',
                       encoding="utf-8")
        entry.main(make_settings(source="board"))
        out = capsys.readouterr().out
        blocks = phase_blocks(out)
        assert "[CHYBA DAT] Soubor measurement.csv" in blocks[1]
        assert "[PRESKOCENO] Fáze 2 nemá data z fáze 1." in blocks[2]
        for phase in (3, 4, 5):
            assert blocks[phase].count("[PRESKOCENO]") == 1
        assert "Tolerance: relativně" in blocks[6]
        assert "Traceback" not in out

    def test_invalid_setting_exits(self, entry, make_settings, capsys) -> None:
        with pytest.raises(SystemExit) as exit_info:
            entry.main(make_settings(source="tabule"))
        assert exit_info.value.code == 1
        assert "[CHYBA NASTAVENI] DATA_SOURCE" in capsys.readouterr().out
