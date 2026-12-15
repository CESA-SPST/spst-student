"""Diagnostické testy a shoda: tabulka 2 × 2, senzitivita, specificita, prediktivní
hodnoty z prevalence, ROC křivka a AUC, Cohenova kappa a meze shody Blanda a Altmana
(spst-lib, modul cvičení 11).

Binární výsledek se zapisuje jako 1 (pozitivní, ano) a 0 (negativní, ne). Tabulka 2 × 2
binárního testu má v řádcích skutečnost (nemoc ano, ne) a ve sloupcích výsledek testu
(pozitivní, negativní), jako ``sklearn.metrics.confusion_matrix(truth, test,
labels=[1, 0])``:

    [[TP, FN],      TP = nemocní s pozitivním testem,  FN = nemocní s negativním
     [FP, TN]]      FP = zdraví s pozitivním testem,   TN = zdraví s negativním

U shody dvou hodnotitelů má tabulka v řádcích hodnocení prvního a ve sloupcích
hodnocení druhého hodnotitele. Rozdíl dvou metod měření je vždy d = A − B. Kvantil
normálního rozdělení se bere ze ``scipy.stats`` (``norm.ppf``); hotové funkce ze
``sklearn.metrics`` a ``statsmodels`` se zde nepoužívají.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from .core import (AgreementLimits, KappaResult, PredictiveValues, RocCurve, as_binary,
                   as_pair, as_sample, as_table, check_probability)


def confusion_table(truth: np.ndarray, test: np.ndarray) -> np.ndarray:
    """Vrátí tabulku 2 × 2 četností dvojic (skutečnost, výsledek testu) jako pole typu
    int ``[[TP, FN], [FP, TN]]`` (README, sekce 5.1).

    Řádky jsou hodnoty ``truth`` v pořadí 1, 0, sloupce hodnoty ``test`` v pořadí 1, 0.
    Táž funkce sestaví tabulku shody dvou hodnotitelů: ``truth`` je pak první
    a ``test`` druhý hodnotitel (README, sekce 5.5).

    Parametry:
        truth: skutečnost (1 = nemoc, 0 = bez nemoci), jednorozměrné pole 0 a 1.
        test: výsledek testu (1 = pozitivní, 0 = negativní), stejný rozsah jako truth.
    """
    actual = as_binary(truth, "Skutečnost")
    result = as_binary(test, "Výsledek testu")
    if actual.size != result.size:
        raise ValueError(f"Skutečnost a výsledek testu musí mít stejný rozsah, mají "
                         f"{actual.size} a {result.size}.")
    # assert  Ověřte, že součet tabulky je počet dvojic
    # assert  Ověřte, že součet prvního řádku je počet jedniček v truth
    raise NotImplementedError(
        "Úkol: Doplňte tabulku 2 × 2 skutečnost × test "
        "(spst_lib/diagnostic.py, funkce confusion_table; README, sekce 5.1).")


def sensitivity(table: np.ndarray) -> float:
    """Vrátí senzitivitu Se = TP / (TP + FN), podíl pozitivních testů mezi nemocnými
    (README, sekce 5.1).

    Parametry:
        table: tabulka 2 × 2 ``[[TP, FN], [FP, TN]]`` s aspoň jedním nemocným.
    """
    counts = as_table(table, shape=(2, 2))
    if counts[0].sum() == 0:
        raise ValueError("Tabulka nemá žádného nemocného (TP + FN = 0); senzitivita "
                         "není definována.")
    # assert  Ověřte, že senzitivita leží v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte senzitivitu "
        "(spst_lib/diagnostic.py, funkce sensitivity; README, sekce 5.1).")


def specificity(table: np.ndarray) -> float:
    """Vrátí specificitu Sp = TN / (TN + FP), podíl negativních testů mezi zdravými
    (README, sekce 5.1).

    Parametry:
        table: tabulka 2 × 2 ``[[TP, FN], [FP, TN]]`` s aspoň jedním zdravým.
    """
    counts = as_table(table, shape=(2, 2))
    if counts[1].sum() == 0:
        raise ValueError("Tabulka nemá žádného zdravého (FP + TN = 0); specificita "
                         "není definována.")
    # assert  Ověřte, že specificita leží v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte specificitu "
        "(spst_lib/diagnostic.py, funkce specificity; README, sekce 5.1).")


def predictive_values(sensitivity: float, specificity: float,
                      prevalence: float | np.ndarray) -> PredictiveValues:
    """Vrátí pozitivní a negativní prediktivní hodnotu z Bayesovy věty (README,
    sekce 5.2):

        PPV = Se·p / (Se·p + (1 − Sp)·(1 − p))
        NPV = Sp·(1 − p) / (Sp·(1 − p) + (1 − Se)·p)

    kde p je prevalence (pravděpodobnost nemoci před testem). Pro pole prevalencí vrátí
    pole prediktivních hodnot stejného tvaru (graf závislosti na prevalenci).

    Parametry:
        sensitivity: senzitivita, 0 < Se ≤ 1.
        specificity: specificita, 0 < Sp ≤ 1.
        prevalence: prevalence, číslo nebo pole hodnot v intervalu (0; 1).
    """
    for value, name in ((sensitivity, "Senzitivita"), (specificity, "Specificita")):
        if not 0.0 < value <= 1.0:
            raise ValueError(f"{name} musí ležet v intervalu (0; 1], zadáno {value!r}.")
    p = np.asarray(prevalence, dtype=float)
    if not np.all((p > 0.0) & (p < 1.0)):
        raise ValueError("Prevalence musí ležet v intervalu (0; 1).")
    # assert  Ověřte, že při prevalenci 0,5 a Se = Sp vyjde PPV = NPV = Se
    # assert  Ověřte, že PPV s rostoucí prevalencí roste
    raise NotImplementedError(
        "Úkol: Doplňte prediktivní hodnoty z prevalence "
        "(spst_lib/diagnostic.py, funkce predictive_values; README, sekce 5.2).")


def roc_curve(truth: np.ndarray, scores: np.ndarray) -> RocCurve:
    """Vrátí body ROC křivky spojitého skóre (README, sekce 5.3).

    Prahy jsou ``inf`` a pak všechny různé hodnoty ``scores`` sestupně. Pro práh c je
    test pozitivní, když skóre ≥ c; tpr je podíl pozitivních mezi nemocnými (Se) a fpr
    podíl pozitivních mezi zdravými (1 − Sp). První bod je (0; 0), poslední (1; 1).
    Výsledek odpovídá ``sklearn.metrics.roc_curve(truth, scores,
    drop_intermediate=False)``.

    Parametry:
        truth: skutečnost (1 = nemoc, 0 = bez nemoci), aspoň jeden nemocný a jeden zdravý.
        scores: skóre (vyšší hodnota svědčí pro nemoc), stejný rozsah jako truth.
    """
    actual = as_binary(truth, "Skutečnost")
    values = as_sample(scores, 1)
    if actual.size != values.size:
        raise ValueError(f"Skutečnost a skóre musí mít stejný rozsah, mají {actual.size} "
                         f"a {values.size}.")
    if actual.min() == actual.max():
        raise ValueError("ROC křivka potřebuje aspoň jednoho nemocného a jednoho zdravého.")
    # assert  Ověřte, že tpr i fpr jsou neklesající
    # assert  Ověřte, že poslední bod křivky je (1, 1)
    raise NotImplementedError(
        "Úkol: Doplňte body ROC křivky "
        "(spst_lib/diagnostic.py, funkce roc_curve; README, sekce 5.3).")


def roc_auc(fpr: np.ndarray, tpr: np.ndarray) -> float:
    """Vrátí plochu pod ROC křivkou (AUC) lichoběžníkovým pravidlem (README, sekce 5.3):

        AUC = Σ (fpr_{k+1} − fpr_k) · (tpr_{k+1} + tpr_k) / 2

    Pro body z ``roc_curve`` odpovídá ``sklearn.metrics.roc_auc_score``.

    Parametry:
        fpr: neklesající 1 − Sp bodů křivky, aspoň dva body.
        tpr: senzitivity týchž bodů.
    """
    x, y = as_pair(fpr, tpr, 2)
    if np.any(np.diff(x) < 0):
        raise ValueError("Hodnoty fpr musí být seřazené vzestupně (body ROC křivky).")
    # assert  Ověřte, že AUC leží v intervalu [0, 1]
    raise NotImplementedError(
        "Úkol: Doplňte plochu pod ROC křivkou "
        "(spst_lib/diagnostic.py, funkce roc_auc; README, sekce 5.3).")


def cohens_kappa(table: np.ndarray) -> KappaResult:
    """Vrátí Cohenovu kappu shody dvou hodnotitelů z tabulky k × k (README, sekce 5.5):

        p_0 = Σ n_ii / n,   p_e = Σ n_i· n_·i / n²,   κ = (p_0 − p_e) / (1 − p_e)

    Řádky tabulky jsou kategorie prvního, sloupce stejné kategorie (ve stejném pořadí)
    druhého hodnotitele. Výsledek odpovídá ``sklearn.metrics.cohen_kappa_score``.

    Parametry:
        table: čtvercová tabulka četností k × k, k ≥ 2, s p_e < 1 (oba hodnotitelé
            nepoužili jen jednu a tutéž kategorii).
    """
    counts = as_table(table)
    if counts.shape[0] != counts.shape[1]:
        raise ValueError(f"Tabulka shody musí být čtvercová, má tvar "
                         f"{counts.shape[0]} × {counts.shape[1]}.")
    n = counts.sum()
    if np.isclose(np.sum(counts.sum(axis=1) * counts.sum(axis=0)), n * n):
        raise ValueError("Oba hodnotitelé použili jen jednu a tutéž kategorii (p_e = 1); "
                         "kappa není definována.")
    # assert  Ověřte, že p_0 a p_e leží v intervalu [0, 1]
    # assert  Ověřte, že při úplné shodě (diagonální tabulce) vyjde kappa 1
    raise NotImplementedError(
        "Úkol: Doplňte Cohenovu kappu "
        "(spst_lib/diagnostic.py, funkce cohens_kappa; README, sekce 5.5).")


def limits_of_agreement(a: np.ndarray, b: np.ndarray,
                        coverage: float = 0.95) -> AgreementLimits:
    """Vrátí meze shody Blanda a Altmana dvou metod měření (README, sekce 5.6).

    Rozdíly d_i = a_i − b_i (metoda A minus metoda B), průměrný rozdíl d̄, výběrová
    směrodatná odchylka rozdílů s (ddof = 1) a kvantil z = z_{(1+coverage)/2}
    normovaného normálního rozdělení (``stats.norm.ppf``; pro coverage = 0,95 je
    z ≐ 1,960):

        meze shody (d̄ − z·s;  d̄ + z·s)

    Při normálně rozdělených rozdílech leží mezi mezemi přibližně podíl ``coverage``
    rozdílů.

    Parametry:
        a: měření metodou A, aspoň 2 hodnoty.
        b: měření metodou B na týchž objektech (párová data), stejný rozsah.
        coverage: podíl rozdílů mezi mezemi, 0 < coverage < 1.
    """
    check_probability(coverage, "Pokrytí mezí shody")
    first, second = as_pair(a, b, 2)
    # assert  Ověřte, že meze jsou symetrické kolem průměrného rozdílu
    # assert  Ověřte, že záměna metod A a B změní znaménko průměrného rozdílu
    raise NotImplementedError(
        "Úkol: Doplňte meze shody Blanda a Altmana "
        "(spst_lib/diagnostic.py, funkce limits_of_agreement; README, sekce 5.6).")
