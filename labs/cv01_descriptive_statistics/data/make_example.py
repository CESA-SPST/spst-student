"""Vyrobí syntetická ukázková data měření na hodině (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

measurement_example.csv: 10 dobrovolníků, u každého
- délka chodidla v cm s rozlišením 0,5 cm, výběr z N(25,5; 1,8²);
- dominantní ruka (ruka, kterou dobrovolník píše): P (pravá), nebo L (levá)
  s pravděpodobnostmi 0,9 a 0,1;
- počet sourozenců: Poissonovo rozdělení se střední hodnotou 1,2; u jednoho náhodně
  vybraného dobrovolníka je hodnota prázdná (odmítnutí odpovědi = chybějící hodnota).

Data jsou syntetická; tvar odpovídá šabloně measurement_template.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261210
SIZE = 10
HERE = Path(__file__).resolve().parent


def make(seed: int = SEED) -> pd.DataFrame:
    """Vrátí tabulku ukázkového měření."""
    rng = np.random.default_rng(seed)
    foot = np.round(rng.normal(25.5, 1.8, size=SIZE) * 2) / 2
    hand = rng.choice(["P", "L"], size=SIZE, p=[0.9, 0.1])
    siblings = rng.poisson(1.2, size=SIZE).astype(float)
    siblings[rng.integers(SIZE)] = np.nan              # odmítnutá odpověď
    return pd.DataFrame({"measurement_id": np.arange(1, SIZE + 1),
                         "foot_length_cm": foot, "dominant_hand": hand,
                         "siblings": pd.array(siblings, dtype="Int64")})


if __name__ == "__main__":
    table = make()
    table.to_csv(HERE / "measurement_example.csv", index=False, lineterminator="\n")
    print(table.to_string(index=False))
