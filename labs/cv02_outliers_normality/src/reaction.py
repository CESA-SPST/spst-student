"""Reakční doba z dráhy padajícího pravítka (látka cvičení 2, README, sekce Padající pravítko)."""

from __future__ import annotations

import numpy as np


def reaction_time(drop_cm: np.ndarray, g: float = 9.81) -> np.ndarray:
    """Vrátí reakční doby t = √(2d/g) v sekundách z drah pádu d v centimetrech.

    Pravítko padá volným pádem, za dobu t urazí dráhu d = g·t²/2 (README, sekce Padající pravítko).
    Dráhu v centimetrech převeďte na metry.

    Parametry:
        drop_cm: dráhy pádu pravítka v cm, všechny nezáporné.
        g: tíhové zrychlení v m/s², g > 0.
    """
    drop = np.asarray(drop_cm, dtype=float)
    if not g > 0:
        raise ValueError(f"Tíhové zrychlení musí být kladné, zadáno {g!r}.")
    if np.any(~np.isfinite(drop)) or np.any(drop < 0):
        raise ValueError("Dráhy pádu musí být konečná nezáporná čísla.")
    # assert  Ověřte, že výsledek má stejný tvar jako drop_cm a dráze 0 cm odpovídá 0 s
    raise NotImplementedError(
        "Úkol: Doplňte převod dráhy pádu pravítka na reakční dobu "
        "(src/reaction.py, funkce reaction_time; README, sekce Padající pravítko).")


def drop_for_time(t: float, g: float = 9.81) -> float:
    """Dráha pádu v cm, kterou pravítko urazí za dobu t sekund: d = g·t²/2."""
    return 100.0 * g * t * t / 2.0
