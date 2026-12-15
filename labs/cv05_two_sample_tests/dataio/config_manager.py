"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.mean_test.alpha``), ne přes slovníkové
klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh. Neznámý
nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``simulation.n1``).

Modul nepoužívá ``from __future__ import annotations``, protože ``_build`` čte typy polí
za běhu.
"""

import math
import typing
from dataclasses import dataclass, fields, is_dataclass
from pathlib import Path

import yaml

ALTERNATIVES = ("two-sided", "less", "greater")
DATASETS = ("penguins",)
SPECIES = ("Adelie", "Chinstrap", "Gentoo", "all")
VARIABLES = ("bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g")
MEASUREMENTS = ("jump", "pulse")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    jump_own_file: Path             # skok se švihem a bez něj, vlastní měření (git je ignoruje)
    jump_example_file: Path         # skok, syntetická ukázka stejného tvaru
    pulse_own_file: Path            # tep vsedě a po dřepech, vlastní měření (git je ignoruje)
    pulse_example_file: Path        # tep, syntetická ukázka stejného tvaru
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class DataConfig:
    """Veřejná data pro nezávislé výběry a druh párového měření."""

    dataset: str                    # penguins = palmerpenguins.load_penguins()
    species: str                    # Adelie | Chinstrap | Gentoo | all
    variable: str                   # sloupec dat Palmer Penguins
    measurement: str                # jump | pulse (párové měření z data/own, jinak ukázka)


@dataclass(frozen=True)
class HypothesisConfig:
    """Hladina významnosti a směr alternativy jednoho testu."""

    alpha: float
    alternative: str


@dataclass(frozen=True)
class PermutationConfig:
    """Permutační test rozdílu průměrů."""

    alpha: float
    alternative: str
    n_resamples: int                # počet náhodných permutací N


@dataclass(frozen=True)
class PairedHypothesis:
    """Směr alternativy párového testu pro jeden druh měření."""

    alternative: str


@dataclass(frozen=True)
class PairedTestConfig:
    """Párový t-test H0: μ_d = 0."""

    alpha: float
    jump: PairedHypothesis
    pulse: PairedHypothesis


@dataclass(frozen=True)
class TablesConfig:
    """Vlastní tabulka kritických hodnot rozdělení F."""

    alternative: str
    alphas: tuple[float, ...]
    dfs: tuple[tuple[int, ...], ...]    # dvojice (df1, df2)


@dataclass(frozen=True)
class SimulationConfig:
    """Simulace skutečné hladiny Studentova a Welchova testu při platné H0."""

    n1: int
    n2: int
    sigma1: float
    sigma2: float
    repetitions: int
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
    variance_test: HypothesisConfig
    mean_test: HypothesisConfig
    permutation_test: PermutationConfig
    paired_test: PairedTestConfig
    tables: TablesConfig
    simulation: SimulationConfig
    diagnostics: DiagnosticsConfig
    plotting: PlottingConfig

    @property
    def paired_hypothesis(self) -> PairedHypothesis:
        """Směr alternativy párového testu pro zvolené měření (``data.measurement``)."""
        return getattr(self.paired_test, self.data.measurement)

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
    _choice(cfg.data.dataset, DATASETS, "data.dataset")
    _choice(cfg.data.species, SPECIES, "data.species")
    _choice(cfg.data.variable, VARIABLES, "data.variable")
    _choice(cfg.data.measurement, MEASUREMENTS, "data.measurement")
    for section in ("variance_test", "mean_test", "permutation_test"):
        test = getattr(cfg, section)
        _probability(test.alpha, f"{section}.alpha")
        _choice(test.alternative, ALTERNATIVES, f"{section}.alternative")
    _positive(cfg.permutation_test.n_resamples, "permutation_test.n_resamples")
    _probability(cfg.paired_test.alpha, "paired_test.alpha")
    for kind in MEASUREMENTS:
        hypothesis = getattr(cfg.paired_test, kind)
        _choice(hypothesis.alternative, ALTERNATIVES, f"paired_test.{kind}.alternative")
    _choice(cfg.tables.alternative, ALTERNATIVES, "tables.alternative")
    for i, alpha in enumerate(cfg.tables.alphas):
        _probability(alpha, f"tables.alphas[{i}]")
    for i, pair in enumerate(cfg.tables.dfs):
        if len(pair) != 2 or min(pair) <= 0:
            raise ValueError(f"tables.dfs[{i}]: očekávána dvojice kladných celých čísel "
                             f"[df1, df2], zadáno {list(pair)}.")
    sim = cfg.simulation
    if min(sim.n1, sim.n2) < 2:
        raise ValueError(f"simulation.n1, simulation.n2: musí být aspoň 2, zadáno "
                         f"{sim.n1} a {sim.n2}.")
    _positive(sim.sigma1, "simulation.sigma1")
    _positive(sim.sigma2, "simulation.sigma2")
    _positive(sim.repetitions, "simulation.repetitions")
    _choice(sim.alternative, ALTERNATIVES, "simulation.alternative")
    _probability(sim.alpha, "simulation.alpha")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.diagnostics.mc_tolerance, "diagnostics.mc_tolerance")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
