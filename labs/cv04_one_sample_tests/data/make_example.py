"""Vyrobí syntetická ukázková data měření ve třídě (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- measurement_jump_example.csv: skok z místa, 8 dobrovolníků, délka v cm (rozlišení
  1 cm), výběr z N(205; 20²);
- measurement_throw_example.csv: hod papírovou koulí na terč ze 3 m, 10 hodů, vzdálenost
  dopadu od středu terče v cm (rozlišení 1 cm); dopad je dvourozměrný normální
  N(0; 15²) v každé ose, vzdálenost je jeho velikost.

Data jsou syntetická; tvar odpovídá šablonám measurement_*_template.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261208
HERE = Path(__file__).resolve().parent


def make(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vrátí tabulky skoku a hodu."""
    rng = np.random.default_rng(seed)
    jump = np.round(rng.normal(205.0, 20.0, size=8)).astype(int)
    landing = rng.normal(0.0, 15.0, size=(10, 2))
    distance = np.round(np.hypot(landing[:, 0], landing[:, 1])).astype(int)
    jumps = pd.DataFrame({"measurement_id": np.arange(1, 9), "jump_cm": jump})
    throws = pd.DataFrame({"measurement_id": np.arange(1, 11), "throw": np.arange(1, 11),
                           "distance_cm": distance})
    return jumps, throws


if __name__ == "__main__":
    jumps, throws = make()
    jumps.to_csv(HERE / "measurement_jump_example.csv", index=False, lineterminator="\n")
    throws.to_csv(HERE / "measurement_throw_example.csv", index=False, lineterminator="\n")
    print(jumps.to_string(index=False))
    print(throws.to_string(index=False))
