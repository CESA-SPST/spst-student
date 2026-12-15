"""Výběrové rozdělení průměru a centrální limitní věta simulací (látka cvičení 3,
README, sekce 5.1 a 5.2).

Generátor náhodných čísel ``rng`` dostávají funkce hotový zvenku (dependency injection);
žádná funkce si generátor nevytváří sama.
"""

from __future__ import annotations

import math

import numpy as np

DISTRIBUTIONS = ("normal", "exponential", "uniform")


def draw_sample(rng: np.random.Generator, distribution: str, mean: float, sd: float,
                size: int | tuple[int, ...]) -> np.ndarray:
    """Vrátí pole tvaru ``size`` nezávislých hodnot z rozdělení se střední hodnotou
    ``mean`` a směrodatnou odchylkou ``sd``.

    ``normal``: N(mean, sd²); ``exponential``: exponenciální rozdělení se střední hodnotou
    mean (zešikmené, jeho směrodatná odchylka je rovna mean, ``sd`` se nepoužije);
    ``uniform``: rovnoměrné na (mean − √3·sd; mean + √3·sd).
    """
    if distribution == "normal":
        return rng.normal(mean, sd, size=size)
    if distribution == "exponential":
        return rng.exponential(mean, size=size)
    if distribution == "uniform":
        half = math.sqrt(3.0) * sd
        return rng.uniform(mean - half, mean + half, size=size)
    raise ValueError(f"Rozdělení musí být jedno z {DISTRIBUTIONS}, zadáno {distribution!r}.")


def population_sd(distribution: str, mean: float, sd: float) -> float:
    """Směrodatná odchylka σ rozdělení z ``draw_sample`` (u exponenciálního je σ = mean)."""
    return mean if distribution == "exponential" else sd


def simulate_means(rng: np.random.Generator, distribution: str, n: int, repetitions: int,
                   mean: float, sd: float) -> np.ndarray:
    """Vrátí výběrové průměry ``repetitions`` nezávislých výběrů rozsahu ``n``
    (README, sekce 5.1).

    Výběry vygenerujte jedním voláním ``draw_sample`` jako pole tvaru
    ``(repetitions, n)`` (řádek = jeden výběr) a vraťte průměr každého řádku.

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)`` (vytváří vstupní skript).
        distribution: normal | exponential | uniform.
        n: rozsah jednoho výběru, n ≥ 1.
        repetitions: počet výběrů N.
        mean, sd: střední hodnota a směrodatná odchylka rozdělení.
    """
    if n < 1 or repetitions < 1:
        raise ValueError("Simulace potřebuje n ≥ 1 a aspoň jeden výběr.")
    # assert  Ověřte, že výsledek má tvar (repetitions,)
    raise NotImplementedError(
        "Úkol: Doplňte simulaci výběrových průměrů "
        "(src/sampling.py, funkce simulate_means; README, sekce 5.1).")


def skewness(x: np.ndarray) -> float:
    """Výběrová šikmost m₃ / m₂^(3/2), kde m_k = Σ (xᵢ − x̄)^k / n (0 pro symetrické
    rozdělení, kladná pro rozdělení s dlouhým pravým chvostem)."""
    values = np.asarray(x, dtype=float)
    deviations = values - values.mean()
    m2 = float(np.mean(deviations**2))
    m3 = float(np.mean(deviations**3))
    return m3 / m2**1.5
