"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy``
a ``statsmodels`` slouží jen ke kontrole: každá funkce knihovny, kterou cvičení volá, se
spustí na pevných vstupech a výsledek se porovná

- s hotovou funkcí ``scipy.stats`` (průměr, rozptyl, t-test, ``binomtest``,
  ``false_discovery_control``) nebo ``statsmodels`` (``NormalIndPower``,
  ``multipletests``), kde ji knihovny mají. Síla jednovýběrového z-testu se porovnává
  s ``NormalIndPower`` s ``ratio=0`` (statsmodels pak bere n_ef = n1). Rozsah výběru se
  kontroluje zpětně: ``NormalIndPower`` při vráceném rozsahu musí dát požadovanou sílu
  (numerické řešení ``zt_ind_solve_power`` má relativní přesnost jen asi 1e-6);
- jinak s čísly uloženými v ``test_data/reference_cv06.npz`` (kritické hodnoty,
  p-hodnoty, FWER; jak vznikla, říká klíč ``source``).

Nedokončená funkce (``NotImplementedError``) se hlásí jako „není hotová“, jiná výjimka
jako chyba implementace. Výsledek se nikde dál nepoužívá.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, is_dataclass
from functools import lru_cache

import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests as statsmodels_multipletests
from statsmodels.stats.power import NormalIndPower

ALTERNATIVES = ("two-sided", "less", "greater")
# Směr alternativy ve statsmodels (larger, smaller) podle konvence scipy.
STATSMODELS = {"two-sided": "two-sided", "greater": "larger", "less": "smaller"}
METHODS = ("bonferroni", "holm", "fdr_bh")
NPZ = "uloženým číslům (test_data)"
POWER = "statsmodels NormalIndPower (ratio = 0: jeden výběr)"
NOBS = "statsmodels NormalIndPower (síla při vráceném rozsahu)"
MULTITEST = "statsmodels multipletests"
FDR = "statsmodels multipletests a scipy.stats.false_discovery_control"
ORDER = ("describe.mean", "describe.var", "tables.critical_value", "tables.p_value",
         "onesample.ttest_1samp", "power.z_power", "power.z_sample_size",
         "power.binomtest", "multiple.fwer", "multiple.bonferroni", "multiple.holm",
         "multiple.fdr_bh", "multiple.multipletests")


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


def _triple(result) -> tuple:
    return float(result.statistic), float(result.df), float(result.pvalue)


def _statsmodels_power(effect_size: float, nobs1: float, alpha: float, ratio: float,
                       alternative: str) -> float:
    return float(NormalIndPower().power(effect_size, nobs1, alpha, ratio=ratio,
                                        alternative=STATSMODELS[alternative]))


def _scipy_binomtest(k: int, n: int, p: float, alternative: str) -> tuple:
    result = stats.binomtest(k, n, p, alternative=alternative)
    return result.k, result.n, float(result.statistic), float(result.pvalue)


@lru_cache(maxsize=64)
def _statsmodels_cached(pvals: tuple[float, ...], alpha: float, method: str) -> tuple:
    """Výsledek statsmodels se počítá pro každou sadu jen jednou: ``multipletests``
    volá při každém volání ``gc.collect()``, což trvá desítky milisekund."""
    reject, corrected = statsmodels_multipletests(np.array(pvals), alpha, method)[:2]
    return reject, corrected


def _statsmodels_corrected(pvals: np.ndarray, alpha: float, method: str) -> np.ndarray:
    return _statsmodels_cached(tuple(pvals), alpha, method)[1]


def _statsmodels_decisions(pvals: np.ndarray, alpha: float, method: str) -> tuple:
    return _statsmodels_cached(tuple(pvals), alpha, method)


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 6. ``lib`` je balík
    ``spst_lib`` (moduly ``describe``, ``tables``, ``onesample``, ``power``,
    ``multiple``), ``reference`` obsah ``test_data/reference_cv06.npz``."""
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    for name in reference["samples"]:
        x = np.asarray(reference[f"x_{name}"], dtype=float)
        add("describe.mean", "scipy.stats.tmean", lambda x=x: lib.describe.mean(x),
            lambda x=x: stats.tmean(x))
        add("describe.var", "scipy.stats.tvar (ddof = 1)", lambda x=x: lib.describe.var(x, 1),
            lambda x=x: stats.tvar(x))
        for alt in ALTERNATIVES:
            add("onesample.ttest_1samp", "scipy.stats.ttest_1samp",
                lambda x=x, alt=alt: lib.onesample.ttest_1samp(x, 0.5, alt),
                lambda x=x, alt=alt: _triple(stats.ttest_1samp(x, 0.5, alternative=alt)))
    for dist, df in (("norm", None), ("t", float(reference["df_t"]))):
        for alt in ALTERNATIVES:
            for j, alpha in enumerate(reference["alphas"]):
                add("tables.critical_value", NPZ,
                    lambda d=dist, a=float(alpha), alt=alt, df=df:
                        lib.tables.critical_value(d, a, alt, df),
                    lambda d=dist, alt=alt, j=j: reference[f"crit_{d}_{alt}"][j])
            add("tables.p_value", NPZ,
                lambda d=dist, alt=alt, df=df: [lib.tables.p_value(d, float(s), alt, df)
                                                for s in reference["statistics"]],
                lambda d=dist, alt=alt: reference[f"pval_{d}_{alt}"])
    for alt in ALTERNATIVES:
        for d, n, a, r in reference["power_cases"]:
            add("power.z_power", POWER,
                lambda d=float(d), n=float(n), a=float(a), r=float(r), alt=alt:
                    lib.power.z_power(d, n, a, r, alt),
                lambda d=float(d), n=float(n), a=float(a), r=float(r), alt=alt:
                    _statsmodels_power(d, n, a, r, alt))
        for d, pw, a, r in reference["nobs_cases"]:
            effect = -abs(float(d)) if alt == "less" else abs(float(d))
            add("power.z_sample_size", NOBS,
                lambda d=effect, pw=float(pw), a=float(a), r=float(r), alt=alt:
                    _statsmodels_power(d, lib.power.z_sample_size(d, pw, a, r, alt), a, r, alt),
                lambda pw=float(pw): pw)
        for k, n, p in reference["binom_cases"]:
            add("power.binomtest", "scipy.stats.binomtest",
                lambda k=int(k), n=int(n), p=float(p), alt=alt:
                    lib.power.binomtest(k, n, p, alt),
                lambda k=int(k), n=int(n), p=float(p), alt=alt: _scipy_binomtest(k, n, p, alt))
    for (a, m), value in zip(reference["fwer_cases"], reference["fwer"]):
        add("multiple.fwer", NPZ, lambda a=float(a), m=int(m): lib.multiple.fwer(a, m),
            lambda value=value: value)
    alpha = float(reference["multiple_alpha"])
    for name in reference["pvalue_sets"]:
        pvals = np.asarray(reference[f"pvals_{name}"], dtype=float)
        for method in METHODS:
            add(f"multiple.{method}", FDR if method == "fdr_bh" else MULTITEST,
                lambda pvals=pvals, method=method: getattr(lib.multiple, method)(pvals),
                lambda pvals=pvals, method=method: _statsmodels_corrected(pvals, alpha, method))
            add("multiple.multipletests", f"{MULTITEST} (rozhodnutí a upravené p-hodnoty)",
                lambda pvals=pvals, method=method: lib.multiple.multipletests(pvals, alpha,
                                                                              method),
                lambda pvals=pvals, method=method: _statsmodels_decisions(pvals, alpha, method))
        add("multiple.fdr_bh", FDR, lambda pvals=pvals: lib.multiple.fdr_bh(pvals),
            lambda pvals=pvals: stats.false_discovery_control(pvals))
    return sorted(cases, key=lambda case: ORDER.index(case.function))
