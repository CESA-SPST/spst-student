"""Vyrobí syntetická ukázková data obou měření (seed níže); spuštění z adresáře
cvičení: python data/make_example.py

- measurement_throw_example.csv: 20 osob, každá jeden hod šipkou na terč
  dominantní a jeden nedominantní rukou (1 = zásah, 0 = mine); dvojice výsledků
  z multinomického rozdělení s pravděpodobnostmi THROW_PAIRS (oba zásah, zásah jen
  dominantní, zásah jen nedominantní, oba mine). Ke každému hodu se pak druhým
  generátorem (seed [SEED, 1]) zvolí vzdálenost hrotu od středu v cm s rozlišením 0,5 cm:
  u zásahu rovnoměrně po kruhu o poloměru HIT_RADIUS_CM (zaokrouhleno dolů), u mine
  s pravděpodobností OFF_BOARD šipka mimo terč (vzdálenost se nezapisuje, zásah 0),
  jinak rovnoměrně od HIT_RADIUS_CM + 0,5 do MISS_MAX_CM. Sloupce zásahu jsou prázdné
  všude, kde je zapsaná vzdálenost; pipeline je odvodí podle throw.hit_radius_cm.
- measurement_laterality_example.csv: 24 osob, dominantní ruka P s pravděpodobností
  0,85, dominantní oko P s pravděpodobností 0,7 u praváků a 0,35 u leváků.

Data jsou syntetická; tvar odpovídá šablonám measurement_throw_template.csv
a measurement_laterality_template.csv. Pravděpodobnosti a vzdálenosti jsou zvolené jen
pro ukázku a nepředpovídají výsledek měření.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261214
THROW_N = 20
THROW_PAIRS = (0.35, 0.35, 0.05, 0.25)      # (1, 1), (1, 0), (0, 1), (0, 0)
HIT_RADIUS_CM = 10.0                        # poloměr zásahu (throw.hit_radius_cm)
OFF_BOARD = 0.2                             # P(šipka mimo terč | mine)
MISS_MAX_CM = 20.0                          # největší vzdálenost zabodnuté šipky mimo R
LATERALITY_N = 24
RIGHT_HAND = 0.85
RIGHT_EYE = {"P": 0.7, "L": 0.35}           # P(oko P | ruka)
HERE = Path(__file__).resolve().parent


def distances(hits: np.ndarray, rng: np.random.Generator) -> tuple[list[str], list[str]]:
    """Texty sloupců zásahu a vzdálenosti [cm] pro zásahy ``hits`` (1 zásah, 0 mine)."""
    hit_text, distance_text = [], []
    for hit in hits:
        if hit:
            value = np.floor(2 * HIT_RADIUS_CM * np.sqrt(rng.random())) / 2
        elif rng.random() < OFF_BOARD:
            hit_text.append("0")
            distance_text.append("")
            continue
        else:
            value = np.round(2 * rng.uniform(HIT_RADIUS_CM + 0.5, MISS_MAX_CM)) / 2
        hit_text.append("")
        distance_text.append(f"{value:.1f}")
    return hit_text, distance_text


def make(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vrátí tabulky obou měření (hody, lateralita)."""
    rng = np.random.default_rng(seed)
    kinds = rng.choice(4, size=THROW_N, p=THROW_PAIRS)
    dominant = np.where(kinds <= 1, 1, 0)
    nondominant = np.where((kinds == 0) | (kinds == 2), 1, 0)
    distance_rng = np.random.default_rng([seed, 1])
    hit_text, distance_text = {}, {}
    for name, hits in (("dominant", dominant), ("nondominant", nondominant)):
        hit_text[name], distance_text[name] = distances(hits, distance_rng)
    throw = pd.DataFrame({"measurement_id": np.arange(1, THROW_N + 1),
                          "dominant_hit": hit_text["dominant"],
                          "nondominant_hit": hit_text["nondominant"],
                          "dominant_distance_cm": distance_text["dominant"],
                          "nondominant_distance_cm": distance_text["nondominant"]})
    hands = np.where(rng.random(LATERALITY_N) < RIGHT_HAND, "P", "L")
    eyes = np.array([("P" if rng.random() < RIGHT_EYE[hand] else "L") for hand in hands])
    laterality = pd.DataFrame({"measurement_id": np.arange(1, LATERALITY_N + 1),
                               "hand": hands, "eye": eyes})
    return throw, laterality


if __name__ == "__main__":
    throw, laterality = make()
    throw.to_csv(HERE / "measurement_throw_example.csv", index=False, lineterminator="\n")
    laterality.to_csv(HERE / "measurement_laterality_example.csv", index=False,
                      lineterminator="\n")
    print(throw.to_string(index=False))
    print(laterality.to_string(index=False))
