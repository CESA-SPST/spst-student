"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy`` a
``statsmodels`` slouží jen ke kontrole: každá funkce knihovny, kterou cvičení volá, se
spustí na pevných vstupech a výsledek se porovná

- s hotovou funkcí, kde ji ``scipy`` nebo ``statsmodels`` má (průměr, rozptyl, interval
  pro μ, interval pro podíl, percentilový bootstrap);
- jinak s čísly uloženými v ``test_data/reference_cv03.npz`` (interval pro σ²; jak
  vznikla, říká klíč ``source``).

Bootstrap používá náhodná čísla: funkce knihovny i ``scipy.stats.bootstrap`` dostanou
každá svůj generátor se stejným seedem z reference, takže vyberou tytéž bootstrapové
výběry. Nedokončená funkce (``NotImplementedError``) se hlásí jako „není hotová“, jiná
výjimka jako chyba implementace. Výsledek se nikde dál nepoužívá.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, is_dataclass

import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

ALTERNATIVES = ("two-sided", "less", "greater")
SAMPLES = ("example", "small", "skew")      # výběry uložené v referenci (x_<jméno>)
NPZ = "uloženým číslům (test_data)"
# statsmodels pojmenovává jednostranné intervaly podle jiné konvence než scipy: interval
# (dolní mez; 1) je u něj alternative="smaller", interval (0; horní mez) "larger"
STATSMODELS_ALTERNATIVE = {"two-sided": "two-sided", "greater": "smaller", "less": "larger"}
BOOTSTRAP_STATISTICS = {"mean": np.mean, "median": np.median}


@dataclass(frozen=True)
class CheckCase:
    """Jedno porovnání: funkce ``spst_lib`` na pevném vstupu proti referenci."""

    function: str                       # modul.funkce, např. intervals.mean_ci
    reference: str                      # odkud je reference (pro výpis)
    ours: Callable[[], object]          # volání funkce spst_lib
    expected: Callable[[], object]      # hotová funkce scipy/statsmodels, nebo uložené číslo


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


def _scipy_mean_ci(x: np.ndarray, confidence_level: float, alternative: str) -> tuple:
    ci = stats.ttest_1samp(x, 0.0, alternative=alternative).confidence_interval(
        confidence_level)
    return float(ci.low), float(ci.high)


def _proportion_reference(count: int, nobs: int, confidence_level: float, method: str,
                          alternative: str) -> tuple:
    """Wilsonův interval ze ``scipy.stats.binomtest``, Waldův ze ``statsmodels``."""
    if method == "wilson":
        ci = stats.binomtest(count, nobs, alternative=alternative).proportion_ci(
            confidence_level, method="wilson")
        return float(ci.low), float(ci.high)
    low, high = proportion_confint(count, nobs, 1.0 - confidence_level, method="normal",
                                   alternative=STATSMODELS_ALTERNATIVE[alternative])
    return float(low), float(high)


def _scipy_bootstrap(x: np.ndarray, statistic, seed: int, confidence_level: float,
                     alternative: str, n_resamples: int) -> tuple:
    ci = stats.bootstrap((x,), statistic, n_resamples=n_resamples, method="percentile",
                         confidence_level=confidence_level, alternative=alternative,
                         vectorized=False, rng=np.random.default_rng(seed)).confidence_interval
    return float(ci.low), float(ci.high)


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 3. ``lib`` je balík
    ``spst_lib`` (moduly ``describe`` a ``intervals``), ``reference`` obsah
    ``test_data/reference_cv03.npz``."""
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    levels = [float(level) for level in reference["levels"]]
    for name in SAMPLES:
        x = np.asarray(reference[f"x_{name}"], dtype=float)
        add("describe.mean", "scipy.stats.tmean", lambda x=x: lib.describe.mean(x),
            lambda x=x: stats.tmean(x))
        add("describe.var", "scipy.stats.tvar (ddof = 1)",
            lambda x=x: lib.describe.var(x, 1), lambda x=x: stats.tvar(x))
        for alt in ALTERNATIVES:
            for i, level in enumerate(levels):
                add("intervals.mean_ci", "scipy.stats.ttest_1samp(...).confidence_interval",
                    lambda x=x, lv=level, alt=alt: lib.intervals.mean_ci(x, lv, alt),
                    lambda x=x, lv=level, alt=alt: _scipy_mean_ci(x, lv, alt))
                add("intervals.var_ci", NPZ,
                    lambda x=x, lv=level, alt=alt: lib.intervals.var_ci(x, lv, alt),
                    lambda name=name, alt=alt, i=i: reference[f"varci_{name}_{alt}"][i])
    for count, nobs in zip(reference["prop_counts"], reference["prop_nobs"]):
        count, nobs = int(count), int(nobs)
        for method in ("normal", "wilson"):
            for alt in ALTERNATIVES:
                for level in levels:
                    add("intervals.proportion_ci",
                        "statsmodels proportion_confint, scipy.stats.binomtest",
                        lambda c=count, n=nobs, lv=level, m=method, alt=alt:
                            lib.intervals.proportion_ci(c, n, lv, m, alt),
                        lambda c=count, n=nobs, lv=level, m=method, alt=alt:
                            _proportion_reference(c, n, lv, m, alt))
    x = np.asarray(reference["x_example"], dtype=float)
    seed, resamples = int(reference["boot_seed"]), int(reference["boot_resamples"])
    for name, statistic in BOOTSTRAP_STATISTICS.items():
        for alt in ALTERNATIVES:
            add("intervals.bootstrap_ci", "scipy.stats.bootstrap (percentile)",
                lambda f=statistic, alt=alt: lib.intervals.bootstrap_ci(
                    x, f, np.random.default_rng(seed), 0.95, alt, resamples),
                lambda f=statistic, alt=alt: _scipy_bootstrap(x, f, seed, 0.95, alt,
                                                              resamples))
    order = ("describe.mean", "describe.var", "intervals.mean_ci", "intervals.var_ci",
             "intervals.proportion_ci", "intervals.bootstrap_ci")
    return sorted(cases, key=lambda case: order.index(case.function))
