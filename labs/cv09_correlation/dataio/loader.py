"""Načtení dat (předvyplněné): veřejná data Palmer Penguins, měření z praxe a Anscombeho
kvarteto.

Veřejná data se načítají z nainstalovaného balíku ``palmerpenguins``, nikdy z internetu.
Měření je v souboru CSV ``data/own/…``; pokud ještě neexistuje, použije se syntetická
ukázka ``data/measurement_…_example.csv`` stejného tvaru a ``Pairs.notice`` to oznámí.
Anscombeho kvarteto (44 čísel) je přímo v tomto souboru (README, sekce Data).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

SPECIES = ("Adelie", "Chinstrap", "Gentoo", "all")
UNITS = {"bill_length_mm": "mm", "bill_depth_mm": "mm", "flipper_length_mm": "mm",
         "body_mass_g": "g"}
# měření: druh → (sloupec x, sloupec y, popisky x a y, jednotky x a y, název)
MEASUREMENTS = {
    "sprint": ("jump_cm", "sprint_s", ("skok z místa", "čas sprintu na 30 m"), ("cm", "s"),
               "Skok z místa a čas sprintu na 30 m"),
    "span": ("height_cm", "arm_span_cm", ("výška", "rozpětí paží"), ("cm", "cm"),
             "Výška a rozpětí paží"),
}
# Anscombeho kvarteto (Anscombe, 1973; README, sekce Data): čtyři dvojice (x, y) po 11
# bodech. Sady 1–3 mají stejné x; sada 4 má deset bodů s x = 8 a jeden s x = 19.
ANSCOMBE_X = (10.0, 8.0, 13.0, 9.0, 11.0, 14.0, 6.0, 4.0, 12.0, 7.0, 5.0)
ANSCOMBE = {
    "1": (ANSCOMBE_X,
          (8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68)),
    "2": (ANSCOMBE_X,
          (9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74)),
    "3": (ANSCOMBE_X,
          (7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73)),
    "4": ((8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 19.0, 8.0, 8.0, 8.0),
          (6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89)),
}


@dataclass(frozen=True)
class Pairs:
    """Dvojice hodnot (x, y) téhož objektu a jejich popis pro výpis a grafy."""

    x: np.ndarray
    y: np.ndarray
    names: tuple[str, str]          # popisky proměnných x a y
    units: tuple[str, str]          # jednotky x a y
    label: str                      # popis zdroje do výpisu
    notice: str | None = None       # upozornění (ukázková data, vynechané řádky)
    groups: np.ndarray | None = None    # skupina (druh tučňáka) každé dvojice
    control: np.ndarray | None = None   # třetí proměnná z (parciální korelace)
    control_name: str | None = None     # sloupec třetí proměnné


def load_public(dataset: str, species: str, x_variable: str, y_variable: str,
                control_variable: str) -> Pairs:
    """Vrátí dvojice (``x_variable``, ``y_variable``) z dat Palmer Penguins
    (``palmerpenguins.load_penguins``; Horst, Hill, Gorman, 2020) pro druh ``species``
    (``all`` = všechny tři druhy), druh každého tučňáka (``groups``) a třetí proměnnou
    ``control_variable`` (``control``). Řádky bez hodnoty některé z proměnných se
    vynechají a ``notice`` uvede jejich počet."""
    if dataset != "penguins":
        raise ValueError(f"data.dataset: podporovaná jsou jen data penguins, zadáno {dataset!r}.")
    if species not in SPECIES:
        raise ValueError(f"data.species: povolené hodnoty {SPECIES}, zadáno {species!r}.")
    columns = (x_variable, y_variable, control_variable)
    for column in columns:
        if column not in UNITS:
            raise ValueError(f"Data Palmer Penguins nemají číselný sloupec {column!r} "
                             f"(sloupce: {', '.join(UNITS)}).")
    from palmerpenguins import load_penguins

    frame = load_penguins()
    if species != "all":
        frame = frame[frame["species"] == species]
    complete = frame.dropna(subset=list(dict.fromkeys(columns)))
    dropped = len(frame) - len(complete)
    which = "všechny druhy" if species == "all" else f"druh {species}"
    notice = (f"Vynechané řádky bez hodnoty {', '.join(dict.fromkeys(columns))}: {dropped}."
              if dropped else None)
    return Pairs(complete[x_variable].to_numpy(dtype=float),
                 complete[y_variable].to_numpy(dtype=float),
                 (x_variable, y_variable), (UNITS[x_variable], UNITS[y_variable]),
                 f"Palmer Penguins, {which}", notice,
                 groups=complete["species"].astype(str).to_numpy(),
                 control=complete[control_variable].to_numpy(dtype=float),
                 control_name=control_variable)


def read_measurement(path: Path, columns: tuple[str, str]) -> tuple[np.ndarray, np.ndarray]:
    """Vrátí hodnoty dvou sloupců ``columns`` souboru CSV ``path`` (dvojice měření téže
    osoby).

    Vyvolá ``ValueError``, pokud sloupec chybí, hodnota není číslo nebo soubor obsahuje
    méně než tři osoby.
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
    if len(table) < 3:
        raise ValueError(f"Soubor {path.name} obsahuje {len(table)} osob; test korelace "
                         "vyžaduje aspoň tři.")
    return values[0], values[1]


def load_measurement(kind: str, own_file: Path, example_file: Path) -> Pairs:
    """Měření druhu ``kind`` (``sprint``, ``span``): ``own_file``, pokud existuje, jinak
    ``example_file`` s upozorněním v ``notice``. Chybějící ukázkový soubor vyvolá
    ``FileNotFoundError``."""
    column_x, column_y, names, units, title = MEASUREMENTS[kind]
    own_file, example_file = Path(own_file), Path(example_file)
    if own_file.is_file():
        x, y = read_measurement(own_file, (column_x, column_y))
        return Pairs(x, y, names, units, f"{title} ({own_file.name})")
    if not example_file.is_file():
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    notice = (f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
              f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    x, y = read_measurement(example_file, (column_x, column_y))
    return Pairs(x, y, names, units, f"{title} ({example_file.name}, syntetická ukázka)",
                 notice)


def load_anscombe() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Anscombeho kvarteto: sada (``"1"`` až ``"4"``) → pole x a y po 11 hodnotách."""
    return {name: (np.array(x), np.array(y)) for name, (x, y) in ANSCOMBE.items()}
