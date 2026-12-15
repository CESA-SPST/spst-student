"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy`` slouží jen
ke kontrole: každá funkce knihovny, kterou cvičení volá, se spustí na pevných vstupech
a výsledek se porovná

- s hotovou funkcí ``scipy.stats``, kde ji scipy má: průměr a rozptyl (``tmean``,
  ``tvar``), t-test, ``binomtest``, ``f_oneway``, ``rankdata``, ``wilcoxon``
  (``zero_method="wilcox"``, ``correction=True``, ``method`` exact a asymptotic),
  ``mannwhitneyu`` (``use_continuity=True``, ``method`` exact a asymptotic) a ``kruskal``;
  znaménkový test se porovnává s ``binomtest`` pro počty kladných a nenulových rozdílů
  uložené v ``test_data``;
- jinak s čísly uloženými v ``test_data/reference_cv07.npz`` (kritické hodnoty
  a p-hodnoty, součty čtverců, F-test ze součtů čtverců a η² ze statsmodels
  ``anova_lm``; jak vznikla, říká klíč ``source``).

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
METHODS = ("exact", "asymptotic")
NPZ = "uloženým číslům (test_data)"
ORDER = ("describe.mean", "describe.var", "tables.critical_value", "tables.p_value",
         "onesample.ttest_1samp", "power.binomtest", "anova.sum_of_squares", "anova.f_test",
         "anova.eta_squared", "anova.f_oneway", "nonparametric.rankdata",
         "nonparametric.sign_test", "nonparametric.wilcoxon", "nonparametric.mannwhitneyu",
         "nonparametric.kruskal")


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


def _pair(result) -> tuple:
    return float(result.statistic), float(result.pvalue)


def _scipy_binomtest(k: int, n: int, p: float, alternative: str) -> tuple:
    result = stats.binomtest(k, n, p, alternative=alternative)
    return result.k, result.n, float(result.statistic), float(result.pvalue)


def _groups(reference: Mapping[str, np.ndarray], name: str) -> list[np.ndarray]:
    return [np.asarray(reference[f"g_{name}_{j}"], dtype=float)
            for j in range(int(reference[f"ngroups_{name}"]))]


def _kruskal(groups: list[np.ndarray]) -> tuple:
    result = stats.kruskal(*groups)
    return float(result.statistic), len(groups) - 1, float(result.pvalue)


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 7. ``lib`` je balík
    ``spst_lib`` (moduly ``describe``, ``tables``, ``onesample``, ``power``, ``anova``,
    ``nonparametric``), ``reference`` obsah ``test_data/reference_cv07.npz``."""
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    signs = reference["sign_counts"]
    # bez shod (přesné rozdělení platí): Wilcoxon jednovýběrový, párový, Mann–Whitney
    exact = reference["exact_allowed"]
    for i, name in enumerate(reference["samples"]):
        x = np.asarray(reference[f"x_{name}"], dtype=float)
        y = np.asarray(reference[f"y_{name}"], dtype=float)
        add("describe.mean", "scipy.stats.tmean", lambda x=x: lib.describe.mean(x),
            lambda x=x: stats.tmean(x))
        add("describe.var", "scipy.stats.tvar (ddof = 1)", lambda x=x: lib.describe.var(x, 1),
            lambda x=x: stats.tvar(x))
        add("nonparametric.rankdata", "scipy.stats.rankdata",
            lambda x=x: lib.nonparametric.rankdata(x), lambda x=x: stats.rankdata(x))
        for alt in ALTERNATIVES:
            add("onesample.ttest_1samp", "scipy.stats.ttest_1samp",
                lambda x=x, alt=alt: lib.onesample.ttest_1samp(x, 0.5, alt),
                lambda x=x, alt=alt: _triple(stats.ttest_1samp(x, 0.5, alternative=alt)))
            for j, (first, second) in enumerate(((x, None), (x, y))):
                k, n = (int(v) for v in signs[2 * i + j])
                add("nonparametric.sign_test",
                    "scipy.stats.binomtest (počty kladných a nenulových rozdílů z test_data)",
                    lambda a=first, b=second, alt=alt: lib.nonparametric.sign_test(a, b, alt),
                    lambda k=k, n=n, alt=alt: _scipy_binomtest(k, n, 0.5, alt))
                for method in METHODS:
                    if method == "exact" and not exact[i, j]:
                        continue
                    add("nonparametric.wilcoxon",
                        "scipy.stats.wilcoxon (zero_method = wilcox, correction = True)",
                        lambda a=first, b=second, alt=alt, m=method:
                            lib.nonparametric.wilcoxon(a, b, alt, m),
                        lambda a=first, b=second, alt=alt, m=method:
                            _pair(stats.wilcoxon(a, b, zero_method="wilcox", correction=True,
                                                 alternative=alt, method=m)))
            for method in METHODS:
                if method == "exact" and not exact[i, 2]:
                    continue
                add("nonparametric.mannwhitneyu",
                    "scipy.stats.mannwhitneyu (use_continuity = True)",
                    lambda x=x, y=y, alt=alt, m=method:
                        lib.nonparametric.mannwhitneyu(x, y, alt, m),
                    lambda x=x, y=y, alt=alt, m=method:
                        _pair(stats.mannwhitneyu(x, y, use_continuity=True,
                                                 alternative=alt, method=m)))
    for dist, df, values in (("norm", None, "statistics"), ("t", float(reference["df_t"]),
                                                          "statistics"),
                             ("chi2", float(reference["df_chi2"]), "statistics_positive"),
                             ("f", tuple(float(v) for v in reference["df_f"]),
                              "statistics_positive")):
        for alt in ALTERNATIVES:
            for j, alpha in enumerate(reference["alphas"]):
                add("tables.critical_value", NPZ,
                    lambda d=dist, a=float(alpha), alt=alt, df=df:
                        lib.tables.critical_value(d, a, alt, df),
                    lambda d=dist, alt=alt, j=j: reference[f"crit_{d}_{alt}"][j])
            add("tables.p_value", NPZ,
                lambda d=dist, alt=alt, df=df, v=values:
                    [lib.tables.p_value(d, float(s), alt, df) for s in reference[v]],
                lambda d=dist, alt=alt: reference[f"pval_{d}_{alt}"])
    for alt in ALTERNATIVES:
        for k, n, p in reference["binom_cases"]:
            add("power.binomtest", "scipy.stats.binomtest",
                lambda k=int(k), n=int(n), p=float(p), alt=alt:
                    lib.power.binomtest(k, n, p, alt),
                lambda k=int(k), n=int(n), p=float(p), alt=alt: _scipy_binomtest(k, n, p, alt))
    for name in reference["group_sets"]:
        groups = _groups(reference, name)
        summary = [reference[f"{key}_{name}"] for key in ("nobs", "means", "vars")]
        ss = reference[f"ss_{name}"]
        add("anova.sum_of_squares", f"{NPZ}, statsmodels anova_lm",
            lambda s=summary: lib.anova.sum_of_squares(*s), lambda ss=ss: ss)
        add("anova.f_test", f"{NPZ}, statsmodels anova_lm",
            lambda ss=ss, k=len(groups), n=int(np.sum(summary[0])):
                lib.anova.f_test(float(ss[0]), float(ss[1]), k, n),
            lambda name=name: reference[f"ftest_{name}"])
        add("anova.eta_squared", f"{NPZ}, statsmodels anova_lm",
            lambda ss=ss: lib.anova.eta_squared(float(ss[0]), float(ss[1])),
            lambda name=name: reference[f"eta_{name}"])
        add("anova.f_oneway", "scipy.stats.f_oneway",
            lambda g=groups: _pair(lib.anova.f_oneway(*g)),
            lambda g=groups: _pair(stats.f_oneway(*g)))
        add("nonparametric.kruskal", "scipy.stats.kruskal (df = k − 1)",
            lambda g=groups: lib.nonparametric.kruskal(*g),
            lambda g=groups: _kruskal(g))
    return sorted(cases, key=lambda case: ORDER.index(case.function))
