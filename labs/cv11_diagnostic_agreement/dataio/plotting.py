"""Grafy cvičení 11 do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná
čárka, ve výpisu pipeline desetinná tečka."""

from __future__ import annotations

import math
from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")       # grafy se jen ukládají do souborů

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

COMMA = FuncFormatter(lambda value, _pos: f"{value:g}".replace(".", ",").replace("-", "−"))


def comma(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou čárkou a znaménkem minus (popisky
    grafů)."""
    if math.isinf(value):
        return "∞" if value > 0 else "−∞"
    return f"{value:#.{digits}g}".rstrip(".").replace(".", ",").replace("-", "−")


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


def plot_predictive_values(prevalence: np.ndarray, ppv: np.ndarray, npv: np.ndarray,
                           marked: Sequence[float], title: str,
                           figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """PPV a NPV v závislosti na prevalenci (logaritmická osa prevalence); svislé čáry
    vyznačí prevalence ``marked``."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.plot(prevalence, ppv, color="tab:red", label="PPV = P(nemoc | pozitivní test)")
    ax.plot(prevalence, npv, color="tab:blue", label="NPV = P(bez nemoci | negativní test)")
    for value in marked:
        ax.axvline(value, color="tab:gray", linewidth=0.8, linestyle=":")
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    ax.set_ylim(0.0, 1.02)
    ax.set_xlabel("prevalence (logaritmická osa)")
    ax.set_ylabel("prediktivní hodnota")
    ax.set_title(title)
    _legend(ax, 2)
    return _save(fig, path, dpi)


def plot_roc(fpr: np.ndarray, tpr: np.ndarray, auc: float, points: Sequence[tuple],
             feature: str, figsize: tuple[float, ...], dpi: int, path: Path) -> Path:
    """ROC křivka s diagonálou náhodného testu a vyznačenými body ``points``
    (dvojice (popisek, fpr, tpr))."""
    fig, ax = plt.subplots(figsize=(figsize[1] * 1.25, figsize[1] * 1.25))
    ax.plot(fpr, tpr, color="tab:blue", drawstyle="default",
            label=f"ROC, {feature}, AUC = {comma(auc)}")
    ax.plot([0.0, 1.0], [0.0, 1.0], color="tab:gray", linestyle="--", linewidth=0.8,
            label="náhodný test")
    for (label, x, y), marker, color in zip(points, ("o", "s"), ("tab:red", "tab:green")):
        ax.plot([x], [y], marker=marker, color=color, linestyle="none", label=label)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.set_aspect("equal")
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    ax.set_xlabel("1 − specificita")
    ax.set_ylabel("senzitivita")
    _legend(ax, 1)
    return _save(fig, path, dpi)


def plot_bland_altman(means: np.ndarray, differences: np.ndarray, bias: float, low: float,
                      high: float, slope: float, intercept: float, coverage: float,
                      label_a: str, label_b: str, unit: str, figsize: tuple[float, ...],
                      dpi: int, path: Path) -> Path:
    """Blandův–Altmanův graf: rozdíly A − B proti průměrům obou metod, průměrný rozdíl,
    meze shody a přímka rozdílů proti průměrům (proporcionální chyba)."""
    fig, ax = plt.subplots(figsize=tuple(figsize))
    ax.scatter(means, differences, color="tab:blue", zorder=3, label="osoby")
    ax.axhline(bias, color="tab:red", label=f"průměrný rozdíl {comma(bias)}")
    level = f"{100 * coverage:g}".replace(".", ",")
    ax.axhline(low, color="tab:red", linestyle="--",
               label=f"meze shody ({level} %) {comma(low)} a {comma(high)}")
    ax.axhline(high, color="tab:red", linestyle="--")
    ax.axhline(0.0, color="black", linewidth=0.8)
    grid = np.linspace(np.min(means), np.max(means), 2)
    ax.plot(grid, intercept + slope * grid, color="tab:gray", linestyle=":",
            label="přímka rozdílů proti průměrům")
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    ax.set_xlabel(f"průměr obou metod [{unit}]")
    ax.set_ylabel(f"rozdíl {label_a} − {label_b} [{unit}]")
    _legend(ax, 2)
    return _save(fig, path, dpi)
