"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.correlation_test.alpha``), ne přes slovníkové
klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh. Neznámý
nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``regression_to_mean.n``).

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
DATASETS = ("penguins",)
SPECIES = ("Adelie", "Chinstrap", "Gentoo", "all")
VARIABLES = ("bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g")
MEASUREMENTS = ("sprint", "span")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    sprint_own_file: Path           # skok a sprint, vlastní měření (git je ignoruje)
    sprint_example_file: Path       # skok a sprint, syntetická ukázka stejného tvaru
    span_own_file: Path             # výška a rozpětí paží, vlastní měření (git je ignoruje)
    span_example_file: Path         # výška a rozpětí paží, syntetická ukázka
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class DataConfig:
    """Zdroj dat korelační analýzy, proměnné dat Palmer Penguins a druh měření."""

    source: str                     # public | board
    dataset: str                    # penguins = palmerpenguins.load_penguins()
    species: str                    # Adelie | Chinstrap | Gentoo | all
    x_variable: str                 # sloupec dat Palmer Penguins (proměnná x)
    y_variable: str                 # sloupec dat Palmer Penguins (proměnná y)
    control_variable: str           # sloupec proměnné z parciální korelace
    measurement: str                # sprint | span (měření z data/own, jinak ukázka)


@dataclass(frozen=True)
class CorrelationHypothesis:
    """Směr alternativy testu H0: ρ = 0 pro jeden zdroj dat."""

    alternative: str


@dataclass(frozen=True)
class BoardHypotheses:
    """Směr alternativy pro každý druh měření."""

    sprint: CorrelationHypothesis
    span: CorrelationHypothesis


@dataclass(frozen=True)
class CorrelationTestConfig:
    """t-test H0: ρ = 0 a interval spolehlivosti pro ρ."""

    alpha: float
    public: CorrelationHypothesis
    board: BoardHypotheses


@dataclass(frozen=True)
class RegressionToMeanConfig:
    """Simulace dvou měření téže skupiny osob."""

    n: int
    mean: float
    sd_true: float
    sd_error: float
    top_fraction: float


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
    correlation_test: CorrelationTestConfig
    regression_to_mean: RegressionToMeanConfig
    diagnostics: DiagnosticsConfig
    plotting: PlottingConfig

    @property
    def hypothesis(self) -> CorrelationHypothesis:
        """Směr alternativy pro zvolený zdroj dat (``data.source``; u ``board`` podle
        ``data.measurement``)."""
        if self.data.source == "public":
            return self.correlation_test.public
        return getattr(self.correlation_test.board, self.data.measurement)

    @property
    def measurement_files(self) -> tuple[Path, Path]:
        """Vlastní a ukázkový soubor zvoleného měření (``data.measurement``)."""
        kind = self.data.measurement
        return (getattr(self.paths, f"{kind}_own_file"),
                getattr(self.paths, f"{kind}_example_file"))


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
    _choice(cfg.data.species, SPECIES, "data.species")
    for key in ("x_variable", "y_variable", "control_variable"):
        _choice(getattr(cfg.data, key), VARIABLES, f"data.{key}")
    variables = (cfg.data.x_variable, cfg.data.y_variable, cfg.data.control_variable)
    if len(set(variables)) != 3:
        raise ValueError(f"data.x_variable, data.y_variable, data.control_variable: musí být "
                         f"tři různé proměnné, zadáno {list(variables)}.")
    _choice(cfg.data.measurement, MEASUREMENTS, "data.measurement")
    _probability(cfg.correlation_test.alpha, "correlation_test.alpha")
    _choice(cfg.correlation_test.public.alternative, ALTERNATIVES,
            "correlation_test.public.alternative")
    for kind in MEASUREMENTS:
        hypothesis = getattr(cfg.correlation_test.board, kind)
        _choice(hypothesis.alternative, ALTERNATIVES,
                f"correlation_test.board.{kind}.alternative")
    rtm = cfg.regression_to_mean
    if rtm.n < 20:
        raise ValueError(f"regression_to_mean.n: musí být aspoň 20, zadáno {rtm.n}.")
    _positive(rtm.sd_true, "regression_to_mean.sd_true")
    _positive(rtm.sd_error, "regression_to_mean.sd_error")
    if not 0.0 < rtm.top_fraction <= 0.5:
        raise ValueError(f"regression_to_mean.top_fraction: hodnota musí ležet v intervalu "
                         f"(0; 0,5], zadáno {rtm.top_fraction}.")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.diagnostics.mc_tolerance, "diagnostics.mc_tolerance")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
