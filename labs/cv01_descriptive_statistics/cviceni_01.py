# -*- coding: utf-8 -*-

"""
Created on 10. 12. 2026 at 14:05:00

Author: Richard Redina
Email: 195715@vut.cz
Affiliation:
         International Clinical Research Center, Brno
         Brno University of Technology, Brno
GitHub: RicRedi

(._.)
 <|>
_/|_

Description:
    Cvičení 1: data a popisná statistika. Celé cvičení je v tomto jediném souboru;
    nastavení jsou konstanty na jeho začátku (sekce Nastavení).

    Fáze:
        1. Data a typy proměnných: veřejná data Palmer Penguins (DATA_SOURCE = "public"),
           nebo měření z hodiny (DATA_SOURCE = "board"); četnosti kategoriálních
           a diskrétních proměnných.
        2. Čištění dat: chybějící a nemožné hodnoty, protokol čištění (úkol clean_values).
        3. Průměr, rozptyl a směrodatná odchylka (úkoly mean a var).
        4. Kvantily, robustní míry a odlehlé hodnoty (úkoly quantile, iqr a mad).
        5. Grafy: histogram, krabicový graf a empirická distribuční funkce.
        6. Kontrola funkcí: vaše funkce proti hotovým funkcím numpy a scipy.

    Nedokončená funkce vypíše hlášku Úkol, fáze, které ji potřebují, se přeskočí
    a ostatní fáze pokračují. Funkce mean, var, quantile, iqr a mad přenesete ve
    cvičení 2 do knihovny spst-lib (README, sekce Knihovna spst-lib).

    Spuštění z adresáře cvičení: python cviceni_01.py
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

try:
    import matplotlib

    matplotlib.use("Agg")       # grafy se jen ukládají do souborů

    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    from matplotlib.ticker import FuncFormatter
    from scipy import stats
except Exception as e:      # chybějící balík: python -m pip install -r requirements.txt
    print(f"[CHYBA IMPORTU] {type(e).__name__}: {e}")
    sys.exit(1)

# =========================================================================================
# Nastavení: chcete-li vyzkoušet jinou variantu, měňte tyto konstanty, ne kód níže.
# =========================================================================================

DATA_SOURCE = "public"      # public = Palmer Penguins | board = měření z hodiny (data/own)
PUBLIC_SPECIES = "Adelie"   # druh tučňáka: "Adelie" | "Chinstrap" | "Gentoo" | None = všechny
QUANTILE_METHOD = "linear"  # konvence kvantilů pro meze odlehlých hodnot: linear | weibull
OUTLIER_FACTOR = 1.5        # meze odlehlých hodnot Q1 − k·IQR a Q3 + k·IQR (krabicový graf)
HIST_BINS = "auto"          # třídy histogramu: počet (např. 10), nebo pravidlo numpy ("auto")
CHECK_RTOL = 1e-9           # kontrola funkcí: největší povolený relativní rozdíl
CHECK_ATOL = 1e-12          # kontrola funkcí: menší absolutní rozdíl je shoda (šum kolem 0)

HERE = Path(__file__).resolve().parent
OWN_FILE = HERE / "data" / "own" / "measurement.csv"       # data z hodiny (git je ignoruje)
EXAMPLE_FILE = HERE / "data" / "measurement_example.csv"   # syntetická ukázka stejného tvaru
GRAPHS_DIR = HERE / "graphs"                               # adresář grafů


@dataclass(frozen=True)
class Variable:
    """Proměnná datové sady: typ, škála, jednotka a pravidla čištění (README, sekce 5.1
    a 5.7). ``limits`` je přípustný rozsah [low; high] numerické proměnné stanovený před
    analýzou; ``None`` znamená, že se proměnná popisuje jen četnostmi."""

    column: str
    label: str
    kind: str               # kategoriální | diskrétní | spojitá | identifikátor
    scale: str              # nominální | ordinální | intervalová | poměrová | —
    unit: str = ""
    limits: tuple[float, float] | None = None
    integer: bool = False   # přípustné jsou jen celá čísla (počty)


# Palmer Penguins: délky a hmotnost nemohou být záporné.
PUBLIC_VARIABLES = (
    Variable("species", "druh", "kategoriální", "nominální"),
    Variable("island", "ostrov", "kategoriální", "nominální"),
    Variable("bill_length_mm", "délka zobáku", "spojitá", "poměrová", "mm", (0.0, math.inf)),
    Variable("bill_depth_mm", "hloubka zobáku", "spojitá", "poměrová", "mm", (0.0, math.inf)),
    Variable("flipper_length_mm", "délka ploutve", "spojitá", "poměrová", "mm",
             (0.0, math.inf)),
    Variable("body_mass_g", "hmotnost", "spojitá", "poměrová", "g", (0.0, math.inf)),
    Variable("sex", "pohlaví", "kategoriální", "nominální"),
    Variable("year", "rok měření", "diskrétní", "intervalová"),
)
# Měření z hodiny (README, sekce Měření): rozsahy pro čištění podle protokolu měření.
BOARD_VARIABLES = (
    Variable("measurement_id", "pořadové číslo měření", "identifikátor", "—"),
    Variable("foot_length_cm", "délka chodidla", "spojitá", "poměrová", "cm", (10.0, 40.0)),
    Variable("dominant_hand", "dominantní ruka", "kategoriální", "nominální"),
    Variable("siblings", "počet sourozenců", "diskrétní", "poměrová", "", (0.0, 20.0), True),
)
PLOT_COLUMNS = {"public": "flipper_length_mm", "board": "foot_length_cm"}   # proměnná do grafů


# =========================================================================================
# Studentské funkce. Funkce mean, var, quantile, iqr a mad jsou budoucí modul
# spst_lib/describe.py: ve cvičení 2 je zkopírujete do knihovny spst-lib.
# =========================================================================================

QUANTILE_METHODS = ("linear", "weibull")


def as_sample(x: np.ndarray, min_size: int) -> np.ndarray:
    """Převede výběr na jednorozměrné pole typu float a ověří jeho rozsah (předvyplněné).

    Vyvolá ``ValueError``, pokud výběr není jednorozměrný, má méně než ``min_size``
    hodnot nebo obsahuje chybějící či nekonečnou hodnotu."""
    sample = np.asarray(x, dtype=float)
    if sample.ndim != 1:
        raise ValueError("Výběr musí být jednorozměrné pole.")
    if sample.size < min_size:
        raise ValueError(f"Výběr musí mít aspoň {min_size} hodnot(y), má {sample.size}.")
    if not np.all(np.isfinite(sample)):
        raise ValueError("Výběr obsahuje chybějící nebo nekonečné hodnoty.")
    return sample


@dataclass(frozen=True)
class CleanedValues:
    """Výsledek čištění jedné numerické proměnné (předvyplněné)."""

    values: np.ndarray      # ponechané hodnoty (bez chybějících a nemožných)
    missing: int            # počet chybějících hodnot (NaN)
    impossible: np.ndarray  # nemožné hodnoty, které se vynechaly (pro protokol)


def clean_values(values: np.ndarray, low: float, high: float,
                 integer: bool = False) -> CleanedValues:
    """Vrátí výsledek čištění jedné proměnné podle předem stanovených pravidel
    (README, sekce 5.7).

    - chybějící hodnota (``NaN``) se vynechá a započítá do ``missing``;
    - hodnota mimo přípustný rozsah [low; high] je nemožná, vynechá se a uloží do
      ``impossible``; při ``integer=True`` je nemožná i hodnota, která není celé číslo;
    - ostatní hodnoty se ponechají v původním pořadí (``values``). Odlehlé hodnoty se
      zde nevynechávají.

    Parametry:
        values: jednorozměrné pole hodnot, chybějící hodnota je ``NaN``.
        low, high: přípustný rozsah včetně mezí (``math.inf`` = bez horní meze).
        integer: přípustná jsou jen celá čísla (počty).
    """
    data = np.asarray(values, dtype=float)
    if data.ndim != 1:
        raise ValueError("Hodnoty musí být jednorozměrné pole.")
    if not low <= high:
        raise ValueError(f"Přípustný rozsah [{low}; {high}] je prázdný.")
    # assert  Ověřte, že missing + počet nemožných + počet ponechaných == data.size
    # assert  Ověřte, že všechny ponechané hodnoty leží v intervalu [low; high]
    raise NotImplementedError(
        "Úkol: Doplňte čištění chybějících a nemožných hodnot "
        "(cviceni_01.py, funkce clean_values; README, sekce 5.7).")


def mean(x: np.ndarray) -> float:
    """Vrátí výběrový průměr x̄ = (1/n)·Σ xᵢ (README, sekce 5.2).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
    """
    sample = as_sample(x, 1)
    # assert  Ověřte, že průměr leží mezi nejmenší a největší hodnotou výběru
    raise NotImplementedError(
        "Úkol: Doplňte výběrový průměr (cviceni_01.py, funkce mean; README, sekce 5.2).")


def var(x: np.ndarray, ddof: int = 1) -> float:
    """Vrátí výběrový rozptyl s² = Σ (xᵢ − x̄)² / (n − ddof) (README, sekce 5.3).

    Výchozí ``ddof = 1`` dává výběrový rozptyl (nestranný odhad rozptylu σ²); pozor,
    ``numpy.var`` má výchozí ``ddof = 0``.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n > ddof.
        ddof: počet stupňů volnosti odečtený od n (0 nebo 1).
    """
    if ddof not in (0, 1):
        raise ValueError("Parametr ddof musí být 0, nebo 1.")
    sample = as_sample(x, ddof + 1)
    # assert  Ověřte, že rozptyl konstantního výběru je nulový
    # assert  Ověřte, že rozptyl s ddof = 1 je větší než s ddof = 0 (pro nekonstantní výběr)
    raise NotImplementedError(
        "Úkol: Doplňte výběrový rozptyl (cviceni_01.py, funkce var; README, sekce 5.3).")


def quantile(x: np.ndarray, q: float, method: str = "linear") -> float:
    """Vrátí výběrový kvantil řádu q zvolenou konvencí (README, sekce 5.4), shodně
    s ``numpy.quantile(x, q, method=method)``.

    Pro seřazené hodnoty x₍₁₎ ≤ … ≤ x₍ₙ₎ je poloha h (číslováno od 1)
        linear:  h = (n − 1)·q + 1,
        weibull: h = (n + 1)·q, omezená na interval [1; n],
    a kvantil je lineární interpolace Q = x₍ₖ₎ + (h − k)·(x₍ₖ₊₁₎ − x₍ₖ₎), k = ⌊h⌋.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
        q: řád kvantilu v intervalu [0; 1] (0,5 = medián, 0,25 a 0,75 = kvartily).
        method: konvence "linear" (výchozí v numpy a pandas), nebo "weibull".
    """
    if method not in QUANTILE_METHODS:
        raise ValueError(f"Konvence kvantilu musí být jedna z {QUANTILE_METHODS}, "
                         f"zadáno {method!r}.")
    if not 0.0 <= q <= 1.0:
        raise ValueError(f"Řád kvantilu musí ležet v intervalu [0; 1], zadáno {q!r}.")
    sample = as_sample(x, 1)
    # assert  Ověřte, že quantile(x, 0) == min(x) a quantile(x, 1) == max(x)
    # assert  Ověřte, že pro lichý rozsah je medián prostřední hodnota seřazeného výběru
    raise NotImplementedError(
        "Úkol: Doplňte výběrový kvantil (cviceni_01.py, funkce quantile; README, sekce 5.4).")


def iqr(x: np.ndarray, method: str = "linear") -> float:
    """Vrátí mezikvartilové rozpětí IQR = Q₃ − Q₁ (README, sekce 5.5); kvartily funkcí
    ``quantile`` se zvolenou konvencí.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
        method: konvence kvantilu, "linear", nebo "weibull".
    """
    sample = as_sample(x, 1)
    # assert  Ověřte, že IQR je nezáporné
    raise NotImplementedError(
        "Úkol: Doplňte mezikvartilové rozpětí (cviceni_01.py, funkce iqr; README, sekce 5.5).")


def mad(x: np.ndarray) -> float:
    """Vrátí medián absolutních odchylek od mediánu MAD = med |xᵢ − med x|
    (README, sekce 5.5), bez škálovací konstanty, shodně se
    ``scipy.stats.median_abs_deviation(x)``. Medián je ``quantile(·, 0.5)``.

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
    """
    sample = as_sample(x, 1)
    # assert  Ověřte, že MAD se nezmění, když největší hodnotu výběru desetkrát zvětšíte (n ≥ 3)
    raise NotImplementedError(
        "Úkol: Doplňte medián absolutních odchylek (cviceni_01.py, funkce mad; "
        "README, sekce 5.5).")


# =========================================================================================
# Rozšiřující úkoly (nepovinné; README, sekce Rozšiřující úkoly). Pipeline je nevolá,
# ověřují je testy třídy TestExtensions.
# =========================================================================================


def trimmed_mean(x: np.ndarray, proportion: float = 0.1) -> float:
    """Vrátí useknutý průměr: z každého konce seřazeného výběru se vynechá
    ⌊proportion·n⌋ hodnot a ze zbytku se spočítá průměr funkcí ``mean``
    (jako ``scipy.stats.trim_mean``).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 1.
        proportion: podíl vynechaný na každém konci, 0 ≤ proportion < 0,5.
    """
    if not 0.0 <= proportion < 0.5:
        raise ValueError(f"Podíl musí ležet v intervalu [0; 0,5), zadáno {proportion!r}.")
    sample = as_sample(x, 1)
    # assert  Ověřte, že pro proportion = 0 je výsledek roven průměru
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte useknutý průměr (cviceni_01.py, funkce trimmed_mean; "
        "README, úkol R1).")


def skewness(x: np.ndarray) -> float:
    """Vrátí výběrovou šikmost g₁ = m₃ / m₂^(3/2), kde mₖ = (1/n)·Σ (xᵢ − x̄)ᵏ
    (jako ``scipy.stats.skew`` s ``bias=True``).

    Parametry:
        x: jednorozměrný výběr bez chybějících hodnot, n ≥ 2, s nenulovým rozptylem.
    """
    sample = as_sample(x, 2)
    if np.ptp(sample) == 0:
        raise ValueError("Výběr má nulový rozptyl; šikmost není definovaná.")
    # assert  Ověřte, že šikmost symetrického výběru (např. 1, 2, 3) je nulová
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte výběrovou šikmost (cviceni_01.py, funkce skewness; "
        "README, úkol R2).")


def frequency_mean_var(values: np.ndarray, counts: np.ndarray,
                       ddof: int = 1) -> tuple[float, float]:
    """Vrátí průměr a rozptyl z tabulky četností: hodnota xⱼ se ve výběru vyskytuje
    nⱼ-krát, n = Σ nⱼ,
        x̄ = Σ nⱼ·xⱼ / n,   s² = Σ nⱼ·(xⱼ − x̄)² / (n − ddof).

    Parametry:
        values: různé hodnoty xⱼ (např. počty sourozenců 0, 1, 2, 3).
        counts: četnosti nⱼ ≥ 0 (celá čísla) ve stejném pořadí.
        ddof: 0 nebo 1 jako u funkce ``var``.
    """
    xs, ns = as_sample(values, 1), as_sample(counts, 1)
    if xs.size != ns.size or np.any(ns < 0) or np.any(ns != np.round(ns)):
        raise ValueError("Četnosti musí být nezáporná celá čísla, jedna ke každé hodnotě.")
    if ddof not in (0, 1) or ns.sum() <= ddof:
        raise ValueError("Parametr ddof musí být 0, nebo 1, a menší než součet četností.")
    # assert  Ověřte, že výsledek je stejný jako mean a var výběru, kde se xⱼ opakuje nⱼ-krát
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte průměr a rozptyl z tabulky četností "
        "(cviceni_01.py, funkce frequency_mean_var; README, úkol R3).")


# =========================================================================================
# Předvyplněné pomocné funkce (neupravujte): hlášky, načtení dat, grafy, kontrola funkcí.
# =========================================================================================

WIDTH = 60
SOURCES = ("public", "board")
SPECIES = ("Adelie", "Chinstrap", "Gentoo")
BIN_RULES = ("auto", "fd", "doane", "scott", "stone", "rice", "sturges", "sqrt")
# Malé výběry pro kontrolu funkcí (fáze 6): sudý rozsah se shodami, lichý rozsah.
CHECK_SMALL = (np.array([2.0, 2.0, 3.0, 5.0, 8.0, 13.0]),
               np.array([4.7, 3.1, 9.5, 2.2, 4.7]))
CHECK_ORDERS = (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0)


@dataclass(frozen=True)
class Settings:
    """Nastavení jednoho běhu (z konstant na začátku souboru, ``settings_from_constants``)."""

    source: str
    species: str | None
    quantile_method: str
    outlier_factor: float
    hist_bins: int | str
    check_rtol: float
    check_atol: float
    own_file: Path
    example_file: Path
    graphs_dir: Path


def settings_from_constants() -> Settings:
    """Nastavení z konstant na začátku souboru (čtou se až při volání)."""
    return Settings(DATA_SOURCE, PUBLIC_SPECIES, QUANTILE_METHOD, OUTLIER_FACTOR, HIST_BINS,
                    CHECK_RTOL, CHECK_ATOL, OWN_FILE, EXAMPLE_FILE, GRAPHS_DIR)


def check_settings(cfg: Settings) -> None:
    """Ověří nastavení; při chybě vyvolá ValueError se jménem konstanty."""
    if cfg.source not in SOURCES:
        raise ValueError(f"DATA_SOURCE: povolené hodnoty {SOURCES}, zadáno {cfg.source!r}.")
    if cfg.species is not None and cfg.species not in SPECIES:
        raise ValueError(f"PUBLIC_SPECIES: povolené hodnoty {SPECIES} nebo None, "
                         f"zadáno {cfg.species!r}.")
    if cfg.quantile_method not in QUANTILE_METHODS:
        raise ValueError(f"QUANTILE_METHOD: povolené hodnoty {QUANTILE_METHODS}, "
                         f"zadáno {cfg.quantile_method!r}.")
    if isinstance(cfg.outlier_factor, bool) or not isinstance(cfg.outlier_factor, (int, float)) \
            or not 0 < cfg.outlier_factor < math.inf:
        raise ValueError(f"OUTLIER_FACTOR: očekáváno kladné číslo, zadáno {cfg.outlier_factor!r}.")
    bins = cfg.hist_bins
    if not ((isinstance(bins, int) and not isinstance(bins, bool) and bins >= 1)
            or bins in BIN_RULES):
        raise ValueError(f"HIST_BINS: očekáván počet tříd ≥ 1 nebo pravidlo {BIN_RULES}, "
                         f"zadáno {bins!r}.")
    if not (0 < cfg.check_rtol < 1 and 0 <= cfg.check_atol < 1):
        raise ValueError("CHECK_RTOL a CHECK_ATOL: očekávány tolerance v intervalu (0; 1).")


def banner(title: str) -> None:
    """Vypíše nadpis oddělený řádky ``=``."""
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def report_implementation_error(exc: BaseException) -> None:
    """Chyba ve studentském kódu (jiná výjimka než ``NotImplementedError``)."""
    print(f"[CHYBA IMPLEMENTACE] {type(exc).__name__}: {exc}")


def report_data_error(exc: BaseException) -> None:
    """Data nelze načíst (chybějící soubor, chybná hodnota)."""
    print(f"[CHYBA DAT] {exc}")


def report_skipped(reason: str) -> None:
    """Fáze se přeskočila, protože jí chybí výsledek předchozí fáze."""
    print(f"[PRESKOCENO] {reason}")


class UnfinishedTasks:
    """Nedokončené úkoly za jeden běh pipeline (záložní výpočet není). Hláška
    ``[NENI HOTOVO] Úkol: …`` se vypíše jen při prvním výskytu; každá přeskočená fáze
    vypíše ``[PRESKOCENO]``."""

    def __init__(self) -> None:
        self.reported: list[str] = []

    def skip_phase(self, exc: NotImplementedError, phase: str) -> None:
        """Vypíše hlášku úkolu (poprvé) a přeskočení fáze ``phase``."""
        message = str(exc)
        if message not in self.reported:
            self.reported.append(message)
            print(f"[NENI HOTOVO] {message}")
            report_skipped(f"{phase}: výpočet nepokračuje, chybí funkce z úkolu výše.")
        else:
            report_skipped(f"{phase}: výpočet nepokračuje, chybí funkce z nedokončeného "
                           "úkolu (hláška [NENI HOTOVO] výše).")


def fmt(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou tečkou (výpis, formát Pythonu)."""
    if math.isinf(value) or math.isnan(value):
        return str(value)
    if value != 0 and abs(value) < 1e-4:
        return f"{value:.{digits - 1}e}"
    return f"{value:#.{digits}g}".rstrip(".")


@dataclass(frozen=True)
class Dataset:
    """Načtená data: tabulka, popis proměnných a zdroje pro výpis."""

    frame: pd.DataFrame
    variables: tuple[Variable, ...]
    label: str
    plot_column: str
    notice: str | None = None       # upozornění, např. použití ukázkových dat

    @property
    def numeric(self) -> tuple[Variable, ...]:
        """Numerické proměnné, které se čistí a popisují mírami polohy a variability."""
        return tuple(v for v in self.variables if v.limits is not None)


def load_public(species: str | None) -> Dataset:
    """Palmer Penguins z balíku palmerpenguins (Horst, Hill a Gorman 2020; data Gorman,
    Williams a Fraser 2014), volitelně jen jeden druh. Data jsou součástí balíku."""
    from palmerpenguins import load_penguins

    frame = load_penguins()
    label = "Palmer Penguins (balík palmerpenguins)"
    if species is not None:
        frame = frame[frame["species"] == species].reset_index(drop=True)
        label += f", druh {species}"
    return Dataset(frame, PUBLIC_VARIABLES, label, PLOT_COLUMNS["public"])


def read_measurement(path: Path) -> pd.DataFrame:
    """Přečte měření z hodiny ve tvaru šablony ``data/measurement_template.csv``.

    Prázdná buňka je chybějící hodnota. Vyvolá ``ValueError``, pokud chybí sloupec
    šablony, soubor nemá žádný řádek nebo numerická buňka obsahuje text (např. desetinnou
    čárku místo tečky)."""
    path = Path(path)
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    columns = [v.column for v in BOARD_VARIABLES]
    missing = [c for c in columns if c not in frame.columns]
    if missing:
        raise ValueError(f"Soubor {path.name} nemá sloupce {missing} "
                         f"(sloupce šablony: {', '.join(columns)}).")
    if frame.empty:
        raise ValueError(f"Soubor {path.name} neobsahuje žádné měření.")
    frame = frame[columns].apply(lambda col: col.str.strip()).replace("", None)
    for variable in BOARD_VARIABLES:
        if variable.limits is None and variable.kind != "identifikátor":
            continue
        text = frame[variable.column]
        numbers = pd.to_numeric(text, errors="coerce")
        wrong = numbers.isna() & text.notna()
        if wrong.any():
            rows = [int(i) + 2 for i in np.flatnonzero(wrong.to_numpy())]
            raise ValueError(f"Soubor {path.name}: sloupec {variable.column!r} obsahuje "
                             f"nečíselnou hodnotu na řádcích {rows} (desetinná tečka, "
                             "ne čárka).")
        frame[variable.column] = numbers.astype(float)
    return frame


def load_measurement(own_file: Path, example_file: Path) -> Dataset:
    """Měření z hodiny: ``own_file``, pokud existuje, jinak ``example_file``
    s upozorněním. Chybějící ukázkový soubor vyvolá ``FileNotFoundError``."""
    own_file, example_file = Path(own_file), Path(example_file)
    if own_file.is_file():
        return Dataset(read_measurement(own_file), BOARD_VARIABLES,
                       f"Měření z hodiny ({own_file.name})", PLOT_COLUMNS["board"])
    if not example_file.is_file():
        raise FileNotFoundError(f"Soubor s měřením {own_file.name} ani ukázka "
                                f"{example_file.name} neexistuje.")
    notice = (f"Upozornění: soubor data/own/{own_file.name} neexistuje, použijí se "
              f"syntetická ukázková data {example_file.name} (README, sekce Měření).")
    return Dataset(read_measurement(example_file), BOARD_VARIABLES,
                   f"Měření z hodiny ({example_file.name}, syntetická ukázka)",
                   PLOT_COLUMNS["board"], notice)


def comma(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou čárkou (popisky grafů)."""
    return f"{value:#.{digits}g}".rstrip(".").replace(".", ",")


COMMA = FuncFormatter(lambda value, _pos: f"{value:g}".replace(".", ","))


def plot_distribution(values: np.ndarray, variable: Variable, centre: float | None,
                      bins: int | str, path: Path) -> Path:
    """Histogram, krabicový graf (vousy do 1,5·IQR, konvence linear) a empirická
    distribuční funkce jedné proměnné; ``centre`` je průměr (svislá čára), je-li znám."""
    data = np.sort(np.asarray(values, dtype=float))
    name = f"{variable.label} [{variable.unit}]" if variable.unit else variable.label
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 3.8))
    axes[0].hist(data, bins=bins, color="tab:blue", edgecolor="white")
    axes[0].set_title("Histogram")
    axes[0].set_ylabel("četnost")
    axes[1].boxplot(data, orientation="horizontal", whis=1.5)
    axes[1].set_yticks([])
    axes[1].set_title("Krabicový graf")
    steps = np.arange(1, data.size + 1) / data.size
    axes[2].step(np.concatenate([[data[0]], data]), np.concatenate([[0.0], steps]),
                 where="post", color="tab:blue")
    axes[2].set_title("Empirická distribuční funkce")
    axes[2].set_ylabel("podíl hodnot ≤ x")
    if centre is not None:
        axes[0].axvline(centre, color="tab:red", linestyle="--",
                        label=f"průměr {comma(centre)}")
        axes[0].legend(frameon=False)
    for ax in axes:
        ax.set_xlabel(name)
        ax.xaxis.set_major_formatter(COMMA)
    axes[2].yaxis.set_major_formatter(COMMA)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


@dataclass(frozen=True)
class CheckCase:
    """Jedno porovnání: vaše funkce na pevném vstupu proti hotové funkci numpy/scipy."""

    function: str
    reference: str
    ours: Callable[[], object]
    expected: Callable[[], object]


@dataclass(frozen=True)
class CheckResult:
    """Výsledek kontroly jedné funkce ze všech jejích porovnání."""

    function: str
    reference: str
    status: str                 # shoda | rozdíl | není hotová | chyba
    difference: float           # největší relativní rozdíl (nan, když se nepočítal)
    cases: int
    message: str = ""


def difference(ours, reference, atol: float) -> float:
    """Největší relativní rozdíl |a − b| / max(|a|, |b|) po složkách; složka
    s |a − b| ≤ ``atol`` má rozdíl nulový (jako ``math.isclose``)."""
    a = np.asarray(ours, dtype=float).ravel()
    b = np.asarray(reference, dtype=float).ravel()
    if a.shape != b.shape or not np.all(np.isfinite(a)):
        return math.inf
    gap = np.abs(a - b)
    scale = np.maximum(np.abs(a), np.abs(b))
    relative = np.divide(gap, scale, out=np.zeros_like(gap), where=gap > atol)
    return float(np.max(relative)) if relative.size else 0.0


def check_functions(cases: list[CheckCase], rtol: float, atol: float) -> list[CheckResult]:
    """Vyhodnotí porovnání po funkcích (v pořadí prvního výskytu); u funkce, která
    vyvolá výjimku, se další porovnání neprovádějí."""
    groups: dict[str, list[CheckCase]] = {}
    for case in cases:
        groups.setdefault(case.function, []).append(case)
    results = []
    for function, group in groups.items():
        gaps: list[float] = []
        status, message = "", ""
        for case in group:
            try:
                value = case.ours()
            except NotImplementedError as exc:
                status, message = "není hotová", str(exc)
                break
            except Exception as exc:                      # noqa: BLE001 (kontrola)
                status, message = "chyba", f"{type(exc).__name__}: {exc}"
                break
            gaps.append(difference(value, case.expected(), atol))
        largest = max(gaps) if gaps and not status else math.nan
        if not status:
            status = "shoda" if largest <= rtol else "rozdíl"
        results.append(CheckResult(function, group[0].reference, status, largest, len(gaps),
                                   message))
    return results


def function_cases(lib, samples: dict[str, np.ndarray]) -> list[CheckCase]:
    """Porovnání funkcí ``mean``, ``var``, ``quantile``, ``iqr`` a ``mad`` (z ``lib``)
    s hotovými funkcemi numpy a scipy na výběrech ``samples``."""
    cases: list[CheckCase] = []
    for x in samples.values():
        cases.append(CheckCase("mean", "numpy.mean", lambda x=x: lib.mean(x),
                               lambda x=x: np.mean(x)))
        for ddof in (0, 1):
            cases.append(CheckCase("var", "numpy.var(x, ddof)",
                                   lambda x=x, d=ddof: lib.var(x, d),
                                   lambda x=x, d=ddof: np.var(x, ddof=d)))
        for method in QUANTILE_METHODS:
            cases.append(CheckCase(
                "quantile", "numpy.quantile(x, q, method)",
                lambda x=x, m=method: [lib.quantile(x, q, m) for q in CHECK_ORDERS],
                lambda x=x, m=method: np.quantile(x, CHECK_ORDERS, method=m)))
            cases.append(CheckCase(
                "iqr", "scipy.stats.iqr(x, interpolation=method)",
                lambda x=x, m=method: lib.iqr(x, m),
                lambda x=x, m=method: stats.iqr(x, interpolation=m)))
        cases.append(CheckCase("mad", "scipy.stats.median_abs_deviation",
                               lambda x=x: lib.mad(x),
                               lambda x=x: stats.median_abs_deviation(x)))
    order = ("mean", "var", "quantile", "iqr", "mad")
    return sorted(cases, key=lambda case: order.index(case.function))


def check_samples(example_file: Path) -> dict[str, np.ndarray]:
    """Pevné vstupy kontroly funkcí: ukázka délky chodidla, hmotnost všech tučňáků
    (chybějící hodnoty vynechá pandas) a dva malé výběry."""
    foot = pd.read_csv(example_file)["foot_length_cm"].dropna().to_numpy(dtype=float)
    from palmerpenguins import load_penguins

    mass = load_penguins()["body_mass_g"].dropna().to_numpy(dtype=float)
    return {"ukázka délky chodidla": foot, "hmotnost tučňáků": mass,
            "malý výběr (sudý rozsah)": CHECK_SMALL[0],
            "malý výběr (lichý rozsah)": CHECK_SMALL[1]}


# =========================================================================================
# Fáze pipeline (jízdní řád cvičení).
# =========================================================================================


def phase_1_data(cfg: Settings) -> Dataset | None:
    """Fáze 1 -- data podle DATA_SOURCE, typy proměnných a četnosti."""
    banner("Faze 1: Data a typy promennych")
    try:
        data = (load_public(cfg.species) if cfg.source == "public"
                else load_measurement(cfg.own_file, cfg.example_file))
    except (FileNotFoundError, ValueError) as exc:
        report_data_error(exc)
        return None
    print(f"Zdroj: {data.label}, záznamů: {len(data.frame)}")
    if data.notice:
        print(data.notice)
    print("Proměnné (sloupec, význam, typ, škála, jednotka):")
    for v in data.variables:
        print(f"  {v.column:<18} {v.label:<22} {v.kind:<13} {v.scale:<11} {v.unit}".rstrip())
    for v in data.variables:
        if v.kind not in ("kategoriální", "diskrétní"):
            continue
        column = data.frame[v.column]
        counts = column.value_counts(dropna=True).sort_index()
        parts = [f"{key:g}" if isinstance(key, float) else str(key) for key in counts.index]
        cells = [f"{name} {count} ({100 * count / len(column):.1f} %)"
                 for name, count in zip(parts, counts.to_numpy())]
        print(f"Četnosti {v.column}: " + ", ".join(cells)
              + f"; chybí {int(column.isna().sum())}")
    return data


def phase_2_cleaning(data: Dataset | None, lib,
                     tasks: UnfinishedTasks) -> dict[str, np.ndarray] | None:
    """Fáze 2 -- čištění numerických proměnných a protokol čištění (úkol clean_values)."""
    banner("Faze 2: Cisteni dat")
    if data is None:
        report_skipped("Fáze 2 nemá data z fáze 1.")
        return None
    try:
        cleaned, rows, notes = {}, [], []
        for v in data.numeric:
            low, high = v.limits
            result = lib.clean_values(data.frame[v.column].to_numpy(dtype=float), low, high,
                                      v.integer)
            cleaned[v.column] = result.values
            rule = f"[{low:g}; {high:g}]" + (f" {v.unit}" if v.unit else "")
            if v.integer:
                rule += ", celá čísla"
            rows.append(f"{v.column:<18} {len(data.frame):>7} {result.missing:>6} "
                        f"{result.impossible.size:>8} {result.values.size:>9}  {rule}")
            if result.impossible.size:
                notes.append(f"{v.column}: " + ", ".join(f"{x:g}" for x in result.impossible))
        print("Pravidla stanovená před analýzou: chybějící hodnota se vynechá; hodnota mimo "
              "přípustný rozsah je nemožná a vynechá se; odlehlé hodnoty se jen označí "
              "(fáze 4).")
        print(f"{'proměnná':<18} {'záznamů':>7} {'chybí':>6} {'nemožné':>8} "
              f"{'ponecháno':>9}  přípustný rozsah")
        print("\n".join(rows))
        print("Vynechané nemožné hodnoty: " + ("; ".join(notes) if notes else "žádné") + ".")
        return cleaned
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 2")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_3_moments(data: Dataset | None, cleaned: dict[str, np.ndarray] | None, lib,
                    tasks: UnfinishedTasks) -> dict[str, tuple[float, float]] | None:
    """Fáze 3 -- průměr, rozptyl a směrodatná odchylka (úkoly mean a var)."""
    banner("Faze 3: Prumer a rozptyl")
    if data is None or cleaned is None:
        report_skipped("Fáze 3 nemá vyčištěná data z fáze 2.")
        return None
    try:
        results, rows = {}, []
        for v in data.numeric:
            x = cleaned[v.column]
            centre, s2 = lib.mean(x), lib.var(x, 1)
            results[v.column] = (centre, s2)
            rows.append(f"{v.column:<18} {x.size:>4} {fmt(centre):>10} {fmt(s2):>10} "
                        f"{fmt(math.sqrt(s2)):>10} {fmt(lib.var(x, 0)):>10}")
        print(f"{'proměnná':<18} {'n':>4} {'průměr':>10} {'s² (n-1)':>10} {'s':>10} "
              f"{'s² (n)':>10}")
        print("\n".join(rows))
        return results
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 3")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_4_robust(cfg: Settings, data: Dataset | None,
                   cleaned: dict[str, np.ndarray] | None, lib,
                   tasks: UnfinishedTasks) -> dict[str, np.ndarray] | None:
    """Fáze 4 -- kvartily ve dvou konvencích, IQR, MAD a označení odlehlých hodnot
    (úkoly quantile, iqr a mad). Vrátí označené odlehlé hodnoty po proměnných."""
    banner("Faze 4: Kvantily, robustni miry a odlehle hodnoty")
    if data is None or cleaned is None:
        report_skipped("Fáze 4 nemá vyčištěná data z fáze 2.")
        return None
    try:
        quartile_rows, spread_rows, outlier_rows, flagged = [], [], [], {}
        k, method = cfg.outlier_factor, cfg.quantile_method
        for v in data.numeric:
            x = cleaned[v.column]
            for convention in QUANTILE_METHODS:
                quartiles = [lib.quantile(x, q, convention) for q in (0.25, 0.5, 0.75)]
                quartile_rows.append(f"{v.column:<18} {convention:<8} "
                                     + " ".join(f"{fmt(value):>9}" for value in quartiles)
                                     + f" {fmt(lib.iqr(x, convention)):>9}")
            spread = lib.mad(x)
            spread_rows.append(f"{v.column:<18} {fmt(spread):>9} {fmt(1.4826 * spread):>11}")
            q1, q3 = lib.quantile(x, 0.25, method), lib.quantile(x, 0.75, method)
            low, high = q1 - k * (q3 - q1), q3 + k * (q3 - q1)
            flagged[v.column] = x[(x < low) | (x > high)]
            listed = ", ".join(f"{value:g}" for value in flagged[v.column]) or "žádné"
            outlier_rows.append(f"  {v.column:<18} meze [{fmt(low)}; {fmt(high)}]: {listed}")
        print(f"{'proměnná':<18} {'konvence':<8} {'Q1':>9} {'medián':>9} {'Q3':>9} "
              f"{'IQR':>9}")
        print("\n".join(quartile_rows))
        print(f"{'proměnná':<18} {'MAD':>9} {'1.4826·MAD':>11}")
        print("\n".join(spread_rows))
        print(f"Odlehlé hodnoty: mimo meze Q1 - {k:g}·IQR a Q3 + {k:g}·IQR "
              f"(konvence {method}); v datech zůstávají, ověřte je.")
        print("\n".join(outlier_rows))
        return flagged
    except NotImplementedError as exc:
        tasks.skip_phase(exc, "Fáze 4")
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_5_plots(cfg: Settings, data: Dataset | None, cleaned: dict[str, np.ndarray] | None,
                  moments: dict[str, tuple[float, float]] | None) -> Path | None:
    """Fáze 5 -- histogram, krabicový graf a empirická distribuční funkce jedné proměnné
    (grafy kreslí matplotlib; průměr z fáze 3, je-li k dispozici)."""
    banner("Faze 5: Grafy")
    if data is None or cleaned is None:
        report_skipped("Fáze 5 nemá vyčištěná data z fáze 2.")
        return None
    try:
        column = data.plot_column
        variable = next(v for v in data.variables if v.column == column)
        centre = moments[column][0] if moments else None
        path = plot_distribution(cleaned[column], variable, centre, cfg.hist_bins,
                                 cfg.graphs_dir / f"describe_{cfg.source}.png")
        print(f"Proměnná: {column}, n = {cleaned[column].size}")
        print(f"Graf uložen: {cfg.graphs_dir.name}/{path.name}")
        return path
    except Exception as exc:
        report_implementation_error(exc)
    return None


def phase_6_check(cfg: Settings, lib) -> list[CheckResult] | None:
    """Fáze 6 -- funkce mean, var, quantile, iqr a mad na pevných vstupech proti hotovým
    funkcím numpy a scipy; nezávisí na předchozích fázích."""
    banner("Faze 6: Kontrola funkci proti numpy a scipy")
    try:
        samples = check_samples(cfg.example_file)
    except (OSError, ValueError, KeyError) as exc:
        report_data_error(exc)
        return None
    results = check_functions(function_cases(lib, samples), cfg.check_rtol, cfg.check_atol)
    print(f"Vstupy: {', '.join(samples)}.")
    print(f"Tolerance: relativně {cfg.check_rtol:g}, absolutně {cfg.check_atol:g}.")
    for result in results:
        if result.status == "chyba":
            print(f"[CHYBA IMPLEMENTACE] {result.function}: {result.message}")
        elif result.status == "není hotová":
            cause = result.message.removeprefix("Úkol:").strip()
            print(f"{result.function:<10} není hotová: {cause}")
        else:
            label = "shoda" if result.status == "shoda" else "ROZDÍL NAD TOLERANCÍ"
            print(f"{result.function:<10} {label}, největší relativní rozdíl "
                  f"{result.difference:.2g} ({result.cases}× proti {result.reference})")
    return results


def main(cfg: Settings | None = None) -> None:
    """Spustí fáze v pořadí; bez argumentu s nastavením z konstant na začátku souboru."""
    banner("CVICENI 01 -- DATA A POPISNA STATISTIKA -- start")
    cfg = cfg or settings_from_constants()
    try:
        check_settings(cfg)
    except ValueError as e:
        print(f"[CHYBA NASTAVENI] {e}")
        sys.exit(1)

    lib = sys.modules[__name__]     # vaše funkce; ve cvičení 2 knihovna spst_lib
    tasks = UnfinishedTasks()
    data = phase_1_data(cfg)
    cleaned = phase_2_cleaning(data, lib, tasks)
    moments = phase_3_moments(data, cleaned, lib, tasks)
    phase_4_robust(cfg, data, cleaned, lib, tasks)
    phase_5_plots(cfg, data, cleaned, moments)
    phase_6_check(cfg, lib)

    banner("CVICENI 01 -- konec")


if __name__ == "__main__":
    main()
