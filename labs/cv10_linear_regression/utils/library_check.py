"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy``
a ``statsmodels`` slouží jen ke kontrole: každá funkce knihovny, kterou cvičení volá, se
spustí na pevných vstupech a výsledek se porovná

- s hotovou funkcí, kde existuje: průměr a rozptyl (``scipy.stats.tmean``, ``tvar``),
  regresní přímka a testy koeficientů (``scipy.stats.linregress``; p-hodnota testu úseku
  a reziduální směrodatná odchylka ze ``statsmodels`` ``OLS``), oboustranný interval
  spolehlivosti a predikční interval (``statsmodels`` ``OLS(...).fit().get_prediction(x0)
  .summary_frame(alpha)``);
- jinak s čísly uloženými v ``test_data/reference_cv10.npz`` (kritické hodnoty
  a p-hodnoty rozdělení t a F, jednostranné intervaly a jednostranná p-hodnota testu
  úseku; jak vznikla, říká klíč ``source``).

Intervaly v bodě x₀ dostanou regresi z uložených čísel (``fit_<p>_two-sided``), ne z funkce
``linregress`` knihovny: chyba nebo nedokončená ``linregress`` se hlásí jen u ní.

Nedokončená funkce (``NotImplementedError``) se hlásí jako „není hotová“, jiná výjimka
jako chyba implementace. Výsledek se nikde dál nepoužívá.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, is_dataclass

import numpy as np
import statsmodels.api as sm
from scipy import stats

from spst_lib.core import LinregressResult

ALTERNATIVES = ("two-sided", "less", "greater")
NPZ = "uloženým číslům (test_data)"
LINREGRESS = "scipy.stats.linregress a statsmodels OLS"
PREDICTION = "statsmodels get_prediction (oboustranně) a test_data"


@dataclass(frozen=True)
class CheckCase:
    """Jedno porovnání: funkce ``spst_lib`` na pevném vstupu proti referenci."""

    function: str                       # modul.funkce, např. correlation.pearsonr
    reference: str                      # odkud je reference (pro výpis)
    ours: Callable[[], object]          # volání funkce spst_lib
    expected: Callable[[], object]      # hotová funkce scipy, nebo uložené číslo


@dataclass(frozen=True)
class CheckResult:
    """Výsledek kontroly jedné funkce ze všech jejích porovnání."""

    function: str
    reference: str
    status: str                 # shoda | rozdíl | není hotová | chyba
    difference: float           # největší relativní rozdíl (nan, když se nepočítal)
    cases: int                  # počet provedených porovnání
    message: str = ""           # text výjimky u stavu „není hotová“ a „chyba“


def _numbers(value) -> np.ndarray:
    """Výsledek jako pole čísel pro porovnání (dataclass a výsledek scipy → pole)."""
    if is_dataclass(value):
        value = astuple(value)
    return np.asarray(value, dtype=float).ravel()


def difference(ours, reference, atol: float) -> float:
    """Největší relativní rozdíl dvou výsledků |a − b| / max(|a|, |b|) po složkách.

    Složka s |a − b| <= ``atol`` má rozdíl nulový (zaokrouhlovací šum kolem nuly). Po
    složkách tedy platí ``difference(a, b, atol) <= r`` právě tehdy, když
    ``math.isclose(a, b, rel_tol=r, abs_tol=atol)``. Nekonečné meze se musejí shodovat
    přesně, jinak je rozdíl nekonečný."""
    a, b = _numbers(ours), _numbers(reference)
    if a.shape != b.shape:
        return math.inf
    infinite = np.isinf(a) | np.isinf(b)
    if np.any(a[infinite] != b[infinite]):
        return math.inf
    a, b = a[~infinite], b[~infinite]
    if a.size == 0:
        return 0.0
    gap = np.abs(a - b)
    scale = np.maximum(np.abs(a), np.abs(b))
    relative = np.divide(gap, scale, out=np.zeros_like(gap), where=gap > atol)
    return float(np.max(relative))


def check_library(cases: list[CheckCase], rtol: float, atol: float) -> list[CheckResult]:
    """Provede porovnání po funkcích (v pořadí prvního výskytu). U funkce, která vyvolá
    výjimku, se další porovnání neprovádějí."""
    order: dict[str, list[CheckCase]] = {}
    for case in cases:
        order.setdefault(case.function, []).append(case)
    results = []
    for function, group in order.items():
        reference, gaps = group[0].reference, []
        status, message = "", ""
        for case in group:
            try:
                value = case.ours()
            except NotImplementedError as exc:
                status, message = "není hotová", str(exc)
                break
            except Exception as exc:                      # noqa: BLE001 (kontrola)
                status, message = "chyba", f"{type(exc).__name__}: {exc}"
                break
            gaps.append(difference(value, case.expected(), atol))
        largest = max(gaps) if gaps and not status else math.nan
        if not status:
            status = "shoda" if largest <= rtol else "rozdíl"
        results.append(CheckResult(function, reference, status, largest, len(gaps), message))
    return results


def _linregress_values(result) -> tuple:
    """Osm čísel výsledku regrese: šest atributů jako ``scipy.stats.linregress``,
    p-hodnota testu úseku a reziduální směrodatná odchylka."""
    return (float(result.slope), float(result.intercept), float(result.rvalue),
            float(result.pvalue), float(result.stderr), float(result.intercept_stderr),
            float(result.intercept_pvalue), float(result.residual_sd))


def _ols(x: np.ndarray, y: np.ndarray):
    return sm.OLS(y, sm.add_constant(x)).fit()


def _stored_fit(reference: Mapping[str, np.ndarray], name: str) -> LinregressResult:
    """Oboustranná regrese dvojice ``name`` z uložených čísel (``fit_<p>_two-sided``)."""
    values = [float(v) for v in reference[f"fit_{name}_two-sided"]]
    values[8] = int(values[8])
    return LinregressResult(*values)


def _expected_linregress(x: np.ndarray, y: np.ndarray, alternative: str,
                         intercept_pvalue: float | None) -> tuple:
    """Reference: ``scipy.stats.linregress`` (šest atributů) a ``statsmodels`` OLS
    (oboustranná p-hodnota testu úseku, s = √scale); jednostrannou p-hodnotu testu úseku
    ``statsmodels`` nemá, proto se bere z ``test_data`` (``intercept_pvalue``)."""
    fit = stats.linregress(x, y, alternative=alternative)
    model = _ols(x, y)
    if intercept_pvalue is None:
        intercept_pvalue = float(model.pvalues[0])
    return (float(fit.slope), float(fit.intercept), float(fit.rvalue), float(fit.pvalue),
            float(fit.stderr), float(fit.intercept_stderr), intercept_pvalue,
            math.sqrt(float(model.scale)))


def _statsmodels_interval(x: np.ndarray, y: np.ndarray, x0: float, confidence_level: float,
                          columns: str) -> tuple:
    """Oboustranný interval ze ``statsmodels``: ``columns`` = ``mean_ci`` (IS pro střední
    hodnotu), nebo ``obs_ci`` (predikční interval)."""
    level = 1.0 - confidence_level
    frame = _ols(x, y).get_prediction(np.array([[1.0, x0]])).summary_frame(alpha=level)
    return (float(frame[f"{columns}_lower"].iloc[0]), float(frame[f"{columns}_upper"].iloc[0]))


ORDER = ("describe.mean", "describe.var", "tables.critical_value", "tables.p_value",
         "regression.linregress", "regression.mean_interval",
         "regression.prediction_interval")


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 10. ``lib`` je balík
    ``spst_lib`` (moduly ``describe``, ``tables``, ``regression``), ``reference`` obsah
    ``test_data/reference_cv10.npz``."""
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    confidence = float(reference["confidence"])
    for name in reference["pairs"]:
        x = np.asarray(reference[f"x_{name}"], dtype=float)
        y = np.asarray(reference[f"y_{name}"], dtype=float)
        points = [float(v) for v in reference[f"x0_{name}"]]
        for sample in (x, y):
            add("describe.mean", "scipy.stats.tmean", lambda s=sample: lib.describe.mean(s),
                lambda s=sample: stats.tmean(s))
            add("describe.var", "scipy.stats.tvar (ddof = 1)",
                lambda s=sample: lib.describe.var(s, 1), lambda s=sample: stats.tvar(s))
        for alt in ALTERNATIVES:
            stored = None if alt == "two-sided" else float(reference[f"fit_{name}_{alt}"][6])
            add("regression.linregress", LINREGRESS,
                lambda x=x, y=y, alt=alt: _linregress_values(lib.regression.linregress(x, y, alt)),
                lambda x=x, y=y, alt=alt, stored=stored: _expected_linregress(x, y, alt, stored))
        for function, columns, key in (("regression.mean_interval", "mean_ci", "mean"),
                                       ("regression.prediction_interval", "obs_ci", "pred")):
            for alt in ALTERNATIVES:
                for k, x0 in enumerate(points):
                    def ours(name=name, x0=x0, alt=alt, function=function):
                        fit = _stored_fit(reference, name)
                        method = getattr(lib.regression, function.split(".")[1])
                        return method(fit, x0, confidence, alt)
                    if alt == "two-sided":
                        expected = (lambda x=x, y=y, x0=x0, columns=columns:
                                    _statsmodels_interval(x, y, x0, confidence, columns))
                    else:
                        expected = (lambda name=name, alt=alt, k=k, key=key:
                                    reference[f"{key}_{name}_{alt}"][k])
                    add(function, PREDICTION, ours, expected)
    dfs = [float(df) for df in reference["dfs_t"]]
    for alt in ALTERNATIVES:
        for i, df in enumerate(dfs):
            for j, alpha in enumerate(reference["alphas"]):
                add("tables.critical_value", NPZ,
                    lambda a=float(alpha), alt=alt, df=df:
                        lib.tables.critical_value("t", a, alt, df),
                    lambda alt=alt, i=i, j=j: reference[f"crit_t_{alt}"][i, j])
        add("tables.p_value", NPZ,
            lambda alt=alt: [lib.tables.p_value("t", float(s), alt, float(reference["p_df_t"]))
                             for s in reference["stat_t"]],
            lambda alt=alt: reference[f"pval_t_{alt}"])
    df_f = tuple(float(d) for d in reference["p_df_f"])
    add("tables.p_value", NPZ,
        lambda: [lib.tables.p_value("f", float(s), "greater", df_f) for s in reference["stat_f"]],
        lambda: reference["pval_f_greater"])
    return sorted(cases, key=lambda case: ORDER.index(case.function))
