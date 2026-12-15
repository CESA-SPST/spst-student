"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Dvojice hodnot jsou ``dataio.Pairs``, výsledky analýz přepravky balíku ``src``, výsledky
vzorců ``spst_lib.core``. Zde jsou data, která fáze 1 předává dalším fázím.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from dataio import Pairs


@dataclass(frozen=True)
class LabData:
    """Data z fáze 1; ``None`` u zdroje, který se nepodařilo načíst."""

    main: Pairs | None              # jednoduchá regrese (fáze 2 až 4): podle data.source
    diabetes: pd.DataFrame | None   # data Diabetes (fáze 5)
    longley: pd.DataFrame | None    # data Longley (fáze 6)
    pendulum: Pairs | None          # kyvadlo (fáze 7): vlastní měření, nebo ukázka
