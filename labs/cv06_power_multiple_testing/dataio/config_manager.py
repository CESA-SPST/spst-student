"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.mean_test.alpha``), ne přes slovníkové
klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh. Neznámý
nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``power.alpha``).

Modul nepoužívá ``from __future__ import annotations``, protože ``_build`` čte typy polí
za běhu.
"""

import math
import typing
from dataclasses import dataclass, fields, is_dataclass
from pathlib import Path

import yaml

ALTERNATIVES = ("two-sided", "less", "greater")
METHODS = ("bonferroni", "holm", "fdr_bh")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    own_file: Path                  # počty úspěchů ve skupině, vlastní měření (git je ignoruje)
    example_file: Path              # syntetická ukázka stejného tvaru
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class MeasurementConfig:
    """Binomický test počtu úspěchů každé osoby."""

    trials: int                     # počet pokusů n na osobu
    p0: float                       # pravděpodobnost úspěchu z H0
    alternative: str
    alpha: float


@dataclass(frozen=True)
class PowerConfig:
    """Síla z-testu a rozsah výběru (z-aproximace)."""

    delta: float                    # skutečný rozdíl δ (jednotka měření)
    sigma: float                    # směrodatná odchylka σ
    nobs: int                       # rozsah výběru (u dvou výběrů v každé skupině)
    alpha: float
    alternative: str
    target_power: float             # požadovaná síla
    curve_nobs: tuple[int, ...]     # rozsahy výběru křivek síly
    curve_max_delta: float          # nejvyšší δ v grafu

    @property
    def effect_size(self) -> float:
        """Standardizovaný účinek d = δ/σ."""
        return self.delta / self.sigma


@dataclass(frozen=True)
class SimulationConfig:
    """Síla jednovýběrového t-testu simulací (σ, n, α a alternativa ze sekce power)."""

    deltas: tuple[float, ...]       # skutečné střední hodnoty δ
    repetitions: int


@dataclass(frozen=True)
class MultipleTestingConfig:
    """Korekce pro mnohonásobné testování a jejich simulace."""

    alpha: float                    # FWER, nebo FDR
    methods: tuple[str, ...]
    m: int                          # počet testů v jedné simulované studii
    m_false: int                    # počet testů, u kterých H0 neplatí
    effect: float                   # posun z-statistiky testů s neplatnou H0
    repetitions: int


@dataclass(frozen=True)
class PHackingConfig:
    """Simulace p-hackingu (více výsledků, průběžné nahlížení do dat)."""

    alpha: float
    outcomes: int
    nobs: int
    n_start: int
    n_step: int
    n_max: int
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
    curve_points: int               # počet bodů křivek síly (fáze 2 a 3), >= 2


@dataclass(frozen=True)
class ExperimentConfig:
    """Kompletní konfigurace cvičení."""

    seed: int
    paths: PathsConfig
    measurement: MeasurementConfig
    power: PowerConfig
    simulation: SimulationConfig
    multiple_testing: MultipleTestingConfig
    p_hacking: PHackingConfig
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
    meas = cfg.measurement
    if meas.trials < 1:
        raise ValueError(f"measurement.trials: musí být aspoň 1, zadáno {meas.trials}.")
    _probability(meas.p0, "measurement.p0")
    _choice(meas.alternative, ALTERNATIVES, "measurement.alternative")
    _probability(meas.alpha, "measurement.alpha")
    power = cfg.power
    _positive(power.sigma, "power.sigma")
    _positive(power.nobs, "power.nobs")
    _probability(power.alpha, "power.alpha")
    _choice(power.alternative, ALTERNATIVES, "power.alternative")
    if not power.alpha < power.target_power < 1.0:
        raise ValueError(f"power.target_power: hodnota musí ležet v intervalu "
                         f"(power.alpha; 1), zadáno {power.target_power}.")
    if power.delta == 0 or (power.alternative == "greater" and power.delta < 0) or (
            power.alternative == "less" and power.delta > 0):
        raise ValueError(f"power.delta: musí být nenulové a ve směru alternativy "
                         f"{power.alternative!r}, zadáno {power.delta}.")
    for i, n in enumerate(power.curve_nobs):
        _positive(n, f"power.curve_nobs[{i}]")
    _positive(power.curve_max_delta, "power.curve_max_delta")
    if power.nobs < 2:
        raise ValueError(f"power.nobs: t-test v simulaci potřebuje aspoň 2 hodnoty, "
                         f"zadáno {power.nobs}.")
    _positive(cfg.simulation.repetitions, "simulation.repetitions")
    mt = cfg.multiple_testing
    _probability(mt.alpha, "multiple_testing.alpha")
    for i, method in enumerate(mt.methods):
        _choice(method, METHODS, f"multiple_testing.methods[{i}]")
    _positive(mt.m, "multiple_testing.m")
    if not 0 <= mt.m_false <= mt.m:
        raise ValueError(f"multiple_testing.m_false: musí ležet mezi 0 a m = {mt.m}, "
                         f"zadáno {mt.m_false}.")
    _nonnegative(mt.effect, "multiple_testing.effect")
    _positive(mt.repetitions, "multiple_testing.repetitions")
    hack = cfg.p_hacking
    _probability(hack.alpha, "p_hacking.alpha")
    _positive(hack.outcomes, "p_hacking.outcomes")
    if hack.nobs < 2 or hack.n_start < 2:
        raise ValueError(f"p_hacking.nobs, p_hacking.n_start: t-test potřebuje aspoň "
                         f"2 hodnoty, zadáno {hack.nobs} a {hack.n_start}.")
    _positive(hack.n_step, "p_hacking.n_step")
    if hack.n_max < hack.n_start:
        raise ValueError(f"p_hacking.n_max: nesmí být menší než n_start = {hack.n_start}, "
                         f"zadáno {hack.n_max}.")
    _positive(hack.repetitions, "p_hacking.repetitions")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.diagnostics.mc_tolerance, "diagnostics.mc_tolerance")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
    if cfg.plotting.curve_points < 2:
        raise ValueError(f"plotting.curve_points: křivka potřebuje aspoň 2 body, "
                         f"zadáno {cfg.plotting.curve_points}.")
