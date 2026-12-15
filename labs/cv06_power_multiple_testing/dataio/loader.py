"""Načtení počtů úspěchů ve skupině (předvyplněné).

Každý řádek souboru CSV je jedna osoba: ``measurement_id`` (pořadové číslo, žádné
jméno) a ``successes`` (počet úspěchů z ``measurement.trials`` pokusů: zásahy při
hodech na koš nebo na cíl, nebo líce při hodech mincí). Vlastní data jsou v souboru
``data/own/measurement.csv``; pokud ještě neexistuje, použije se syntetická ukázka
``data/measurement_example.csv`` stejného tvaru a ``Successes.notice`` to oznámí.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

COLUMN = "successes"


@dataclass(frozen=True)
class Successes:
    """Počty úspěchů osob ve skupině a jejich popis pro výpis a grafy."""

    counts: np.ndarray              # počet úspěchů každé osoby (celá čísla)
    trials: int                     # počet pokusů na osobu
    label: str                      # popis zdroje do výpisu
    notice: str | None = None       # upozornění (ukázková data)


def read_successes(path: Path, trials: int) -> np.ndarray:
    """Vrátí počty úspěchů ze sloupce ``successes`` souboru CSV ``path``.

    Vyvolá ``ValueError``, pokud sloupec chybí, soubor nemá žádný řádek nebo hodnota
    není celé číslo od 0 do ``trials``.
    """
    path = Path(path)
    table = pd.read_csv(path)
    if COLUMN not in table.columns:
        raise ValueError(f"Soubor {path.name} nemá sloupec {COLUMN!r} "
                         f"(sloupce: {', '.join(map(str, table.columns))}).")
    if len(table) < 1:
        raise ValueError(f"Soubor {path.name} neobsahuje žádný řádek; vyplňte počty "
                         "úspěchů (README, sekce Měření).")
    numbers = pd.to_numeric(table[COLUMN], errors="coerce").to_numpy(dtype=float)
    bad = ~(np.isfinite(numbers) & (numbers == np.round(numbers)) & (numbers >= 0)
            & (numbers <= trials))
    if np.any(bad):
        rows = [int(i) + 2 for i in np.flatnonzero(bad)]
        raise ValueError(f"Soubor {path.name}: sloupec {COLUMN!r} musí obsahovat celá čísla "
                         f"od 0 do {trials}; chyba na řádcích {rows}.")
    return numbers.astype(int)


def load_measurement(own_file: Path, example_file: Path, trials: int) -> Successes:
    """Počty úspěchů ze souboru ``own_file``, pokud existuje, jinak z ``example_file``
    s upozorněním v ``notice``. Chybějící ukázkový soubor vyvolá ``FileNotFoundError``."""
    own_file, example_file = Path(own_file), Path(example_file)
    if own_file.is_file():
        counts = read_successes(own_file, trials)
        return Successes(counts, trials, f"Počty úspěchů z {trials} pokusů ({own_file.name})")
    if not example_file.is_file():
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    notice = (f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
              f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    counts = read_successes(example_file, trials)
    return Successes(counts, trials, f"Počty úspěchů z {trials} pokusů "
                     f"({example_file.name}, syntetická ukázka)", notice)
