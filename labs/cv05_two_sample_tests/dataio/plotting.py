"""Grafy cvičení 5 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
čárka, ve výpisu pipeline desetinná tečka."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")       # grafy se jen ukládají do souborů

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
from scipy import stats  # noqa: E402

COMMA = FuncFormatter(lambda value, _pos: f"{value:g}".replace(".", ","))
NAMES = {"t": "t", "chi2": "χ²", "norm": "z", "f": "F"}


def comma(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou čárkou (popisky grafů)."""
    return f"{value:#.{digits}g}".rstrip(".").replace(".", ",")


def short(value: float) -> str:
    """Číslo z konfigurace bez zbytečných nul s desetinnou čárkou (0.05 → 0,05)."""
    return f"{value:g}".replace(".", ",")


def _legend(ax, columns: int) -> None:
    """Legenda pod osami, aby nezakrývala data."""
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=columns)


def _save(fig, path: Path, dpi: int) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=dpi)
    plt.close(fig)
    return path


def _frozen(dist: str, df):
    """Rozdělení statistiky při H0 (``df`` je u ``f`` dvojice)."""
    if dist == "t":
        return stats.t(df)
    if dist == "chi2":
        return stats.chi2(df)
    if dist == "f":
        return stats.f(*df)
    return stats.norm()


def _df_label(df) -> str:
    return ", ".join(short(d) for d in df) if isinstance(df, (tuple, list)) else short(df)


def plot_critical_region(dist: str, df, statistic: float, low: float, high: float,
                         figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Hustota rozdělení testové statistiky při H0, vyšrafovaný kritický obor
    (statistika ≤ ``low`` nebo ≥ ``high``) a pozorovaná hodnota statistiky. U rozdělení
    ``f`` je ``df`` dvojice (df1, df2)."""
    frozen = _frozen(dist, df)
    left = min(frozen.ppf(0.0005), statistic)
    right = max(frozen.ppf(0.9995), statistic)
    margin = 0.05 * (right - left)
    grid = np.linspace(left - margin, right + margin, 600)
    if dist in ("chi2", "f"):
        grid = grid[grid >= 0]
    density = frozen.pdf(grid)
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.plot(grid, density, color="tab:blue",
            label=f"hustota {NAMES[dist]}({_df_label(df)}) při H0")
    for bound, side in ((low, grid <= low), (high, grid >= high)):
        if math.isfinite(bound):
            ax.fill_between(grid[side], density[side], color="tab:red", alpha=0.35)
            ax.axvline(bound, color="tab:red", linewidth=1)
    ax.fill_between([], [], color="tab:red", alpha=0.35, label="kritický obor")
    ax.axvline(statistic, color="black", linestyle="--",
               label=f"pozorovaná statistika {comma(statistic)}")
    ax.set_xlabel(f"hodnota statistiky {NAMES[dist]}")
    ax.set_ylabel("hustota")
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 3)
    return _save(fig, path, dpi)


def plot_groups(x: np.ndarray, y: np.ndarray, names: tuple[str, str], unit: str,
                title: str, figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Krabicové grafy dvou nezávislých výběrů s jednotlivými hodnotami a průměry."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.boxplot([x, y], orientation="horizontal", widths=0.5, showfliers=False)
    for position, values in ((1, x), (2, y)):
        offsets = np.linspace(-0.12, 0.12, values.size) if values.size > 1 else [0.0]
        ax.scatter(values, position + np.asarray(offsets), s=12, color="tab:blue", alpha=0.6)
        ax.plot(np.mean(values), position, marker="D", color="tab:red")
    ax.plot([], [], "D", color="tab:red", label="průměr")
    ax.set_yticks([1, 2], [f"{names[0]} (n = {x.size})", f"{names[1]} (n = {y.size})"])
    ax.set_xlabel(f"{title} [{unit}]")
    ax.xaxis.set_major_formatter(COMMA)
    _legend(ax, 1)
    return _save(fig, path, dpi)


def plot_paired(x: np.ndarray, y: np.ndarray, names: tuple[str, str], unit: str,
                figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Párová měření: vlevo dvojice hodnot spojené úsečkou, vpravo rozdíly x − y."""
    fig, (left, right) = plt.subplots(1, 2, figsize=tuple(figsize))
    for a, b in zip(y, x):
        left.plot([0, 1], [a, b], color="tab:blue", marker="o", alpha=0.7)
    left.set_xticks([0, 1], [names[1], names[0]])
    left.set_xlim(-0.3, 1.3)
    left.set_ylabel(f"hodnota [{unit}]")
    left.yaxis.set_major_formatter(COMMA)
    differences = x - y
    right.axhline(0.0, color="black", linewidth=1)
    right.scatter(np.zeros(differences.size), differences, color="tab:blue", alpha=0.7)
    right.plot(0.0, np.mean(differences), marker="D", color="tab:red",
               label=f"průměr rozdílů {comma(float(np.mean(differences)))} {unit}")
    right.set_xticks([0], [f"{names[0]} − {names[1]}"])
    right.set_ylabel(f"rozdíl [{unit}]")
    right.yaxis.set_major_formatter(COMMA)
    _legend(right, 1)
    return _save(fig, path, dpi)


def plot_null_distribution(null: np.ndarray, statistic: float, unit: str,
                           figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Histogram statistik z náhodných permutací (rozdělení při H0) s pozorovanou
    statistikou a její zrcadlovou hodnotou (oboustranná alternativa)."""
    values = np.asarray(null, dtype=float)
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.hist(values, bins=50, color="tab:blue", edgecolor="white",
            label=f"{values.size} náhodných permutací")
    ax.axvline(statistic, color="black", linestyle="--",
               label=f"pozorovaný rozdíl průměrů {comma(statistic)} {unit}")
    ax.axvline(-statistic, color="black", linestyle=":", label="zrcadlová hodnota")
    ax.set_xlabel(f"rozdíl průměrů x̄ − ȳ [{unit}]")
    ax.set_ylabel("četnost")
    ax.xaxis.set_major_formatter(COMMA)
    _legend(ax, 3)
    return _save(fig, path, dpi)
