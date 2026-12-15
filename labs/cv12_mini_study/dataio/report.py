"""Kostra zprávy studie v Markdownu (předvyplněné).

Pipeline doplní čísla z výpočtu (plán, popis dat, volba testu, výsledek testu); části,
které vyžadují úsudek skupiny (měření, závěr, omezení), zůstanou označené
``_(doplňte)_``. Pokud jsou data syntetická ukázka místo chybějících dat skupiny
(``data.notice``), začíná zpráva upozorněním. Zpráva se ukládá do
``graphs/study_report.md`` a přepíše se při každém běhu; hotovou zprávu si skupina
zkopíruje jinam (README, sekce 5.5).
"""

from __future__ import annotations

import math
from pathlib import Path

TODO = "_(doplňte)_"
DECISIONS = {True: "$H_0$ zamítáme", False: "$H_0$ nezamítáme"}
SYMBOLS = {"two-sided": "\\neq", "less": "<", "greater": ">"}


def cz(value: float, digits: int = 4) -> str:
    """Číslo na ``digits`` platných číslic s desetinnou čárkou (text zprávy)."""
    if math.isinf(value):
        return "\\infty" if value > 0 else "-\\infty"
    if math.isnan(value):
        return "–"
    if value != 0 and abs(value) < 1e-4:
        mantissa, exponent = f"{value:.{digits - 1}e}".split("e")
        return f"{mantissa.replace('.', '{,}')} \\cdot 10^{{{int(exponent)}}}"
    return f"{value:#.{digits}g}".rstrip(".").replace(".", "{,}")


def setting(value: float) -> str:
    """Hodnota nastavení bez doplňování nul (0,05; 0,8) s desetinnou čárkou."""
    return f"{value:g}".replace(".", "{,}")


def _interval(ci, alpha: float, unit: str) -> str:
    if ci is None:
        return "pořadový test interval spolehlivosti nedává"
    level = setting(round(100 * (1 - alpha), 6))
    return f"{level}% interval spolehlivosti $({cz(ci.low)};\\ {cz(ci.high)})$ {unit}"


def _test_row(report, names: dict[str, str]) -> str:
    df = "–" if math.isnan(report.df) else f"${cz(report.df)}$"
    return (f"| {names[report.test]} | ${report.statistic_label} = {cz(report.statistic)}$ "
            f"| {df} | ${cz(report.pvalue)}$ | {report.method} |")


def write_report(path: Path, cfg, data, plan: dict[str, float], summaries, choice: str | None,
                 normality: tuple[float, ...], primary, secondary,
                 names: dict[str, str]) -> Path:
    """Zapíše kostru zprávy studie do ``path`` a vrátí cestu.

    Parametry:
        path: cílový soubor (``graphs/study_report.md``).
        cfg: nastavení běhu (otázka, alternativa, hladina, plánovaný účinek).
        data: data studie (podmínky, popis zdroje, jednotka, upozornění na ukázku).
        plan: plán studie: ``"n"`` potřebný rozsah, ``"power"`` síla pro plánovaný
            účinek při skutečném rozsahu (chybějící klíč: úkol není hotový).
        summaries: souhrny podmínek (a rozdílů) z fáze Popis dat.
        choice: klíč zvoleného testu, nebo None.
        normality: p-hodnoty Shapirova–Wilkova testu (pravidlo volby, citlivost).
        primary, secondary: výsledky hlavního a citlivostního testu, nebo None.
        names: české názvy testů podle klíče.
    """
    first, second = data.conditions
    symbol = SYMBOLS[cfg.alternative]
    unit = data.value_unit
    lines = ["# Zpráva mini-studie", ""]
    if data.notice:
        lines += [f"> **{data.notice}** Zprávu studie z této kostry nepište.", ""]
    lines += [
        "## Otázka a hypotézy",
        "",
        f"Otázka (zapsaná před měřením): {cfg.question}",
        "",
        f"- $H_0$: veličina {data.value_label} se mezi podmínkami {first} a {second} neliší.",
        f"- $H_1$: {first} ${symbol}$ {second} (alternativa {cfg.alternative}).",
        f"- Hladina významnosti $\\alpha = {setting(cfg.alpha)}$.",
        "",
        "## Plán a síla",
        "",
        f"Plánovaný účinek $d = {setting(cfg.planned_effect)}$, požadovaná síla "
        f"${setting(cfg.target_power)}$ (z-aproximace).",
        "",
    ]
    size_unit = "párů" if data.design == "paired" else "osob v každé skupině"
    needed = f"{int(plan['n'])} {size_unit}" if "n" in plan else TODO
    power = f"${cz(plan['power'])}$" if "power" in plan else TODO
    lines += [f"- Potřebný rozsah: {needed}.",
              f"- Síla pro plánovaný účinek při skutečném rozsahu: {power}."]
    lines += [
        "",
        "## Měření",
        "",
        f"Zdroj dat: {data.label}. Postup, pomůcky, pořadí podmínek a odchylky od plánu: "
        f"{TODO}",
        "",
        "## Popis dat",
        "",
        f"| Soubor | $n$ | průměr [{unit}] | sm. odch. [{unit}] | medián [{unit}] "
        f"| kvartily [{unit}] |",
        "|---|---|---|---|---|---|",
    ]
    for s in summaries:
        lines.append(f"| {s.label} | {s.n} | ${cz(s.mean)}$ | ${cz(s.sd)}$ | ${cz(s.median)}$ "
                     f"| ${cz(s.q1)}$; ${cz(s.q3)}$ |")
    lines += ["", "Graf: `study.png`.", "", "## Volba testu", ""]
    pvalues = ", ".join(f"${cz(p)}$" for p in normality)
    rule = ("pořadový test předepsaný plánem (`TEST_RULE = \"rank\"`); normalita o volbě "
            "nerozhoduje" if cfg.test_rule == "rank"
            else "podle README, sekce 5.3 (`TEST_RULE = \"auto\"`)")
    lines.append(f"Pravidlo volby: {rule}.")
    lines.append(f"p-hodnoty Shapirova–Wilkova testu: {pvalues}.")
    lines.append(f"Zvolený test: {names[choice] if choice else TODO}.")
    lines += ["", "## Výsledek", ""]
    reports = [r for r in (primary, secondary) if r is not None]
    if reports:
        lines += ["| Test | Statistika | df | p-hodnota | Rozdělení |", "|---|---|---|---|---|"]
        lines += [_test_row(r, names) for r in reports]
        lines.append("")
    if primary is not None:
        lines += [
            f"- Odhad ({primary.estimate_label}): ${cz(primary.estimate)}$ {unit}, "
            f"{_interval(primary.ci, primary.alpha, unit)}.",
            f"- Míra účinku ({primary.effect_label}): ${cz(primary.effect)}$.",
            f"- Rozhodnutí hlavního testu: {DECISIONS[primary.reject]}.",
        ]
    else:
        lines.append(f"- {TODO}")
    lines += ["", "## Závěr", "", TODO, "", "## Omezení a zdroje chyb", "", TODO, ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
