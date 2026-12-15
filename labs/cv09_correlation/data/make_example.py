"""Vyrobí syntetická ukázková data obou měření (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- measurement_sprint_example.csv: skok z místa a čas sprintu na 30 m, 15 osob. Skok je
  N(205; 25²) cm (rozlišení 1 cm); čas sprintu je 4,95 s − 0,0075 s/cm · (skok − 205 cm)
  plus N(0; 0,15²) s (rozlišení 0,01 s): delší skok jde v průměru s kratším časem.
- measurement_span_example.csv: výška a rozpětí paží, 10 osob. Výška je N(174; 9²) cm,
  rozpětí paží je výška plus N(1; 4²) cm; obojí s rozlišením 1 cm.

Data jsou syntetická; tvar odpovídá šablonám measurement_*_template.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20270112
N_SPRINT = 15
N_SPAN = 10
HERE = Path(__file__).resolve().parent


def make(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vrátí tabulky skoku se sprintem a výšky s rozpětím paží."""
    rng = np.random.default_rng(seed)
    jump = rng.normal(205.0, 25.0, size=N_SPRINT)
    sprint = 4.95 - 0.0075 * (jump - 205.0) + rng.normal(0.0, 0.15, size=N_SPRINT)
    height = rng.normal(174.0, 9.0, size=N_SPAN)
    span = height + rng.normal(1.0, 4.0, size=N_SPAN)
    sprints = pd.DataFrame({"measurement_id": np.arange(1, N_SPRINT + 1),
                            "jump_cm": np.round(jump).astype(int),
                            "sprint_s": np.round(sprint, 2)})
    spans = pd.DataFrame({"measurement_id": np.arange(1, N_SPAN + 1),
                          "height_cm": np.round(height).astype(int),
                          "arm_span_cm": np.round(span).astype(int)})
    return sprints, spans


if __name__ == "__main__":
    sprints, spans = make()
    sprints.to_csv(HERE / "measurement_sprint_example.csv", index=False, lineterminator="\n")
    spans.to_csv(HERE / "measurement_span_example.csv", index=False, lineterminator="\n")
    print(sprints.to_string(index=False))
    print(spans.to_string(index=False))
