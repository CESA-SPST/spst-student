"""Vyrobí list s Müllerovou-Lyerovou iluzí pro hodnocení shody dvou hodnotitelů;
spuštění z adresáře cvičení: python data/make_stimuli.py [--seed SEED] [--output SOUBOR]

Bez parametrů vyrobí ukázkový list ``data/muller_lyer_sheet.png`` (seed ``SEED`` níže),
ke kterému patří syntetická ukázka ``data/measurement_rating_example.csv``. List pro
hodinu se vyrábí týmž skriptem s jiným seedem, aby ukázková data neprozrazovala
skutečnost; ten seed a klíč k listu má jen vyučující.

List (A4 na výšku, 150 dpi) má 15 dvojic vodorovných úseček A (nahoře) a B (dole).
Jedna úsečka dvojice má šipky obrácené ven (>—<, působí delší), druhá šipky dovnitř
(<—>, působí kratší). Délky jsou v milimetrech při tisku ve skutečné velikosti (100 %):
délka B je celé číslo z intervalu [BASE_MIN; BASE_MAX], rozdíl A − B je jedna z hodnot
DIFFERENCES a šipky ven má úsečka A, nebo B. Dvojice se vybírají bez opakování ze všech
kombinací (délka B, rozdíl, úsečka se šipkami ven), takže se žádná dvojice na listu
neopakuje. Odpověď na otázku „Je úsečka A delší než B?“ podle pravítka (sloupec
``truth``) je 1, když A − B > 0.

Funkce ``stimuli()`` vrací tabulku dvojic; ``data/make_example.py`` z ní bere
skutečnost pro syntetickou ukázku hodnocení.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SEED = 20261211
ITEMS = 15
BASE_MIN, BASE_MAX = 46, 58                 # délka úsečky B [mm]
DIFFERENCES = (-6, -4, -3, 3, 4, 6)         # A − B [mm]
FIN = 9.0                                   # délka šipky [mm]
ANGLE = np.deg2rad(35.0)                    # úhel šipky od úsečky
PAGE = (210.0, 297.0)                       # A4 [mm]
DPI = 150
HERE = Path(__file__).resolve().parent


def stimuli(seed: int = SEED) -> pd.DataFrame:
    """Vrátí tabulku dvojic: ``item``, délky ``length_a_mm`` a ``length_b_mm``, ``fins_out``
    (``A`` nebo ``B``: úsečka se šipkami ven) a ``truth`` (1, když A je delší). Dvojice
    jsou navzájem různé (výběr bez vracení ze všech kombinací)."""
    rng = np.random.default_rng(seed)
    bases = np.arange(BASE_MIN, BASE_MAX + 1)
    combos = [(b, d, f) for b in bases for d in DIFFERENCES for f in ("A", "B")]
    chosen = [combos[i] for i in rng.choice(len(combos), size=ITEMS, replace=False)]
    base = np.array([c[0] for c in chosen])
    diff = np.array([c[1] for c in chosen])
    fins_out = np.array([c[2] for c in chosen])
    return pd.DataFrame({"item": np.arange(1, ITEMS + 1), "length_a_mm": base + diff,
                         "length_b_mm": base, "fins_out": fins_out,
                         "truth": (diff > 0).astype(int)})


def _segment(ax, centre_x: float, y: float, length: float, outward: bool) -> None:
    """Vodorovná úsečka délky ``length`` se šipkami ven (``outward``) nebo dovnitř."""
    left, right = centre_x - length / 2.0, centre_x + length / 2.0
    ax.plot([left, right], [y, y], color="black", linewidth=1.2)
    dx, dy = FIN * np.cos(ANGLE), FIN * np.sin(ANGLE)
    for end, direction in ((left, -1.0), (right, 1.0)):
        tip = end + direction * dx if outward else end - direction * dx
        for sign in (-1.0, 1.0):
            ax.plot([end, tip], [y, y + sign * dy], color="black", linewidth=1.2)


def draw_sheet(table: pd.DataFrame, path: Path) -> Path:
    """Nakreslí list dvojic do souboru ``path`` (souřadnice v milimetrech)."""
    fig = plt.figure(figsize=(PAGE[0] / 25.4, PAGE[1] / 25.4))
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0.0, PAGE[0])
    ax.set_ylim(PAGE[1], 0.0)
    ax.axis("off")
    ax.text(PAGE[0] / 2.0, 14.0, "Je úsečka A delší než úsečka B? Zapište ano (1), nebo ne (0).",
            ha="center", va="center", fontsize=11)
    ax.text(PAGE[0] / 2.0, 21.0, "Tiskněte ve skutečné velikosti (100 %). Délky neměřte, "
            "dokud nejsou zapsána obě hodnocení.", ha="center", va="center", fontsize=8)
    for k, row in table.iterrows():
        column, line = divmod(k, 8)
        centre_x = 60.0 + 95.0 * column
        top = 36.0 + 32.0 * line
        ax.text(centre_x - 51.0, top + 6.5, f"{row['item']}", ha="center", va="center",
                fontsize=11, fontweight="bold")
        for label, y, length in (("A", top, row["length_a_mm"]),
                                 ("B", top + 13.0, row["length_b_mm"])):
            ax.text(centre_x - 44.0, y, label, ha="center", va="center", fontsize=10)
            _segment(ax, centre_x, y, float(length), row["fins_out"] == label)
    path = Path(path)
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="List s Müllerovou-Lyerovou iluzí.")
    parser.add_argument("--seed", type=int, default=SEED, help="seed výběru dvojic")
    parser.add_argument("--output", type=Path, default=HERE / "muller_lyer_sheet.png",
                        help="výstupní soubor PNG")
    args = parser.parse_args(argv)
    table = stimuli(args.seed)
    print(table.to_string(index=False))
    print(f"Uloženo: {draw_sheet(table, args.output)}")


if __name__ == "__main__":
    main()
