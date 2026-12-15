"""Načtení dat (předvyplněné): veřejná data Palmer Penguins a Iris rozdělená podle
druhu, nebo měření doletu ve třech skupinách.

Veřejná data se načítají z nainstalovaných balíků ``palmerpenguins`` a ``scikit-learn``,
nikdy z internetu. Měření je v souboru CSV ``data/own/measurement.csv``; pokud ještě
neexistuje, použije se syntetická ukázka ``data/measurement_example.csv`` stejného tvaru
a ``GroupedData.notice`` to oznámí.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DATASETS = ("penguins", "iris")
PENGUIN_UNITS = {"bill_length_mm": "mm", "bill_depth_mm": "mm", "flipper_length_mm": "mm",
                 "body_mass_g": "g"}
# sloupec v config.yaml → název příznaku v sklearn.datasets.load_iris
IRIS_FEATURES = {"sepal_length": "sepal length (cm)", "sepal_width": "sepal width (cm)",
                 "petal_length": "petal length (cm)", "petal_width": "petal width (cm)"}
GROUP_COLUMN = "group"
VALUE_COLUMN = "distance_m"
# Každá skupina potřebuje aspoň 2 hodnoty (rozptyl ve skupině, analýza rozptylu).
MIN_GROUP_SIZE = 2


@dataclass(frozen=True)
class GroupedData:
    """Hodnoty jedné veličiny v k skupinách a jejich popis pro výpis a grafy."""

    groups: dict[str, np.ndarray]   # název skupiny → hodnoty (pořadí skupin je pořadí výpisu)
    variable: str                   # název veličiny (popisek osy)
    unit: str
    label: str                      # popis zdroje do výpisu
    notice: str | None = None       # upozornění (ukázková data, vynechané řádky)


def _check_groups(groups: dict[str, np.ndarray], source: str) -> None:
    """Ověří aspoň dvě skupiny a aspoň ``MIN_GROUP_SIZE`` hodnot v každé."""
    if len(groups) < 2:
        raise ValueError(f"{source}: potřebné jsou aspoň dvě skupiny, nalezeno {len(groups)}.")
    small = [name for name, values in groups.items() if values.size < MIN_GROUP_SIZE]
    if small:
        raise ValueError(f"{source}: každá skupina potřebuje aspoň {MIN_GROUP_SIZE} hodnoty; "
                         f"málo hodnot má {', '.join(small)}.")


def load_public(dataset: str, variable: str) -> GroupedData:
    """Vrátí proměnnou ``variable`` rozdělenou podle druhu: Palmer Penguins
    (``palmerpenguins.load_penguins``; Horst, Hill, Gorman, 2020; druhy Adelie, Chinstrap,
    Gentoo; řádky bez hodnoty se vynechají a ``notice`` uvede jejich počet), nebo Iris
    (``sklearn.datasets.load_iris``; Fisher, 1936; druhy setosa, versicolor,
    virginica)."""
    if dataset == "penguins":
        if variable not in PENGUIN_UNITS:
            raise ValueError(f"data.variable: data Palmer Penguins mají číselné sloupce "
                             f"{', '.join(PENGUIN_UNITS)}, zadáno {variable!r}.")
        from palmerpenguins import load_penguins

        frame = load_penguins()
        complete = frame.dropna(subset=[variable])
        dropped = len(frame) - len(complete)
        names = sorted(complete["species"].unique())
        groups = {name: complete.loc[complete["species"] == name, variable].to_numpy(float)
                  for name in names}
        notice = f"Vynecháno {dropped} řádků bez hodnoty {variable}." if dropped else None
        data = GroupedData(groups, variable, PENGUIN_UNITS[variable],
                           f"Palmer Penguins, sloupec {variable} podle druhu", notice)
    elif dataset == "iris":
        if variable not in IRIS_FEATURES:
            raise ValueError(f"data.variable: data Iris mají číselné sloupce "
                             f"{', '.join(IRIS_FEATURES)}, zadáno {variable!r}.")
        from sklearn.datasets import load_iris

        iris = load_iris()
        column = iris.feature_names.index(IRIS_FEATURES[variable])
        groups = {str(name): iris.data[iris.target == code, column].astype(float)
                  for code, name in enumerate(iris.target_names)}
        data = GroupedData(groups, variable, "cm", f"Iris, sloupec {variable} podle druhu")
    else:
        raise ValueError(f"data.dataset: povolené hodnoty {DATASETS}, zadáno {dataset!r}.")
    _check_groups(data.groups, data.label)
    return data


def read_groups(path: Path) -> dict[str, np.ndarray]:
    """Vrátí dolet ``distance_m`` podle skupiny ``group`` ze souboru CSV ``path``;
    skupiny jsou seřazené podle názvu (A, B, C).

    Vyvolá ``ValueError``, pokud sloupec chybí, hodnota není kladné číslo, skupina chybí
    nebo má méně než ``MIN_GROUP_SIZE`` hodnot, nebo jsou v souboru méně než dvě
    skupiny."""
    path = Path(path)
    table = pd.read_csv(path, dtype={GROUP_COLUMN: str})
    for column in (GROUP_COLUMN, VALUE_COLUMN):
        if column not in table.columns:
            raise ValueError(f"Soubor {path.name} nemá sloupec {column!r} "
                             f"(sloupce: {', '.join(map(str, table.columns))}).")
    numbers = pd.to_numeric(table[VALUE_COLUMN], errors="coerce").to_numpy(dtype=float)
    labels = table[GROUP_COLUMN].fillna("").astype(str).str.strip()
    bad = ~(np.isfinite(numbers) & (numbers > 0)) | (labels == "").to_numpy()
    if np.any(bad):
        rows = [int(i) + 2 for i in np.flatnonzero(bad)]
        raise ValueError(f"Soubor {path.name}: každý řádek potřebuje skupinu a kladný dolet "
                         f"{VALUE_COLUMN!r}; chyba na řádcích {rows}.")
    groups = {name: numbers[(labels == name).to_numpy()] for name in sorted(labels.unique())}
    _check_groups(groups, f"Soubor {path.name}")
    return groups


def load_measurement(own_file: Path, example_file: Path) -> GroupedData:
    """Dolet ve skupinách ze souboru ``own_file``, pokud existuje, jinak
    z ``example_file`` s upozorněním v ``notice``. Chybějící ukázkový soubor vyvolá
    ``FileNotFoundError``."""
    own_file, example_file = Path(own_file), Path(example_file)
    if own_file.is_file():
        return GroupedData(read_groups(own_file), "dolet", "m",
                           f"Dolet podle skupin ({own_file.name})")
    if not example_file.is_file():
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    notice = (f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
              f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    return GroupedData(read_groups(example_file), "dolet", "m",
                       f"Dolet podle skupin ({example_file.name}, syntetická ukázka)",
                       notice)


def load_data(source: str, dataset: str, variable: str, own_file: Path,
              example_file: Path) -> GroupedData:
    """Data podle ``data.source``: ``public`` (``load_public``), nebo ``board``
    (měření, ``load_measurement``)."""
    if source == "public":
        return load_public(dataset, variable)
    return load_measurement(own_file, example_file)
