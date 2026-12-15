"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.mean_test.alpha``), ne přes slovníkové
klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh. Neznámý
nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``simulation.n``).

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
DATASETS = ("diabetes",)
VARIABLES = ("age", "bmi", "bp", "s1", "s2", "s3", "s4", "s5", "s6")
DISTRIBUTIONS = ("norm", "t", "chi2")
SIM_DISTRIBUTIONS = ("normal", "exponential")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    jump_own_file: Path             # skok z místa, čísla z tabule (git je ignoruje)
    jump_example_file: Path         # skok z místa, syntetická ukázka stejného tvaru
    throw_own_file: Path            # hod na terč, čísla z tabule (git je ignoruje)
    throw_example_file: Path        # hod na terč, syntetická ukázka stejného tvaru
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class DataConfig:
    """Zdroj dat t-testu: ``public`` (veřejná data), nebo ``board`` (skok z místa)."""

    source: str
    dataset: str                    # diabetes = sklearn.datasets.load_diabetes(scaled=False)
    variable: str                   # sloupec veřejných dat


@dataclass(frozen=True)
class MeanHypothesis:
    """Hodnota z H0 a směr alternativy pro jeden zdroj dat."""

    mu0: float
    alternative: str


@dataclass(frozen=True)
class MeanTestConfig:
    """Jednovýběrový t-test H0: μ = μ0."""

    alpha: float
    public: MeanHypothesis
    board: MeanHypothesis


@dataclass(frozen=True)
class VarianceTestConfig:
    """χ² test rozptylu H0: σ² = σ0² (hod na terč)."""

    alpha: float
    var0: float
    alternative: str


@dataclass(frozen=True)
class TablesConfig:
    """Vlastní tabulka kritických hodnot."""

    dist: str
    alternative: str
    alphas: tuple[float, ...]
    dfs: tuple[int, ...]


@dataclass(frozen=True)
class SimulationConfig:
    """Simulace rozdělení p-hodnot t-testu při platné H0."""

    distribution: str
    n: int
    repetitions: int
    mu0: float
    sigma: float
    alternative: str
    alpha: float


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
    mean_test: MeanTestConfig
    variance_test: VarianceTestConfig
    tables: TablesConfig
    simulation: SimulationConfig
    diagnostics: DiagnosticsConfig
    plotting: PlottingConfig

    @property
    def hypothesis(self) -> MeanHypothesis:
        """Hodnota z H0 a alternativa t-testu pro zvolený zdroj dat (``data.source``)."""
        return getattr(self.mean_test, self.data.source)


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
    _choice(cfg.data.variable, VARIABLES, "data.variable")
    _probability(cfg.mean_test.alpha, "mean_test.alpha")
    for source in SOURCES:
        hypothesis = getattr(cfg.mean_test, source)
        _choice(hypothesis.alternative, ALTERNATIVES, f"mean_test.{source}.alternative")
    _probability(cfg.variance_test.alpha, "variance_test.alpha")
    _positive(cfg.variance_test.var0, "variance_test.var0")
    _choice(cfg.variance_test.alternative, ALTERNATIVES, "variance_test.alternative")
    _choice(cfg.tables.dist, DISTRIBUTIONS, "tables.dist")
    _choice(cfg.tables.alternative, ALTERNATIVES, "tables.alternative")
    for i, alpha in enumerate(cfg.tables.alphas):
        _probability(alpha, f"tables.alphas[{i}]")
    for i, df in enumerate(cfg.tables.dfs):
        _positive(df, f"tables.dfs[{i}]")
    sim = cfg.simulation
    _choice(sim.distribution, SIM_DISTRIBUTIONS, "simulation.distribution")
    if sim.n < 2:
        raise ValueError(f"simulation.n: musí být aspoň 2, zadáno {sim.n}.")
    _positive(sim.repetitions, "simulation.repetitions")
    _positive(sim.sigma, "simulation.sigma")
    if sim.distribution == "exponential":
        _positive(sim.mu0, "simulation.mu0")
    _choice(sim.alternative, ALTERNATIVES, "simulation.alternative")
    _probability(sim.alpha, "simulation.alpha")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.diagnostics.mc_tolerance, "diagnostics.mc_tolerance")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
