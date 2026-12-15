"""Načtení dat (předvyplněné): Palmer Penguins a China smoking z nainstalovaných balíků,
měření zásahů dominantní a nedominantní rukou a dominantní ruky a oka.

Měření jsou v souborech CSV ``data/own/measurement_throw.csv``
a ``data/own/measurement_laterality.csv``; pokud soubor ještě neexistuje, použije se
syntetická ukázka ``data/measurement_<druh>_example.csv`` stejného tvaru a pole
``notice`` to oznámí. Kategorie se v tabulkách řadí abecedně (Palmer Penguins), u měření
pevně: nejdřív ``P`` (pravá), pak ``L`` (levá).

Soubor hodů může mít nepovinné sloupce vzdálenosti hrotu od středu terče v cm
(``DISTANCE_COLUMNS``). Prázdný zásah se pak odvodí ze vzdálenosti (zásah je vzdálenost
nejvýše ``throw.hit_radius_cm``); je-li vyplněný zásah i vzdálenost, musí si odpovídat.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

THROW_COLUMNS = ("dominant_hit", "nondominant_hit")     # measurement_throw_template.csv
DISTANCE_COLUMNS = ("dominant_distance_cm", "nondominant_distance_cm")   # nepovinné
LATERALITY_COLUMNS = ("hand", "eye")                    # measurement_laterality_template.csv
SIDES = ("P", "L")                                      # pravá, levá (pořadí řádků a sloupců)


@dataclass(frozen=True)
class ContingencyData:
    """Kontingenční tabulka četností s popisem pro výpis."""

    table: np.ndarray               # četnosti r × c (řádky = row_name, sloupce = column_name)
    row_name: str
    column_name: str
    row_labels: tuple[str, ...]
    column_labels: tuple[str, ...]
    label: str                      # popis zdroje do výpisu
    notice: str | None = None       # upozornění, např. použití ukázkových dat


@dataclass(frozen=True)
class PairedData:
    """Párové binární výsledky (1 = zásah, 0 = mine) téže osoby."""

    first: np.ndarray               # dominantní ruka
    second: np.ndarray              # nedominantní ruka
    label: str
    notice: str | None = None


@dataclass(frozen=True)
class StrataData:
    """Stratifikované tabulky 2 × 2 (vrstvy = města)."""

    tables: np.ndarray              # tvar (K, 2, 2): [[a, b], [c, d]] pro každou vrstvu
    names: tuple[str, ...]          # jména vrstev
    label: str


def load_penguins(row: str, column: str) -> ContingencyData:
    """Kontingenční tabulka dvou kategoriálních proměnných Palmer Penguins (``species``,
    ``island``, ``sex``) z balíku ``palmerpenguins``; tučňáci s chybějící hodnotou
    některé z obou proměnných se vynechají (``notice`` uvede jejich počet)."""
    from palmerpenguins import load_penguins as load

    data = load()[[row, column]]
    complete = data.dropna()
    crosstab = pd.crosstab(complete[row], complete[column])
    dropped = len(data) - len(complete)
    notice = (f"Vynecháno {dropped} tučňáků s chybějící hodnotou proměnné "
              f"{row if data[row].isna().any() else column}." if dropped else None)
    return ContingencyData(crosstab.to_numpy(dtype=int), row, column,
                           tuple(map(str, crosstab.index)), tuple(map(str, crosstab.columns)),
                           f"Palmer Penguins, {row} × {column}, n = {len(complete)}", notice)


def load_china_smoking() -> StrataData:
    """Tabulky kouření × rakovina plic v 8 čínských městech (``statsmodels.datasets.
    china_smoking``); řádky kouřící, nekouřící, sloupce rakovina ano, ne."""
    from statsmodels.datasets import china_smoking

    data = china_smoking.load_pandas().data
    columns = ["smoking_yes_cancer_yes", "smoking_yes_cancer_no", "smoking_no_cancer_yes",
               "smoking_no_cancer_no"]
    tables = data[columns].to_numpy(dtype=int).reshape(-1, 2, 2)
    return StrataData(tables, tuple(map(str, data.index)),
                      f"China smoking (statsmodels), {len(tables)} měst")


def read_measurement(path: Path, columns: tuple[str, ...]) -> pd.DataFrame:
    """Vrátí sloupce ``columns`` souboru CSV ``path`` (hodnoty jako text bez mezer).

    Vyvolá ``ValueError``, pokud sloupec chybí, hodnota je prázdná nebo soubor
    neobsahuje žádný řádek.
    """
    path = Path(path)
    table = pd.read_csv(path, dtype=str)
    missing = [column for column in columns if column not in table.columns]
    if missing:
        raise ValueError(f"Soubor {path.name} nemá sloupec {missing[0]!r} "
                         f"(sloupce: {', '.join(map(str, table.columns))}).")
    if table.empty:
        raise ValueError(f"Soubor {path.name} neobsahuje žádný řádek měření.")
    values = table[list(columns)].apply(lambda column: column.str.strip())
    if values.isna().any().any() or (values == "").any().any():
        rows = sorted({int(i) + 2 for i in np.flatnonzero(
            (values.isna() | (values == "")).any(axis=1).to_numpy())})
        raise ValueError(f"Soubor {path.name} obsahuje prázdnou hodnotu na řádcích {rows}.")
    return values


def _check_values(values: pd.DataFrame, allowed: tuple[str, ...], name: str) -> None:
    bad = ~values.isin(allowed)
    if bad.any().any():
        rows = [int(i) + 2 for i in np.flatnonzero(bad.any(axis=1).to_numpy())]
        raise ValueError(f"Soubor {name}: povolené hodnoty jsou {', '.join(allowed)}; "
                         f"jiná hodnota na řádcích {rows}.")


def _choose(own_file: Path, example_file: Path) -> tuple[Path, str | None]:
    """Vlastní soubor, pokud existuje, jinak ukázkový s upozorněním."""
    own_file, example_file = Path(own_file), Path(example_file)
    if own_file.is_file():
        return own_file, None
    if not example_file.is_file():
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    notice = (f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
              f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    return example_file, notice


def _parse_distance(text: str, column: str, row: int, name: str) -> float:
    value = float(pd.to_numeric(text, errors="coerce"))     # nečíselný text → NaN
    if not (np.isfinite(value) and value >= 0):
        raise ValueError(f"Soubor {name}: sloupec {column}, řádek {row}: vzdálenost musí být "
                         f"nezáporné číslo v cm, zadáno {text!r}.")
    return value


def _throw_hits(table: pd.DataFrame, name: str, hit_radius_cm: float) -> pd.DataFrame:
    """Zásahy 0/1 obou rukou jako text; prázdný zásah odvodí ze vzdálenosti
    (zásah = vzdálenost nejvýše ``hit_radius_cm``), vyplněný zásah zkontroluje proti
    vzdálenosti. Vyvolá ``ValueError`` s číslem řádku souboru."""
    hits = table[list(THROW_COLUMNS)].apply(lambda column: column.str.strip()).fillna("")
    for hit_column, distance_column in zip(THROW_COLUMNS, DISTANCE_COLUMNS):
        distances = table[distance_column].str.strip().fillna("")
        for i, (hit, text) in enumerate(zip(hits[hit_column], distances)):
            row = i + 2
            if text == "":
                if hit == "":
                    raise ValueError(
                        f"Soubor {name} obsahuje prázdnou hodnotu na řádcích [{row}]: "
                        f"chybí {hit_column} i {distance_column} (šipka mimo terč nebo "
                        f"nezabodnutá se zapisuje jako {hit_column} = 0).")
                continue
            distance = _parse_distance(text, distance_column, row, name)
            derived = "1" if distance <= hit_radius_cm else "0"
            if hit == "":
                hits.loc[hits.index[i], hit_column] = derived
            elif hit in ("0", "1") and hit != derived:
                raise ValueError(
                    f"Soubor {name}: řádek {row}: {hit_column} = {hit} neodpovídá "
                    f"{distance_column} = {text} (zásah je vzdálenost nejvýše "
                    f"throw.hit_radius_cm = {hit_radius_cm:g} cm).")
    return hits


def load_throw(own_file: Path, example_file: Path, hit_radius_cm: float) -> PairedData:
    """Zásahy (1) a míjení (0) dominantní a nedominantní rukou: ``own_file``, pokud
    existuje, jinak ``example_file`` s upozorněním v ``notice``.

    Má-li soubor sloupce ``DISTANCE_COLUMNS``, prázdný zásah se odvodí ze vzdálenosti
    hrotu od středu (zásah je vzdálenost nejvýše ``hit_radius_cm``) a vyplněný zásah se
    s ní porovná; rozpor vyvolá ``ValueError``.
    """
    path, notice = _choose(own_file, example_file)
    # keep_default_na=False: text jako „nan“ ve vzdálenosti je chyba, ne chybějící hodnota
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    has_distance = [column in table.columns for column in DISTANCE_COLUMNS]
    if not any(has_distance):
        values = read_measurement(path, THROW_COLUMNS)
    else:
        if not all(has_distance):
            missing = DISTANCE_COLUMNS[has_distance.index(False)]
            raise ValueError(f"Soubor {path.name} má jen jeden sloupec vzdálenosti; chybí "
                             f"{missing!r} (vyplňte oba, nebo oba vynechte).")
        for column in THROW_COLUMNS:
            if column not in table.columns:
                raise ValueError(f"Soubor {path.name} nemá sloupec {column!r} "
                                 f"(sloupce: {', '.join(map(str, table.columns))}).")
        if table.empty:
            raise ValueError(f"Soubor {path.name} neobsahuje žádný řádek měření.")
        values = _throw_hits(table, path.name, hit_radius_cm)
    _check_values(values, ("0", "1"), path.name)
    source = path.name if notice is None else f"{path.name}, syntetická ukázka"
    if any(has_distance):
        source += f", zásah: vzdálenost nejvýše {hit_radius_cm:g} cm"
    return PairedData(values[THROW_COLUMNS[0]].astype(int).to_numpy(),
                      values[THROW_COLUMNS[1]].astype(int).to_numpy(),
                      f"Zásahy dominantní a nedominantní rukou ({source})", notice)


def load_laterality(own_file: Path, example_file: Path) -> ContingencyData:
    """Tabulka 2 × 2 dominantní ruka × dominantní oko (řádky a sloupce v pořadí P, L):
    ``own_file``, pokud existuje, jinak ``example_file`` s upozorněním v ``notice``."""
    path, notice = _choose(own_file, example_file)
    values = read_measurement(path, LATERALITY_COLUMNS)
    _check_values(values, SIDES, path.name)
    table = np.array([[int(np.sum((values["hand"] == hand) & (values["eye"] == eye)))
                       for eye in SIDES] for hand in SIDES])
    source = path.name if notice is None else f"{path.name}, syntetická ukázka"
    return ContingencyData(table, "hand", "eye", SIDES, SIDES,
                           f"Dominantní ruka × dominantní oko ({source}), n = {len(values)}",
                           notice)
