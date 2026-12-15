"""Plán studie: potřebný rozsah výběru a síla testu pro plánovaný účinek (síla testu
ze cvičení 6 použitá v plánu mini-studie).

Funkce dostávají knihovnu jako argument ``lib`` (vstupní skript předá balík
``spst_lib``) a volají ``lib.power.z_sample_size`` a ``lib.power.z_power``.
"""

from __future__ import annotations

import math

DESIGNS = ("paired", "independent")


def _check_design(design: str) -> None:
    if design not in DESIGNS:
        raise ValueError(f"Design musí být jeden z {DESIGNS}, zadáno {design!r}.")


def required_sample_size(lib, design: str, effect: float, power: float,
                         alpha: float, alternative: str) -> int:
    """Vrátí potřebný počet párů (``paired``), nebo počet jednotek v každé ze dvou stejně
    velkých skupin (``independent``), aby test na hladině ``alpha`` odhalil plánovaný
    účinek se silou ``power`` (README, sekce 5.2).

    1. Poměr rozsahů ``ratio`` je 0 pro párový design (párový test je jednovýběrový test
       rozdílů) a 1 pro dvě stejně velké nezávislé skupiny.
    2. ``effect`` je velikost plánovaného účinku |d|. Knihovně předejte účinek se
       znaménkem podle alternativy: pro ``less`` záporný (−|d|), jinak kladný.
    3. ``lib.power.z_sample_size(účinek, power, alpha, ratio, alternative)`` vrátí
       reálné číslo; potřebný rozsah je nejbližší vyšší celé číslo.

    Parametry:
        lib: knihovna spst_lib (používá ``lib.power.z_sample_size``).
        design: paired | independent.
        effect: plánovaný standardizovaný účinek d > 0 (u párového designu d_z).
        power: požadovaná síla, alpha < power < 1.
        alpha: hladina významnosti.
        alternative: two-sided | less | greater (podmínka 1 proti podmínce 2).
    """
    _check_design(design)
    if not effect > 0:
        raise ValueError(f"Plánovaný účinek musí být kladný, zadáno {effect!r}.")
    # assert  Ověřte, že výsledek je celé číslo aspoň 2
    # assert  Ověřte, že pro větší effect nevyjde větší rozsah
    raise NotImplementedError(
        "Úkol: Doplňte potřebný rozsah výběru podle plánu studie "
        "(src/plan.py, funkce required_sample_size; README, sekce 5.2).")


def planned_power(lib, design: str, effect: float, sizes: tuple[int, ...],
                  alpha: float, alternative: str) -> float:
    """Vrátí sílu testu pro plánovaný účinek při skutečném rozsahu dat (README,
    sekce 5.2). Nejde o „pozorovanou sílu“ z naměřeného účinku: účinek je plánovaný.

    - Párový design (``sizes = (n,)``, počet párů):
      ``lib.power.z_power(účinek, n, alpha, 0, alternative)``.
    - Nezávislé skupiny (``sizes = (n1, n2)``):
      ``lib.power.z_power(účinek, n1, alpha, n2/n1, alternative)``.

    Účinek má znaménko podle alternativy jako v ``required_sample_size``.

    Parametry:
        lib: knihovna spst_lib (používá ``lib.power.z_power``).
        design: paired | independent.
        effect: plánovaný standardizovaný účinek d > 0.
        sizes: (počet párů,) nebo (n1, n2).
        alpha: hladina významnosti.
        alternative: two-sided | less | greater.
    """
    _check_design(design)
    if len(sizes) != (1 if design == "paired" else 2):
        raise ValueError(f"Rozsahy {sizes!r} neodpovídají designu {design!r}.")
    # assert  Ověřte, že síla leží v intervalu (alpha, 1)
    raise NotImplementedError(
        "Úkol: Doplňte sílu testu pro plánovaný účinek při skutečném rozsahu "
        "(src/plan.py, funkce planned_power; README, sekce 5.2).")
