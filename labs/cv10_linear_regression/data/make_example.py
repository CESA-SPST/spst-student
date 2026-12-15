"""Vyrobí syntetická ukázková data obou měření (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- measurement_runup_example.csv: délka skoku do dálky podle délky rozběhu 0, 2, 4, 6
  a 8 m, na každé délce tři skoky (15 skoků) v losovaném pořadí (measurement_id je
  pořadí skoku). Skok je 170 cm + 13 cm/m · rozběh plus N(0; 14²) cm, zaokrouhleno
  na 1 cm.
- measurement_pendulum_example.csv: perioda kyvadla pro šest délek 0,25 až 1,25 m po
  0,2 m. Perioda je 2π·√(L/g) s g = 9,81 m/s² plus N(0; 0,008²) s (chyba stopek dělená
  deseti kmity), zaokrouhleno na 0,001 s.

Data jsou syntetická; tvar odpovídá šablonám measurement_*_template.csv. Parametry
(úsek a směrnice skoku, rozptyl) jsou zvolené a nepředpovídají výsledek měření.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20270119
RUN_UPS = (0.0, 2.0, 4.0, 6.0, 8.0)
JUMPS_PER_RUN_UP = 3
LENGTHS = (0.25, 0.45, 0.65, 0.85, 1.05, 1.25)
G = 9.81
HERE = Path(__file__).resolve().parent


def make(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vrátí tabulky skoku s rozběhem a periody kyvadla s délkou."""
    rng = np.random.default_rng(seed)
    run_up = np.repeat(RUN_UPS, JUMPS_PER_RUN_UP)
    jump = 170.0 + 13.0 * run_up + rng.normal(0.0, 14.0, size=run_up.size)
    length = np.array(LENGTHS)
    period = 2.0 * np.pi * np.sqrt(length / G) + rng.normal(0.0, 0.008, size=length.size)
    # Losované pořadí skoků (README, Měření): measurement_id je pořadí skoku.
    order = rng.permutation(run_up.size)
    runups = pd.DataFrame({"measurement_id": np.arange(1, run_up.size + 1),
                           "run_up_m": run_up[order],
                           "jump_cm": np.round(jump[order]).astype(int)})
    pendulum = pd.DataFrame({"measurement_id": np.arange(1, length.size + 1),
                             "length_m": length, "period_s": np.round(period, 3)})
    return runups, pendulum


if __name__ == "__main__":
    runups, pendulum = make()
    runups.to_csv(HERE / "measurement_runup_example.csv", index=False, lineterminator="\n")
    pendulum.to_csv(HERE / "measurement_pendulum_example.csv", index=False, lineterminator="\n")
    print(runups.to_string(index=False))
    print(pendulum.to_string(index=False))
