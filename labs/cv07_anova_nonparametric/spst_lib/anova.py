"""Jednofaktorová analýza rozptylu (spst-lib, nový modul cvičení 7).

Tabulka analýzy rozptylu (ANOVA) vzniká v krocích, každý krok je úkol: součty čtverců
mezi skupinami a uvnitř skupin (``sum_of_squares``), F-test se stupni volnosti
(``f_test``) a míra účinku η² (``eta_squared``). Předvyplněná funkce ``anova_summary``
kroky volá a výsledek uloží do přepravky ``AnovaTable``. Tabulka se počítá ze souhrnů
skupin (rozsah n_j, průměr x̄_j, výběrový rozptyl s_j²), takže stejný výpočet slouží
pro surová data (``f_oneway``) i pro příklad na papíře, kde jsou dané jen souhrny.

Výsledek ``f_oneway`` odpovídá ``scipy.stats.f_oneway`` (``statistic``, ``pvalue``).
"""

from __future__ import annotations

import numpy as np

from . import describe, tables
from .core import AnovaTable, FTestResult, as_sample


def _summaries(nobs, means, variances) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Ověří souhrny skupin a vrátí je jako pole typu float; jinak vyvolá ``ValueError``."""
    n = np.asarray(nobs, dtype=float)
    m = np.asarray(means, dtype=float)
    v = np.asarray(variances, dtype=float)
    if n.ndim != 1 or n.size < 2 or m.shape != n.shape or v.shape != n.shape:
        raise ValueError("Souhrny musí být tři stejně dlouhá jednorozměrná pole pro aspoň "
                         "dvě skupiny.")
    if not (np.all(np.isfinite(n)) and np.all(n == np.round(n)) and np.all(n >= 2)):
        raise ValueError("Rozsah každé skupiny musí být celé číslo aspoň 2.")
    if not (np.all(np.isfinite(m)) and np.all(np.isfinite(v)) and np.all(v >= 0)):
        raise ValueError("Průměry musejí být konečná čísla a rozptyly nezáporná čísla.")
    return n, m, v


def sum_of_squares(nobs: np.ndarray, means: np.ndarray,
                   variances: np.ndarray) -> tuple[float, float]:
    """Vrátí součty čtverců (SS_A, SS_E) ze souhrnů k skupin (README, sekce 5.2):

        x̄ = Σ n_j·x̄_j / N,   N = Σ n_j            (celkový průměr)
        SS_A = Σ n_j·(x̄_j − x̄)²                  (mezi skupinami)
        SS_E = Σ (n_j − 1)·s_j²                   (uvnitř skupin, reziduální)

    Celkový součet čtverců Σ Σ (x_ij − x̄)² je SS_T = SS_A + SS_E.

    Parametry:
        nobs: rozsahy skupin n_j (celá čísla, každé aspoň 2).
        means: průměry skupin x̄_j.
        variances: výběrové rozptyly skupin s_j² (``ddof = 1``).
    """
    n, m, v = _summaries(nobs, means, variances)
    # assert  Ověřte, že SS_A je nulový, když mají všechny skupiny stejný průměr
    raise NotImplementedError(
        "Úkol: Doplňte součty čtverců mezi skupinami a uvnitř skupin "
        "(spst_lib/anova.py, funkce sum_of_squares; README, sekce 5.2).")


def f_test(ss_between: float, ss_within: float, n_groups: int, n_total: int) -> FTestResult:
    """Vrátí F-test shody středních hodnot k skupin (README, sekce 5.2):

        df_A = k − 1,   df_E = N − k,
        MS_A = SS_A / df_A,   MS_E = SS_E / df_E,   F = MS_A / MS_E.

    Při platné H0 (všechny střední hodnoty stejné) má F rozdělení F(df_A; df_E). H0 se
    zamítá jen pro velké F (pravostranný test), p-hodnota je ``tables.p_value("f", F,
    "greater", (df_A, df_E))``.

    Parametry:
        ss_between: součet čtverců mezi skupinami SS_A ≥ 0.
        ss_within: součet čtverců uvnitř skupin SS_E > 0.
        n_groups: počet skupin k ≥ 2.
        n_total: celkový počet hodnot N > k.
    """
    if n_groups < 2 or n_total <= n_groups:
        raise ValueError(f"Musí platit k ≥ 2 a N > k, zadáno k = {n_groups}, N = {n_total}.")
    if not (ss_between >= 0 and ss_within > 0):
        raise ValueError(f"Musí platit SS_A ≥ 0 a SS_E > 0, zadáno SS_A = {ss_between}, "
                         f"SS_E = {ss_within}.")
    # assert  Ověřte, že df1 + df2 == n_total - 1
    raise NotImplementedError(
        "Úkol: Doplňte stupně volnosti, střední čtverce a F-test "
        "(spst_lib/anova.py, funkce f_test; README, sekce 5.2).")


def eta_squared(ss_between: float, ss_within: float) -> float:
    """Vrátí míru účinku η² = SS_A / SS_T, SS_T = SS_A + SS_E (README, sekce 5.3):
    podíl celkové variability, který připadá na rozdíly mezi skupinami.

    Parametry:
        ss_between: součet čtverců mezi skupinami SS_A ≥ 0.
        ss_within: součet čtverců uvnitř skupin SS_E ≥ 0 (SS_A + SS_E > 0).
    """
    if not (ss_between >= 0 and ss_within >= 0 and ss_between + ss_within > 0):
        raise ValueError(f"Součty čtverců musejí být nezáporné a SS_T kladný, zadáno "
                         f"SS_A = {ss_between}, SS_E = {ss_within}.")
    # assert  Ověřte, že η² leží v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte míru účinku eta na druhou "
        "(spst_lib/anova.py, funkce eta_squared; README, sekce 5.3).")


def anova_summary(nobs: np.ndarray, means: np.ndarray, variances: np.ndarray) -> AnovaTable:
    """Tabulka analýzy rozptylu ze souhrnů skupin (předvyplněné): volá kroky
    ``sum_of_squares`` a ``f_test``."""
    n = np.asarray(nobs)
    ss_between, ss_within = sum_of_squares(nobs, means, variances)
    result = f_test(ss_between, ss_within, int(n.size), int(np.sum(n)))
    return AnovaTable(ss_between, ss_within, int(result.df1), int(result.df2),
                      float(result.statistic), float(result.pvalue))


def f_oneway(*groups: np.ndarray) -> AnovaTable:
    """Tabulka analýzy rozptylu ze surových dat k skupin (předvyplněné; výsledek jako
    ``scipy.stats.f_oneway``). Souhrny skupin počítají ``describe.mean``
    a ``describe.var`` (``ddof = 1``), tabulku ``anova_summary``.

    Parametry:
        groups: aspoň dvě skupiny, každá aspoň se dvěma hodnotami.
    """
    if len(groups) < 2:
        raise ValueError("Analýza rozptylu potřebuje aspoň dvě skupiny.")
    samples = [as_sample(group, 2) for group in groups]
    nobs = [sample.size for sample in samples]
    means = [describe.mean(sample) for sample in samples]
    variances = [describe.var(sample, 1) for sample in samples]
    return anova_summary(nobs, means, variances)


def format_anova_table(table: AnovaTable, digits: int = 4) -> str:
    """Tabulka analýzy rozptylu jako text pro výpis (předvyplněné; desetinná tečka,
    ``digits`` platných číslic, p-hodnota v exponentovém tvaru, je-li menší než 1e-4)."""
    def number(value: float) -> str:
        if value != 0 and abs(value) < 1e-4:
            return f"{value:.{digits - 1}e}"
        return f"{value:#.{digits}g}".rstrip(".")

    rows = [("mezi skupinami (A)", table.ss_between, table.df_between, table.ms_between,
             number(table.statistic), number(table.pvalue)),
            ("uvnitř skupin (E)", table.ss_within, table.df_within, table.ms_within, "", ""),
            ("celkem (T)", table.ss_total, table.df_total, None, "", "")]
    lines = [f"{'zdroj variability':<20}{'SS':>12}{'df':>6}{'MS':>12}{'F':>10}{'p':>12}"]
    for label, ss, df, ms, f_text, p_text in rows:
        ms_text = "" if ms is None else number(ms)
        lines.append(f"{label:<20}{number(ss):>12}{df:>6}{ms_text:>12}{f_text:>10}{p_text:>12}")
    return "\n".join(lines)
