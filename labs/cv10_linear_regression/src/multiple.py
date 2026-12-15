"""Vícenásobná regrese a kategorický prediktor (látka cvičení 10, README, sekce 5.5).

Modely s více vysvětlujícími proměnnými počítá ``statsmodels`` (``statsmodels.formula.api
.ols``); vzorce pro odhad koeficientů ve vícenásobné regresi vyžadují maticový počet
a v knihovně je nemáte. Kategorická proměnná (pohlaví ``sex``, kódy 1 a 2) se do modelu
zapisuje jako ``C(sex)``: ``statsmodels`` ji převede na umělou (dummy) proměnnou
``C(sex)[T.2.0]``, která je 1 pro kód 2 a 0 pro kód 1 (referenční skupina). Úkolem v tomto
souboru je F-test, který porovná menší model s větším (``partial_f_test``).
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import statsmodels.formula.api as smf

from spst_lib.core import FTestResult

CATEGORICAL = ("sex",)


@dataclass(frozen=True)
class Coefficient:
    """Odhad jednoho koeficientu modelu se směrodatnou chybou a t-testem H0: β = 0."""

    name: str
    estimate: float
    stderr: float
    tvalue: float
    pvalue: float                   # oboustranná p-hodnota (statsmodels)


@dataclass(frozen=True)
class ModelSummary:
    """Výsledek jednoho modelu ze ``statsmodels``."""

    formula: str
    n: int
    coefficients: tuple[Coefficient, ...]
    rsquared: float
    rsquared_adj: float
    sse: float                      # reziduální součet čtverců SSE
    df_resid: float                 # stupně volnosti reziduí n − p


def formula(response: str, predictors: tuple[str, ...]) -> str:
    """Zápis modelu pro ``statsmodels``: kategorická proměnná jako ``C(jméno)``."""
    terms = [f"C({name})" if name in CATEGORICAL else name for name in predictors]
    return f"{response} ~ {' + '.join(terms)}"


def fit_model(frame: pd.DataFrame, response: str, predictors: tuple[str, ...]) -> ModelSummary:
    """Odhad modelu metodou nejmenších čtverců (``statsmodels.formula.api.ols``)."""
    text = formula(response, predictors)
    result = smf.ols(text, data=frame).fit()
    coefficients = tuple(
        Coefficient(name, float(result.params[name]), float(result.bse[name]),
                    float(result.tvalues[name]), float(result.pvalues[name]))
        for name in result.params.index)
    return ModelSummary(text, int(result.nobs), coefficients, float(result.rsquared),
                        float(result.rsquared_adj), float(result.ssr), float(result.df_resid))


def group_means(frame: pd.DataFrame, response: str, category: str) -> dict[float, float]:
    """Průměr ``response`` v každé skupině kategorické proměnné (bez ohledu na ostatní
    proměnné, pro srovnání s koeficientem umělé proměnné)."""
    return {float(k): float(v) for k, v in frame.groupby(category)[response].mean().items()}


def partial_f_test(sse_reduced: float, df_reduced: float, sse_full: float, df_full: float,
                   lib) -> FTestResult:
    """Vrátí F-test, který porovná menší model s větším, do kterého jsou menší model
    vnořený (README, sekce 5.5). H0: koeficienty přidaných proměnných jsou všechny nulové:

        F = ((SSE_r − SSE_f) / q) / (SSE_f / df_f),   q = df_r − df_f,

    kde SSE_r, df_r jsou reziduální součet čtverců a stupně volnosti reziduí menšího
    modelu, SSE_f, df_f většího. Při H0 má F rozdělení F(q, df_f); test je pravostranný
    (velké F svědčí proti H0), p-hodnota funkcí
    ``lib.tables.p_value("f", F, "greater", (q, df_f))``. Vraťte
    ``FTestResult(statistic, df1=q, df2=df_f, pvalue)``.

    Parametry:
        sse_reduced, df_reduced: SSE a stupně volnosti reziduí menšího modelu.
        sse_full, df_full: totéž pro větší model; df_full < df_reduced, SSE_f > 0.
        lib: balík ``spst_lib``.
    """
    if not 0 < df_full < df_reduced:
        raise ValueError("Větší model musí mít méně stupňů volnosti reziduí než menší "
                         f"(0 < df_full < df_reduced), zadáno {df_full} a {df_reduced}.")
    if not 0 < sse_full <= sse_reduced * (1 + 1e-12):
        raise ValueError("Reziduální součet čtverců většího modelu musí být kladný a nejvýš "
                         f"roven SSE menšího modelu, zadáno {sse_full} a {sse_reduced}.")
    # assert  Ověřte, že F >= 0
    # assert  Ověřte, že při jediné přidané proměnné je F rovno druhé mocnině jejího t
    raise NotImplementedError(
        "Úkol: Doplňte F-test porovnání menšího a většího modelu "
        "(src/multiple.py, funkce partial_f_test; README, sekce 5.5).")
