"""Grafy cvičení 6 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
čárka, ve výpisu pipeline desetinná tečka."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")       # grafy se jen ukládají do souborů

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

COMMA = FuncFormatter(lambda value, _pos: f"{value:g}".replace(".", ","))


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


def plot_successes(counts: np.ndarray, trials: int, pmf: np.ndarray,
                   rejected: Sequence[int], figsize: tuple[float, ...], dpi: int,
                   path: Path) -> Path:
    """Počet osob s k úspěchy (sloupce) a očekávaný počet m·P(X = k) při platné H0
    (body); hodnoty k v kritickém oboru binomického testu jsou červeně."""
    counts = np.asarray(counts, dtype=int)
    ks = np.arange(trials + 1)
    observed = np.bincount(counts, minlength=trials + 1)
    in_region = np.isin(ks, np.asarray(rejected, dtype=int))
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.bar(ks[~in_region], observed[~in_region], color="tab:blue", width=0.8,
           label="počet osob s k úspěchy")
    ax.bar(ks[in_region], observed[in_region], color="tab:red", width=0.8,
           label="k v kritickém oboru")
    ax.plot(ks, counts.size * np.asarray(pmf), "o", color="black", markersize=4,
            label=f"očekávaný počet při H0 (m = {counts.size})")
    ax.set_xlabel(f"počet úspěchů k z {trials} pokusů")
    ax.set_ylabel("počet osob")
    ax.set_xticks(ks[:: max(1, (trials + 1) // 11)])
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 3)
    return _save(fig, path, dpi)


def plot_power_curves(deltas: np.ndarray, curves: Mapping[str, np.ndarray], alpha: float,
                      target: float, unit: str, figsize: tuple[float, ...], dpi: int,
                      path: Path) -> Path:
    """Křivky síly z-testu v závislosti na skutečném rozdílu δ, jedna pro každý rozsah
    výběru; vodorovné čáry hladiny α a požadované síly."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    for label, values in curves.items():
        ax.plot(deltas, values, label=label)
    ax.axhline(alpha, color="gray", linestyle=":", label=f"α = {short(alpha)}")
    ax.axhline(target, color="gray", linestyle="--", label=f"síla {short(target)}")
    ax.set_xlabel(f"skutečný rozdíl δ [{unit}]")
    ax.set_ylabel("síla 1 − β")
    ax.set_ylim(0.0, 1.02)
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 3)
    return _save(fig, path, dpi)


def plot_power_simulation(grid: np.ndarray, exact: np.ndarray, approximate: np.ndarray,
                          deltas: np.ndarray, rates: np.ndarray, errors: np.ndarray,
                          unit: str, figsize: tuple[float, ...], dpi: int,
                          path: Path) -> Path:
    """Síla t-testu: přesná hodnota (necentrální t), z-aproximace a podíly zamítnutí
    ze simulace s chybovými úsečkami ±2 Monte Carlo chyby."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.plot(grid, exact, color="tab:blue", label="t-test, přesně")
    ax.plot(grid, approximate, color="tab:orange", linestyle="--", label="z-aproximace")
    ax.errorbar(deltas, rates, yerr=2 * np.asarray(errors), fmt="o", color="black",
                capsize=3, label="simulace (±2 Monte Carlo chyby)")
    ax.set_xlabel(f"skutečná střední hodnota δ [{unit}]")
    ax.set_ylabel("síla 1 − β")
    ax.set_ylim(0.0, 1.02)
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 3)
    return _save(fig, path, dpi)


def plot_corrections(labels: Sequence[str], values: Mapping[str, np.ndarray], alpha: float,
                     figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Odhady FWER, FDR a průměrné síly ze simulace pro každou metodu (skupiny sloupců)
    a hladina α."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    positions = np.arange(len(labels))
    width = 0.8 / len(values)
    for i, (name, numbers) in enumerate(values.items()):
        ax.bar(positions + (i - (len(values) - 1) / 2) * width, numbers, width=width,
               label=name)
    ax.axhline(alpha, color="gray", linestyle=":", label=f"α = {short(alpha)}")
    ax.set_xticks(positions, list(labels))
    ax.set_ylabel("podíl replikací")
    ax.set_ylim(0.0, 1.02)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 4)
    return _save(fig, path, dpi)
