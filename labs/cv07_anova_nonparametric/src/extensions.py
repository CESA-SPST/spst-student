"""Rozšiřující úkoly cvičení 7 (nepovinné; README, sekce Rozšiřující úkoly).

Welchova analýza rozptylu pro skupiny s různými rozptyly, Dunnův test pro párová
porovnání po Kruskalově–Wallisově testu a Friedmanův test pro opakovaná měření. Pipeline
tyto funkce nevolá; ověřují je testy třídy ``TestExtensions`` (dokud nejsou doplněné,
skončí ``xfailed``).
"""

from __future__ import annotations

import numpy as np

from spst_lib import describe, nonparametric, tables
from spst_lib.core import FTestResult, HypothesisResult, as_sample


def welch_anova(*groups: np.ndarray) -> FTestResult:
    """Vrátí Welchovu analýzu rozptylu k skupin (README, sekce Rozšiřující úkoly; jako
    ``scipy.stats.f_oneway(*groups, equal_var=False)``). S váhami w_j = n_j / s_j²,
    W = Σ w_j a vážený průměr x̄_w = Σ w_j·x̄_j / W:

        A = Σ w_j·(x̄_j − x̄_w)² / (k − 1),
        λ = Σ (1 − w_j/W)² / (n_j − 1),
        F = A / (1 + 2(k − 2)/(k² − 1) · λ),   df1 = k − 1,   df2 = (k² − 1) / (3λ).

    p-hodnota je ``tables.p_value("f", F, "greater", (df1, df2))``; průměry a rozptyly
    (``ddof = 1``) dává ``describe``.

    Parametry:
        groups: aspoň dvě skupiny, každá aspoň se dvěma hodnotami a nenulovým rozptylem.
    """
    if len(groups) < 2:
        raise ValueError("Welchova analýza rozptylu potřebuje aspoň dvě skupiny.")
    samples = [as_sample(group, 2) for group in groups]
    if any(np.ptp(sample) == 0 for sample in samples):
        raise ValueError("Každá skupina musí mít nenulový rozptyl.")
    # assert  Ověřte, že pro dvě skupiny je F rovno druhé mocnině Welchovy t-statistiky
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Welchovu analýzu rozptylu "
        "(src/extensions.py, funkce welch_anova; README, sekce Rozšiřující úkoly).")


def dunn(*groups: np.ndarray) -> np.ndarray:
    """Vrátí matici p-hodnot Dunnova testu pro všechny dvojice skupin, bez korekce na
    mnohonásobné testování (README, sekce Rozšiřující úkoly; jako
    ``scikit_posthocs.posthoc_dunn(groups, p_adjust=None)``).

    Všech N hodnot dostane společná pořadí (``nonparametric.rankdata``), R̄_i je průměrné
    pořadí skupiny i. Pro dvojici (i, j):

        z = |R̄_i − R̄_j| / √((N(N + 1)/12 − Σ (t³ − t) / (12(N − 1))) · (1/n_i + 1/n_j)),

    p = 2·(1 − Φ(z)), tedy ``tables.p_value("norm", z, "two-sided")``; Σ (t³ − t) dává
    ``nonparametric.tie_term``. Na diagonále matice je 1.

    Parametry:
        groups: aspoň dvě skupiny, každá aspoň s jednou hodnotou.
    """
    if len(groups) < 2:
        raise ValueError("Dunnův test potřebuje aspoň dvě skupiny.")
    samples = [as_sample(group, 1) for group in groups]
    # assert  Ověřte, že matice je symetrická
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Dunnův test "
        "(src/extensions.py, funkce dunn; README, sekce Rozšiřující úkoly).")


def friedman(*measurements: np.ndarray) -> HypothesisResult:
    """Vrátí Friedmanův test hypotézy H0: k podmínek (ošetření) má stejné rozdělení,
    měří-li se každý z n subjektů (bloků) ve všech podmínkách (README, sekce Rozšiřující
    úkoly; jako ``scipy.stats.friedmanchisquare``).

    ``measurements[j][i]`` je hodnota subjektu i v podmínce j. Pořadí se přidělují
    v každém subjektu zvlášť (``nonparametric.rankdata`` hodnot jednoho subjektu ve všech
    podmínkách), R_j je součet pořadí podmínky j přes subjekty:

        Q = 12 / (n·k·(k + 1)) · Σ R_j² − 3n(k + 1),
        C = 1 − Σ (t³ − t) / (n·k·(k² − 1))   (shody uvnitř subjektů, ``tie_term``),

    statistika je Q/C, p-hodnota ``tables.p_value("chi2", Q/C, "greater", k − 1)``.

    Parametry:
        measurements: aspoň tři podmínky, stejný počet subjektů n ≥ 1 v každé.
    """
    if len(measurements) < 3:
        raise ValueError("Friedmanův test potřebuje aspoň tři podmínky.")
    samples = [as_sample(values, 1) for values in measurements]
    if len({sample.size for sample in samples}) != 1:
        raise ValueError("Všechny podmínky musejí mít stejný počet subjektů.")
    # assert  Ověřte, že součet R_j je n·k(k + 1)/2
    raise NotImplementedError(
        "Úkol: (BONUS) Doplňte Friedmanův test "
        "(src/extensions.py, funkce friedman; README, sekce Rozšiřující úkoly).")
