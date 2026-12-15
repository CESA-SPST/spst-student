"""Načtení dat (předvyplněné): veřejná data Wisconsin Breast Cancer ze scikit-learn,
hodnocení dvou hodnotitelů a měření dvěma metodami.

Měření jsou v souborech CSV ``data/own/measurement_rating.csv``
a ``data/own/measurement_methods.csv``; pokud soubor ještě neexistuje, použije se
syntetická ukázka ``data/measurement_<druh>_example.csv`` stejného tvaru a pole
``notice`` to oznámí. Binární hodnoty se zapisují jako 1 (ano, pozitivní) a 0 (ne,
negativní).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

RATING_COLUMNS = ("rater_1", "rater_2", "truth")        # measurement_rating_template.csv
METHODS_COLUMNS = ("method_a", "method_b")              # measurement_methods_template.csv


@dataclass(frozen=True)
class ScoreData:
    """Spojitý znak (skóre testu) a skutečná diagnóza."""

    scores: np.ndarray              # hodnoty znaku (vyšší hodnota svědčí pro nemoc)
    truth: np.ndarray               # 1 = zhoubný nález, 0 = nezhoubný
    feature: str                    # jméno znaku
    label: str                      # popis zdroje do výpisu


@dataclass(frozen=True)
class RatingData:
    """Binární hodnocení týchž položek dvěma hodnotiteli a skutečnost (může chybět)."""

    rater_1: np.ndarray
    rater_2: np.ndarray
    truth: np.ndarray | None        # skutečnost (pravítko, videozáznam); None = nevyplněna
    label: str
    notice: str | None = None       # upozornění, např. použití ukázkových dat


@dataclass(frozen=True)
class MethodsData:
    """Měření týchž objektů dvěma metodami (párová data)."""

    a: np.ndarray                   # metoda A
    b: np.ndarray                   # metoda B
    label: str
    notice: str | None = None


def load_breast_cancer_feature(feature: str) -> ScoreData:
    """Vrátí znak ``feature`` dat Wisconsin Breast Cancer
    (``sklearn.datasets.load_breast_cancer``; 569 vzorků, 30 charakteristik buněčných
    jader) a diagnózu: 1 = zhoubný nález (``target`` 0), 0 = nezhoubný (``target`` 1).
    Data jsou součástí balíku scikit-learn; jejich popis jednotky neuvádí."""
    from sklearn.datasets import load_breast_cancer

    frame = load_breast_cancer(as_frame=True).frame
    if feature not in frame.columns or feature == "target":
        raise ValueError(f"diagnostic_test.feature: data Breast Cancer nemají sloupec "
                         f"{feature!r}.")
    truth = (frame["target"].to_numpy() == 0).astype(int)
    return ScoreData(frame[feature].to_numpy(dtype=float), truth, feature,
                     f"Wisconsin Breast Cancer (scikit-learn), znak {feature}, "
                     f"n = {len(frame)}, zhoubných {int(truth.sum())}")


def read_measurement(path: Path, columns: tuple[str, ...],
                     optional: tuple[str, ...] = ()) -> pd.DataFrame:
    """Vrátí sloupce ``columns`` souboru CSV ``path`` (hodnoty jako text bez mezer).

    Vyvolá ``ValueError``, pokud sloupec chybí, soubor neobsahuje žádný řádek nebo je
    hodnota prázdná. Sloupec z ``optional`` smí být prázdný celý (vrátí se prázdné
    texty), ne jen v některých řádcích.
    """
    path = Path(path)
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    missing = [column for column in columns if column not in table.columns]
    if missing:
        raise ValueError(f"Soubor {path.name} nemá sloupec {missing[0]!r} "
                         f"(sloupce: {', '.join(map(str, table.columns))}).")
    if table.empty:
        raise ValueError(f"Soubor {path.name} neobsahuje žádný řádek měření.")
    values = table[list(columns)].apply(lambda column: column.str.strip())
    empty = values == ""
    for column in optional:
        if empty[column].all():
            empty[column] = False
    if empty.any().any():
        rows = [int(i) + 2 for i in np.flatnonzero(empty.any(axis=1).to_numpy())]
        raise ValueError(f"Soubor {path.name} obsahuje prázdnou hodnotu na řádcích {rows}.")
    return values


def _binary(values: pd.Series, name: str) -> np.ndarray:
    bad = ~values.isin(("0", "1"))
    if bad.any():
        rows = [int(i) + 2 for i in np.flatnonzero(bad.to_numpy())]
        raise ValueError(f"Soubor {name}: povolené hodnoty jsou 0 a 1; jiná hodnota "
                         f"na řádcích {rows}.")
    return values.astype(int).to_numpy()


def _numeric(values: pd.Series, name: str) -> np.ndarray:
    numbers = pd.to_numeric(values, errors="coerce")
    bad = numbers.isna() | ~np.isfinite(numbers)
    if bad.any():
        rows = [int(i) + 2 for i in np.flatnonzero(bad.to_numpy())]
        raise ValueError(f"Soubor {name}: hodnota není číslo (desetinná tečka) na řádcích "
                         f"{rows}.")
    return numbers.to_numpy(dtype=float)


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


def load_rating(own_file: Path, example_file: Path) -> RatingData:
    """Hodnocení dvou hodnotitelů a skutečnost: ``own_file``, pokud existuje, jinak
    ``example_file`` s upozorněním v ``notice``. Celý prázdný sloupec ``truth`` dá
    ``truth = None``."""
    path, notice = _choose(own_file, example_file)
    values = read_measurement(path, RATING_COLUMNS, optional=("truth",))
    first = _binary(values["rater_1"], path.name)
    second = _binary(values["rater_2"], path.name)
    truth = None if (values["truth"] == "").all() else _binary(values["truth"], path.name)
    source = path.name if notice is None else f"{path.name}, syntetická ukázka"
    return RatingData(first, second, truth,
                      f"Hodnocení dvou hodnotitelů ({source}), n = {first.size} položek",
                      notice)


def load_methods(own_file: Path, example_file: Path) -> MethodsData:
    """Měření dvěma metodami (sloupce ``method_a``, ``method_b``): ``own_file``, pokud
    existuje, jinak ``example_file`` s upozorněním v ``notice``."""
    path, notice = _choose(own_file, example_file)
    values = read_measurement(path, METHODS_COLUMNS)
    a = _numeric(values["method_a"], path.name)
    b = _numeric(values["method_b"], path.name)
    source = path.name if notice is None else f"{path.name}, syntetická ukázka"
    return MethodsData(a, b, f"Měření dvěma metodami ({source}), n = {a.size}", notice)
