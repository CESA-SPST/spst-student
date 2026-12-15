"""Vyrobí syntetická ukázková data párových měření (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- measurement_jump_example.csv: skok z místa bez švihu paží a se švihem, 8 osob, délka
  v cm (rozlišení 1 cm). Skok bez švihu je N(190; 20²), skok se švihem je skok bez
  švihu plus N(14; 8²): výkon osoby se v obou podmínkách opakuje, švih přidá v průměru
  14 cm.
- measurement_pulse_example.csv: tep vsedě a po 20 dřepech, 8 osob, tepy za minutu
  (počítání 15 s × 4, proto násobky 4). Tep vsedě je N(76; 10²), po dřepech tep vsedě
  plus N(28; 10²); obojí se zaokrouhlí na násobek 4.

Data jsou syntetická; tvar odpovídá šablonám measurement_*_template.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261215
N_PERSONS = 8
HERE = Path(__file__).resolve().parent


def make(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vrátí tabulky skoku a tepu."""
    rng = np.random.default_rng(seed)
    no_swing = rng.normal(190.0, 20.0, size=N_PERSONS)
    swing = no_swing + rng.normal(14.0, 8.0, size=N_PERSONS)
    rest = rng.normal(76.0, 10.0, size=N_PERSONS)
    after = rest + rng.normal(28.0, 10.0, size=N_PERSONS)
    ids = np.arange(1, N_PERSONS + 1)
    jumps = pd.DataFrame({"measurement_id": ids,
                          "jump_no_swing_cm": np.round(no_swing).astype(int),
                          "jump_swing_cm": np.round(swing).astype(int)})
    pulses = pd.DataFrame({"measurement_id": ids,
                           "pulse_rest_bpm": (4 * np.round(rest / 4)).astype(int),
                           "pulse_after_bpm": (4 * np.round(after / 4)).astype(int)})
    return jumps, pulses


if __name__ == "__main__":
    jumps, pulses = make()
    jumps.to_csv(HERE / "measurement_jump_example.csv", index=False, lineterminator="\n")
    pulses.to_csv(HERE / "measurement_pulse_example.csv", index=False, lineterminator="\n")
    print(jumps.to_string(index=False))
    print(pulses.to_string(index=False))
