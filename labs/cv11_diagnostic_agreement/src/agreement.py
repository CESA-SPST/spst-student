"""Proporcionální chyba v Blandově–Altmanově grafu (látka cvičení 11, README, sekce 5.6).

Proporcionální chyba znamená, že rozdíl metod d = A − B závisí na velikosti měřené
veličiny. Posuzuje se přímkou rozdílů d_i proti průměrům m_i = (a_i + b_i)/2 obou metod:
směrnice blízká nule chybu nenaznačuje. Přímku a test nulové směrnice počítá hotová
funkce ``scipy.stats.linregress`` (regrese je látkou cvičení 10).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats

from spst_lib.core import as_pair


@dataclass(frozen=True)
class ProportionalBias:
    """Přímka d = intercept + slope · m rozdílů proti průměrům a test nulové směrnice."""

    slope: float                # směrnice: změna rozdílu na jednotku průměru
    intercept: float            # absolutní člen
    pvalue: float               # p-hodnota testu H0: směrnice = 0 (oboustranně)


def proportional_bias(a: np.ndarray, b: np.ndarray) -> ProportionalBias:
    """Vrátí přímku rozdílů d_i = a_i − b_i proti průměrům m_i = (a_i + b_i)/2
    a p-hodnotu testu nulové směrnice (README, sekce 5.6).

    Postup: spočítejte průměry m a rozdíly d a zavolejte
    ``stats.linregress(m, d)``; výsledek má atributy ``slope``, ``intercept``
    a ``pvalue``.

    Parametry:
        a: měření metodou A, aspoň 3 hodnoty a ne všechny průměry stejné.
        b: měření metodou B na týchž objektech, stejný rozsah.
    """
    first, second = as_pair(a, b, 3)
    if np.ptp(first + second) == 0:
        raise ValueError("Průměry obou metod jsou všechny stejné; přímku nelze proložit.")
    # assert  Ověřte, že posunutí všech hodnot b o konstantu nezmění směrnici
    raise NotImplementedError(
        "Úkol: Doplňte přímku rozdílů proti průměrům "
        "(src/agreement.py, funkce proportional_bias; README, sekce 5.6).")
