"""Neparametrické metody: pořadí se shodami (spst-lib, modul cvičení 7).

Modul vzniká ve cvičení 7 (neparametrické testy). Cvičení 9 z něj volá jen funkci
``rankdata`` (Spearmanův koeficient v ``spst_lib/correlation.py``). Zkopírujte do tohoto
souboru jen svou funkci ``rankdata`` ze souboru ``spst_lib/nonparametric.py`` cvičení 7;
ostatní funkce modulu cvičení 9 nevolá, proto v souboru nejsou (README, sekce
*Předpoklad: knihovna spst-lib*).
"""

from __future__ import annotations

import numpy as np

from .core import as_sample


def rankdata(x: np.ndarray) -> np.ndarray:
    """Vrátí pořadí hodnot výběru 1, 2, …, n (nejmenší hodnota má pořadí 1), shodně
    s ``scipy.stats.rankdata(x)`` (README cvičení 9, sekce 5.3).

    Shodné hodnoty dostanou průměrné pořadí: hodnoty 3, 5, 5, 8 mají pořadí 1; 2,5; 2,5; 4
    (dvě pětky obsadily pořadí 2 a 3).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
    """
    sample = as_sample(x, 1)
    # assert  Ověřte, že součet pořadí je n(n + 1)/2
    raise NotImplementedError(
        "Úkol: Zkopírujte do spst_lib/nonparametric.py svou funkci rankdata ze cvičení 7 "
        "(README, sekce Předpoklad: knihovna spst-lib).")
