"""Grafy cvičení 8 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
čárka, ve výpisu pipeline desetinná tečka."""

from __future__ import annotations

import math
from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")       # grafy se jen ukládají do souborů

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter  # noqa: E402

COMMA = FuncFormatter(lambda value, _pos: f"{value:g}".replace(".", ","))


def comma(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou čárkou (popisky grafů)."""
    if math.isinf(value):
        return "∞" if value > 0 else "−∞"
    return f"{value:#.{digits}g}".rstrip(".").replace(".", ",")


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


def plot_goodness_of_fit(observed: np.ndarray, expected: np.ndarray,
                         labels: Sequence[str], figsize: tuple[float, ...], dpi: int,
                         path: Path) -> Path:
    """Pozorované a očekávané četnosti kategorií vedle sebe (test dobré shody)."""
    positions = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.bar(positions - 0.2, observed, width=0.4, color="tab:blue", label="pozorované O")
    ax.bar(positions + 0.2, expected, width=0.4, color="tab:gray",
           label="očekávané E při platné H0")
    ax.set_xticks(positions, labels)
    ax.set_xlabel("kategorie")
    ax.set_ylabel("četnost")
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 2)
    return _save(fig, path, dpi)


def plot_profiles(table: np.ndarray, row_labels: Sequence[str],
                  column_labels: Sequence[str], row_name: str, column_name: str,
                  figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Řádkové profily: podíly sloupcových kategorií v každém řádku (skládané sloupce).
    Při nezávislosti mají všechny řádky přibližně stejný profil."""
    values = np.asarray(table, dtype=float)
    shares = values / values.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=tuple(figsize))
    bottom = np.zeros(len(row_labels))
    for j, label in enumerate(column_labels):
        ax.bar(row_labels, shares[:, j], bottom=bottom, label=f"{column_name} = {label}")
        bottom += shares[:, j]
    ax.set_xlabel(row_name)
    ax.set_ylabel(f"podíl v řádku ({column_name})")
    ax.set_ylim(0.0, 1.0)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, min(len(column_labels), 4))
    return _save(fig, path, dpi)


def plot_proportions(labels: Sequence[str], estimates: Sequence[float],
                     lows: Sequence[float], highs: Sequence[float], confidence_level: float,
                     figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Podíly (zásahů) s intervaly spolehlivosti jako body s úsečkami."""
    positions = np.arange(len(labels))
    estimates = np.asarray(estimates, dtype=float)
    errors = np.vstack([estimates - np.asarray(lows), np.asarray(highs) - estimates])
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.errorbar(positions, estimates, yerr=errors, fmt="o", color="tab:blue", capsize=6,
                label=f"podíl a {comma(100 * confidence_level, 3)}% interval spolehlivosti")
    ax.set_xticks(positions, labels)
    ax.set_xlim(-0.5, len(labels) - 0.5)
    ax.set_ylim(0.0, 1.0)
    ax.set_ylabel("podíl zásahů")
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 1)
    return _save(fig, path, dpi)


def plot_forest(names: Sequence[str], estimates: Sequence[float], lows: Sequence[float],
                highs: Sequence[float], pooled: float, crude: float,
                figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Poměry šancí vrstev s intervaly spolehlivosti (logaritmická osa), společný
    Mantelův–Haenszelův odhad a poměr šancí souhrnné tabulky."""
    rows = np.arange(len(names))[::-1]
    estimates = np.asarray(estimates, dtype=float)
    fig, ax = plt.subplots(figsize=(figsize[0], max(figsize[1], 0.45 * len(names) + 1.5)))
    ax.errorbar(estimates, rows, xerr=np.vstack([estimates - np.asarray(lows),
                                                 np.asarray(highs) - estimates]),
                fmt="s", color="tab:blue", capsize=3, label="OR vrstvy a interval")
    ax.axvline(pooled, color="tab:red", label=f"Mantel–Haenszel {comma(pooled)}")
    ax.axvline(crude, color="tab:gray", linestyle="--",
               label=f"souhrnná tabulka {comma(crude)}")
    ax.axvline(1.0, color="black", linewidth=0.8)
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
    ax.xaxis.set_major_formatter(COMMA)
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_yticks(rows, names)
    ax.set_xlabel("poměr šancí (logaritmická osa)")
    _legend(ax, 3)
    return _save(fig, path, dpi)
