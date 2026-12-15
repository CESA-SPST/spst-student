"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.regression.alpha``), ne přes slovníkové
klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh. Neznámý
nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``coverage.reps``).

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
VARIABLES = ("age", "bmi", "bp", "s1", "s2", "s3", "s4", "s5", "s6", "target")
CATEGORICAL = ("sex",)
LONGLEY = ("GNPDEFL", "GNP", "UNEMP", "ARMED", "POP", "YEAR")
MEASUREMENTS = ("runup", "pendulum")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    runup_own_file: Path            # skok a rozběh, vlastní měření (git je ignoruje)
    runup_example_file: Path        # skok a rozběh, syntetická ukázka stejného tvaru
    pendulum_own_file: Path         # kyvadlo, vlastní měření (git je ignoruje)
    pendulum_example_file: Path     # kyvadlo, syntetická ukázka
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class DataConfig:
    """Zdroj dat jednoduché regrese, proměnné dat Diabetes a druh měření."""

    source: str                     # public | board
    dataset: str                    # diabetes = sklearn.datasets.load_diabetes(scaled=False)
    x_variable: str                 # vysvětlující proměnná x (sloupec dat Diabetes)
    y_variable: str                 # vysvětlovaná proměnná y
    measurement: str                # runup | pendulum (měření z data/own, jinak ukázka)


@dataclass(frozen=True)
class RegressionHypothesis:
    """Směr alternativy testu H0: β₁ = 0 a body x₀ pro intervaly u jednoho zdroje dat."""

    alternative: str
    x0: tuple[float, ...]


@dataclass(frozen=True)
class BoardHypotheses:
    """Nastavení pro každý druh měření."""

    runup: RegressionHypothesis
    pendulum: RegressionHypothesis


@dataclass(frozen=True)
class RegressionConfig:
    """Testy koeficientů, interval spolehlivosti a predikční interval (1 − α)."""

    alpha: float
    interval_alternative: str       # směr intervalů v bodě x₀
    public: RegressionHypothesis
    board: BoardHypotheses


@dataclass(frozen=True)
class MultipleConfig:
    """Vícenásobná regrese na datech Diabetes: menší model a přidané proměnné."""

    reduced: tuple[str, ...]        # vysvětlující proměnné menšího modelu
    added: tuple[str, ...]          # proměnné přidané ve větším modelu (sex = kategorická)


@dataclass(frozen=True)
class CollinearityConfig:
    """Kolinearita na datech Longley."""

    predictors: tuple[str, ...]     # vysvětlující proměnné modelu pro TOTEMP
    focus: str                      # proměnná, jejíž směrnice se srovná v obou modelech
    vif_threshold: float            # hranice VIF pro upozornění


@dataclass(frozen=True)
class PowerLawConfig:
    """Mocninný vztah T = a·L^b (kyvadlo) a log–log model."""

    slope0: float                   # směrnice log–log přímky podle teorie (b = 0,5)
    alternative: str                # směr alternativy testu H0: b = slope0
    g_reference: float              # srovnávací hodnota tíhového zrychlení [m/s²]


@dataclass(frozen=True)
class CoverageConfig:
    """Simulace pokrytí intervalu spolehlivosti a predikčního intervalu."""

    reps: int                       # počet simulovaných datových souborů
    levels: tuple[float, ...]       # úrovně x (řízená vysvětlující proměnná)
    repeats: int                    # počet měření na každé úrovni
    intercept: float                # skutečné β₀
    slope: float                    # skutečné β₁
    sigma: float                    # skutečné σ
    x0: float                       # bod, ve kterém se intervaly počítají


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
    regression: RegressionConfig
    multiple: MultipleConfig
    collinearity: CollinearityConfig
    power_law: PowerLawConfig
    coverage: CoverageConfig
    diagnostics: DiagnosticsConfig
    plotting: PlottingConfig

    @property
    def hypothesis(self) -> RegressionHypothesis:
        """Směr alternativy a body x₀ pro zvolený zdroj dat (``data.source``; u ``board``
        podle ``data.measurement``)."""
        if self.data.source == "public":
            return self.regression.public
        return getattr(self.regression.board, self.data.measurement)

    def measurement_files(self, kind: str | None = None) -> tuple[Path, Path]:
        """Vlastní a ukázkový soubor měření ``kind`` (výchozí ``data.measurement``)."""
        kind = kind or self.data.measurement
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


def _names(values: tuple[str, ...], allowed: tuple[str, ...], key: str) -> None:
    for value in values:
        _choice(value, allowed, key)
    if len(set(values)) != len(values):
        raise ValueError(f"{key}: proměnné se nesmějí opakovat, zadáno {list(values)}.")


def validate_config(cfg: ExperimentConfig) -> None:
    """Ověří rozsahy a povolené hodnoty; při chybě vyvolá ValueError se jménem klíče."""
    if cfg.seed < 0:
        raise ValueError(f"seed: musí být nezáporné celé číslo, zadáno {cfg.seed}.")
    _choice(cfg.data.source, SOURCES, "data.source")
    _choice(cfg.data.dataset, DATASETS, "data.dataset")
    _choice(cfg.data.x_variable, VARIABLES, "data.x_variable")
    _choice(cfg.data.y_variable, VARIABLES, "data.y_variable")
    if cfg.data.x_variable == cfg.data.y_variable:
        raise ValueError("data.x_variable, data.y_variable: musí být dvě různé proměnné, "
                         f"zadáno {cfg.data.x_variable!r} dvakrát.")
    _choice(cfg.data.measurement, MEASUREMENTS, "data.measurement")
    reg = cfg.regression
    _probability(reg.alpha, "regression.alpha")
    _choice(reg.interval_alternative, ALTERNATIVES, "regression.interval_alternative")
    for key, hypothesis in [("public", reg.public)] + [
            (f"board.{kind}", getattr(reg.board, kind)) for kind in MEASUREMENTS]:
        _choice(hypothesis.alternative, ALTERNATIVES, f"regression.{key}.alternative")
    predictors = tuple(v for v in VARIABLES if v != "target") + CATEGORICAL
    _names(cfg.multiple.reduced, predictors, "multiple.reduced")
    _names(cfg.multiple.added, predictors, "multiple.added")
    if set(cfg.multiple.reduced) & set(cfg.multiple.added):
        raise ValueError("multiple.added: proměnná menšího modelu se nepřidává znovu, "
                         f"zadáno {list(cfg.multiple.added)}.")
    col = cfg.collinearity
    _names(col.predictors, LONGLEY, "collinearity.predictors")
    if len(col.predictors) < 2:
        raise ValueError("collinearity.predictors: VIF vyžaduje aspoň dvě proměnné.")
    _choice(col.focus, col.predictors, "collinearity.focus")
    if not col.vif_threshold > 1:
        raise ValueError(f"collinearity.vif_threshold: musí být větší než 1, "
                         f"zadáno {col.vif_threshold}.")
    _positive(cfg.power_law.slope0, "power_law.slope0")
    _choice(cfg.power_law.alternative, ALTERNATIVES, "power_law.alternative")
    _positive(cfg.power_law.g_reference, "power_law.g_reference")
    cov = cfg.coverage
    if cov.reps < 100:
        raise ValueError(f"coverage.reps: musí být aspoň 100, zadáno {cov.reps}.")
    if len(set(cov.levels)) < 2:
        raise ValueError(f"coverage.levels: očekávány aspoň dvě různé úrovně, "
                         f"zadáno {list(cov.levels)}.")
    if cov.repeats < 1 or len(cov.levels) * cov.repeats < 4:
        raise ValueError(f"coverage.repeats: musí být kladné a dát aspoň 4 měření, "
                         f"zadáno {cov.repeats}.")
    _positive(cov.sigma, "coverage.sigma")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.diagnostics.mc_tolerance, "diagnostics.mc_tolerance")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
