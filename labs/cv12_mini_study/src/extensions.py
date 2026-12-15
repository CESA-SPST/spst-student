"""Rozšiřující úkoly cvičení 12 (nepovinné; README, sekce Rozšiřující úkoly).

Síla zvoleného testu simulací (cvičení 6 a 7) a percentilový bootstrapový interval
spolehlivosti pro odhad pořadového testu (cvičení 3). Pipeline tyto funkce nevolá;
ověřují je testy třídy ``TestExtensions`` (dokud nejsou doplněné, skončí ``xfailed``).
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from spst_lib.core import ConfidenceInterval, as_sample, check_probability


def simulated_power(rng: np.random.Generator, pvalue: Callable[[np.ndarray, np.ndarray], float],
                    design: str, effect: float, sizes: tuple[int, ...], alpha: float = 0.05,
                    repetitions: int = 2000) -> float:
    """Vrátí sílu testu odhadnutou simulací: podíl opakování, ve kterých p-hodnota
    nepřekročí ``alpha`` (README, sekce Rozšiřující úkoly).

    V každém opakování se vygenerují data s plánovaným standardizovaným účinkem
    ``effect`` z normálního rozdělení se směrodatnou odchylkou 1:

        paired:       rozdíly d ~ N(effect; 1) rozsahu n = sizes[0];
                      x = d, y = nulový vektor délky n;
        independent:  x ~ N(effect; 1) rozsahu n1, y ~ N(0; 1) rozsahu n2,
                      (n1, n2) = sizes; nejdřív x, potom y.

    a spočítá se ``pvalue(x, y)``. Data jednoho opakování se generují voláním
    ``rng.normal`` v uvedeném pořadí.

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)``.
        pvalue: funkce dvou výběrů vracející p-hodnotu testu (např. p-hodnota
            ``spst_lib.twosample.ttest_rel``).
        design: paired | independent.
        effect: plánovaný standardizovaný účinek (u párového designu d_z).
        sizes: (n,) pro paired, (n1, n2) pro independent.
        alpha: hladina významnosti.
        repetitions: počet opakování simulace R ≥ 1.
    """
    check_probability(alpha, "Hladina")
    if design not in ("paired", "independent"):
        raise ValueError(f"Design musí být paired nebo independent, zadáno {design!r}.")
    if len(sizes) != (1 if design == "paired" else 2) or min(sizes) < 2:
        raise ValueError(f"Rozsahy {sizes!r} neodpovídají designu {design!r} (každý ≥ 2).")
    if repetitions < 1:
        raise ValueError(f"Počet opakování musí být aspoň 1, zadáno {repetitions}.")
    # assert  Ověřte, že při effect = 0 vyjde podíl blízký hladině alpha
    # assert  Ověřte, že výsledek leží v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte odhad síly testu simulací "
        "(src/extensions.py, funkce simulated_power; README, sekce Rozšiřující úkoly).")


def bootstrap_median_ci(rng: np.random.Generator, x: np.ndarray, y: np.ndarray, design: str,
                        confidence_level: float = 0.95,
                        n_resamples: int = 9999) -> ConfidenceInterval:
    """Vrátí oboustranný percentilový bootstrapový interval spolehlivosti pro odhad
    pořadového testu (README, sekce Rozšiřující úkoly):

        paired:       medián rozdílů d = x − y; výběry s vracením z rozdílů
                      (indexy z jedné matice tvaru (n_resamples, n) z ``rng.integers``);
        independent:  rozdíl mediánů med(x) − med(y); výběry s vracením z každé skupiny
                      zvlášť (nejdřív matice indexů pro x tvaru (n_resamples, n1),
                      potom pro y tvaru (n_resamples, n2)).

    Meze jsou kvantily α/2 a 1 − α/2 bootstrapových hodnot (``numpy.quantile``, lineární
    interpolace), α = 1 − confidence_level. Stejný postup má
    ``scipy.stats.bootstrap(..., method="percentile")``.

    Parametry:
        rng: generátor ``numpy.random.default_rng(seed)``.
        x, y: hodnoty podmínky 1 a 2 (paired: stejné délky, i-tý prvek je týž subjekt).
        design: paired | independent.
        confidence_level: spolehlivost 1 − α.
        n_resamples: počet bootstrapových výběrů B ≥ 1.
    """
    check_probability(confidence_level, "Spolehlivost")
    first, second = as_sample(x, 2), as_sample(y, 2)
    if design not in ("paired", "independent"):
        raise ValueError(f"Design musí být paired nebo independent, zadáno {design!r}.")
    if design == "paired" and first.size != second.size:
        raise ValueError("Párová data musí mít stejný počet hodnot x a y.")
    if n_resamples < 1:
        raise ValueError(f"Počet bootstrapových výběrů musí být aspoň 1, zadáno {n_resamples}.")
    # assert  Ověřte, že dolní mez není větší než horní
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte bootstrapový interval pro odhad pořadového testu "
        "(src/extensions.py, funkce bootstrap_median_ci; README, sekce Rozšiřující úkoly).")
