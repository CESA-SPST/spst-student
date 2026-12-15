"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy`` slouží jen
ke kontrole: každá funkce knihovny, kterou cvičení volá, se spustí na pevných vstupech
a výsledek se porovná

- s hotovou funkcí ``scipy.stats``, kde ji ``scipy`` má (průměr, rozptyl, pořadí,
  Pearsonův a Spearmanův koeficient s p-hodnotou, interval spolehlivosti přes Fisherovu z
  metodou ``pearsonr(...).confidence_interval``);
- jinak s čísly uloženými v ``test_data/reference_cv09.npz`` (kritické hodnoty
  a p-hodnoty rozdělení t, test korelace; jak vznikla, říká klíč ``source``).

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
NPZ = "uloženým číslům (test_data)"
FISHER = "scipy.stats.pearsonr(...).confidence_interval"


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


def _pair_result(result) -> tuple:
    return float(result.statistic), float(result.pvalue)


def _scipy_fisher(x: np.ndarray, y: np.ndarray, confidence_level: float,
                  alternative: str) -> tuple:
    ci = stats.pearsonr(x, y, alternative=alternative).confidence_interval(confidence_level)
    return float(ci.low), float(ci.high)


ORDER = ("describe.mean", "describe.var", "tables.critical_value", "tables.p_value",
         "nonparametric.rankdata", "correlation.correlation_test", "correlation.pearsonr",
         "correlation.spearmanr", "correlation.fisher_ci")


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 9. ``lib`` je balík
    ``spst_lib`` (moduly ``describe``, ``tables``, ``nonparametric``, ``correlation``),
    ``reference`` obsah ``test_data/reference_cv09.npz``."""
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    confidence = float(reference["confidence"])
    for name in reference["pairs"]:
        x = np.asarray(reference[f"x_{name}"], dtype=float)
        y = np.asarray(reference[f"y_{name}"], dtype=float)
        n = int(x.size)
        for sample in (x, y):
            add("describe.mean", "scipy.stats.tmean", lambda s=sample: lib.describe.mean(s),
                lambda s=sample: stats.tmean(s))
            add("describe.var", "scipy.stats.tvar (ddof = 1)",
                lambda s=sample: lib.describe.var(s, 1), lambda s=sample: stats.tvar(s))
            add("nonparametric.rankdata", "scipy.stats.rankdata",
                lambda s=sample: lib.nonparametric.rankdata(s),
                lambda s=sample: stats.rankdata(s))
        for alt in ALTERNATIVES:
            r = float(reference[f"pearson_{name}_{alt}"][0])
            add("correlation.correlation_test", NPZ,
                lambda r=r, n=n, alt=alt: lib.correlation.correlation_test(r, n, alt),
                lambda name=name, alt=alt: reference[f"ttest_{name}_{alt}"])
            add("correlation.pearsonr", "scipy.stats.pearsonr",
                lambda x=x, y=y, alt=alt: lib.correlation.pearsonr(x, y, alt),
                lambda x=x, y=y, alt=alt: _pair_result(stats.pearsonr(x, y, alternative=alt)))
            add("correlation.spearmanr", "scipy.stats.spearmanr",
                lambda x=x, y=y, alt=alt: lib.correlation.spearmanr(x, y, alt),
                lambda x=x, y=y, alt=alt: _pair_result(stats.spearmanr(x, y, alternative=alt)))
            add("correlation.fisher_ci", FISHER,
                lambda r=r, n=n, alt=alt: lib.correlation.fisher_ci(r, n, confidence, alt),
                lambda x=x, y=y, alt=alt: _scipy_fisher(x, y, confidence, alt))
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
    return sorted(cases, key=lambda case: ORDER.index(case.function))
