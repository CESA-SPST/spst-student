"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy`` slouží jen
ke kontrole: každá funkce knihovny, kterou cvičení volá, se spustí na pevných vstupech
a výsledek se porovná

- s hotovou funkcí ``scipy.stats``, kde ji ``scipy`` má (průměr, rozptyl, t-test,
  interval pro μ);
- jinak s čísly uloženými v ``test_data/reference_cv04.npz`` (kritické hodnoty,
  p-hodnoty, χ² test rozptylu, interval pro σ²; jak vznikla, říká klíč ``source``).

Nedokončená funkce (``NotImplementedError``) se hlásí jako „není hotová“, jiná výjimka
jako chyba implementace. Výsledek se nikde dál nepoužívá.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, is_dataclass

import numpy as np
from scipy import stats

ALTERNATIVES = ("two-sided", "less", "greater")
SAMPLES = ("jump", "throw", "small", "skew")      # výběry uložené v referenci (x_<jméno>)
NPZ = "uloženým číslům (test_data)"


@dataclass(frozen=True)
class CheckCase:
    """Jedno porovnání: funkce ``spst_lib`` na pevném vstupu proti referenci."""

    function: str                       # modul.funkce, např. onesample.ttest_1samp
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


def _scipy_ci(x: np.ndarray, confidence_level: float, alternative: str) -> tuple:
    ci = stats.ttest_1samp(x, 0.0, alternative=alternative).confidence_interval(
        confidence_level)
    return float(ci.low), float(ci.high)


def _scipy_ttest(x: np.ndarray, popmean: float, alternative: str) -> tuple:
    result = stats.ttest_1samp(x, popmean, alternative=alternative)
    return float(result.statistic), float(result.df), float(result.pvalue)


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 4. ``lib`` je balík
    ``spst_lib`` (moduly ``describe``, ``intervals``, ``tables``, ``onesample``),
    ``reference`` obsah ``test_data/reference_cv04.npz``."""
    names = list(reference["samples"])
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    for name in SAMPLES:
        x = np.asarray(reference[f"x_{name}"], dtype=float)
        popmean = float(reference["popmean"][names.index(name)])
        popvar = float(reference["popvar"][names.index(name)])
        add("describe.mean", "scipy.stats.tmean", lambda x=x: lib.describe.mean(x),
            lambda x=x: stats.tmean(x))
        add("describe.var", "scipy.stats.tvar (ddof = 1)",
            lambda x=x: lib.describe.var(x, 1), lambda x=x: stats.tvar(x))
        for alt in ALTERNATIVES:
            add("intervals.mean_ci", "scipy.stats.ttest_1samp(...).confidence_interval",
                lambda x=x, alt=alt: lib.intervals.mean_ci(x, 0.95, alt),
                lambda x=x, alt=alt: _scipy_ci(x, 0.95, alt))
            add("intervals.var_ci", NPZ,
                lambda x=x, alt=alt: lib.intervals.var_ci(x, 0.95, alt),
                lambda name=name, alt=alt: reference[f"varci_{name}_{alt}"])
            add("onesample.ttest_1samp", "scipy.stats.ttest_1samp",
                lambda x=x, m=popmean, alt=alt: lib.onesample.ttest_1samp(x, m, alt),
                lambda x=x, m=popmean, alt=alt: _scipy_ttest(x, m, alt))
            add("onesample.chi2_var_test", NPZ,
                lambda x=x, v=popvar, alt=alt: lib.onesample.chi2_var_test(x, v, alt),
                lambda name=name, alt=alt: reference[f"chi2_{name}_{alt}"])
    for dist in ("norm", "t", "chi2"):
        dfs = [None] if dist == "norm" else [float(df) for df in reference["dfs"]]
        p_df = {"norm": None, "t": 7.0, "chi2": 9.0}[dist]
        for alt in ALTERNATIVES:
            for i, df in enumerate(dfs):
                for j, alpha in enumerate(reference["alphas"]):
                    add("tables.critical_value", NPZ,
                        lambda d=dist, a=float(alpha), alt=alt, df=df:
                            lib.tables.critical_value(d, a, alt, df),
                        lambda d=dist, alt=alt, i=i, j=j: reference[f"crit_{d}_{alt}"][i, j])
            add("tables.p_value", NPZ,
                lambda d=dist, alt=alt, df=p_df: [lib.tables.p_value(d, float(s), alt, df)
                                                  for s in reference[f"stat_{d}"]],
                lambda d=dist, alt=alt: reference[f"pval_{d}_{alt}"])
    order = ("describe.mean", "describe.var", "intervals.mean_ci", "intervals.var_ci",
             "tables.critical_value", "tables.p_value", "onesample.ttest_1samp",
             "onesample.chi2_var_test")
    return sorted(cases, key=lambda case: order.index(case.function))
