"""Grafy cvičení 10 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
čárka, ve výpisu pipeline desetinná tečka. Grafy kreslí jen spočítané hodnoty: přímku,
meze intervalů a rezidua počítá knihovna ``spst_lib``, kvantily Q-Q grafu ``scipy.stats``."""

from __future__ import annotations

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


def plot_band(x: np.ndarray, y: np.ndarray, grid: np.ndarray, fitted: np.ndarray,
              mean_band: tuple[np.ndarray, np.ndarray] | None,
              prediction_band: tuple[np.ndarray, np.ndarray] | None,
              x_range: tuple[float, float], xlabel: str, ylabel: str, title: str,
              figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Body, regresní přímka na mřížce ``grid``, pás intervalu spolehlivosti pro střední
    hodnotu a predikční pás (jsou-li spočítané); šedě oblast mimo naměřený rozsah x
    (extrapolace)."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    if prediction_band is not None:
        ax.fill_between(grid, *prediction_band, color="tab:orange", alpha=0.2,
                        label="predikční interval")
    if mean_band is not None:
        ax.fill_between(grid, *mean_band, color="tab:blue", alpha=0.3,
                        label="IS pro střední hodnotu")
    ax.scatter(x, y, s=12, color="black", alpha=0.6, label="data")
    ax.plot(grid, fitted, color="tab:blue", linewidth=1.5, label="regresní přímka")
    low, high = x_range
    for start, stop in ((grid.min(), low), (high, grid.max())):
        if stop > start:
            ax.axvspan(start, stop, color="gray", alpha=0.12, linewidth=0)
    ax.set_title(title)
    _axes(ax, xlabel, ylabel)
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5))
    return _save(fig, path, dpi)


def plot_residuals(fitted: np.ndarray, residuals: np.ndarray, unit: str,
                   figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Vlevo rezidua proti vyrovnaným hodnotám ŷ (homoskedasticita, tvar závislosti),
    vpravo Q-Q graf reziduí proti normálnímu rozdělení (normalita); ``unit`` je jednotka y
    ("" = neuvedena)."""
    suffix = f" [{unit}]" if unit else ""
    fig, (left, right) = plt.subplots(1, 2, figsize=tuple(figsize))
    left.scatter(fitted, residuals, s=10, color="tab:blue", alpha=0.6)
    left.axhline(0.0, color="black", linewidth=1)
    _axes(left, f"vyrovnaná hodnota ŷ{suffix}", f"reziduum e = y − ŷ{suffix}")
    left.set_title("Rezidua proti ŷ")
    (theoretical, ordered), (slope, intercept, _r) = stats.probplot(residuals, dist="norm")
    right.scatter(theoretical, ordered, s=10, color="tab:blue", alpha=0.6)
    right.plot(theoretical, intercept + slope * theoretical, color="black", linewidth=1)
    _axes(right, "kvantil N(0; 1)", "uspořádané reziduum")
    right.set_title("Q-Q graf reziduí")
    return _save(fig, path, dpi)


def plot_loglog(length: np.ndarray, period: np.ndarray, intercept: float, slope: float,
                figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """Vlevo perioda proti délce s křivkou T = e^{b₀}·L^{b₁}, vpravo ln T proti ln L
    s přímkou ln T = b₀ + b₁·ln L (b₀, b₁ z log–log regrese)."""
    fig, (left, right) = plt.subplots(1, 2, figsize=tuple(figsize))
    grid = np.linspace(length.min(), length.max(), 100)
    left.scatter(length, period, s=16, color="tab:blue")
    left.plot(grid, np.exp(intercept) * grid**slope, color="tab:orange", linewidth=1)
    _axes(left, "délka L [m]", "perioda T [s]")
    left.set_title(f"T = {comma(np.exp(intercept))}·L^{comma(slope)}")
    log_grid = np.log(grid)
    right.scatter(np.log(length), np.log(period), s=16, color="tab:blue")
    right.plot(log_grid, intercept + slope * log_grid, color="tab:orange", linewidth=1)
    _axes(right, "ln L", "ln T")
    right.set_title(f"ln T = {comma(intercept)} + {comma(slope)}·ln L")
    return _save(fig, path, dpi)
