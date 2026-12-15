"""Kolinearita a VIF na datech Longley (látka cvičení 10, README, sekce 5.6).

Vysvětlující proměnné dat Longley spolu silně souvisejí (HNP, populace, rok …). Odhady
koeficientů vícenásobné regrese pak mají velké směrodatné chyby a mohou změnit znaménko
proti jednoduché regresi. Modely počítá ``statsmodels``; úkolem v tomto souboru je
inflační faktor rozptylu VIF (``vif``) z vlastních pomocných regresí.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm

RESPONSE = "TOTEMP"


@dataclass(frozen=True)
class SlopeSummary:
    """Směrnice jedné proměnné s její směrodatnou chybou a p-hodnotou (statsmodels)."""

    estimate: float
    stderr: float
    pvalue: float                   # oboustranná p-hodnota testu H0: β = 0


@dataclass(frozen=True)
class CollinearityReport:
    """Jednoduchá a vícenásobná regrese ``TOTEMP`` a párové korelace."""

    n: int
    names: tuple[str, ...]
    strongest_pair: tuple[str, str, float]     # dvojice s největším |r| a její r
    simple: SlopeSummary                       # focus v jednoduché regresi
    multiple: SlopeSummary                     # focus ve vícenásobné regresi
    rsquared: float                            # R² vícenásobné regrese
    condition_number: float                    # číslo podmíněnosti matice plánu (statsmodels)


def _slope(result, name: str) -> SlopeSummary:
    return SlopeSummary(float(result.params[name]), float(result.bse[name]),
                        float(result.pvalues[name]))


def longley_models(frame: pd.DataFrame, predictors: tuple[str, ...],
                   focus: str) -> CollinearityReport:
    """Párové korelace vysvětlujících proměnných, jednoduchá regrese ``TOTEMP`` na
    ``focus`` a vícenásobná regrese na všech ``predictors`` (``statsmodels.OLS``)."""
    names = tuple(predictors)
    corr = frame.loc[:, list(names)].corr().to_numpy()
    upper = np.triu_indices(len(names), 1)
    k = int(np.argmax(np.abs(corr[upper])))
    i, j = upper[0][k], upper[1][k]
    y = frame[RESPONSE]
    simple = sm.OLS(y, sm.add_constant(frame[[focus]])).fit()
    full = sm.OLS(y, sm.add_constant(frame.loc[:, list(names)])).fit()
    return CollinearityReport(int(frame.shape[0]), names, (names[i], names[j], float(corr[i, j])),
                              _slope(simple, focus), _slope(full, focus), float(full.rsquared),
                              float(full.condition_number))


def vif(X: np.ndarray) -> np.ndarray:
    """Vrátí inflační faktor rozptylu VIF každého sloupce matice ``X`` (README,
    sekce 5.6), jako ``statsmodels.stats.outliers_influence.variance_inflation_factor``
    s maticí rozšířenou o sloupec jedniček (absolutní člen):

        VIFⱼ = 1 / (1 − Rⱼ²),

    kde Rⱼ² je koeficient determinace pomocné regrese j-tého sloupce na všech ostatních
    sloupcích s absolutním členem. Pomocnou regresi spočítejte metodou nejmenších
    čtverců funkcí ``numpy.linalg.lstsq(A, b, rcond=None)`` (matice A = sloupec jedniček
    a ostatní sloupce X); Rⱼ² = 1 − SSE/SST, SST = Σ (xᵢⱼ − x̄ⱼ)².

    Parametry:
        X: matice tvaru (n, k), k ≥ 2 vysvětlujících proměnných ve sloupcích, n > k + 1.
    """
    matrix = np.asarray(X, dtype=float)
    if matrix.ndim != 2 or matrix.shape[1] < 2 or matrix.shape[0] <= matrix.shape[1] + 1:
        raise ValueError("VIF vyžaduje matici tvaru (n, k) s k >= 2 sloupci a n > k + 1 "
                         f"řádky, zadáno {matrix.shape}.")
    # assert  Ověřte, že všechny VIF jsou aspoň 1
    # assert  Ověřte, že pro dva sloupce vychází VIF obou stejně, 1/(1 − r²)
    raise NotImplementedError(
        "Úkol: Doplňte inflační faktor rozptylu VIF z pomocných regresí "
        "(src/collinearity.py, funkce vif; README, sekce 5.6).")
