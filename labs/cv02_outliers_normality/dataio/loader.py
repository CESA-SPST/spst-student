"""Načtení dat (předvyplněné): veřejná data Wisconsin Breast Cancer ze scikit-learn
a měření z tabule.

Veřejná data se načítají z nainstalovaného balíku, nikdy z internetu. Měření z tabule je
v souboru CSV ``data/own/…``; pokud ještě neexistuje, použije se syntetická ukázka
``data/measurement_…_example.csv`` stejného tvaru a ``Sample.notice`` to oznámí.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

# měření z tabule: druh → (sloupec CSV, jednotka, název do výpisu, smí chybět hodnota);
# README, sekce Měření
MEASUREMENTS = {"sprint": ("time_s", "s", "Sprint na 30 m", False),
                "ruler": ("drop_cm", "cm", "Padající pravítko", True)}


@dataclass(frozen=True)
class Sample:
    """Jeden výběr a jeho popis pro výpis."""

    values: np.ndarray
    label: str                      # popis zdroje do výpisu
    unit: str
    notice: str | None = None       # upozornění, např. použití ukázkových dat


def load_public(dataset: str, variable: str) -> Sample:
    """Vrátí sloupec ``variable`` dat Wisconsin Breast Cancer
    (``sklearn.datasets.load_breast_cancer``; 569 vzorků, 30 charakteristik buněčných
    jader). Data jsou součástí balíku scikit-learn; jejich popis jednotky neuvádí."""
    if dataset != "breast_cancer":
        raise ValueError(f"data.dataset: podporovaná jsou jen data breast_cancer, "
                         f"zadáno {dataset!r}.")
    from sklearn.datasets import load_breast_cancer

    frame = load_breast_cancer(as_frame=True).frame
    if variable not in frame.columns or variable == "target":
        raise ValueError(f"Data Breast Cancer nemají sloupec {variable!r}.")
    values = frame[variable].to_numpy(dtype=float)
    return Sample(values, f"Wisconsin Breast Cancer (scikit-learn), sloupec {variable}", "")


def read_measurement(path: Path, column: str, allow_missing: bool = False) -> np.ndarray:
    """Vrátí hodnoty sloupce ``column`` souboru CSV ``path``.

    Prázdná hodnota je při ``allow_missing=True`` chybějící měření (např. nechycené
    pravítko) a vynechá se; jinak, stejně jako nečíselná hodnota, vyvolá ``ValueError``
    s čísly řádků. ``ValueError`` vyvolá i chybějící sloupec a méně než tři hodnoty.
    """
    path = Path(path)
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    if column not in table.columns:
        raise ValueError(f"Soubor {path.name} nemá sloupec {column!r} "
                         f"(sloupce: {', '.join(map(str, table.columns))}).")
    text = table[column].str.strip()
    empty = (text == "").to_numpy()
    values = pd.to_numeric(text.where(~empty, None), errors="coerce").to_numpy(dtype=float)
    invalid = np.isnan(values) & (~empty if allow_missing else np.ones_like(empty))
    if invalid.any():
        rows = [int(i) + 2 for i in np.flatnonzero(invalid)]
        what = "nečíselnou" if allow_missing else "prázdnou nebo nečíselnou"
        raise ValueError(f"Soubor {path.name}: sloupec {column!r} obsahuje {what} hodnotu "
                         f"na řádcích {rows}.")
    values = values[~np.isnan(values)]
    if values.size < 3:
        raise ValueError(f"Soubor {path.name} obsahuje {values.size} hodnot; výpočty "
                         "vyžadují aspoň tři.")
    return values


def load_measurement(kind: str, own_file: Path, example_file: Path) -> Sample:
    """Měření z tabule druhu ``kind`` (``sprint``, ``ruler``): ``own_file``, pokud
    existuje, jinak ``example_file`` s upozorněním v ``Sample.notice``. U pravítka se
    prázdné hodnoty (nechycené pokusy) vynechají a ``notice`` uvede jejich počet.
    Chybějící ukázkový soubor vyvolá ``FileNotFoundError``."""
    column, unit, title, allow_missing = MEASUREMENTS[kind]
    own_file, example_file = Path(own_file), Path(example_file)
    notices = []
    if own_file.is_file():
        path, label = own_file, f"{title} ({own_file.name})"
    elif example_file.is_file():
        path, label = example_file, f"{title} ({example_file.name}, syntetická ukázka)"
        notices.append(f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
                       f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    else:
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    values = read_measurement(path, column, allow_missing)
    rows = len(pd.read_csv(path, dtype=str, keep_default_na=False))
    if rows > values.size:
        notices.append(f"Upozornění: {rows - values.size} z {rows} pokusů bez hodnoty "
                       "(nechycené pravítko) se vynechává (README, sekce Měření).")
    return Sample(values, label, unit, " ".join(notices) or None)
