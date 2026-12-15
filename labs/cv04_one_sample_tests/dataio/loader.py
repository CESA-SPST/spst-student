"""Načtení dat (předvyplněné): veřejná data Diabetes ze scikit-learn a měření z tabule.

Veřejná data se načítají z nainstalovaného balíku, nikdy z internetu. Měření z tabule je
v souboru CSV ``data/own/…``; pokud ještě neexistuje, použije se syntetická ukázka
``data/measurement_…_example.csv`` stejného tvaru a ``Sample.notice`` to oznámí.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

UNITS = {"age": "let", "bmi": "kg/m²", "bp": "mm Hg"}
# měření z tabule: druh → (sloupec CSV, jednotka, název do výpisu); README, sekce Měření
MEASUREMENTS = {"jump": ("jump_cm", "cm", "Skok z místa"),
                "throw": ("distance_cm", "cm", "Hod na terč")}


@dataclass(frozen=True)
class Sample:
    """Jeden výběr a jeho popis pro výpis."""

    values: np.ndarray
    label: str                      # popis zdroje do výpisu
    unit: str
    notice: str | None = None       # upozornění, např. použití ukázkových dat


def load_public(dataset: str, variable: str) -> Sample:
    """Vrátí sloupec ``variable`` dat Diabetes (``sklearn.datasets.load_diabetes``
    v původních jednotkách, ``scaled=False``; Efron et al., 2004). Data jsou součástí
    balíku scikit-learn."""
    if dataset != "diabetes":
        raise ValueError(f"data.dataset: podporovaná jsou jen data diabetes, zadáno {dataset!r}.")
    from sklearn.datasets import load_diabetes

    frame = load_diabetes(scaled=False, as_frame=True).frame
    if variable not in frame.columns:
        raise ValueError(f"Data Diabetes nemají sloupec {variable!r} "
                         f"(sloupce: {', '.join(map(str, frame.columns))}).")
    values = frame[variable].to_numpy(dtype=float)
    return Sample(values, f"Diabetes (scikit-learn), sloupec {variable}",
                  UNITS.get(variable, ""))


def read_measurement(path: Path, column: str) -> np.ndarray:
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
        raise ValueError(f"Soubor {path.name} obsahuje {len(values)} hodnot; test "
                         "vyžaduje aspoň dvě.")
    return values.to_numpy(dtype=float)


def load_measurement(kind: str, own_file: Path, example_file: Path) -> Sample:
    """Měření z tabule druhu ``kind`` (``jump``, ``throw``): ``own_file``, pokud
    existuje, jinak ``example_file`` s upozorněním v ``Sample.notice``. Chybějící
    ukázkový soubor vyvolá ``FileNotFoundError``."""
    column, unit, title = MEASUREMENTS[kind]
    own_file, example_file = Path(own_file), Path(example_file)
    if own_file.is_file():
        return Sample(read_measurement(own_file, column), f"{title} ({own_file.name})", unit)
    if not example_file.is_file():
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    notice = (f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
              f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    return Sample(read_measurement(example_file, column),
                  f"{title} ({example_file.name}, syntetická ukázka)", unit, notice)
