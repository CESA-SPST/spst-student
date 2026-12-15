"""Pravidla pro odlehlé hodnoty na normálním rozdělení (látka cvičení 2, README,
sekce 5.1 a 5.2): kolik hodnot pravidlo označí, i když odlehlé hodnoty v datech nejsou."""

from __future__ import annotations

from scipy import stats

RULES = ("sigma", "iqr")


def normal_outside_probability(rule: str, k: float) -> float:
    """Vrátí pravděpodobnost, že hodnota z normálního rozdělení N(μ; σ²) leží za mezemi
    pravidla, jsou-li meze spočítané z μ, σ a teoretických kvartilů (README, sekce 5.1
    a 5.2):

        sigma:  P(|X − μ| > k·σ) = 2·(1 − Φ(k)),
        iqr:    P(X > Q₃ + k·IQR) + P(X < Q₁ − k·IQR) = 2·(1 − Φ(z₀,₇₅·(1 + 2k))),

    kde Φ je distribuční funkce N(0; 1) (``stats.norm.cdf``) a z₀,₇₅ = Φ⁻¹(0,75)
    (``stats.norm.ppf``).

    Parametry:
        rule: "sigma", nebo "iqr".
        k: násobek, k > 0.
    """
    if rule not in RULES:
        raise ValueError(f"Pravidlo musí být jedno z {RULES}, zadáno {rule!r}.")
    if not k > 0:
        raise ValueError(f"Násobek k musí být kladný, zadáno {k!r}.")
    # assert  Ověřte, že pravděpodobnost s rostoucím k klesá
    raise NotImplementedError(
        "Úkol: Doplňte pravděpodobnost hodnoty za mezemi pravidla u normálního rozdělení "
        "(src/rules.py, funkce normal_outside_probability; README, sekce 5.2).")
