"""Načtení dat (předvyplněné): veřejná data Diabetes a Longley a měření.

Veřejná data se načítají z nainstalovaných balíků ``scikit-learn`` (Diabetes)
a ``statsmodels`` (Longley), nikdy z internetu; v repozitáři nejsou (README, sekce Data).
Měření je v souboru CSV ``data/own/…``; pokud ještě neexistuje, použije se syntetická
ukázka ``data/measurement_…_example.csv`` stejného tvaru a ``Pairs.notice`` to oznámí.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

# Diabetes: sloupec → (popis, jednotka). Jednotku uvádí popis dat jen u věku; BMI je
# index tělesné hmotnosti (kg/m²). U ostatních proměnných jednotku popis dat neuvádí.
DIABETES = {
    "age": ("věk", "roky"),
    "bmi": ("BMI", "kg/m²"),
    "bp": ("průměrný krevní tlak", ""),
    "s1": ("celkový cholesterol v séru (tc)", ""),
    "s2": ("LDL (ldl)", ""),
    "s3": ("HDL (hdl)", ""),
    "s4": ("celkový cholesterol / HDL (tch)", ""),
    "s5": ("triglyceridy, pravděpodobně logaritmus (ltg)", ""),
    "s6": ("glykemie (glu)", ""),
    "target": ("progrese onemocnění po roce", ""),
}
CATEGORICAL = ("sex",)          # pohlaví kódované 1 a 2 (popis dat význam kódů neuvádí)
LONGLEY = ("TOTEMP", "GNPDEFL", "GNP", "UNEMP", "ARMED", "POP", "YEAR")
# měření: druh → (sloupec x, sloupec y, popisky x a y, jednotky x a y, název)
MEASUREMENTS = {
    "runup": ("run_up_m", "jump_cm", ("délka rozběhu", "délka skoku"), ("m", "cm"),
              "Délka skoku a délka rozběhu"),
    "pendulum": ("length_m", "period_s", ("délka kyvadla", "perioda"), ("m", "s"),
                 "Perioda kyvadla a jeho délka"),
}


@dataclass(frozen=True)
class Pairs:
    """Dvojice hodnot (x, y) a jejich popis pro výpis a grafy."""

    x: np.ndarray
    y: np.ndarray
    names: tuple[str, str]          # popisky proměnných x a y
    units: tuple[str, str]          # jednotky x a y ("" = popis dat jednotku neuvádí)
    label: str                      # popis zdroje do výpisu
    notice: str | None = None       # upozornění (ukázková data)


def load_diabetes_frame() -> pd.DataFrame:
    """Data Diabetes v původních jednotkách (``sklearn.datasets.load_diabetes(scaled=False)``;
    Efron et al., 2004): 442 pacientů, sloupce ``age``, ``sex``, ``bmi``, ``bp``, ``s1`` až
    ``s6`` a ``target``."""
    from sklearn.datasets import load_diabetes

    return load_diabetes(scaled=False, as_frame=True).frame


def load_public(dataset: str, x_variable: str, y_variable: str) -> Pairs:
    """Vrátí dvojice (``x_variable``, ``y_variable``) z dat Diabetes."""
    if dataset != "diabetes":
        raise ValueError(f"data.dataset: podporovaná jsou jen data diabetes, zadáno {dataset!r}.")
    for column in (x_variable, y_variable):
        if column not in DIABETES:
            raise ValueError(f"Data Diabetes nemají číselný sloupec {column!r} "
                             f"(sloupce: {', '.join(DIABETES)}).")
    frame = load_diabetes_frame()
    return Pairs(frame[x_variable].to_numpy(dtype=float), frame[y_variable].to_numpy(dtype=float),
                 (x_variable, y_variable), (DIABETES[x_variable][1], DIABETES[y_variable][1]),
                 "Diabetes (scikit-learn)")


def load_longley() -> pd.DataFrame:
    """Data Longley (``statsmodels.datasets.longley``; Longley, 1967): 16 let (1947–1962),
    sloupce ``TOTEMP`` (zaměstnanost) a šest silně korelovaných vysvětlujících proměnných."""
    from statsmodels.datasets import longley

    return longley.load_pandas().data.loc[:, list(LONGLEY)].astype(float)


def read_measurement(path: Path, columns: tuple[str, str]) -> tuple[np.ndarray, np.ndarray]:
    """Vrátí hodnoty dvou sloupců ``columns`` souboru CSV ``path``.

    Vyvolá ``ValueError``, pokud sloupec chybí, hodnota není číslo, soubor obsahuje méně
    než tři řádky nebo má x jen jednu hodnotu (přímku nelze proložit).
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
        raise ValueError(f"Soubor {path.name} obsahuje {len(table)} řádků; regrese "
                         "vyžaduje aspoň tři.")
    if np.ptp(values[0]) == 0:
        raise ValueError(f"Soubor {path.name}: sloupec {columns[0]!r} má jedinou hodnotu, "
                         "přímku nelze proložit.")
    return values[0], values[1]


def load_measurement(kind: str, own_file: Path, example_file: Path) -> Pairs:
    """Měření druhu ``kind`` (``runup``, ``pendulum``): ``own_file``, pokud existuje, jinak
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
