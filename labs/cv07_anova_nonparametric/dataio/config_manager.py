"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.anova.alpha``), ne přes slovníkové
klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh. Neznámý
nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``anova.alpha``).

Modul nepoužívá ``from __future__ import annotations``, protože ``_build`` čte typy polí
za běhu.
"""

import math
import typing
from dataclasses import dataclass, fields, is_dataclass
from pathlib import Path

import yaml

ALTERNATIVES = ("two-sided", "less", "greater")
SOURCES = ("public", "board")
DATASETS = ("penguins", "iris")
VARIABLES = {"penguins": ("bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"),
             "iris": ("sepal_length", "sepal_width", "petal_length", "petal_width")}
RANK_METHODS = ("auto", "exact", "asymptotic")
DISTRIBUTIONS = ("normal", "laplace")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    own_file: Path                  # dolet ve skupinách, vlastní měření (git je ignoruje)
    example_file: Path              # syntetická ukázka stejného tvaru
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class DataConfig:
    """Zdroj dat: veřejná data podle druhu, nebo měření (data/own/, jinak ukázka)."""

    source: str                     # public | board
    dataset: str                    # penguins | iris (jen source: public)
    variable: str                   # číselný sloupec veřejných dat


@dataclass(frozen=True)
class AnovaConfig:
    """Analýza rozptylu a Tukeyho metoda."""

    alpha: float                    # hladina F-testu; Tukeyho intervaly mají spolehlivost 1 − α


@dataclass(frozen=True)
class RankTestsConfig:
    """Kruskalův–Wallisův test a párová porovnání Mannovým–Whitneyovým testem."""

    alpha: float                    # hladina Kruskalova–Wallisova testu; párová porovnání α/m
    method: str                     # auto | exact | asymptotic (Mannův–Whitneyův test)


@dataclass(frozen=True)
class SimulationConfig:
    """Hladina a síla t-testu, Wilcoxonova a znaménkového testu simulací."""

    nobs: int                       # rozsah výběru n
    shifts: tuple[float, ...]       # skutečný medián δ v násobcích σ (0: H0 platí)
    distributions: tuple[str, ...]  # normal | laplace
    alpha: float
    alternative: str
    repetitions: int


@dataclass(frozen=True)
class DiagnosticsConfig:
    """Prahy kontrol, které pipeline vypisuje."""

    check_rtol: float               # kontrola knihovny: největší relativní rozdíl
    check_atol: float               # kontrola knihovny: absolutní tolerance (šum), >= 0
    mc_tolerance: float             # povolená odchylka v násobcích Monte Carlo chyby


@dataclass(frozen=True)
class PlottingConfig:
    """Vzhled grafů."""

    dpi: int
    figsize: tuple[float, ...]


@dataclass(frozen=True)
class ExperimentConfig:
    """Kompletní konfigurace cvičení."""

    seed: int
    paths: PathsConfig
    data: DataConfig
    anova: AnovaConfig
    rank_tests: RankTestsConfig
    simulation: SimulationConfig
    diagnostics: DiagnosticsConfig
    plotting: PlottingConfig


def _convert(value: object, kind: object, key: str, base: Path) -> object:
    """Převede hodnotu z YAML na typ pole; jiný typ skončí ValueError se jménem klíče."""
    if typing.get_origin(kind) is tuple:
        item = typing.get_args(kind)[0]
        if not isinstance(value, list) or not value:
            raise ValueError(f"{key}: očekáván neprázdný seznam, zadáno {value!r}.")
        return tuple(_convert(v, item, f"{key}[{i}]", base) for i, v in enumerate(value))
    if kind is float and isinstance(value, (int, float)) and not isinstance(value, bool):
        if not math.isfinite(value):
            raise ValueError(f"{key}: očekáváno konečné číslo, zadáno {value!r}.")
        return float(value)
    if kind is int and isinstance(value, int) and not isinstance(value, bool):
        return value
    if kind is str and isinstance(value, str):
        return value
    if kind is Path and isinstance(value, str) and value.strip():
        path = Path(value)
        return path if path.is_absolute() else (base / path).resolve()
    name = getattr(kind, "__name__", str(kind))
    raise ValueError(f"{key}: očekáván typ {name}, zadáno {value!r}.")


def _build(cls: type, raw: object, base: Path, prefix: str = "") -> object:
    """Sestaví dataclass ze slovníku; kontroluje neznámé a chybějící klíče i typy."""
    if not isinstance(raw, dict):
        raise ValueError(f"{prefix.rstrip('.') or 'config.yaml'}: očekávána sekce s klíči.")
    hints = typing.get_type_hints(cls)
    names = [f.name for f in fields(cls)]
    for key in raw:
        if key not in names:
            raise ValueError(f"{prefix}{key}: neznámý klíč.")
    values = {}
    for name in names:
        if name not in raw:
            raise ValueError(f"{prefix}{name}: chybí v config.yaml.")
        kind = hints[name]
        if is_dataclass(kind):
            values[name] = _build(kind, raw[name], base, f"{prefix}{name}.")
        else:
            values[name] = _convert(raw[name], kind, f"{prefix}{name}", base)
    return cls(**values)


def load_config(filepath: str | Path = "config.yaml") -> ExperimentConfig:
    """Načte YAML, sestaví ``ExperimentConfig``, zavolá ``validate_config`` a vrátí ho.
    Chybějící soubor vyvolá ``FileNotFoundError``, neplatný YAML ``ValueError`` se jménem
    souboru."""
    path = Path(filepath)
    if not path.is_file():
        raise FileNotFoundError(f"Konfigurační soubor {path} neexistuje.")
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ValueError(f"Soubor {path.name} není platný YAML: {exc}") from exc
    cfg = _build(ExperimentConfig, raw, path.resolve().parent)
    validate_config(cfg)
    return cfg


def _choice(value: str, allowed: tuple[str, ...], key: str) -> None:
    if value not in allowed:
        raise ValueError(f"{key}: povolené hodnoty {allowed}, zadáno {value!r}.")


def _probability(value: float, key: str) -> None:
    if not 0.0 < value < 1.0:
        raise ValueError(f"{key}: hodnota musí ležet v intervalu (0; 1), zadáno {value}.")


def _positive(value: float, key: str) -> None:
    if not value > 0:
        raise ValueError(f"{key}: musí být kladné, zadáno {value}.")


def _nonnegative(value: float, key: str) -> None:
    if not value >= 0:
        raise ValueError(f"{key}: nesmí být záporné, zadáno {value}.")


def validate_config(cfg: ExperimentConfig) -> None:
    """Ověří rozsahy a povolené hodnoty; při chybě vyvolá ValueError se jménem klíče."""
    if cfg.seed < 0:
        raise ValueError(f"seed: musí být nezáporné celé číslo, zadáno {cfg.seed}.")
    _choice(cfg.data.source, SOURCES, "data.source")
    _choice(cfg.data.dataset, DATASETS, "data.dataset")
    _choice(cfg.data.variable, VARIABLES[cfg.data.dataset], "data.variable")
    _probability(cfg.anova.alpha, "anova.alpha")
    _probability(cfg.rank_tests.alpha, "rank_tests.alpha")
    _choice(cfg.rank_tests.method, RANK_METHODS, "rank_tests.method")
    sim = cfg.simulation
    if sim.nobs < 2:
        raise ValueError(f"simulation.nobs: t-test potřebuje aspoň 2 hodnoty, zadáno {sim.nobs}.")
    for i, distribution in enumerate(sim.distributions):
        _choice(distribution, DISTRIBUTIONS, f"simulation.distributions[{i}]")
    _probability(sim.alpha, "simulation.alpha")
    _choice(sim.alternative, ALTERNATIVES, "simulation.alternative")
    _positive(sim.repetitions, "simulation.repetitions")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.diagnostics.mc_tolerance, "diagnostics.mc_tolerance")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
