"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.grubbs.alpha``), ne přes slovníkové
klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh. Neznámý
nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``simulation.sizes``).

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
BOARDS = ("sprint", "ruler")
DATASETS = ("breast_cancer",)
VARIABLES = (
    "mean radius", "mean texture", "mean perimeter", "mean area", "mean smoothness",
    "mean compactness", "mean concavity", "mean concave points", "mean symmetry",
    "mean fractal dimension", "radius error", "texture error", "perimeter error",
    "area error", "smoothness error", "compactness error", "concavity error",
    "concave points error", "symmetry error", "fractal dimension error", "worst radius",
    "worst texture", "worst perimeter", "worst area", "worst smoothness",
    "worst compactness", "worst concavity", "worst concave points", "worst symmetry",
    "worst fractal dimension")
QUANTILE_METHODS = ("linear", "weibull")
TESTS = ("shapiro", "lilliefors", "anderson", "ks_estimated")
SIM_DISTRIBUTIONS = ("normal", "t5", "lognormal", "exponential")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    sprint_own_file: Path           # sprint, čísla z tabule (git je ignoruje)
    sprint_example_file: Path       # sprint, syntetická ukázka stejného tvaru
    ruler_own_file: Path            # pravítko, čísla z tabule (git je ignoruje)
    ruler_example_file: Path        # pravítko, syntetická ukázka stejného tvaru
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class DataConfig:
    """Zdroj hlavního výběru: ``public`` (veřejná data), nebo ``board`` (měření
    ``board``: ``sprint``, nebo ``ruler``)."""

    source: str
    board: str
    dataset: str                    # breast_cancer = sklearn.datasets.load_breast_cancer
    variable: str                   # sloupec veřejných dat


@dataclass(frozen=True)
class RulerConfig:
    """Převod dráhy pádu pravítka na reakční dobu."""

    g: float                        # tíhové zrychlení [m/s²]


@dataclass(frozen=True)
class OutliersConfig:
    """Pravidla x·σ a k·IQR."""

    sigma_factors: tuple[float, ...]
    ddof: int
    iqr_factor: float
    quantile_method: str


@dataclass(frozen=True)
class GrubbsConfig:
    """Opakovaný Grubbsův test."""

    alpha: float
    alternative: str
    max_steps: int


@dataclass(frozen=True)
class WinsorizeConfig:
    """Winsorizace hlavního výběru: z každé strany se nahradí m = ⌊proportion·n⌋ hodnot."""

    proportion: float


@dataclass(frozen=True)
class NormalityConfig:
    """Testy normality."""

    alpha: float


@dataclass(frozen=True)
class RulesSimulationConfig:
    """Pravidla na výběru z normálního rozdělení N(mean; sd²)."""

    n: int
    mean: float
    sd: float


@dataclass(frozen=True)
class SimulationConfig:
    """Podíl zamítnutí testu normality pro několik rozsahů výběru."""

    test: str
    distribution: str
    sizes: tuple[int, ...]
    repetitions: int
    alpha: float


@dataclass(frozen=True)
class DiagnosticsConfig:
    """Prahy kontrol, které pipeline vypisuje."""

    check_rtol: float               # kontrola knihovny: největší relativní rozdíl
    check_atol: float               # kontrola knihovny: absolutní tolerance (šum), >= 0
    lambda_atol: float              # Box-Cox: největší rozdíl λ proti scipy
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
    ruler: RulerConfig
    outliers: OutliersConfig
    grubbs: GrubbsConfig
    winsorize: WinsorizeConfig
    normality: NormalityConfig
    rules_simulation: RulesSimulationConfig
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


def _choice(value: object, allowed: tuple, key: str) -> None:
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
    _choice(cfg.data.board, BOARDS, "data.board")
    _choice(cfg.data.dataset, DATASETS, "data.dataset")
    _choice(cfg.data.variable, VARIABLES, "data.variable")
    _positive(cfg.ruler.g, "ruler.g")
    for i, k in enumerate(cfg.outliers.sigma_factors):
        _positive(k, f"outliers.sigma_factors[{i}]")
    _choice(cfg.outliers.ddof, (0, 1), "outliers.ddof")
    _positive(cfg.outliers.iqr_factor, "outliers.iqr_factor")
    _choice(cfg.outliers.quantile_method, QUANTILE_METHODS, "outliers.quantile_method")
    _probability(cfg.grubbs.alpha, "grubbs.alpha")
    _choice(cfg.grubbs.alternative, ALTERNATIVES, "grubbs.alternative")
    _positive(cfg.grubbs.max_steps, "grubbs.max_steps")
    if not 0.0 <= cfg.winsorize.proportion < 0.5:
        raise ValueError(f"winsorize.proportion: hodnota musí ležet v intervalu [0; 0,5), "
                         f"zadáno {cfg.winsorize.proportion}.")
    _probability(cfg.normality.alpha, "normality.alpha")
    rules = cfg.rules_simulation
    if rules.n < 4:
        raise ValueError(f"rules_simulation.n: musí být aspoň 4, zadáno {rules.n}.")
    _positive(rules.sd, "rules_simulation.sd")
    sim = cfg.simulation
    _choice(sim.test, TESTS, "simulation.test")
    _choice(sim.distribution, SIM_DISTRIBUTIONS, "simulation.distribution")
    for i, n in enumerate(sim.sizes):
        if n < 5:
            raise ValueError(f"simulation.sizes[{i}]: musí být aspoň 5, zadáno {n}.")
    _positive(sim.repetitions, "simulation.repetitions")
    _probability(sim.alpha, "simulation.alpha")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.diagnostics.lambda_atol, "diagnostics.lambda_atol")
    _positive(cfg.diagnostics.mc_tolerance, "diagnostics.mc_tolerance")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
