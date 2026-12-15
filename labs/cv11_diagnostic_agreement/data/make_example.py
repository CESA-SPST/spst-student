"""Vyrobí syntetická ukázková data obou měření (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- measurement_methods_example.csv: 8 osob, tep [tepy/min] měřený oxymetrem
  (``method_b``, celé číslo, N(PULSE_MEAN; PULSE_SD²)) a palpací 30 s × 2
  (``method_a``): tep oxymetru + PALPATION_BIAS + šum N(0; PALPATION_SD²), zaokrouhleno
  na sudé číslo (rozlišení palpace 2 tepy/min).
- measurement_rating_example.csv: 15 dvojic úseček listu ``muller_lyer_sheet.png``
  (``data/make_stimuli.py``), dva hodnotitelé odpovídají na otázku „Je úsečka A delší
  než B?“. Hodnotitel odpoví ano (1), když A − B + ILLUSION · s + šum N(0; RATER_SD²)
  > 0; s = 1, když má šipky ven úsečka A, jinak s = −1 [mm]. Sloupec ``truth`` je
  skutečnost podle pravítka z ``make_stimuli.stimuli()``.

Data jsou syntetická; tvar odpovídá šablonám measurement_methods_template.csv
a measurement_rating_template.csv.
"""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261211
PULSE_N = 8
PULSE_MEAN, PULSE_SD = 74.0, 9.0            # tep oxymetrem [tepy/min]
PALPATION_BIAS, PALPATION_SD = -2.0, 3.0    # palpace proti oxymetru [tepy/min]
ILLUSION, RATER_SD = 5.0, 2.5               # síla iluze a šum hodnotitele [mm]
HERE = Path(__file__).resolve().parent


def _stimuli() -> pd.DataFrame:
    """Dvojice úseček ze skriptu make_stimuli.py ve stejném adresáři."""
    spec = importlib.util.spec_from_file_location("make_stimuli", HERE / "make_stimuli.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.stimuli()


def make(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vrátí tabulky obou měření (tep dvěma metodami, hodnocení dvojic úseček)."""
    rng = np.random.default_rng(seed)
    oximeter = np.round(rng.normal(PULSE_MEAN, PULSE_SD, PULSE_N)).astype(int)
    noisy = oximeter + PALPATION_BIAS + rng.normal(0.0, PALPATION_SD, PULSE_N)
    palpation = (2 * np.round(noisy / 2.0)).astype(int)
    methods = pd.DataFrame({"measurement_id": np.arange(1, PULSE_N + 1),
                            "method_a": palpation, "method_b": oximeter})
    pairs = _stimuli()
    difference = (pairs["length_a_mm"] - pairs["length_b_mm"]).to_numpy(dtype=float)
    side = np.where(pairs["fins_out"] == "A", 1.0, -1.0)
    raters = [((difference + ILLUSION * side + rng.normal(0.0, RATER_SD, difference.size))
               > 0).astype(int) for _ in range(2)]
    rating = pd.DataFrame({"measurement_id": pairs["item"], "rater_1": raters[0],
                           "rater_2": raters[1], "truth": pairs["truth"]})
    return methods, rating


if __name__ == "__main__":
    methods, rating = make()
    methods.to_csv(HERE / "measurement_methods_example.csv", index=False, lineterminator="\n")
    rating.to_csv(HERE / "measurement_rating_example.csv", index=False, lineterminator="\n")
    print(methods.to_string(index=False))
    print(rating.to_string(index=False))
