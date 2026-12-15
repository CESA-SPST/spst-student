"""Grafy cvičení 7 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
čárka, ve výpisu pipeline desetinná tečka."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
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


def plot_groups(groups: Mapping[str, np.ndarray], variable: str, unit: str,
                figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Krabicový graf každé skupiny s jednotlivými hodnotami (body, mírně rozptýlené do
    strany) a průměrem skupiny (kosočtverec)."""
    names = list(groups)
    values = [np.asarray(groups[name], dtype=float) for name in names]
    positions = np.arange(1, len(names) + 1)
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.boxplot(values, positions=positions, widths=0.5, showfliers=False)
    jitter = np.random.default_rng(0)       # jen pro vzhled grafu, výsledky neovlivní
    for position, sample in zip(positions, values):
        offsets = jitter.uniform(-0.12, 0.12, size=sample.size)
        ax.plot(position + offsets, sample, "o", color="tab:blue", alpha=0.5, markersize=4)
    ax.plot(positions, [sample.mean() for sample in values], "D", color="tab:red",
            label="průměr skupiny")
    ax.set_xticks(positions, [f"{name} (n = {sample.size})" for name, sample in
                              zip(names, values)])
    ax.set_ylabel(f"{variable} [{unit}]")
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 1)
    return _save(fig, path, dpi)


def plot_residuals(residuals: np.ndarray, figsize: tuple[float, ...], dpi: int,
                   path: Path) -> Path:
    """Normální Q-Q graf reziduí x_ij − x̄_j (``scipy.stats.probplot``): body leží
    přibližně na přímce, pokud jsou rezidua přibližně normální."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    (theoretical, ordered), (slope, intercept, _r) = stats.probplot(residuals, dist="norm")
    ax.plot(theoretical, ordered, "o", color="tab:blue", markersize=4, label="rezidua")
    ax.plot(theoretical, slope * theoretical + intercept, color="tab:red",
            label="přímka proložená body")
    ax.set_xlabel("kvantil normovaného normálního rozdělení")
    ax.set_ylabel("reziduum")
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, 2)
    return _save(fig, path, dpi)


def plot_rejection_rates(labels: Sequence[str], rates: Mapping[str, np.ndarray],
                         alpha: float, figsize: tuple[float, ...], dpi: int,
                         path: Path) -> Path:
    """Podíl zamítnutí H0 ze simulace pro každý scénář (skupiny sloupců: rozdělení a δ)
    a každý test (sloupce ve skupině); vodorovná čára hladiny α."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    positions = np.arange(len(labels))
    width = 0.8 / len(rates)
    for i, (name, values) in enumerate(rates.items()):
        ax.bar(positions + (i - (len(rates) - 1) / 2) * width, values, width=width,
               label=name)
    ax.axhline(alpha, color="gray", linestyle=":", label=f"α = {short(alpha)}")
    ax.set_xticks(positions, list(labels))
    ax.set_ylabel("podíl zamítnutí H0")
    ax.set_ylim(0.0, 1.02)
    ax.yaxis.set_major_formatter(COMMA)
    _legend(ax, len(rates) + 1)
    return _save(fig, path, dpi)
