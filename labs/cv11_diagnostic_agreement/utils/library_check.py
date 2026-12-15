"""Kontrola knihovny ``spst_lib`` (poslední fáze pipeline; předvyplněné).

Pipeline počítá vždy funkcemi ``spst_lib``; záložní výpočet není. ``scipy``,
``scikit-learn`` a ``statsmodels`` slouží jen ke kontrole: každá funkce knihovny, kterou
cvičení volá, se spustí na pevných vstupech z ``test_data/reference_cv11.npz``
a výsledek se porovná s hotovou funkcí:

- interval pro podíl: ``scipy.stats.binomtest`` (Wilson), ``statsmodels`` (Wald);
- tabulka 2 × 2: ``sklearn.metrics.confusion_matrix`` s ``labels=[1, 0]``;
- senzitivita a specificita: ``sklearn.metrics.recall_score`` (``pos_label`` 1 a 0);
- prediktivní hodnoty při prevalenci rovné podílu nemocných ve výběru:
  ``sklearn.metrics.precision_score`` (``pos_label`` 1 a 0);
- ROC křivka a AUC: ``sklearn.metrics.roc_curve`` (``drop_intermediate=False``)
  a ``roc_auc_score``; ``roc_auc`` dostane body křivky ze ``scikit-learn``;
- Cohenova kappa: ``sklearn.metrics.cohen_kappa_score`` a ``statsmodels``
  ``cohens_kappa`` (porovnává se jen složka ``kappa``);
- meze shody: čáry grafu ``statsmodels.graphics.agreement.mean_diff_plot`` se
  ``sd_limit = z``. ``statsmodels`` počítá směrodatnou odchylku rozdílů s dělitelem n
  (ddof = 0), knihovna s dělitelem n − 1 (ddof = 1); polovina šířky mezí ze
  ``statsmodels`` se proto vynásobí √(n/(n − 1)).

Nedokončená funkce (``NotImplementedError``) se hlásí jako „není hotová“, jiná výjimka
jako chyba implementace. Výsledek se nikde dál nepoužívá.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, is_dataclass

import matplotlib

matplotlib.use("Agg")       # mean_diff_plot kreslí graf; jen se z něj čtou čáry

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402
from sklearn import metrics  # noqa: E402
from statsmodels.graphics.agreement import mean_diff_plot  # noqa: E402
from statsmodels.stats.inter_rater import cohens_kappa  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

ALTERNATIVES = ("two-sided", "less", "greater")
# statsmodels pojmenovává jednostranné intervaly podle jiné konvence než scipy: interval
# (dolní mez; 1) je u něj alternative="smaller", interval (0; horní mez) "larger"
STATSMODELS_ALTERNATIVE = {"two-sided": "two-sided", "greater": "smaller", "less": "larger"}
ORDER = ("intervals.proportion_ci", "diagnostic.confusion_table", "diagnostic.sensitivity",
         "diagnostic.specificity", "diagnostic.predictive_values", "diagnostic.roc_curve",
         "diagnostic.roc_auc", "diagnostic.cohens_kappa", "diagnostic.limits_of_agreement")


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


def labels_from_table(table: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Dvojice hodnocení (řádek, sloupec) z tabulky četností k × k: kategorie i řádku
    a j sloupce je k − 1 − i a k − 1 − j (první řádek a sloupec jsou nejvyšší kategorie,
    u tabulky 2 × 2 hodnota 1)."""
    counts = np.asarray(table, dtype=int)
    top = counts.shape[0] - 1
    rows, columns = [], []
    for i, j in np.ndindex(counts.shape):
        rows += [top - i] * counts[i, j]
        columns += [top - j] * counts[i, j]
    return np.array(rows), np.array(columns)


def _sklearn_rates(table: np.ndarray, pos_label: int, kind: str) -> float:
    truth, test = labels_from_table(table)
    score = metrics.recall_score if kind == "recall" else metrics.precision_score
    return float(score(truth, test, pos_label=pos_label))


def _sklearn_roc(truth: np.ndarray, scores: np.ndarray) -> tuple:
    fpr, tpr, thresholds = metrics.roc_curve(truth, scores, drop_intermediate=False)
    return fpr, tpr, thresholds


def _statsmodels_limits(a: np.ndarray, b: np.ndarray, coverage: float) -> tuple:
    """Průměrný rozdíl, směrodatná odchylka (ddof = 1) a meze z čar ``mean_diff_plot``."""
    quantile = float(stats.norm.ppf((1.0 + coverage) / 2.0))
    fig = mean_diff_plot(np.asarray(a, dtype=float), np.asarray(b, dtype=float),
                         sd_limit=quantile)
    try:
        bias, low, high = (float(line.get_ydata()[0]) for line in fig.axes[0].lines[:3])
    finally:
        plt.close(fig)
    n = len(a)
    half = (high - low) / 2.0 * math.sqrt(n / (n - 1))
    return bias, half / quantile, bias - half, bias + half


def library_cases(lib, reference: Mapping[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání pro funkce ``spst_lib``, které volá cvičení 11. ``lib`` je balík
    ``spst_lib`` (moduly ``intervals``, ``diagnostic``), ``reference`` obsah
    ``test_data/reference_cv11.npz``."""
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
    for truth, test in zip(reference["binary_truth"], reference["binary_test"]):
        add("diagnostic.confusion_table", "sklearn.metrics.confusion_matrix",
            lambda t=truth, s=test: lib.diagnostic.confusion_table(t, s),
            lambda t=truth, s=test: metrics.confusion_matrix(t, s, labels=[1, 0]))
    for table in reference["tables_2x2"]:
        add("diagnostic.sensitivity", "sklearn.metrics.recall_score",
            lambda t=table: lib.diagnostic.sensitivity(t),
            lambda t=table: _sklearn_rates(t, 1, "recall"))
        add("diagnostic.specificity", "sklearn.metrics.recall_score (pos_label=0)",
            lambda t=table: lib.diagnostic.specificity(t),
            lambda t=table: _sklearn_rates(t, 0, "recall"))
        add("diagnostic.predictive_values", "sklearn.metrics.precision_score",
            lambda t=table: lib.diagnostic.predictive_values(
                _sklearn_rates(t, 1, "recall"), _sklearn_rates(t, 0, "recall"),
                float(t[0].sum() / t.sum())),
            lambda t=table: (_sklearn_rates(t, 1, "precision"),
                             _sklearn_rates(t, 0, "precision")))
    for i in range(int(reference["roc_count"])):
        truth, scores = reference[f"roc_truth_{i}"], reference[f"roc_scores_{i}"]
        add("diagnostic.roc_curve", "sklearn.metrics.roc_curve",
            lambda t=truth, s=scores: lib.diagnostic.roc_curve(t, s),
            lambda t=truth, s=scores: _sklearn_roc(t, s))
        add("diagnostic.roc_auc", "sklearn.metrics.roc_auc_score",
            lambda t=truth, s=scores: lib.diagnostic.roc_auc(*_sklearn_roc(t, s)[:2]),
            lambda t=truth, s=scores: metrics.roc_auc_score(t, s))
    for i in range(int(reference["kappa_count"])):
        table = reference[f"kappa_table_{i}"]
        add("diagnostic.cohens_kappa", "sklearn.metrics.cohen_kappa_score, statsmodels",
            lambda t=table: lib.diagnostic.cohens_kappa(t).kappa,
            lambda t=table: metrics.cohen_kappa_score(*labels_from_table(t)))
        add("diagnostic.cohens_kappa", "sklearn.metrics.cohen_kappa_score, statsmodels",
            lambda t=table: lib.diagnostic.cohens_kappa(t).kappa,
            lambda t=table: cohens_kappa(np.asarray(t, dtype=float))["kappa"])
    # Jedno pokrytí na sadu dat (každé volání mean_diff_plot kreslí celý graf).
    coverages = [float(c) for c in reference["coverages"]]
    for i in range(int(reference["loa_count"])):
        a, b = reference[f"loa_a_{i}"], reference[f"loa_b_{i}"]
        coverage = coverages[i % len(coverages)]
        add("diagnostic.limits_of_agreement", "statsmodels mean_diff_plot (ddof přepočteno)",
            lambda a=a, b=b, c=coverage: lib.diagnostic.limits_of_agreement(a, b, c),
            lambda a=a, b=b, c=coverage: _statsmodels_limits(a, b, c))
    return sorted(cases, key=lambda case: ORDER.index(case.function))
