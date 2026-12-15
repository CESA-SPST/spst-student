"""Vyrobí syntetická ukázková data mini-studie (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- study_paired_example.csv: náhradní téma A (reakční doba padajícím pravítkem),
  10 osob, každá oběma rukama; dráha pádu v cm (rozlišení 0,5 cm). Osobní úroveň
  N(17; 4²), u nedominantní ruky posun +1 cm, chyba jednoho měření N(0; 1,2²).
- study_independent_example.csv: náhradní téma B (odhad 30 s bez hodinek), dvě
  skupiny po 8 osobách; odhad v s (rozlišení 0,1 s). Skupina counting (počítá v duchu)
  N(30; 1,5²), skupina silent (nepočítá) 24 + Exp(střední hodnota 6), rozdělení zešikmené
  doprava.

Data jsou syntetická: parametry jsou zvolené jen pro ukázku a nepředpovídají výsledek
měření skupiny. Tvar odpovídá šabloně study_template.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261213
HERE = Path(__file__).resolve().parent


def _round(values: np.ndarray, step: float) -> np.ndarray:
    return np.round(values / step) * step


def make(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vrátí párovou a nezávislou ukázku ve formátu study_template.csv."""
    rng = np.random.default_rng(seed)
    level = rng.normal(17.0, 4.0, size=10)
    dominant = _round(level + rng.normal(0.0, 1.2, size=10), 0.5)
    nondominant = _round(level + 1.0 + rng.normal(0.0, 1.2, size=10), 0.5)
    ids = np.arange(1, 11)
    paired = pd.DataFrame({"measurement_id": np.concatenate([ids, ids]),
                           "condition": ["dominant"] * 10 + ["nondominant"] * 10,
                           "value": np.concatenate([dominant, nondominant])})
    counting = np.round(rng.normal(30.0, 1.5, size=8), 1)
    silent = np.round(24.0 + rng.exponential(6.0, size=8), 1)
    independent = pd.DataFrame({"measurement_id": np.arange(1, 17),
                                "condition": ["counting"] * 8 + ["silent"] * 8,
                                "value": np.concatenate([counting, silent])})
    return paired, independent


if __name__ == "__main__":
    paired, independent = make()
    paired.to_csv(HERE / "study_paired_example.csv", index=False, lineterminator="\n")
    independent.to_csv(HERE / "study_independent_example.csv", index=False,
                       lineterminator="\n")
    print(paired.to_string(index=False))
    print(independent.to_string(index=False))
