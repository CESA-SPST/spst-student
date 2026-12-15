"""Grafy cvičení 4 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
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
NAMES = {"t": "t", "chi2": "χ²", "norm": "z"}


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


def plot_critical_region(dist: str, df: float, statistic: float, low: float, high: float,
                         figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Hustota rozdělení testové statistiky při H0, vyšrafovaný kritický obor
    (statistika ≤ ``low`` nebo ≥ ``high``) a pozorovaná hodnota statistiky."""
    frozen = stats.t(df) if dist == "t" else stats.chi2(df) if dist == "chi2" else stats.norm()
    left = min(frozen.ppf(0.0005), statistic)
    right = max(frozen.ppf(0.9995), statistic)
    margin = 0.05 * (right - left)
    grid = np.linspace(left - margin, right + margin, 600)
    if dist == "chi2":
        grid = grid[grid >= 0]
    density = frozen.pdf(grid)
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.plot(grid, density, color="tab:blue", label=f"hustota {NAMES[dist]}({short(df)}) při H0")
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


def plot_pvalues(pvalues: np.ndarray, alpha: float, figsize: tuple[float, ...], dpi: int,
                 path: Path) -> Path:
    """Histogram simulovaných p-hodnot (20 tříd šířky 0,05) s očekávanou četností
    třídy při rovnoměrném rozdělení na (0; 1)."""
    values = np.asarray(pvalues, dtype=float)
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.hist(values, bins=np.linspace(0.0, 1.0, 21), color="tab:blue", edgecolor="white",
            label="simulované p-hodnoty")
    ax.axhline(values.size / 20, color="black", linestyle="--",
               label="očekávaná četnost při rovnoměrném rozdělení")
    ax.axvline(alpha, color="tab:red", label=f"α = {short(alpha)}")
    ax.set_xlabel("p-hodnota")
    ax.set_ylabel("četnost")
    ax.xaxis.set_major_formatter(COMMA)
    _legend(ax, 3)
    return _save(fig, path, dpi)
