"""Grafy cvičení 9 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
čárka, ve výpisu pipeline desetinná tečka."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")       # grafy se jen ukládají do souborů

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

COMMA = FuncFormatter(lambda value, _pos: f"{value:g}".replace(".", ","))
COLORS = ("tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple")


def comma(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou čárkou (popisky grafů)."""
    return f"{value:#.{digits}g}".rstrip(".").replace(".", ",")


def _axes(ax, xlabel: str, ylabel: str) -> None:
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)


def _save(fig, path: Path, dpi: int) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=dpi)
    plt.close(fig)
    return path


def _line(ax, x: np.ndarray, y: np.ndarray, color: str, label: str | None = None) -> None:
    """Přímka metodou nejmenších čtverců (jen pro orientaci; regrese je ve cvičení 10)."""
    slope, intercept = np.polyfit(x, y, 1)
    grid = np.array([x.min(), x.max()])
    ax.plot(grid, intercept + slope * grid, color=color, linewidth=1, label=label)


def plot_scatter(x: np.ndarray, y: np.ndarray, xlabel: str, ylabel: str, r: float | None,
                 figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Bodový graf dvojic (x, y), v nadpisu Pearsonův koeficient (je-li spočítaný)."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.scatter(x, y, s=16, color="tab:blue", alpha=0.7)
    if r is not None:
        ax.set_title(f"r = {comma(r)}, n = {np.size(x)}")
    _axes(ax, xlabel, ylabel)
    return _save(fig, path, dpi)


def plot_groups(x: np.ndarray, y: np.ndarray, groups: np.ndarray, xlabel: str, ylabel: str,
                figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Bodový graf obarvený podle skupin s přímkou pro každou skupinu (plně) a pro
    všechna data dohromady (čárkovaně): Simpsonův paradox."""
    labels = np.asarray(groups)
    fig, ax = plt.subplots(figsize=tuple(figsize))
    for color, name in zip(COLORS, sorted(set(labels.tolist()))):
        mask = labels == name
        ax.scatter(x[mask], y[mask], s=12, color=color, alpha=0.6, label=str(name))
        if mask.sum() > 1 and np.ptp(x[mask]) > 0:
            _line(ax, x[mask], y[mask], color)
    slope, intercept = np.polyfit(x, y, 1)
    grid = np.array([x.min(), x.max()])
    ax.plot(grid, intercept + slope * grid, color="black", linestyle="--", linewidth=1,
            label="všechna data")
    _axes(ax, xlabel, ylabel)
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5))
    return _save(fig, path, dpi)


def plot_quartet(data: dict[str, tuple[np.ndarray, np.ndarray]],
                 figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Anscombeho kvarteto: čtyři bodové grafy se stejnými osami a přímkou."""
    width, height = figsize
    fig, axes = plt.subplots(2, 2, figsize=(width, 1.6 * height), sharex=True, sharey=True)
    for ax, (name, (x, y)) in zip(axes.ravel(), data.items()):
        ax.scatter(x, y, s=16, color="tab:blue")
        _line(ax, np.asarray(x), np.asarray(y), "tab:red")
        ax.set_title(f"sada {name}")
        _axes(ax, "x", "y")
    return _save(fig, path, dpi)


def plot_retest(first: np.ndarray, second: np.ndarray, top: np.ndarray, bottom: np.ndarray,
                mean: float, figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """První a druhé měření téže osoby; vybrané skupiny barevně, přímka y = x a střední
    hodnota."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    rest = ~(top | bottom)
    ax.scatter(first[rest], second[rest], s=6, color="tab:gray", alpha=0.4, label="ostatní")
    ax.scatter(first[top], second[top], s=8, color="tab:red", label="nejlepší v 1. měření")
    ax.scatter(first[bottom], second[bottom], s=8, color="tab:blue",
               label="nejhorší v 1. měření")
    grid = np.array([min(first.min(), second.min()), max(first.max(), second.max())])
    ax.plot(grid, grid, color="black", linewidth=1, label="y = x")
    ax.axhline(mean, color="black", linestyle=":", linewidth=1, label="střední hodnota")
    _axes(ax, "1. měření", "2. měření")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5))
    return _save(fig, path, dpi)
