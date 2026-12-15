"""Graf dat studie do adresáře ``graphs/`` (předvyplněné). V popiscích je desetinná čárka,
ve výpisu pipeline desetinná tečka."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")       # grafy se jen ukládají do souborů

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from .loader import StudyData  # noqa: E402

COMMA = FuncFormatter(lambda value, _pos: f"{value:g}".replace(".", ","))
FIGSIZE = (6.0, 4.0)
DPI = 100


def plot_study(data: StudyData, path: Path) -> Path:
    """Párový design: hodnoty obou podmínek spojené úsečkou pro každou jednotku.
    Nezávislé skupiny: krabicový graf a jednotlivé hodnoty (posunuté do stran pevným
    krokem, aby se nepřekrývaly)."""
    fig, ax = plt.subplots(figsize=FIGSIZE)
    positions = np.array([1.0, 2.0])
    if data.design == "paired":
        for first, second in zip(data.x, data.y):
            ax.plot(positions, [first, second], color="tab:gray", linewidth=0.8, alpha=0.7)
        ax.plot(np.ones(data.x.size), data.x, "o", color="tab:blue")
        ax.plot(np.full(data.y.size, 2.0), data.y, "o", color="tab:orange")
        ax.set_title(f"Párová data (n = {data.x.size} párů)")
    else:
        ax.boxplot([data.x, data.y], positions=positions, widths=0.4)
        for position, values, color in ((1.0, data.x, "tab:blue"), (2.0, data.y, "tab:orange")):
            offsets = np.linspace(-0.12, 0.12, values.size) if values.size > 1 else [0.0]
            ax.plot(position + np.asarray(offsets), values, "o", color=color, alpha=0.8)
        ax.set_title(f"Nezávislé skupiny (n = {data.x.size} a {data.y.size})")
    ax.set_xticks(positions, labels=list(data.conditions))
    ax.set_xlim(0.5, 2.5)
    ax.set_ylabel(f"{data.value_label} [{data.value_unit}]")
    ax.yaxis.set_major_formatter(COMMA)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path
