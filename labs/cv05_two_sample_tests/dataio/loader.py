"""Načtení dat (předvyplněné): veřejná data Palmer Penguins a párové měření z praxe.

Veřejná data se načítají z nainstalovaného balíku ``palmerpenguins``, nikdy z internetu.
Párové měření je v souboru CSV ``data/own/…``; pokud ještě neexistuje, použije se
syntetická ukázka ``data/measurement_…_example.csv`` stejného tvaru a ``TwoSamples.notice``
to oznámí.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

SPECIES = ("Adelie", "Chinstrap", "Gentoo", "all")
UNITS = {"bill_length_mm": "mm", "bill_depth_mm": "mm", "flipper_length_mm": "mm",
         "body_mass_g": "g"}
# párové měření: druh → (sloupec x, sloupec y, jednotka, název, popisky x a y);
# rozdíl se počítá x − y (README, sekce Měření)
MEASUREMENTS = {
    "jump": ("jump_swing_cm", "jump_no_swing_cm", "cm",
             "Skok z místa se švihem paží a bez něj", ("se švihem", "bez švihu")),
    "pulse": ("pulse_after_bpm", "pulse_rest_bpm", "tepů/min",
              "Tep po 20 dřepech a vsedě", ("po dřepech", "vsedě")),
}


@dataclass(frozen=True)
class TwoSamples:
    """Dva výběry (nezávislé, nebo párové) a jejich popis pro výpis a grafy."""

    x: np.ndarray
    y: np.ndarray
    names: tuple[str, str]          # popisky výběrů x a y
    label: str                      # popis zdroje do výpisu
    unit: str
    notice: str | None = None       # upozornění (ukázková data, vynechané řádky)


def load_public(dataset: str, species: str, variable: str) -> TwoSamples:
    """Vrátí proměnnou ``variable`` samců (x) a samic (y) z dat Palmer Penguins
    (``palmerpenguins.load_penguins``; Horst, Hill, Gorman, 2020) pro druh ``species``
    (``all`` = všechny tři druhy). Řádky bez pohlaví nebo bez hodnoty proměnné se
    vynechají a ``notice`` uvede jejich počet."""
    if dataset != "penguins":
        raise ValueError(f"data.dataset: podporovaná jsou jen data penguins, zadáno {dataset!r}.")
    if species not in SPECIES:
        raise ValueError(f"data.species: povolené hodnoty {SPECIES}, zadáno {species!r}.")
    from palmerpenguins import load_penguins

    frame = load_penguins()
    if variable not in UNITS:
        raise ValueError(f"Data Palmer Penguins nemají číselný sloupec {variable!r} "
                         f"(sloupce: {', '.join(UNITS)}).")
    if species != "all":
        frame = frame[frame["species"] == species]
    complete = frame.dropna(subset=["sex", variable])
    dropped = len(frame) - len(complete)
    x = complete.loc[complete["sex"] == "male", variable].to_numpy(dtype=float)
    y = complete.loc[complete["sex"] == "female", variable].to_numpy(dtype=float)
    which = "všechny druhy" if species == "all" else f"druh {species}"
    notice = (f"Vynecháno {dropped} řádků bez pohlaví nebo bez hodnoty {variable}."
              if dropped else None)
    return TwoSamples(x, y, ("samci", "samice"),
                      f"Palmer Penguins, {which}, sloupec {variable}", UNITS[variable],
                      notice)


def read_measurement(path: Path, columns: tuple[str, str]) -> tuple[np.ndarray, np.ndarray]:
    """Vrátí hodnoty dvou sloupců ``columns`` souboru CSV ``path`` (párová měření).

    Vyvolá ``ValueError``, pokud sloupec chybí, hodnota není číslo nebo soubor obsahuje
    méně než dva páry.
    """
    path = Path(path)
    table = pd.read_csv(path)
    values = []
    for column in columns:
        if column not in table.columns:
            raise ValueError(f"Soubor {path.name} nemá sloupec {column!r} "
                             f"(sloupce: {', '.join(map(str, table.columns))}).")
        numbers = pd.to_numeric(table[column], errors="coerce")
        if numbers.isna().any():
            rows = [int(i) + 2 for i in np.flatnonzero(numbers.isna().to_numpy())]
            raise ValueError(f"Soubor {path.name}: sloupec {column!r} obsahuje prázdnou "
                             f"nebo nečíselnou hodnotu na řádcích {rows}.")
        values.append(numbers.to_numpy(dtype=float))
    if len(table) < 2:
        raise ValueError(f"Soubor {path.name} obsahuje {len(table)} párů; párový test "
                         "vyžaduje aspoň dva.")
    return values[0], values[1]


def load_measurement(kind: str, own_file: Path, example_file: Path) -> TwoSamples:
    """Párové měření druhu ``kind`` (``jump``, ``pulse``): ``own_file``, pokud
    existuje, jinak ``example_file`` s upozorněním v ``notice``. Chybějící ukázkový
    soubor vyvolá ``FileNotFoundError``."""
    column_x, column_y, unit, title, names = MEASUREMENTS[kind]
    own_file, example_file = Path(own_file), Path(example_file)
    if own_file.is_file():
        x, y = read_measurement(own_file, (column_x, column_y))
        return TwoSamples(x, y, names, f"{title} ({own_file.name})", unit)
    if not example_file.is_file():
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    notice = (f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
              f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    x, y = read_measurement(example_file, (column_x, column_y))
    return TwoSamples(x, y, names, f"{title} ({example_file.name}, syntetická ukázka)",
                      unit, notice)
