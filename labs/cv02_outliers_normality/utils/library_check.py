"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy`` a ``numpy``
slouží jen ke kontrole: každá funkce knihovny, kterou cvičení volá, se spustí na pevných
vstupech a výsledek se porovná

- s hotovou funkcí ``scipy`` nebo ``numpy``, kde existuje (průměr, rozptyl, kvantil,
  IQR, MAD, body Q-Q grafu, winsorizace);
- jinak s čísly uloženými v ``test_data/reference_cv02.npz`` (meze pravidel, kritická
  hodnota a statistika Grubbsova testu; jak vznikla, říká klíč ``source``).

Nedokončená funkce (``NotImplementedError``) se hlásí jako „není hotová“, jiná výjimka
jako chyba implementace. Výsledek se nikde dál nepoužívá.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, is_dataclass

import numpy as np
from scipy import stats

SAMPLES = ("sprint", "ruler", "mask", "skew")      # výběry uložené v referenci (x_<jméno>)
METHODS = ("linear", "weibull")
NPZ = "uloženým číslům (test_data)"
ORDER = ("describe.mean", "describe.var", "describe.quantile", "describe.iqr",
         "describe.mad", "outliers.sigma_fences", "outliers.iqr_fences",
         "outliers.grubbs_critical", "outliers.grubbs_test", "outliers.qq_points",
         "outliers.winsorize")
WINSOR_COUNTS = (0, 1, 2)                           # počty m pro kontrolu winsorizace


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


def _probplot(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    osm, osr = stats.probplot(x, dist="norm", fit=False)
    return np.asarray(osm), np.asarray(osr)


def _winsorize(x: np.ndarray, m: int) -> np.ndarray:
    """Winsorizace ``scipy.stats.mstats.winsorize`` s podílem m/n na každé straně;
    ``inclusive=(False, False)`` převede podíl zpět na počet zaokrouhlením, takže vyjde
    přesně m (výchozí převod dolní celou částí může v plovoucí čárce dát m − 1)."""
    share = m / x.size
    return np.asarray(stats.mstats.winsorize(x, limits=(share, share),
                                             inclusive=(False, False)).data)


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 2. ``lib`` je balík
    ``spst_lib`` (moduly ``describe`` a ``outliers``), ``reference`` obsah
    ``test_data/reference_cv02.npz``."""
    cases: list[CheckCase] = []

    def add(function: str, source: str, ours: Callable[[], object],
            expected: Callable[[], object]) -> None:
        cases.append(CheckCase(function, source, ours, expected))

    for name in SAMPLES:
        x = np.asarray(reference[f"x_{name}"], dtype=float)
        add("describe.mean", "scipy.stats.tmean", lambda x=x: lib.describe.mean(x),
            lambda x=x: stats.tmean(x))
        add("describe.var", "scipy.stats.tvar (ddof = 1), numpy.var (ddof = 0)",
            lambda x=x: lib.describe.var(x, 1), lambda x=x: stats.tvar(x))
        add("describe.var", "", lambda x=x: lib.describe.var(x, 0), lambda x=x: np.var(x))
        for method in METHODS:
            for q in reference["quantile_orders"]:
                add("describe.quantile", "numpy.quantile",
                    lambda x=x, q=float(q), m=method: lib.describe.quantile(x, q, m),
                    lambda x=x, q=float(q), m=method: np.quantile(x, q, method=m))
        add("describe.iqr", "scipy.stats.iqr, numpy.quantile (weibull)",
            lambda x=x: lib.describe.iqr(x, "linear"), lambda x=x: stats.iqr(x))
        add("describe.iqr", "",
            lambda x=x: lib.describe.iqr(x, "weibull"),
            lambda x=x: np.subtract(*np.quantile(x, [0.75, 0.25], method="weibull")))
        add("describe.mad", "scipy.stats.median_abs_deviation",
            lambda x=x: lib.describe.mad(x), lambda x=x: stats.median_abs_deviation(x))
        for i, k in enumerate(reference["sigma_factors"]):
            for ddof in (0, 1):
                add("outliers.sigma_fences", NPZ,
                    lambda x=x, k=float(k), d=ddof: lib.outliers.sigma_fences(x, k, d),
                    lambda name=name, i=i, d=ddof: reference[f"sigma_{name}"][i, d])
        for i, k in enumerate(reference["iqr_factors"]):
            for j, method in enumerate(METHODS):
                add("outliers.iqr_fences", NPZ,
                    lambda x=x, k=float(k), m=method: lib.outliers.iqr_fences(x, k, m),
                    lambda name=name, i=i, j=j: reference[f"iqr_{name}"][i, j])
        for j, alt in enumerate(reference["alternatives"]):
            add("outliers.grubbs_test", NPZ,
                lambda x=x, alt=str(alt): lib.outliers.grubbs_test(x, 0.05, alt),
                lambda name=name, j=j: reference[f"grubbs_{name}"][j])
        add("outliers.qq_points", "scipy.stats.probplot",
            lambda x=x: lib.outliers.qq_points(x), lambda x=x: _probplot(x))
        for m in WINSOR_COUNTS:
            add("outliers.winsorize", "scipy.stats.mstats.winsorize",
                lambda x=x, m=m: lib.outliers.winsorize(x, m), lambda x=x, m=m: _winsorize(x, m))
    for i, n in enumerate(reference["grubbs_n"]):
        for j, alpha in enumerate(reference["grubbs_alphas"]):
            for k, alt in enumerate(reference["alternatives"]):
                add("outliers.grubbs_critical", NPZ,
                    lambda n=int(n), a=float(alpha), alt=str(alt):
                        lib.outliers.grubbs_critical(n, a, alt),
                    lambda i=i, j=j, k=k: reference["grubbs_critical"][i, j, k])
    first = {}
    for case in cases:                      # popis reference z prvního porovnání funkce
        first.setdefault(case.function, case.reference)
    cases = [CheckCase(c.function, first[c.function], c.ours, c.expected) for c in cases]
    return sorted(cases, key=lambda case: ORDER.index(case.function))
