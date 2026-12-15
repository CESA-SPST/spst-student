"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.estimation.confidence_level``), ne přes
slovníkové klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh.
Neznámý nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``coverage.n``).

Modul nepoužívá ``from __future__ import annotations``, protože ``_build`` čte typy polí
za běhu.
"""

import math
import types
import typing
from dataclasses import dataclass, fields, is_dataclass
from pathlib import Path

import yaml

ALTERNATIVES = ("two-sided", "less", "greater")
SOURCES = ("synthetic", "board")
DISTRIBUTIONS = ("normal", "exponential", "uniform")
STATISTICS = ("mean", "median")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    own_file: Path                  # měření z tabule (git je ignoruje)
    example_file: Path              # syntetická ukázka stejného tvaru
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class PopulationConfig:
    """Rozdělení, ze kterého se generují výběry (střední hodnota a σ)."""

    distribution: str               # normal | exponential | uniform
    mean: float
    sd: float                       # u exponential musí být sd = mean


@dataclass(frozen=True)
class DataConfig:
    """Zdroj dat: ``synthetic`` (výběr ze známého rozdělení), nebo ``board`` (měření)."""

    source: str
    n: int                          # rozsah syntetického výběru
    population: PopulationConfig    # rozdělení syntetického výběru
    board_reference: float | None   # skutečná hodnota pro měření z tabule (None = neznámá)


@dataclass(frozen=True)
class EstimationConfig:
    """Spolehlivost a směr intervalů spolehlivosti."""

    confidence_level: float
    alternative: str


@dataclass(frozen=True)
class BootstrapConfig:
    """Percentilový bootstrap."""

    statistic: str                  # mean | median
    n_resamples: int


@dataclass(frozen=True)
class CltConfig:
    """Výběrové rozdělení průměru simulací (centrální limitní věta)."""

    population: PopulationConfig
    sizes: tuple[int, ...]
    repetitions: int


@dataclass(frozen=True)
class CoverageConfig:
    """Simulace pokrytí intervalů spolehlivosti."""

    population: PopulationConfig    # rozdělení pro intervaly pro μ a σ²
    n: int
    repetitions: int
    proportion_nobs: int            # počet pokusů pro interval pro podíl
    proportion_p: float             # skutečná pravděpodobnost úspěchu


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
    estimation: EstimationConfig
    bootstrap: BootstrapConfig
    clt: CltConfig
    coverage: CoverageConfig
    diagnostics: DiagnosticsConfig
    plotting: PlottingConfig

    @property
    def reference_value(self) -> float | None:
        """Skutečná hodnota pro zvolený zdroj dat: u syntetických dat střední hodnota
        rozdělení, u měření ``data.board_reference`` (None = neznámá)."""
        if self.data.source == "synthetic":
            return self.data.population.mean
        return self.data.board_reference


def _convert(value: object, kind: object, key: str, base: Path) -> object:
    """Převede hodnotu z YAML na typ pole; jiný typ skončí ValueError se jménem klíče."""
    if typing.get_origin(kind) in (typing.Union, types.UnionType):
        options = [k for k in typing.get_args(kind) if k is not type(None)]
        if value is None:
            return None
        return _convert(value, options[0], key, base)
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


def _population(population: PopulationConfig, key: str) -> None:
    _choice(population.distribution, DISTRIBUTIONS, f"{key}.distribution")
    _positive(population.sd, f"{key}.sd")
    if population.distribution == "exponential":
        _positive(population.mean, f"{key}.mean")
        if population.sd != population.mean:
            raise ValueError(f"{key}.sd: exponenciální rozdělení má σ rovnou střední "
                             f"hodnotě, nastavte sd = mean (zadáno sd = {population.sd}, "
                             f"mean = {population.mean}).")


def validate_config(cfg: ExperimentConfig) -> None:
    """Ověří rozsahy a povolené hodnoty; při chybě vyvolá ValueError se jménem klíče."""
    if cfg.seed < 0:
        raise ValueError(f"seed: musí být nezáporné celé číslo, zadáno {cfg.seed}.")
    _choice(cfg.data.source, SOURCES, "data.source")
    if cfg.data.n < 2:
        raise ValueError(f"data.n: musí být aspoň 2, zadáno {cfg.data.n}.")
    _population(cfg.data.population, "data.population")
    _probability(cfg.estimation.confidence_level, "estimation.confidence_level")
    _choice(cfg.estimation.alternative, ALTERNATIVES, "estimation.alternative")
    _choice(cfg.bootstrap.statistic, STATISTICS, "bootstrap.statistic")
    _positive(cfg.bootstrap.n_resamples, "bootstrap.n_resamples")
    _population(cfg.clt.population, "clt.population")
    for i, size in enumerate(cfg.clt.sizes):
        _positive(size, f"clt.sizes[{i}]")
    if cfg.clt.repetitions < 2:
        raise ValueError(f"clt.repetitions: musí být aspoň 2, zadáno {cfg.clt.repetitions}.")
    cov = cfg.coverage
    _population(cov.population, "coverage.population")
    if cov.n < 2:
        raise ValueError(f"coverage.n: musí být aspoň 2, zadáno {cov.n}.")
    _positive(cov.repetitions, "coverage.repetitions")
    _positive(cov.proportion_nobs, "coverage.proportion_nobs")
    _probability(cov.proportion_p, "coverage.proportion_p")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.diagnostics.mc_tolerance, "diagnostics.mc_tolerance")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
