"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy`` a
``statsmodels`` slouží jen ke kontrole: každá funkce knihovny, kterou cvičení volá, se
spustí na pevných vstupech a výsledek se porovná

- s hotovou funkcí, kde ji ``scipy`` nebo ``statsmodels`` má (interval pro podíl,
  očekávané četnosti, χ² testy, Cramérovo V, McNemarův test, poměr rizik a šancí);
- jinak s čísly uloženými v ``test_data/reference_cv08.npz`` (kritické hodnoty
  a p-hodnoty podle směru alternativy; jak vznikla, říká klíč ``source``).

χ² test nezávislosti se porovnává se ``scipy.stats.chi2_contingency`` se stejnou
hodnotou ``correction``, McNemarův test se ``statsmodels`` se stejnými hodnotami
``exact`` a ``correction``. Nedokončená funkce (``NotImplementedError``) se hlásí jako
„není hotová“, jiná výjimka jako chyba implementace. Výsledek se nikde dál nepoužívá.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, is_dataclass

import numpy as np
from scipy import stats
from scipy.stats import contingency
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.proportion import proportion_confint

ALTERNATIVES = ("two-sided", "less", "greater")
TABLES = ("rxc", "small", "near", "species_island", "species_sex", "laterality")
GOF = ("die", "weighted", "ddof")           # testy dobré shody uložené v referenci
NPZ = "uloženým číslům (test_data)"
# statsmodels pojmenovává jednostranné intervaly podle jiné konvence než scipy: interval
# (dolní mez; 1) je u něj alternative="smaller", interval (0; horní mez) "larger"
STATSMODELS_ALTERNATIVE = {"two-sided": "two-sided", "greater": "smaller", "less": "larger"}
MCNEMAR_VARIANTS = ((True, True), (False, True), (False, False))   # (exact, correction)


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


def _scipy_chisquare(observed: np.ndarray, expected, ddof: int) -> tuple:
    res = stats.chisquare(observed, expected, ddof=ddof)
    return float(res.statistic), len(observed) - 1 - ddof, float(res.pvalue)


def _scipy_independence(table: np.ndarray, correction: bool) -> tuple:
    res = stats.chi2_contingency(table, correction=correction)
    return float(res.statistic), float(res.dof), float(res.pvalue)


def _statsmodels_mcnemar(table: np.ndarray, exact: bool, correction: bool) -> tuple:
    res = mcnemar(table, exact=exact, correction=correction)
    return float(res.statistic), float(res.pvalue)


def _scipy_relative_risk(table: np.ndarray, confidence_level: float) -> tuple:
    (a, b), (c, d) = np.asarray(table, dtype=int).tolist()
    res = contingency.relative_risk(a, a + b, c, c + d)
    ci = res.confidence_interval(confidence_level)
    return float(res.relative_risk), float(ci.low), float(ci.high)


def _scipy_odds_ratio(table: np.ndarray, confidence_level: float) -> tuple:
    res = contingency.odds_ratio(np.asarray(table, dtype=int), kind="sample")
    ci = res.confidence_interval(confidence_level)
    return float(res.statistic), float(ci.low), float(ci.high)


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 8. ``lib`` je balík
    ``spst_lib`` (moduly ``intervals``, ``tables``, ``categorical``), ``reference``
    obsah ``test_data/reference_cv08.npz``."""
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    levels = [float(level) for level in reference["levels"]]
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
    for dist in ("norm", "chi2"):
        dfs = [None] if dist == "norm" else [float(df) for df in reference["dfs"]]
        p_df = None if dist == "norm" else 4.0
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
    for name in TABLES:
        table = np.asarray(reference[f"t_{name}"])
        add("categorical.expected_frequencies", "scipy.stats.contingency.expected_freq",
            lambda t=table: lib.categorical.expected_frequencies(t),
            lambda t=table: contingency.expected_freq(t))
        for correction in (True, False):
            add("categorical.chi2_independence", "scipy.stats.chi2_contingency",
                lambda t=table, cr=correction: lib.categorical.chi2_independence(t, cr),
                lambda t=table, cr=correction: _scipy_independence(t, cr))
        add("categorical.cramers_v", "scipy.stats.contingency.association (cramer)",
            lambda t=table: lib.categorical.cramers_v(t),
            lambda t=table: contingency.association(t, method="cramer", correction=False))
    for name in GOF:
        observed = np.asarray(reference[f"gof_{name}_observed"])
        expected = (np.asarray(reference[f"gof_{name}_expected"])
                    if f"gof_{name}_expected" in reference else None)
        ddof = int(reference[f"gof_{name}_ddof"])
        add("categorical.chi2_gof", "scipy.stats.chisquare",
            lambda o=observed, e=expected, k=ddof: lib.categorical.chi2_gof(o, e, k),
            lambda o=observed, e=expected, k=ddof: _scipy_chisquare(o, e, k))
    for table in reference["mcnemar_tables"]:
        for exact, correction in MCNEMAR_VARIANTS:
            add("categorical.mcnemar", "statsmodels contingency_tables.mcnemar",
                lambda t=table, e=exact, c=correction:
                    _statistic_pvalue(lib.categorical.mcnemar(t, e, c)),
                lambda t=table, e=exact, c=correction: _statsmodels_mcnemar(t, e, c))
    for table in reference["ratio_tables"]:
        if not np.all(table == np.round(table)):
            continue                    # scipy přijímá jen celé četnosti
        for level in levels:
            add("categorical.relative_risk", "scipy.stats.contingency.relative_risk",
                lambda t=table, lv=level: lib.categorical.relative_risk(t, lv),
                lambda t=table, lv=level: _scipy_relative_risk(t, lv))
            add("categorical.odds_ratio", "scipy.stats.contingency.odds_ratio (sample)",
                lambda t=table, lv=level: lib.categorical.odds_ratio(t, lv),
                lambda t=table, lv=level: _scipy_odds_ratio(t, lv))
    order = ("intervals.proportion_ci", "tables.critical_value", "tables.p_value",
             "categorical.expected_frequencies", "categorical.chi2_gof",
             "categorical.chi2_independence", "categorical.cramers_v", "categorical.mcnemar",
             "categorical.relative_risk", "categorical.odds_ratio")
    return sorted(cases, key=lambda case: order.index(case.function))


def _statistic_pvalue(result) -> tuple:
    """Statistika a p-hodnota výsledku testu (``statsmodels`` vrací u McNemarova testu jen
    tyto dva údaje; ``df`` se neporovnává)."""
    return float(result.statistic), float(result.pvalue)
