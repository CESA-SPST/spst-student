"""Načtení a kontrola konfigurace ``config.yaml`` do typovaných dataclass (předvyplněné).

K hodnotám se přistupuje přes atributy (``cfg.agreement.coverage``), ne přes slovníkové
klíče: překlep v názvu atributu odhalí editor, chybějící klíč slovníku až běh. Neznámý
nebo chybějící klíč, hodnota nesprávného typu a nepřípustná hodnota vyvolají
``ValueError`` se jménem klíče včetně sekce (např. ``agreement.coverage``).

Modul nepoužívá ``from __future__ import annotations``, protože ``_build`` čte typy polí
za běhu.
"""

import math
import types
import typing
from dataclasses import dataclass, fields, is_dataclass
from pathlib import Path

import yaml

SOURCES = ("public", "board")
PROPORTION_METHODS = ("normal", "wilson")


@dataclass(frozen=True)
class PathsConfig:
    """Cesty ke vstupům a výstupům (relativní cesty z YAML se počítají od adresáře
    konfiguračního souboru)."""

    rating_own_file: Path           # hodnocení dvou hodnotitelů (git je ignoruje)
    rating_example_file: Path       # syntetická ukázka stejného tvaru
    methods_own_file: Path          # měření dvěma metodami (git je ignoruje)
    methods_example_file: Path      # syntetická ukázka stejného tvaru
    graphs_dir: Path                # adresář grafů
    reference_file: Path            # test_data/*.npz, uložená čísla pro kontrolu knihovny


@dataclass(frozen=True)
class DataConfig:
    """Binární test pro senzitivitu a specificitu (fáze 2 a 3): ``public`` (znak
    Wisconsin Breast Cancer ≥ práh), nebo ``board`` (hodnotitel 1 proti pravítku)."""

    source: str


@dataclass(frozen=True)
class DiagnosticTestConfig:
    """Spojitý znak Wisconsin Breast Cancer, práh binárního testu a prevalence
    (fáze 2–4)."""

    feature: str                    # sloupec dat (např. mean radius)
    threshold: float                # test pozitivní, když znak ≥ práh (data.source: public)
    prevalences: tuple[float, ...]  # prevalence pro tabulku PPV a NPV, každá v (0; 1)


@dataclass(frozen=True)
class EstimationConfig:
    """Intervaly spolehlivosti pro senzitivitu a specificitu (fáze 2)."""

    confidence_level: float
    proportion_method: str          # normal (Waldův) | wilson


@dataclass(frozen=True)
class AgreementConfig:
    """Shoda dvou metod měření, Blandův–Altmanův graf (fáze 6)."""

    method_a: str                   # název metody A (sloupec method_a)
    method_b: str                   # název metody B (sloupec method_b)
    unit: str                       # jednotka obou metod
    coverage: float                 # podíl rozdílů mezi mezemi shody, v (0; 1)
    alpha: float                    # hladina testu nulové směrnice (proporcionální chyba)
    max_difference: float           # největší přijatelný rozdíl jednoho měření (jednotka unit)


@dataclass(frozen=True)
class DiagnosticsConfig:
    """Prahy kontrol, které pipeline vypisuje."""

    check_rtol: float               # kontrola knihovny: největší relativní rozdíl
    check_atol: float               # kontrola knihovny: absolutní tolerance (šum), >= 0


@dataclass(frozen=True)
class PlottingConfig:
    """Vzhled grafů."""

    dpi: int
    figsize: tuple[float, ...]


@dataclass(frozen=True)
class ExperimentConfig:
    """Kompletní konfigurace cvičení."""

    paths: PathsConfig
    data: DataConfig
    diagnostic_test: DiagnosticTestConfig
    estimation: EstimationConfig
    agreement: AgreementConfig
    diagnostics: DiagnosticsConfig
    plotting: PlottingConfig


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
    if kind is bool and isinstance(value, bool):
        return value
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
    _choice(cfg.data.source, SOURCES, "data.source")
    test = cfg.diagnostic_test
    if not test.feature.strip():
        raise ValueError("diagnostic_test.feature: očekáváno jméno sloupce dat.")
    for i, prevalence in enumerate(test.prevalences):
        _probability(prevalence, f"diagnostic_test.prevalences[{i}]")
    _probability(cfg.estimation.confidence_level, "estimation.confidence_level")
    _choice(cfg.estimation.proportion_method, PROPORTION_METHODS,
            "estimation.proportion_method")
    agreement = cfg.agreement
    for key in ("method_a", "method_b", "unit"):
        if not getattr(agreement, key).strip():
            raise ValueError(f"agreement.{key}: očekáván neprázdný text.")
    _probability(agreement.coverage, "agreement.coverage")
    _probability(agreement.alpha, "agreement.alpha")
    _positive(agreement.max_difference, "agreement.max_difference")
    _positive(cfg.diagnostics.check_rtol, "diagnostics.check_rtol")
    _nonnegative(cfg.diagnostics.check_atol, "diagnostics.check_atol")
    _positive(cfg.plotting.dpi, "plotting.dpi")
    if len(cfg.plotting.figsize) != 2 or min(cfg.plotting.figsize) <= 0:
        raise ValueError(f"plotting.figsize: očekávána dvojice kladných čísel, "
                         f"zadáno {list(cfg.plotting.figsize)}.")
