"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy`` slouží jen
ke kontrole: každá funkce knihovny, kterou cvičení volá, se spustí na pevných vstupech
a výsledek se porovná

- s hotovou funkcí ``scipy.stats``, kde ji ``scipy`` má (průměr, rozptyl, interval pro μ,
  t-testy, permutační test se stejným seedem; Cohenovo d ze statistiky Studentova
  a párového t-testu: d = t·√(1/n1 + 1/n2), d_z = t/√n);
- jinak s čísly uloženými v ``test_data/reference_cv05.npz`` (kritické hodnoty,
  p-hodnoty, F-test; jak vznikla, říká klíč ``source``).

Nedokončená funkce (``NotImplementedError``) se hlásí jako „není hotová“, jiná výjimka
jako chyba implementace. Porovnání s rozdělením F se hlásí jako „není hotová“ s pokynem,
pokud ``spst_lib/tables.py`` rozdělení F nezná (soubor celý zkopírovaný ze cvičení 4).
Výsledek se nikde dál nepoužívá.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, is_dataclass

import numpy as np
from scipy import stats

ALTERNATIVES = ("two-sided", "less", "greater")
NPZ = "uloženým číslům (test_data)"
COHEN = "scipy.stats.ttest_ind a ttest_rel (d = t·√(1/n1 + 1/n2), d_z = t/√n)"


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


def _triple(result) -> tuple:
    return float(result.statistic), float(result.df), float(result.pvalue)


def _mean_difference(a: np.ndarray, b: np.ndarray, axis: int = -1) -> np.ndarray:
    return np.mean(a, axis=axis) - np.mean(b, axis=axis)


def _scipy_permutation(x: np.ndarray, y: np.ndarray, seed: int, n_resamples: int,
                       alternative: str) -> tuple:
    result = stats.permutation_test((x, y), _mean_difference, vectorized=True,
                                    n_resamples=n_resamples, alternative=alternative,
                                    rng=np.random.default_rng(seed))
    return float(result.statistic), float(result.pvalue)


def _with_f(lib, call: Callable[[], object]) -> object:
    """Porovnání s rozdělením F: nejdřív ověří, že ``tables`` rozdělení F zná."""
    lib.twosample.require_f_distribution()
    return call()


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 5. ``lib`` je balík
    ``spst_lib`` (moduly ``describe``, ``intervals``, ``tables``, ``onesample``,
    ``twosample``), ``reference`` obsah ``test_data/reference_cv05.npz``."""
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    seed, n_resamples = int(reference["perm_seed"]), int(reference["perm_resamples"])
    for name in reference["pairs"]:
        x = np.asarray(reference[f"x_{name}"], dtype=float)
        y = np.asarray(reference[f"y_{name}"], dtype=float)
        is_paired = str(name) in {str(p) for p in reference["paired"]}
        for sample in (x, y):
            add("describe.mean", "scipy.stats.tmean", lambda s=sample: lib.describe.mean(s),
                lambda s=sample: stats.tmean(s))
            add("describe.var", "scipy.stats.tvar (ddof = 1)",
                lambda s=sample: lib.describe.var(s, 1), lambda s=sample: stats.tvar(s))
        add("twosample.cohen_d", COHEN,
            lambda x=x, y=y: lib.twosample.cohen_d(x, y),
            lambda x=x, y=y: stats.ttest_ind(x, y).statistic * np.sqrt(1 / x.size + 1 / y.size))
        if is_paired:
            add("twosample.cohen_d", COHEN,
                lambda x=x, y=y: lib.twosample.cohen_d(x, y, paired=True),
                lambda x=x, y=y: stats.ttest_rel(x, y).statistic / np.sqrt(x.size))
        for alt in ALTERNATIVES:
            for equal_var in (True, False):
                add("twosample.ttest_ind", "scipy.stats.ttest_ind",
                    lambda x=x, y=y, e=equal_var, alt=alt: lib.twosample.ttest_ind(x, y, e, alt),
                    lambda x=x, y=y, e=equal_var, alt=alt:
                        _triple(stats.ttest_ind(x, y, equal_var=e, alternative=alt)))
            add("twosample.f_test", NPZ,
                lambda x=x, y=y, alt=alt: _with_f(lib, lambda: lib.twosample.f_test(x, y, alt)),
                lambda name=name, alt=alt: reference[f"ftest_{name}_{alt}"])
            add("twosample.permutation_test", "scipy.stats.permutation_test (stejný seed)",
                lambda x=x, y=y, alt=alt: (
                    lambda r: (r.statistic, r.pvalue))(lib.twosample.permutation_test(
                        x, y, np.random.default_rng(seed), n_resamples, alt)),
                lambda x=x, y=y, alt=alt: _scipy_permutation(x, y, seed, n_resamples, alt))
            if is_paired:
                d = x - y
                add("intervals.mean_ci", "scipy.stats.ttest_1samp(...).confidence_interval",
                    lambda d=d, alt=alt: lib.intervals.mean_ci(d, 0.95, alt),
                    lambda d=d, alt=alt: _scipy_ci(d, 0.95, alt))
                add("onesample.ttest_1samp", "scipy.stats.ttest_1samp",
                    lambda d=d, alt=alt: lib.onesample.ttest_1samp(d, 0.0, alt),
                    lambda d=d, alt=alt: _triple(stats.ttest_1samp(d, 0.0, alternative=alt)))
                add("twosample.ttest_rel", "scipy.stats.ttest_rel",
                    lambda x=x, y=y, alt=alt: lib.twosample.ttest_rel(x, y, alt),
                    lambda x=x, y=y, alt=alt: _triple(stats.ttest_rel(x, y, alternative=alt)))
    dfs = {"t": [float(df) for df in reference["dfs_t"]],
           "f": [tuple(float(d) for d in pair) for pair in reference["dfs_f"]]}
    p_df = {"t": float(reference["p_df_t"]), "f": tuple(float(d) for d in reference["p_df_f"])}
    for dist in ("t", "f"):
        wrap = (lambda call: _with_f(lib, call)) if dist == "f" else (lambda call: call())
        for alt in ALTERNATIVES:
            for i, df in enumerate(dfs[dist]):
                for j, alpha in enumerate(reference["alphas"]):
                    add("tables.critical_value", NPZ,
                        lambda d=dist, a=float(alpha), alt=alt, df=df, wrap=wrap:
                            wrap(lambda: lib.tables.critical_value(d, a, alt, df)),
                        lambda d=dist, alt=alt, i=i, j=j: reference[f"crit_{d}_{alt}"][i, j])
            add("tables.p_value", NPZ,
                lambda d=dist, alt=alt, df=p_df[dist], wrap=wrap: wrap(
                    lambda: [lib.tables.p_value(d, float(s), alt, df)
                             for s in reference[f"stat_{d}"]]),
                lambda d=dist, alt=alt: reference[f"pval_{d}_{alt}"])
    order = ("describe.mean", "describe.var", "intervals.mean_ci", "tables.critical_value",
             "tables.p_value", "onesample.ttest_1samp", "twosample.ttest_ind",
             "twosample.ttest_rel", "twosample.f_test", "twosample.cohen_d",
             "twosample.permutation_test")
    return sorted(cases, key=lambda case: order.index(case.function))
