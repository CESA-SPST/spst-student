"""Nastavení jednoho běhu pipeline a jeho kontrola (předvyplněné).

Hodnoty pocházejí z konstant na začátku vstupního skriptu ``cviceni_12.py``
(``settings_from_constants``); testy si nastavení sestaví samy. Chybná hodnota vyvolá
``ValueError`` se jménem konstanty, vstupní skript ji vypíše jako
``[CHYBA NASTAVENI] …`` a skončí kódem 1.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

SOURCES = ("example", "own")
DESIGNS = ("paired", "independent")
ALTERNATIVES = ("two-sided", "less", "greater")
TEST_RULES = ("auto", "rank")


@dataclass(frozen=True)
class Settings:
    """Nastavení jednoho běhu (README, sekce Pokyny k vypracování)."""

    source: str                         # example | own
    design: str                         # paired | independent
    conditions: tuple[str, str]         # názvy podmínek ve sloupci condition
    question: str                       # otázka studie zapsaná předem
    value_label: str                    # název měřené veličiny
    value_unit: str                     # jednotka sloupce value
    alternative: str                    # two-sided | less | greater (podmínka 1 proti 2)
    alpha: float                        # hladina významnosti
    planned_effect: float               # plánovaný standardizovaný účinek d (> 0)
    target_power: float                 # požadovaná síla testu
    own_file: Path                      # vlastní data (data/own/study.csv)
    example_files: dict[str, Path]      # syntetická ukázka podle designu
    graphs_dir: Path                    # grafy a kostra zprávy
    test_rule: str = "auto"             # auto = pravidlo z README 5.3 | rank = pořadový test


def _text(value: object, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name}: očekáván neprázdný text, zadáno {value!r}.")


def _probability(value: object, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not 0.0 < value < 1.0:
        raise ValueError(f"{name}: hodnota musí ležet v intervalu (0; 1), zadáno {value!r}.")


def check_settings(cfg: Settings) -> None:
    """Ověří nastavení; při chybě vyvolá ``ValueError`` se jménem konstanty."""
    if cfg.source not in SOURCES:
        raise ValueError(f"DATA_SOURCE: povolené hodnoty {SOURCES}, zadáno {cfg.source!r}.")
    if cfg.design not in DESIGNS:
        raise ValueError(f"DESIGN: povolené hodnoty {DESIGNS}, zadáno {cfg.design!r}.")
    if cfg.alternative not in ALTERNATIVES:
        raise ValueError(f"ALTERNATIVE: povolené hodnoty {ALTERNATIVES}, "
                         f"zadáno {cfg.alternative!r}.")
    if cfg.test_rule not in TEST_RULES:
        raise ValueError(f"TEST_RULE: povolené hodnoty {TEST_RULES}, zadáno {cfg.test_rule!r}.")
    conditions = cfg.conditions
    if not (isinstance(conditions, tuple) and len(conditions) == 2):
        raise ValueError(f"CONDITIONS: očekávána dvojice názvů podmínek, zadáno {conditions!r}.")
    for name in conditions:
        _text(name, "CONDITIONS")
    if conditions[0] == conditions[1]:
        raise ValueError(f"CONDITIONS: názvy podmínek se musejí lišit, zadáno {conditions!r}.")
    for value, name in ((cfg.question, "QUESTION"), (cfg.value_label, "VALUE_LABEL"),
                        (cfg.value_unit, "VALUE_UNIT")):
        _text(value, name)
    _probability(cfg.alpha, "ALPHA")
    _probability(cfg.target_power, "TARGET_POWER")
    if cfg.target_power <= cfg.alpha:
        raise ValueError(f"TARGET_POWER: síla musí být větší než ALPHA, zadáno "
                         f"{cfg.target_power!r} a {cfg.alpha!r}.")
    effect = cfg.planned_effect
    if isinstance(effect, bool) or not isinstance(effect, (int, float)) \
            or not 0.0 < effect < math.inf:
        raise ValueError(f"PLANNED_EFFECT: očekáváno kladné číslo (velikost účinku d), "
                         f"zadáno {effect!r}.")
