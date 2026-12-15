"""Vyrobí syntetická ukázková data měření (seed níže); spuštění z adresáře cvičení:
python data/make_example.py

- measurement_sprint_example.csv: sprint na 30 m měřený ručními stopkami, 20 osob,
  čas v s (rozlišení 0,01 s). Časy jsou 4 s + lognormální složka (zešikmení doprava:
  pomalejších běžců je málo, ale jsou pomalejší výrazně). Hodnota osoby 7 obsahuje
  záměrnou hrubou chybu: místo 4,63 s je zapsáno 6,63 s (chybně přečtená číslice).
- measurement_ruler_example.csv: reakční doba metodou padajícího pravítka, jeden
  dobrovolník, 10 pokusů, dráha pádu v cm (rozlišení 0,5 cm). Reakční doby jsou
  z N(0,19; 0,02²) s, dráha d = g·t²/2 se zaokrouhlí na 0,5 cm. Pokus 7 je záměrně
  nechycený (prázdná hodnota, pravítko propadlo).

Data jsou syntetická; tvar odpovídá šablonám measurement_*_template.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261210
HERE = Path(__file__).resolve().parent
G = 9.81                    # tíhové zrychlení [m/s²]


def make(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vrátí tabulky sprintu a pravítka."""
    rng = np.random.default_rng(seed)
    sprint = np.round(4.0 + rng.lognormal(np.log(0.9), 0.4, size=20), 2)
    sprint[6] = round(sprint[6] + 2.0, 2)              # hrubá chyba zápisu (osoba 7)
    reaction = rng.normal(0.19, 0.02, size=10)
    drop = np.round(G * reaction ** 2 / 2 * 100 * 2) / 2
    drop_text = [f"{value:g}" for value in drop]
    drop_text[6] = ""                                   # pokus 7: pravítko nechyceno
    sprints = pd.DataFrame({"measurement_id": np.arange(1, 21),
                            "time_s": [f"{value:.2f}" for value in sprint]})
    rulers = pd.DataFrame({"measurement_id": np.ones(10, dtype=int),
                           "trial": np.arange(1, 11), "drop_cm": drop_text})
    return sprints, rulers


if __name__ == "__main__":
    sprints, rulers = make()
    sprints.to_csv(HERE / "measurement_sprint_example.csv", index=False, lineterminator="\n")
    rulers.to_csv(HERE / "measurement_ruler_example.csv", index=False, lineterminator="\n")
    print(sprints.to_string(index=False))
    print(rulers.to_string(index=False))
