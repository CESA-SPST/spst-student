"""Grafy cvičení 2 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
čárka, ve výpisu pipeline desetinná tečka."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")       # grafy se jen ukládají do souborů

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

COMMA = FuncFormatter(lambda value, _pos: f"{value:g}".replace(".", ","))
COLORS = ("tab:red", "tab:orange", "tab:purple", "tab:brown")


def short(value: float) -> str:
    """Číslo bez zbytečných nul s desetinnou čárkou (1.5 → 1,5)."""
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


def plot_outliers(values: np.ndarray, fences: dict[str, tuple[float, float]], xlabel: str,
                  figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Histogram výběru a meze pravidel pro odlehlé hodnoty (``fences``: popisek →
    (dolní, horní) mez)."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.hist(values, bins="auto", color="tab:blue", edgecolor="white", label="data")
    for (label, (low, high)), color in zip(fences.items(), COLORS):
        ax.axvline(low, color=color, linestyle="--", label=label)
        ax.axvline(high, color=color, linestyle="--")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("četnost")
    ax.xaxis.set_major_formatter(COMMA)
    _legend(ax, len(fences) + 1)
    return _save(fig, path, dpi)


def plot_qq(theoretical: np.ndarray, ordered: np.ndarray, ylabel: str,
            figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Normální Q-Q graf: seřazený výběr proti kvantilům N(0; 1) a přímka
    x̄ + s·z (body na přímce odpovídají normálnímu rozdělení)."""
    mean, sd = float(np.mean(ordered)), float(np.std(ordered, ddof=1))
    fig, ax = plt.subplots(figsize=(figsize[1] * 1.25, figsize[1]))
    ax.plot(theoretical, ordered, "o", color="tab:blue", markersize=3, label="data")
    ax.plot(theoretical, mean + sd * theoretical, color="tab:red", label="přímka x̄ + s·z")
    ax.set_xlabel("kvantil N(0; 1)")
    ax.set_ylabel(ylabel)
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 2)
    return _save(fig, path, dpi)


def plot_transform(panels: dict[str, np.ndarray], figsize: tuple[float, ...], dpi: int,
                   path: Path) -> Path:
    """Histogramy výběru před transformací a po ní, jeden panel na popisek."""
    fig, axes = plt.subplots(1, len(panels), figsize=tuple(figsize))
    for ax, (label, values) in zip(np.atleast_1d(axes), panels.items()):
        ax.hist(values, bins="auto", color="tab:blue", edgecolor="white")
        ax.set_title(label, fontsize=10)
        ax.set_ylabel("četnost")
        ax.xaxis.set_major_formatter(COMMA)
    return _save(fig, path, dpi)


def plot_rejection(sizes: tuple[int, ...], rates: np.ndarray, errors: np.ndarray,
                   alpha: float, title: str, figsize: tuple[float, ...], dpi: int,
                   path: Path) -> Path:
    """Podíl zamítnutí testu normality podle rozsahu výběru s ± 2 Monte Carlo chybami
    a hladinou α."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.errorbar(sizes, rates, yerr=2 * np.asarray(errors), fmt="o-", color="tab:blue",
                capsize=3, label="podíl zamítnutí ± 2 Monte Carlo chyby")
    ax.axhline(alpha, color="tab:red", linestyle="--", label=f"α = {short(alpha)}")
    ax.set_xscale("log")
    ax.set_xticks(list(sizes), [str(n) for n in sizes])
    ax.minorticks_off()
    ax.set_ylim(0.0, 1.05)
    ax.set_xlabel("rozsah výběru n")
    ax.set_ylabel("podíl zamítnutí")
    ax.set_title(title, fontsize=10)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 2)
    return _save(fig, path, dpi)
