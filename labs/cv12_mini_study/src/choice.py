"""Volba testu podle pravidla zapsaného v plánu studie (souhrn látky cvičení 4, 5 a 7).

Pravidlo se zapisuje do plánu dříve, než se změří data; pipeline ho pak jen provede.
Druhý test (parametrický, nebo pořadový) se počítá jako citlivostní analýza a o závěru
nerozhoduje.
"""

from __future__ import annotations

TEST_NAMES = {"paired-t": "párový t-test", "wilcoxon": "Wilcoxonův párový test",
              "welch": "Welchův t-test", "mann-whitney": "Mannův–Whitneyův test"}
COUNTERPARTS = {"paired-t": "wilcoxon", "wilcoxon": "paired-t",
                "welch": "mann-whitney", "mann-whitney": "welch"}
RANK_TESTS = {"paired": "wilcoxon", "independent": "mann-whitney"}
LARGE_SAMPLE = 30           # od tohoto rozsahu skupiny se t-test opírá o CLV (README, 5.3)


def counterpart(test: str) -> str:
    """Druhý test citlivostní analýzy: k t-testu pořadový test téhož designu a naopak."""
    return COUNTERPARTS[test]


def rank_test(design: str) -> str:
    """Pořadový test uspořádání ``design`` (paired | independent). Je hlavním testem,
    když plán studie pořadový test předepíše předem (``TEST_RULE = "rank"``, např. pro
    pořadovou veličinu; README, sekce 5.3); pravidlo ``choose_test`` se pak nepoužije."""
    if design not in RANK_TESTS:
        raise ValueError(f"Design musí být jeden z {tuple(RANK_TESTS)}, zadáno {design!r}.")
    return RANK_TESTS[design]


def choose_test(design: str, normality_pvalues: tuple[float, ...], sizes: tuple[int, ...],
                alpha: float) -> str:
    """Vrátí klíč testu podle pravidla z plánu studie (README, sekce 5.3).

    - Párový design (``paired``): posuzují se rozdíly párů, ``normality_pvalues``
      a ``sizes`` mají po jedné hodnotě (p-hodnota Shapirova–Wilkova testu rozdílů,
      počet párů). Výsledek ``"paired-t"``, když p > alpha, nebo n ≥ ``LARGE_SAMPLE``;
      jinak ``"wilcoxon"``.
    - Nezávislé skupiny (``independent``): dvě p-hodnoty a dva rozsahy. Výsledek
      ``"welch"``, když v každé skupině platí p > alpha, nebo n ≥ ``LARGE_SAMPLE``;
      jinak ``"mann-whitney"``.
    - p-hodnota ``nan`` (skupina má méně než 3 hodnoty, normalitu nelze posoudit) se
      počítá jako nesplněný předpoklad normality.

    Parametry:
        design: paired | independent.
        normality_pvalues: p-hodnoty Shapirova–Wilkova testu (rozdílů, nebo skupin).
        sizes: rozsahy (počet párů, nebo n1 a n2) ve stejném pořadí.
        alpha: hladina, se kterou se p-hodnota normality porovnává.
    """
    expected = {"paired": 1, "independent": 2}
    if design not in expected:
        raise ValueError(f"Design musí být jeden z {tuple(expected)}, zadáno {design!r}.")
    if not len(normality_pvalues) == len(sizes) == expected[design]:
        raise ValueError(f"Design {design!r} potřebuje {expected[design]} p-hodnoty "
                         f"a rozsahy, zadáno {normality_pvalues!r} a {sizes!r}.")
    # assert  Ověřte, že výsledek je klíč z TEST_NAMES
    # assert  Ověřte, že párový design nikdy nevrátí test nezávislých skupin
    raise NotImplementedError(
        "Úkol: Doplňte volbu testu podle pravidla z plánu studie "
        "(src/choice.py, funkce choose_test; README, sekce 5.3).")
