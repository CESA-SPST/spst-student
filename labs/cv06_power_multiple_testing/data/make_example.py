"""Vyrobí syntetická ukázková data počtů úspěchů (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- measurement_example.csv: 16 osob, každá 20 pokusů, počet úspěchů z rozdělení
  Bi(20; 0,5), tedy jako 20 hodů férovou mincí (náhradní měření na hodině). Nulová
  hypotéza p0 = 0,5 v ukázce platí pro všechny osoby, každé zamítnutí je tedy chybou
  I. druhu.

Data jsou syntetická; tvar odpovídá šabloně measurement_template.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261222
N_PERSONS = 16
TRIALS = 20
P_SUCCESS = 0.5
HERE = Path(__file__).resolve().parent


def make(seed: int = SEED) -> pd.DataFrame:
    """Vrátí tabulku počtů úspěchů."""
    rng = np.random.default_rng(seed)
    successes = rng.binomial(TRIALS, P_SUCCESS, size=N_PERSONS)
    return pd.DataFrame({"measurement_id": np.arange(1, N_PERSONS + 1),
                         "successes": successes})


if __name__ == "__main__":
    table = make()
    table.to_csv(HERE / "measurement_example.csv", index=False, lineterminator="\n")
    print(table.to_string(index=False))
