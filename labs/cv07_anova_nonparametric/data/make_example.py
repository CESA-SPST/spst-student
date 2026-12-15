"""Vyrobí syntetická ukázková data doletu ve třech skupinách (seed níže); spuštění
z adresáře cvičení: python data/make_example.py

- measurement_example.csv: tři skupiny A, B, C po 4 hodnotách (12 papírových vlaštovek
  tří konstrukcí po jednom hodu, náhradní měření na hodině; stejný tvar má hod míčkem
  třemi technikami z praxe). Dolet z normálního rozdělení se středními hodnotami
  4,5 m, 6,0 m a 5,0 m a směrodatnou odchylkou 0,8 m, zaokrouhlený na 0,1 m (rozlišení
  měření 10 cm). Pořadí řádků je náhodné jako pořadí hodů určené losem.

Data jsou syntetická; tvar odpovídá šabloně measurement_template.csv. Pořadí středních
hodnot (B > C > A) je zvolené pro generátor a nepředpovídá, která konstrukce nebo
technika ve skutečném měření doletí dál.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261229
GROUPS = ("A", "B", "C")
MEANS_M = (4.5, 6.0, 5.0)
SD_M = 0.8
PER_GROUP = 4
HERE = Path(__file__).resolve().parent


def make(seed: int = SEED) -> pd.DataFrame:
    """Vrátí tabulku doletů (měření v náhodném pořadí)."""
    rng = np.random.default_rng(seed)
    groups = np.repeat(GROUPS, PER_GROUP)
    distances = np.round(rng.normal(np.repeat(MEANS_M, PER_GROUP), SD_M), 1)
    order = rng.permutation(groups.size)
    return pd.DataFrame({"measurement_id": np.arange(1, groups.size + 1),
                         "group": groups[order], "distance_m": distances[order]})


if __name__ == "__main__":
    table = make()
    table.to_csv(HERE / "measurement_example.csv", index=False, lineterminator="\n")
    print(table.to_string(index=False))
