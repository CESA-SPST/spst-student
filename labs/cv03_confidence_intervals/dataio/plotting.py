"""Grafy cvičení 3 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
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


def comma(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou čárkou (popisky grafů)."""
    if math.isinf(value):
        return "∞" if value > 0 else "−∞"
    return f"{value:#.{digits}g}".rstrip(".").replace(".", ",")


def short(value: float) -> str:
    """Číslo z konfigurace bez zbytečných nul s desetinnou čárkou (0.95 → 0,95)."""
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


def plot_interval(values: np.ndarray, mean: float, low: float, high: float,
                  reference: float | None, confidence_level: float, unit: str,
                  figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Hodnoty výběru na ose, výběrový průměr a interval spolehlivosti pro μ; svislá
    čára je skutečná hodnota (pokud je známá). Nekonečná mez se kreslí k okraji grafu."""
    values = np.asarray(values, dtype=float)
    finite = [v for v in (low, high) if math.isfinite(v)]
    ends = [values.min(), values.max(), *finite] + ([reference] if reference is not None else [])
    margin = 0.1 * (max(ends) - min(ends) or 1.0)
    left, right = min(ends) - margin, max(ends) + margin
    fig, ax = plt.subplots(figsize=tuple(figsize))
    jitter = np.linspace(-0.15, 0.15, values.size)
    ax.scatter(values, 1.0 + jitter, color="tab:blue", label="hodnoty výběru")
    ax.hlines(0.0, max(low, left), min(high, right), color="tab:red", linewidth=4,
              label=f"{short(100 * confidence_level)}% interval pro μ "
                    f"({comma(low)}; {comma(high)})")
    ax.plot([mean], [0.0], "o", color="black", label=f"průměr {comma(mean)}")
    if reference is not None:
        ax.axvline(reference, color="tab:green", linestyle="--",
                   label=f"skutečná hodnota {short(reference)}")
    ax.set_xlim(left, right)
    ax.set_ylim(-0.6, 1.6)
    ax.set_yticks([])
    ax.set_xlabel(f"hodnota [{unit}]")
    ax.xaxis.set_major_formatter(COMMA)
    _legend(ax, 2)
    return _save(fig, path, dpi)


def plot_means(means: dict[int, np.ndarray], mean: float, sd: float,
               figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Histogramy výběrových průměrů pro jednotlivé rozsahy n a hustota normálního
    rozdělení N(μ, σ²/n), kterou podle centrální limitní věty rozdělení průměru
    s rostoucím n aproximuje."""
    sizes = sorted(means)
    fig, axes = plt.subplots(1, len(sizes), figsize=tuple(figsize), squeeze=False)
    for ax, n in zip(axes[0], sizes):
        values = np.asarray(means[n], dtype=float)
        ax.hist(values, bins=40, density=True, color="tab:blue", edgecolor="white")
        grid = np.linspace(values.min(), values.max(), 300)
        ax.plot(grid, stats.norm.pdf(grid, mean, sd / math.sqrt(n)), color="black")
        ax.set_title(f"n = {n}")
        ax.set_xlabel("průměr")
        ax.set_yticks([])
        ax.xaxis.set_major_formatter(COMMA)
    axes[0][0].set_ylabel("hustota")
    return _save(fig, path, dpi)


def plot_coverage(low: np.ndarray, high: np.ndarray, covered: np.ndarray,
                  true_value: float, figsize: tuple[float, ...], dpi: int,
                  path: Path) -> Path:
    """Prvních nejvýš 50 intervalů ze simulace pokrytí: intervaly, které skutečnou
    hodnotu neobsahují, jsou červené."""
    count = min(50, len(low))
    low, high = np.asarray(low[:count], dtype=float), np.asarray(high[:count], dtype=float)
    hit = np.asarray(covered[:count], dtype=bool)
    finite = np.concatenate([low[np.isfinite(low)], high[np.isfinite(high)], [true_value]])
    margin = 0.05 * (finite.max() - finite.min() or 1.0)
    left, right = finite.min() - margin, finite.max() + margin
    fig, ax = plt.subplots(figsize=tuple(figsize))
    rows = np.arange(1, count + 1)
    for flag, color, label in ((True, "tab:blue", "obsahuje skutečnou hodnotu"),
                               (False, "tab:red", "neobsahuje skutečnou hodnotu")):
        chosen = hit == flag
        ax.hlines(rows[chosen], np.maximum(low[chosen], left), np.minimum(high[chosen], right),
                  color=color, label=f"{label} ({np.count_nonzero(chosen)}×)")
    ax.axvline(true_value, color="black", linestyle="--",
               label=f"skutečná hodnota {short(true_value)}")
    ax.set_xlim(left, right)
    ax.set_xlabel("meze intervalu")
    ax.set_ylabel("replikace")
    ax.xaxis.set_major_formatter(COMMA)
    _legend(ax, 3)
    return _save(fig, path, dpi)
