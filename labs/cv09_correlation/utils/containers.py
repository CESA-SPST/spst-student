"""Přepravky výsledků pipeline, které nevytváří žádná nižší vrstva (předvyplněné).

Dvojice hodnot jsou ``dataio.Pairs``, výsledky analýz ``src.CorrelationReport``,
``src.PartialReport``, ``src.QuartetRow`` a ``src.RetestSummary``, výsledky vzorců
``spst_lib.core``. Zde jsou data, která fáze 1 předává dalším fázím.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from dataio import Pairs


@dataclass(frozen=True)
class LabData:
    """Data z fáze 1; ``None`` u zdroje, který se nepodařilo načíst."""

    main: Pairs | None              # korelační analýza (fáze 2): podle data.source
    public: Pairs | None            # Palmer Penguins se skupinami a proměnnou z (fáze 3 a 4)
    quartet: dict[str, tuple[np.ndarray, np.ndarray]]   # Anscombeho kvarteto (fáze 5)
