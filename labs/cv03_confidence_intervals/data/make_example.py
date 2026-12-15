"""Vyrobí syntetická ukázková data měření ve třídě (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- measurement_example.csv: odhad 30 sekund bez hodinek, 10 dobrovolníků, naměřená doba
  v sekundách (rozlišení 0,1 s), výběr z N(30; 4²).

Data jsou syntetická; tvar odpovídá šabloně measurement_template.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261210
HERE = Path(__file__).resolve().parent


def make(seed: int = SEED) -> pd.DataFrame:
    """Vrátí tabulku měření."""
    rng = np.random.default_rng(seed)
    times = np.round(rng.normal(30.0, 4.0, size=10), 1)
    return pd.DataFrame({"measurement_id": np.arange(1, 11), "time_s": times})


if __name__ == "__main__":
    table = make()
    table.to_csv(HERE / "measurement_example.csv", index=False, lineterminator="\n")
    print(table.to_string(index=False))
