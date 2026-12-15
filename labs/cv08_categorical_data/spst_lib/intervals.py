"""Interval spolehlivosti pro podíl (spst-lib, modul cvičení 3).

Modul vzniká ve cvičení 3. Cvičení 8 z něj volá jen funkci ``proportion_ci`` (podíl
zásahů dominantní a nedominantní rukou, podíl jedné kategorie), proto ji modul jako
jedinou nese. Zkopírujte sem svou funkci ``proportion_ci`` ze cvičení 3 (nebo
z kteréhokoli pozdějšího cvičení, kde ji máte hotovou), ne celý soubor: ostatní funkce
modulu potřebují modul ``describe``, který cvičení 8 nemá. README, sekce *Předpoklad:
knihovna spst-lib*.

Směr ``alternative`` odpovídá směru alternativy testu: ``two-sided`` dává oboustranný
interval, ``greater`` dolní mez (horní je ``1``), ``less`` horní mez (dolní je ``0``).
"""

from __future__ import annotations

import math
import numbers

from scipy import stats

from .core import ConfidenceInterval, check_alternative, check_probability

METHODS = ("normal", "wilson")


def proportion_ci(count: int, nobs: int, confidence_level: float = 0.95,
                  method: str = "normal",
                  alternative: str = "two-sided") -> ConfidenceInterval:
    """Vrátí interval spolehlivosti pro podíl (pravděpodobnost) p z ``count`` úspěchů
    v ``nobs`` pokusech (README, sekce 5.6).

    S výběrovým podílem p̂ = count/nobs, n = nobs a kvantilem z normovaného normálního
    rozdělení (``stats.norm.ppf``), z = z_{1−α/2} oboustranně a z = z_{1−α} jednostranně:

        normal (Waldův):  střed p̂,  polovina šířky z·√(p̂(1 − p̂)/n)
        wilson:           střed (p̂ + z²/(2n)) / (1 + z²/n),
                          polovina šířky z/(1 + z²/n) · √(p̂(1 − p̂)/n + z²/(4n²))

    Meze střed ± polovina šířky se oříznou na interval [0, 1] (jako
    ``statsmodels.stats.proportion.proportion_confint``). Jednostranný interval:
    ``greater`` → (dolní mez; 1), ``less`` → (0; horní mez).

    Parametry:
        count: počet úspěchů, celé číslo 0 ≤ count ≤ nobs.
        nobs: počet pokusů, celé číslo nobs ≥ 1.
        confidence_level: spolehlivost 1 − α, 0 < confidence_level < 1.
        method: normal (Waldův interval) | wilson.
        alternative: two-sided | less | greater.
    """
    check_probability(confidence_level, "Spolehlivost")
    check_alternative(alternative)
    if method not in METHODS:
        raise ValueError(f"Metoda musí být jedna z {METHODS}, zadáno {method!r}.")
    if not (isinstance(count, numbers.Integral) and isinstance(nobs, numbers.Integral)
            and nobs >= 1 and 0 <= count <= nobs):
        raise ValueError(f"Počet úspěchů a pokusů musí být celá čísla, 0 ≤ count ≤ nobs "
                         f"a nobs ≥ 1; zadáno count = {count!r}, nobs = {nobs!r}.")
    # assert  Ověřte, že meze leží v intervalu [0, 1]
    # assert  Ověřte, že interval obsahuje výběrový podíl count/nobs
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/intervals.py svou funkci proportion_ci ze "
        "cvičení 3 (README, sekce Předpoklad: knihovna spst-lib).")
