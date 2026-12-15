# Sada 11: Diagnostické testy a shoda metod

> K řešení jsou potřeba statistické tabulky: kvantily normovaného normálního rozdělení.

Sada navazuje na cvičení 11. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily na 3 desetinná místa jako ve statistických tabulkách,
mezivýsledky nezaokrouhlujte. Spolehlivost intervalů a pokrytí mezí shody je 95 %,
pokud zadání neříká jinak. Tabulka 2 × 2 má v řádcích skutečnost (nemoc ano, ne)
a ve sloupcích výsledek testu (pozitivní, negativní); tabulka shody má v řádcích
prvního a ve sloupcích druhého hodnotitele.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| senzitivita, specificita | $Se = TP/(TP + FN)$, $Sp = TN/(TN + FP)$ |
| Wilsonův interval pro podíl $\hat p = x/n$ | $\dfrac{\hat p + z^2/(2n) \pm z \sqrt{\hat p(1 - \hat p)/n + z^2/(4n^2)}}{1 + z^2/n}$, $z = z_{1-\alpha/2}$ |
| prediktivní hodnoty při prevalenci $p$ | $PPV = \dfrac{Se\, p}{Se\, p + (1 - Sp)(1 - p)}$, $NPV = \dfrac{Sp\,(1 - p)}{Sp\,(1 - p) + (1 - Se)\, p}$ |
| bod ROC křivky pro práh $c$ (pozitivní, když skóre $\ge c$) | $(1 - Sp(c);\ Se(c))$ |
| plocha pod ROC křivkou | $AUC$ = podíl dvojic (nemocný, zdravý), ve kterých má nemocný vyšší skóre; shoda se počítá napůl |
| Youdenův index | $J = Se + Sp - 1$ |
| Cohenova kappa | $p_0 = \sum_i n_{ii}/n$, $p_e = \sum_i n_{i\cdot}\, n_{\cdot i}/n^2$, $\kappa = (p_0 - p_e)/(1 - p_e)$ |
| meze shody (rozdíly $d_i = a_i - b_i$) | $\bar d \pm z_{1-\alpha/2}\, s_d$, $s_d$ s dělitelem $n - 1$ |

### Příklad 1: Senzitivita a specificita rychlotestu

Rychlotest byl ověřen na 300 pacientech, u nichž byla skutečnost zjištěna
referenční metodou:

| | test pozitivní | test negativní |
|---|---|---|
| nemoc ano | 47 | 8 |
| nemoc ne | 23 | 222 |

1. Spočítejte senzitivitu a specificitu testu.
2. Spočítejte 95% Wilsonův interval spolehlivosti pro senzitivitu.
3. Spočítejte podíl pozitivních výsledků, které jsou správné, a podíl negativních
   výsledků, které jsou správné. Pro jakou populaci tyto podíly platí?

### Příklad 2: Screening a prevalence

Screeningový test má senzitivitu 95 % a specificitu 98 %.

1. Spočítejte $PPV$ a $NPV$ při prevalenci 1 % a 10 %.
2. Sestavte pro prevalenci 1 % tabulku pro 10 000 vyšetřených osob a vysvětlte
   z ní výsledek bodu 1.

### Příklad 3: ROC křivka a Youdenův práh

Pomocná laboratorní hodnota (skóre 1 až 9) byla změřena u 5 nemocných a 5 zdravých
osob:

| skupina | skóre |
|---|---|
| nemocní | 9, 8, 6, 5, 3 |
| zdraví | 7, 4, 3, 2, 1 |

Test je pozitivní, když je skóre aspoň rovno prahu $c$.

1. Pro prahy 9 až 1 spočítejte senzitivitu a $1 - Sp$ a načrtněte ROC křivku.
2. Spočítejte plochu pod ROC křivkou jako podíl dvojic.
3. Najděte práh s největším Youdenovým indexem.

### Příklad 4: Chyby interpretace

Posuďte, zda jsou následující tvrzení správná, a nesprávná opravte. Test je
screeningový test z příkladu 2.

1. „Pacient s pozitivním výsledkem je nemocný s pravděpodobností 95 %, protože
   senzitivita testu je 95 %.“
2. „Senzitivita a specificita se se změnou prevalence nemění, prediktivní hodnoty
   ano.“
3. „Test s vyšší plochou pod ROC křivkou má při každém prahu vyšší senzitivitu.“
4. „Dva hodnotitelé se shodli u 90 % položek, proto hodnotí správně.“

### Příklad 5: Shoda dvou hodnotitelů

Dva lékaři nezávisle posoudili 50 rentgenových snímků (nález ano, ne):

| | lékař 2 ano | lékař 2 ne |
|---|---|---|
| lékař 1 ano | 20 | 5 |
| lékař 1 ne | 3 | 22 |

1. Spočítejte podíl shod $p_0$.
2. Spočítejte shodu očekávanou náhodou $p_e$ a Cohenovu kappu.
3. Vysvětlete, proč se kappa liší od $p_0$.

### Příklad 6: Paradox kappy

Dvě dvojice hodnotitelů posoudily po 50 položkách (ano, ne). Dvojice A:

| | hodnotitel 2 ano | hodnotitel 2 ne |
|---|---|---|
| hodnotitel 1 ano | 23 | 3 |
| hodnotitel 1 ne | 3 | 21 |

Dvojice B:

| | hodnotitel 2 ano | hodnotitel 2 ne |
|---|---|---|
| hodnotitel 1 ano | 42 | 3 |
| hodnotitel 1 ne | 3 | 2 |

1. Spočítejte pro obě dvojice $p_0$, $p_e$ a $\kappa$.
2. Vysvětlete, proč se kappa liší, ačkoli je podíl shod stejný.

### Příklad 7: Tep palpací a oxymetrem

U 6 dobrovolníků byl tep (tepy/min) změřen současně palpací (A) a oxymetrem (B):

| osoba | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| palpace | 76 | 62 | 82 | 86 | 70 | 76 |
| oxymetr | 72 | 65 | 80 | 88 | 69 | 75 |

1. Spočítejte rozdíly A − B, průměrný rozdíl a směrodatnou odchylku rozdílů.
2. Spočítejte 95% meze shody.
3. Předem byl za přijatelný stanoven rozdíl nejvýše 5 tepů/min v každém směru. Lze
   metody zaměňovat?

### Příklad 8: Korelace není shoda

Hmotnost 5 osob (kg) byla změřena dvěma váhami A a B:

| osoba | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| váha A | 52 | 60 | 68 | 75 | 85 |
| váha B | 54,5 | 61,5 | 70,5 | 77 | 86,5 |

1. Korelační koeficient měření je $r = 0{,}9994$. Znamená to, že se váhy shodují?
2. Spočítejte průměrný rozdíl A − B, směrodatnou odchylku rozdílů a 95% meze shody.
3. Jak by se změnila korelace a meze shody, kdyby váha B ukazovala u každé osoby
   o 10 kg víc než v tabulce?

