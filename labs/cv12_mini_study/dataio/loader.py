"""Načtení dat studie (předvyplněné).

Data studie jsou v souboru CSV se sloupci ``measurement_id`` (pořadové číslo měřené
osoby nebo objektu, žádné jméno), ``condition`` (název podmínky nebo skupiny) a ``value``
(naměřená hodnota). U párového designu má každé ``measurement_id`` právě jednu hodnotu
v každé podmínce, u nezávislých skupin se každé ``measurement_id`` vyskytuje jen jednou.
Vlastní data jsou v ``data/own/study.csv``. Když soubor chybí nebo nemá žádný datový
řádek, použije se syntetická ukázka náhradního tématu pro zvolený design s jeho
podmínkami, veličinou a jednotkou a ``StudyData.notice`` upozorní, že výsledky jsou
z ukázky, ne z dat skupiny.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .settings import Settings

COLUMNS = ("measurement_id", "condition", "value")
# Náhradní témata se syntetickou ukázkou (README, sekce Měření): design → název tématu,
# podmínky (hodnoty sloupce condition), veličina a jednotka.
EXAMPLE_TOPICS = {
    "paired": ("náhradní téma A", ("dominant", "nondominant"), "dráha pádu pravítka", "cm"),
    "independent": ("náhradní téma B", ("counting", "silent"), "odhad 30 s", "s"),
}


@dataclass(frozen=True)
class StudyData:
    """Hodnoty obou podmínek a popis dat pro výpis a zprávu.

    U párového designu patří ``x[i]`` a ``y[i]`` k téže jednotce (``ids[i]``)."""

    x: np.ndarray                   # hodnoty první podmínky (CONDITIONS[0])
    y: np.ndarray                   # hodnoty druhé podmínky (CONDITIONS[1])
    conditions: tuple[str, str]
    design: str                     # paired | independent
    value_label: str
    value_unit: str
    label: str                      # popis zdroje do výpisu
    notice: str | None = None       # upozornění: ukázka místo chybějících dat skupiny

    @property
    def differences(self) -> np.ndarray:
        """Rozdíly párů x − y (jen párový design)."""
        if self.design != "paired":
            raise ValueError("Rozdíly párů existují jen u párového designu.")
        return self.x - self.y


def read_study(path: Path, design: str, conditions: tuple[str, str]) -> tuple[np.ndarray,
                                                                             np.ndarray]:
    """Vrátí hodnoty obou podmínek ze souboru CSV ``path``; u párového designu seřazené
    podle ``measurement_id``, takže i-té hodnoty tvoří pár.

    Vyvolá ``ValueError``, pokud soubor nemá sloupce ``measurement_id``, ``condition``
    a ``value``, obsahuje prázdnou nebo nečíselnou hodnotu, neznámou podmínku, méně než
    dvě hodnoty v některé podmínce, nebo neodpovídá designu (pár bez druhé hodnoty,
    opakované ``measurement_id``)."""
    path = Path(path)
    table = pd.read_csv(path, dtype={"condition": str})
    if tuple(table.columns) != COLUMNS:
        raise ValueError(f"Soubor {path.name} musí mít sloupce {', '.join(COLUMNS)} "
                         f"(má: {', '.join(map(str, table.columns))}).")
    ids = pd.to_numeric(table["measurement_id"], errors="coerce")
    values = pd.to_numeric(table["value"], errors="coerce")
    labels = table["condition"].fillna("").str.strip()
    bad = (ids.isna() | values.isna() | (labels == "")).to_numpy()
    if bad.any():
        rows = [int(i) + 2 for i in np.flatnonzero(bad)]
        raise ValueError(f"Soubor {path.name}: prázdná nebo nečíselná hodnota na řádcích "
                         f"{rows}.")
    unknown = sorted(set(labels) - set(conditions))
    if unknown:
        raise ValueError(f"Soubor {path.name}: podmínky {unknown} nejsou v CONDITIONS "
                         f"{conditions}; nastavte CONDITIONS podle sloupce condition.")
    groups = []
    for name in conditions:
        mask = (labels == name).to_numpy()
        if mask.sum() < 2:
            raise ValueError(f"Soubor {path.name}: podmínka {name!r} má {int(mask.sum())} "
                             "hodnot; analýza vyžaduje aspoň dvě.")
        groups.append(pd.Series(values[mask].to_numpy(dtype=float),
                                index=ids[mask].to_numpy(dtype=int)))
    first, second = groups
    if design == "paired":
        for name, group in zip(conditions, groups):
            if not group.index.is_unique:
                raise ValueError(f"Soubor {path.name}: v podmínce {name!r} se opakuje "
                                 "measurement_id; párový design má jednu hodnotu na "
                                 "jednotku a podmínku.")
        missing = sorted(set(first.index) ^ set(second.index))
        if missing:
            raise ValueError(f"Soubor {path.name}: measurement_id {missing} nemá hodnotu "
                             "v obou podmínkách (párový design).")
        order = sorted(first.index)
        return first[order].to_numpy(), second[order].to_numpy()
    if not ids.is_unique:
        raise ValueError(f"Soubor {path.name}: measurement_id se opakuje; u nezávislých "
                         "skupin se každá jednotka měří jen jednou.")
    return first.to_numpy(), second.to_numpy()


def has_no_rows(path: Path) -> bool:
    """True, když soubor ``path`` nemá žádný datový řádek: je prázdný, nebo obsahuje jen
    hlavičku šablony (i v uvozovkách) a prázdné řádky (zkopírovaná, ale nevyplněná
    šablona). Soubor s jinou hlavičkou se čte dál a chybu ohlásí ``load_study``."""
    path = Path(path)
    if not path.read_text(encoding="utf-8-sig").strip():
        return True
    table = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    header = tuple(str(column).strip() for column in table.columns)
    return header == COLUMNS and table.dropna(how="all").empty


def load_example(cfg: Settings, notice: str | None = None) -> StudyData:
    """Syntetická ukázka náhradního tématu pro design ``cfg.design``.

    Bez ``notice`` (``DATA_SOURCE = "example"``) se čte s podmínkami, veličinou
    a jednotkou z nastavení. S ``notice`` (náhrada za chybějící data skupiny) se čte
    s podmínkami, veličinou a jednotkou náhradního tématu (``EXAMPLE_TOPICS``), protože
    podmínky vlastního tématu v ukázce nejsou."""
    path = Path(cfg.example_files[cfg.design])
    if not path.is_file():
        raise FileNotFoundError(f"Ukázkový soubor {path.name} neexistuje.")
    conditions, value_label, value_unit = cfg.conditions, cfg.value_label, cfg.value_unit
    if notice is not None:
        _, conditions, value_label, value_unit = EXAMPLE_TOPICS[cfg.design]
    x, y = read_study(path, cfg.design, conditions)
    return StudyData(x, y, conditions, cfg.design, value_label, value_unit,
                     f"{path.name}, syntetická ukázka", notice)


def load_study(cfg: Settings) -> StudyData:
    """Data studie podle ``cfg.source``: vlastní soubor ``cfg.own_file`` (``own``), nebo
    syntetická ukázka náhradního tématu pro zvolený design (``example``).

    Když u zdroje ``own`` soubor chybí nebo nemá žádný datový řádek, vrátí ukázku
    náhradního tématu pro zvolený design s upozorněním v ``StudyData.notice``. Vyvolá
    ``FileNotFoundError``, když chybí i ukázkový soubor, a ``ValueError``, když soubor
    neodpovídá nastavení (``read_study``)."""
    if cfg.source == "own":
        path = Path(cfg.own_file)
        if path.is_file() and not has_no_rows(path):
            x, y = read_study(path, cfg.design, cfg.conditions)
            return StudyData(x, y, cfg.conditions, cfg.design, cfg.value_label,
                             cfg.value_unit, f"vlastní data ({path.name})")
        topic, conditions, value_label, value_unit = EXAMPLE_TOPICS[cfg.design]
        state = "neexistuje" if not path.is_file() else "nemá žádný datový řádek"
        example = Path(cfg.example_files[cfg.design]).name
        notice = (f"Upozornění: soubor data/own/{path.name} {state}, použije se syntetická "
                  f"ukázka {example} ({topic}, veličina {value_label}, jednotka "
                  f"{value_unit}, podmínky {conditions[0]} a {conditions[1]}). Výsledky "
                  "fází 3 až 6 a kostra zprávy jsou z ukázky, ne z dat skupiny (README, "
                  "sekce Zápis do Pythonu).")
        return load_example(cfg, notice)
    return load_example(cfg)
