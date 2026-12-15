"""Jednoduchá lineární regrese: přímka metodou nejmenších čtverců, testy koeficientů,
interval spolehlivosti pro střední hodnotu a predikční interval v bodě x₀ (spst-lib, nový
modul cvičení 10).

Funkce ``linregress`` má jméno, parametry a atributy výsledku jako
``scipy.stats.linregress`` (``slope``, ``intercept``, ``rvalue``, ``pvalue``, ``stderr``,
``intercept_stderr``). Výsledek ``LinregressResult`` nese navíc p-hodnotu testu úseku,
reziduální směrodatnou odchylku s a údaje o x pro intervaly v bodě x₀. Intervaly jsou
samostatné funkce; ve ``statsmodels`` je počítá
``OLS(y, X).fit().get_prediction(x0).summary_frame(alpha)`` (sloupce ``mean_ci_*``
a ``obs_ci_*``), jen oboustranně. Ze ``scipy.stats`` modul nepoužívá nic přímo: průměr
a rozptyl počítá ``describe``, kvantily a p-hodnoty ``tables``.
"""

from __future__ import annotations

import math

import numpy as np

from . import describe, tables
from .core import (ConfidenceInterval, LinregressResult, as_sample, check_alternative,
                   check_probability)


def _pair(x: np.ndarray, y: np.ndarray, min_size: int) -> tuple[np.ndarray, np.ndarray]:
    """Převede dvojici výběrů na pole typu float a ověří, že mají stejnou délku."""
    first, second = as_sample(x, min_size), as_sample(y, min_size)
    if first.size != second.size:
        raise ValueError(f"Výběry x a y musí mít stejnou délku (dvojice hodnot), mají "
                         f"{first.size} a {second.size}.")
    return first, second


def linregress(x: np.ndarray, y: np.ndarray,
               alternative: str = "two-sided") -> LinregressResult:
    """Vrátí přímku y = b₀ + b₁·x metodou nejmenších čtverců a testy jejích koeficientů,
    jako ``scipy.stats.linregress(x, y, alternative=alternative)`` (README, sekce 5.1
    a 5.2):

        S_xx = Σ (xᵢ − x̄)²,  S_yy = Σ (yᵢ − ȳ)²,  S_xy = Σ (xᵢ − x̄)(yᵢ − ȳ),
        b₁ = S_xy / S_xx,   b₀ = ȳ − b₁·x̄,   r = S_xy / √(S_xx·S_yy),
        SSE = Σ (yᵢ − b₀ − b₁·xᵢ)²,   s = √(SSE / (n − 2)),
        SE(b₁) = s / √S_xx,   SE(b₀) = s·√(1/n + x̄²/S_xx),

    p-hodnoty statistik t = b₁/SE(b₁) a t = b₀/SE(b₀) funkcí
    ``tables.p_value("t", t, alternative, n − 2)``. Průměry počítejte funkcí
    ``describe.mean``, S_xx a S_yy z ``describe.var`` (ddof = 1): S_xx = (n − 1)·s_x².
    Zaokrouhlovací chyba může dát r nepatrně mimo [−1; 1]; omezte ho do něj, např.
    ``min(1.0, max(-1.0, r))``. Vraťte ``LinregressResult(slope, intercept, rvalue,
    pvalue, stderr, intercept_stderr, intercept_pvalue, residual_sd, n, x_mean, sxx)``.

    Parametry:
        x, y: dvojice hodnot (xᵢ, yᵢ), stejná délka n ≥ 3; x ani y není konstantní
            a body neleží všechny přesně na přímce.
        alternative: two-sided | less | greater (směr alternativy obou testů,
            H1: β₁ ≠ 0, β₁ < 0, β₁ > 0 a totéž pro β₀).
    """
    check_alternative(alternative)
    first, second = _pair(x, y, 3)
    if np.ptp(first) == 0 or np.ptp(second) == 0:
        raise ValueError("Regresní přímku nelze spočítat, když je x nebo y konstantní.")
    # assert  Ověřte, že přímka prochází bodem (x̄, ȳ): b₀ + b₁·x̄ == ȳ (až na zaokrouhlení)
    # assert  Ověřte, že b₁ má stejné znaménko jako r
    # assert  Ověřte, že součet reziduí yᵢ − b₀ − b₁·xᵢ je (až na zaokrouhlení) nulový
    raise NotImplementedError(
        "Úkol: Doplňte regresní přímku metodou nejmenších čtverců a testy koeficientů "
        "(spst_lib/regression.py, funkce linregress; README, sekce 5.1 a 5.2).")


def _check_fit(fit: LinregressResult, x0: float, confidence_level: float,
               alternative: str) -> None:
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    if not isinstance(fit, LinregressResult):
        raise TypeError("Parametr fit musí být výsledek funkce regression.linregress.")
    if not math.isfinite(x0):
        raise ValueError(f"Bod x0 musí být konečné číslo, zadáno {x0!r}.")


def mean_interval(fit: LinregressResult, x0: float, confidence_level: float = 0.95,
                  alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí interval spolehlivosti pro střední hodnotu y v bodě x₀, tj. pro
    β₀ + β₁·x₀ (README, sekce 5.3); oboustranně jako sloupce ``mean_ci_lower``
    a ``mean_ci_upper`` výsledku ``statsmodels``
    ``OLS(y, X).fit().get_prediction(x0).summary_frame(alpha=1 − confidence_level)``:

        ŷ₀ = b₀ + b₁·x₀ (``fit.predict(x0)``),
        SE(ŷ₀) = s·√(1/n + (x₀ − x̄)²/S_xx),
        two-sided:  (ŷ₀ − t_{(1+γ)/2}·SE(ŷ₀);  ŷ₀ + t_{(1+γ)/2}·SE(ŷ₀)),
        greater:    (ŷ₀ − t_γ·SE(ŷ₀);  +∞),
        less:       (−∞;  ŷ₀ + t_γ·SE(ŷ₀)),

    kde γ = ``confidence_level`` a t_q je kvantil rozdělení t s n − 2 stupni volnosti
    (``tables.quantile("t", q, fit.df)``). Hodnoty s, n, x̄ a S_xx nese ``fit``.

    Parametry:
        fit: výsledek ``linregress``.
        x0: bod, ve kterém se interval počítá (mimo rozsah naměřených x jde
            o extrapolaci).
        confidence_level: spolehlivost γ = 1 − α, 0 < γ < 1.
        alternative: two-sided | less | greater (jednostranný interval jako u testu:
            ``greater`` dává dolní mez).
    """
    _check_fit(fit, x0, confidence_level, alternative)
    # assert  Ověřte, že interval obsahuje ŷ₀
    # assert  Ověřte, že interval je nejužší v bodě x₀ = x̄
    raise NotImplementedError(
        "Úkol: Doplňte interval spolehlivosti pro střední hodnotu v bodě x0 "
        "(spst_lib/regression.py, funkce mean_interval; README, sekce 5.3).")


def prediction_interval(fit: LinregressResult, x0: float, confidence_level: float = 0.95,
                        alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí predikční interval pro jedno nové pozorování y v bodě x₀ (README,
    sekce 5.3); oboustranně jako sloupce ``obs_ci_lower`` a ``obs_ci_upper`` výsledku
    ``statsmodels`` ``get_prediction(x0).summary_frame(alpha=1 − confidence_level)``.
    Vzorce jsou jako u ``mean_interval``, jen se směrodatnou chybou

        SE_pred(ŷ₀) = s·√(1 + 1/n + (x₀ − x̄)²/S_xx):

    nové pozorování má kromě nejistoty přímky ještě vlastní náhodnou odchylku
    s rozptylem σ² (odhad s²).

    Parametry:
        fit: výsledek ``linregress``.
        x0: bod, ve kterém se interval počítá.
        confidence_level: spolehlivost γ = 1 − α, 0 < γ < 1.
        alternative: two-sided | less | greater (``greater`` dává dolní mez).
    """
    _check_fit(fit, x0, confidence_level, alternative)
    # assert  Ověřte, že predikční interval je širší než mean_interval ve stejném bodě
    raise NotImplementedError(
        "Úkol: Doplňte predikční interval pro nové pozorování v bodě x0 "
        "(spst_lib/regression.py, funkce prediction_interval; README, sekce 5.3).")
