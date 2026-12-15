"""Načtení dat (předvyplněné): měření času z tabule, nebo syntetický výběr.

Měření z tabule je v souboru CSV ``data/own/measurement.csv``; pokud ještě neexistuje,
použije se syntetická ukázka ``data/measurement_example.csv`` stejného tvaru
a ``Sample.notice`` to oznámí. Syntetický výběr ze známého rozdělení vytváří vstupní
skript generátorem se seedem z ``config.yaml``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

COLUMN = "time_s"                   # sloupec šablony measurement_template.csv (README, Měření)
UNIT = "s"


@dataclass(frozen=True)
class Sample:
    """Jeden výběr a jeho popis pro výpis."""

    values: np.ndarray
    label: str                      # popis zdroje do výpisu
    unit: str
    notice: str | None = None       # upozornění, např. použití ukázkových dat


def synthetic_sample(values: np.ndarray, distribution: str, mean: float, sd: float) -> Sample:
    """Syntetický výběr (hodnoty vygeneroval vstupní skript) s popisem rozdělení."""
    label = (f"syntetický výběr z rozdělení {distribution} se střední hodnotou "
             f"{mean:g} {UNIT} a sigma {sd:g} {UNIT}")
    return Sample(np.asarray(values, dtype=float), label, UNIT)


def read_measurement(path: Path, column: str = COLUMN) -> np.ndarray:
    """Vrátí hodnoty sloupce ``column`` souboru CSV ``path``.

    Vyvolá ``ValueError``, pokud sloupec chybí, hodnota není číslo nebo soubor obsahuje
    méně než dvě hodnoty.
    """
    path = Path(path)
    table = pd.read_csv(path)
    if column not in table.columns:
        raise ValueError(f"Soubor {path.name} nemá sloupec {column!r} "
                         f"(sloupce: {', '.join(map(str, table.columns))}).")
    values = pd.to_numeric(table[column], errors="coerce")
    if values.isna().any():
        rows = [int(i) + 2 for i in np.flatnonzero(values.isna().to_numpy())]
        raise ValueError(f"Soubor {path.name}: sloupec {column!r} obsahuje prázdnou nebo "
                         f"nečíselnou hodnotu na řádcích {rows}.")
    if len(values) < 2:
        raise ValueError(f"Soubor {path.name} obsahuje {len(values)} hodnot; interval "
                         "spolehlivosti vyžaduje aspoň dvě.")
    return values.to_numpy(dtype=float)


def load_measurement(own_file: Path, example_file: Path) -> Sample:
    """Měření času z tabule: ``own_file``, pokud existuje, jinak ``example_file``
    s upozorněním v ``Sample.notice``. Chybějící ukázkový soubor vyvolá
    ``FileNotFoundError``."""
    own_file, example_file = Path(own_file), Path(example_file)
    if own_file.is_file():
        return Sample(read_measurement(own_file), f"Měření času ({own_file.name})", UNIT)
    if not example_file.is_file():
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    notice = (f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
              f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    return Sample(read_measurement(example_file),
                  f"Měření času ({example_file.name}, syntetická ukázka)", UNIT, notice)
