# Sada 12: Souhrnná volba testu

> K řešení jsou potřeba statistické tabulky: kvantily normovaného normálního rozdělení,
> Studentova t-rozdělení a rozdělení χ².

Sada navazuje na cvičení 12 a shrnuje látku cvičení 1 až 11. Má dvě varianty se stejnými
tématy: varianta A se řeší na papíře s kalkulačkou a statistickými tabulkami, varianta B
v Pythonu s vlastní knihovnou spst-lib. Každá varianta odpovídá zhruba 90 minutám práce.
Výsledky zaokrouhlujte na 4 platné číslice, kvantily a kritické hodnoty na 3 desetinná
místa jako ve statistických tabulkách, mezivýsledky nezaokrouhlujte. Hladina významnosti
je $\alpha = 0{,}05$ a spolehlivost intervalů 95 %, pokud zadání neříká jinak. U každého
testu nejprve stanovte hypotézy a směr alternativy, ověřte předpoklady a teprve potom
počítejte.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| výběrový rozptyl | $s^2 = \sum (x_i - \bar x)^2/(n-1)$, $\sum (x_i - \bar x)^2 = \sum x_i^2 - (\sum x_i)^2/n$ |
| odlehlá hodnota | mimo meze $Q_1 - 1{,}5 \cdot \mathrm{IQR}$ a $Q_3 + 1{,}5 \cdot \mathrm{IQR}$; kvartily v konvenci `linear`: pořadí $h = (n-1)q + 1$ |
| interval a t-test pro $\mu$ | $\bar x \pm t_{1-\alpha/2;\,n-1}\, s/\sqrt n$; $t = (\bar x - \mu_0)/(s/\sqrt n)$, $n - 1$ stupňů volnosti; $d = (\bar x - \mu_0)/s$ |
| párový t-test | $d_i = x_i - y_i$, $t = \bar d/(s_d/\sqrt n)$, $n - 1$ stupňů volnosti; $d_z = \bar d/s_d$ |
| Welchův t-test | $\mathrm{SE} = \sqrt{s_1^2/n_1 + s_2^2/n_2}$, $t = (\bar x - \bar y)/\mathrm{SE}$, $\mathrm{df} = \frac{(s_1^2/n_1 + s_2^2/n_2)^2}{(s_1^2/n_1)^2/(n_1-1) + (s_2^2/n_2)^2/(n_2-1)}$ |
| Cohenovo $d$ dvou výběrů | $d = (\bar x - \bar y)/s_p$, $s_p^2 = \frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}$ |
| rozsah výběru pro sílu $1 - \beta$ | jeden výběr $n = \left((z_{1-\alpha/2} + z_{1-\beta})/d\right)^2$, zaokrouhlit nahoru |
| znaménkový test | $k$ kladných z $n$ nenulových rozdílů má při $H_0$ rozdělení $\mathrm{Bi}(n;\ 0{,}5)$ |
| test nezávislosti v tabulce | $e_{ij} = n_{i\cdot}\, n_{\cdot j}/n$, $\chi^2 = \sum (O - E)^2/E$, $df = (r-1)(c-1)$; všechny $e_{ij} \ge 5$ |
| poměr rizik | $RR = \dfrac{a/(a+b)}{c/(c+d)}$, $SE(\ln RR) = \sqrt{1/a - 1/(a+b) + 1/c - 1/(c+d)}$, interval $\exp(\ln RR \pm z_{1-\alpha/2}\, SE)$ |
| korelace | $r = S_{xy}/\sqrt{S_{xx} S_{yy}}$, test $H_0\colon \rho = 0$: $t = r\sqrt{n-2}/\sqrt{1-r^2}$, $n - 2$ stupňů volnosti |
| regresní přímka | $b_1 = S_{xy}/S_{xx}$, $b_0 = \bar y - b_1 \bar x$, $\mathrm{SSE} = S_{yy} - b_1 S_{xy}$, $s = \sqrt{\mathrm{SSE}/(n-2)}$, $R^2 = 1 - \mathrm{SSE}/S_{yy}$ |
| predikční interval v bodě $x_0$ | $\hat y_0 \pm t_{1-\alpha/2;\,n-2}\, s\sqrt{1 + 1/n + (x_0 - \bar x)^2/S_{xx}}$ |
| diagnostický test | $Se = TP/(TP + FN)$, $Sp = TN/(TN + FP)$, $PPV = \dfrac{Se\, \pi}{Se\, \pi + (1 - Sp)(1 - \pi)}$ při prevalenci $\pi$ |
| Wilsonův interval pro podíl $\hat\pi = x/n$ | $\dfrac{\hat\pi + z^2/(2n)}{1 + z^2/n} \pm \dfrac{z}{1 + z^2/n}\sqrt{\dfrac{\hat\pi(1-\hat\pi)}{n} + \dfrac{z^2}{4n^2}}$, $z = z_{1-\alpha/2}$ |
| Holmova metoda, $p_{(1)} \le \dots \le p_{(m)}$ | porovnání $p_{(j)}$ s $\alpha/(m - j + 1)$ od nejmenší p-hodnoty do prvního nezamítnutí |

## Varianta A – na papíře

### Příklad 1: Volba metody

U každé situace uveďte vhodný test nebo postup, nulovou a alternativní hypotézu (včetně
směru) a předpoklady s tím, jak se ověří.

1. Výrobce uvádí, že tableta obsahuje v průměru 250 mg účinné látky. Laboratoř změřila
   obsah v 16 tabletách a zajímá ji, zda se střední obsah od deklarované hodnoty liší.
2. U 12 pacientů byla změřena klidová tepová frekvence před osmitýdenním tréninkem a po
   něm. Otázka zní, zda trénink tepovou frekvenci snižuje; směr byl stanoven před
   měřením.
3. Délka hospitalizace (ve dnech, silně zešikmené rozdělení s několika velmi dlouhými
   pobyty) se porovnává mezi 18 pacienty operovanými laparoskopicky a 20 pacienty
   operovanými otevřeně.
4. Hladina cholesterolu po třech měsících se porovnává mezi třemi dietami, každou
   dodržovalo 15 jiných osob.
5. Krevní tlak byl u 40 osob změřen novým zápěstním tonometrem i referenčním přístrojem.
   Otázka zní, zda lze novou metodu používat místo referenční.
6. Dva radiologové nezávisle hodnotili tytéž snímky (nález ano, ne). Otázka zní, zda
   jeden z nich označuje nález systematicky častěji než druhý.
7. U 25 pacientů se zjišťuje, zda souvisí věk se skóre únavy na pořadové škále 0 až 30.
8. Lékař chce z tělesné hmotnosti odhadnout potřebnou dávku léku a pro nového pacienta
   uvést rozmezí, ve kterém jeho dávka pravděpodobně bude.
9. Nový rychlotest se porovnává s referenční laboratorní metodou u 200 osob a zajímá nás,
   jak spolehlivě odhalí nemocné a jak spolehlivě označí zdravé jako negativní.

### Příklad 2: Chybné závěry

Posuďte každé tvrzení a nesprávné opravte.

1. „Shapirův–Wilkův test dal $p = 0{,}41$, data tedy pocházejí z normálního rozdělení.“
2. „Hodnota $p = 0{,}03$ znamená, že nulová hypotéza platí s pravděpodobností 3 %.“
3. „Studie porovnala 20 ukazatelů, jeden vyšel s $p = 0{,}04$, léčba proto tento ukazatel
   ovlivňuje.“ Jaká je pravděpodobnost aspoň jednoho falešně pozitivního výsledku
   ve 20 nezávislých testech, pokud všechny nulové hypotézy platí?
4. „Test nezamítl $H_0$ ($p = 0{,}30$), léčba tedy nemá žádný účinek.“
5. „Korelační koeficient počtu lékáren a počtu úmrtí v obcích je $r = 0{,}62$, lékárny
   tedy úmrtnost zvyšují.“
6. „Odlehlou hodnotu jsme z dat vyřadili, protože zhoršovala výsledek testu.“
7. Pět sekundárních ukazatelů má p-hodnoty 0,003; 0,012; 0,021; 0,040 a 0,30. Které
   nulové hypotézy zamítá Holmova metoda a které Bonferroniho metoda při celkové
   hladině 0,05?

### Příklad 3: Doba probouzení z anestezie

U deseti pacientů byla zaznamenána doba probouzení z anestezie (v minutách):

34, 41, 29, 38, 45, 36, 31, 40, 72, 37

1. Spočítejte průměr, medián a směrodatnou odchylku.
2. Určete kvartily v konvenci `linear`, mezikvartilové rozpětí a meze pravidla
   $1{,}5 \cdot \mathrm{IQR}$. Je některá hodnota odlehlá?
3. Spočítejte 95% interval spolehlivosti pro střední dobu probouzení.

### Příklad 4: Obsah účinné látky

Ve 16 tabletách byl změřen obsah účinné látky: průměr 246,3 mg, směrodatná odchylka
6,8 mg. Výrobce deklaruje střední obsah 250 mg.

1. Testujte oboustranně, zda se střední obsah od deklarované hodnoty liší.
2. Spočítejte 95% interval spolehlivosti pro střední obsah a míru účinku $d$.
3. Kolik tablet by podle z-aproximace bylo potřeba, aby test odhalil odchylku
   $\lvert d \rvert = 0{,}5$ se silou 0,9?

### Příklad 5: Test šestiminutové chůze

Vzdálenost ušlá za šest minut (v metrech) byla změřena u 14 pacientů po rehabilitačním
programu (průměr 512,4 m, směrodatná odchylka 38,5 m) a u 18 pacientů se standardní péčí
(průměr 478,6 m, směrodatná odchylka 61,2 m). Obě skupiny jsou nezávislé a rozdělení
vzdálenosti v nich lze považovat za normální.

1. Proveďte oboustranný Welchův t-test. Neuvádějí-li tabulky kvantil pro neceločíselné
   stupně volnosti, použijte nejbližší menší celé číslo.
2. Spočítejte 95% interval spolehlivosti pro rozdíl středních hodnot.
3. Formulujte závěr.

### Příklad 6: Tepová frekvence po tréninku

U deseti osob byla změřena klidová tepová frekvence (tepy/min) před osmitýdenním
tréninkem a po něm. Před měřením bylo stanoveno, že se testuje pokles.

| Osoba | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| před | 78 | 85 | 72 | 90 | 81 | 76 | 88 | 83 | 79 | 86 |
| po | 74 | 80 | 73 | 84 | 78 | 75 | 82 | 80 | 79 | 82 |

1. Spočítejte rozdíly $d_i$ = po $-$ před a stanovte hypotézy.
2. Proveďte párový t-test, spočítejte jednostrannou horní mez 95% intervalu
   spolehlivosti pro $\mu_d$ a míru účinku $d_z$.
3. Proveďte znaménkový test. Kdy je vhodnější než t-test?

### Příklad 7: Infekce rány

Ve dvou skupinách po 60 pacientech byly použity dva typy obvazu. Infekce rány nastala
u 12 pacientů s obvazem A a u 4 pacientů s obvazem B.

1. Sestavte tabulku 2 × 2 a tabulku očekávaných četností. Je splněn předpoklad testu?
2. Testujte $\chi^2$ testem nezávislosti (bez korekce na spojitost), zda se riziko
   infekce u obou obvazů liší.
3. Spočítejte poměr rizik infekce (obvaz A vůči obvazu B) s 95% intervalem spolehlivosti.

### Příklad 8: Hmotnost a dávka

U 12 pacientů byla zjištěna tělesná hmotnost $x$ (v kg) a dávka léku $y$ (v mg)
potřebná k dosažení cílové hladiny. Souhrny: $\bar x = 74$ kg, $\bar y = 152$ mg,
$S_{xx} = 1850$, $S_{xy} = 2960$, $S_{yy} = 6450$ (součty čtverců a součinů odchylek
od průměrů).

1. Spočítejte korelační koeficient a testujte $H_0\colon \rho = 0$.
2. Odhadněte regresní přímku dávky na hmotnosti a koeficient determinace.
3. Spočítejte 95% predikční interval dávky pro pacienta s hmotností 90 kg.

### Příklad 9: Rychlotest

Rychlotest byl porovnán s referenční metodou u 200 osob. Z 50 nemocných mělo 46
pozitivní výsledek, ze 150 zdravých mělo 18 pozitivní výsledek.

1. Spočítejte senzitivitu a specificitu.
2. Spočítejte podíl nemocných mezi pozitivními ve výběru a pozitivní prediktivní
   hodnotu při prevalenci $\pi = 2\,\%$. Vysvětlete rozdíl.

## Varianta B – v Pythonu

Smyšlená pilotní studie rehabilitace po operaci kolene zahrnuje 45 pacientů rozdělených
náhodně do tří skupin po 15: A (standardní péče), B (rehabilitační program 1)
a C (rehabilitační program 2). Data jsou syntetická, vyrobená skriptem se seedem.
Sloupce:

| Sloupec | Význam |
|---|---|
| `id` | pořadové číslo pacienta |
| `group` | skupina A, B, C |
| `age` | věk v letech |
| `before` | rozsah ohybu kolene na začátku (ve stupních) |
| `after` | rozsah ohybu kolene po šesti týdnech (ve stupních) |
| `complication` | komplikace během rehabilitace (1 ano, 0 ne) |
| `screen` | vstupní dotazník rizika komplikace (1 pozitivní, 0 negativní) |

Zlepšení pacienta je rozdíl `after` − `before`. Data uložte jako soubor `s12_study.csv`
do adresáře cvičení, který uvádí příklad: tam jsou moduly knihovny spst-lib, které
příklad potřebuje (jsou to vaše funkce dokončené v daném cvičení). Každý příklad řešte
samostatným skriptem v tomto adresáři. Skript začíná společnou částí a za ní importem
modulů, který uvádí příklad:

```python
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("s12_study.csv")
df["gain"] = df["after"] - df["before"]


def values(group: str, column: str) -> np.ndarray:
    """Hodnoty sloupce column ve skupině group jako pole typu float."""
    return df.loc[df["group"] == group, column].to_numpy(dtype=float)
```

Normalitu ověřujte Shapirovým–Wilkovým testem `stats.shapiro` jako ve cvičeních,
ostatní výpočty funkcemi knihovny spst-lib. Pořadové testy počítejte normální aproximací
(`method="asymptotic"`), protože data obsahují shody. Výsledky ve slovních závěrech
zaokrouhlujte na 4 platné číslice.

Data:

| id | group | age | before | after | complication | screen |
|---|---|---|---|---|---|---|
| 1 | A | 55 | 83 | 101 | 1 | 1 |
| 2 | A | 64 | 93 | 101 | 1 | 1 |
| 3 | A | 72 | 76 | 92 | 0 | 0 |
| 4 | A | 71 | 96 | 111 | 1 | 1 |
| 5 | A | 56 | 105 | 119 | 1 | 1 |
| 6 | A | 70 | 76 | 92 | 1 | 1 |
| 7 | A | 51 | 65 | 100 | 0 | 0 |
| 8 | A | 61 | 89 | 104 | 0 | 0 |
| 9 | A | 58 | 87 | 114 | 0 | 0 |
| 10 | A | 59 | 70 | 89 | 0 | 0 |
| 11 | A | 64 | 97 | 104 | 0 | 0 |
| 12 | A | 63 | 108 | 118 | 0 | 1 |
| 13 | A | 50 | 83 | 104 | 0 | 0 |
| 14 | A | 57 | 78 | 95 | 1 | 0 |
| 15 | A | 71 | 109 | 124 | 0 | 1 |
| 16 | B | 58 | 81 | 106 | 0 | 1 |
| 17 | B | 74 | 95 | 115 | 0 | 1 |
| 18 | B | 50 | 84 | 113 | 0 | 0 |
| 19 | B | 66 | 96 | 111 | 1 | 1 |
| 20 | B | 64 | 96 | 116 | 0 | 0 |
| 21 | B | 47 | 96 | 125 | 1 | 1 |
| 22 | B | 58 | 78 | 101 | 0 | 0 |
| 23 | B | 59 | 94 | 110 | 1 | 1 |
| 24 | B | 61 | 70 | 97 | 0 | 0 |
| 25 | B | 57 | 74 | 95 | 0 | 1 |
| 26 | B | 58 | 106 | 137 | 1 | 1 |
| 27 | B | 78 | 76 | 92 | 0 | 0 |
| 28 | B | 46 | 96 | 123 | 0 | 0 |
| 29 | B | 48 | 93 | 113 | 1 | 0 |
| 30 | B | 60 | 91 | 111 | 0 | 1 |
| 31 | C | 52 | 93 | 115 | 1 | 0 |
| 32 | C | 47 | 80 | 105 | 0 | 0 |
| 33 | C | 54 | 98 | 130 | 0 | 0 |
| 34 | C | 78 | 88 | 113 | 1 | 0 |
| 35 | C | 68 | 85 | 148 | 0 | 0 |
| 36 | C | 60 | 101 | 117 | 1 | 1 |
| 37 | C | 61 | 86 | 110 | 1 | 0 |
| 38 | C | 63 | 96 | 118 | 1 | 1 |
| 39 | C | 63 | 94 | 109 | 0 | 0 |
| 40 | C | 69 | 85 | 121 | 1 | 1 |
| 41 | C | 53 | 83 | 100 | 0 | 1 |
| 42 | C | 67 | 84 | 108 | 1 | 0 |
| 43 | C | 49 | 88 | 111 | 0 | 0 |
| 44 | C | 62 | 80 | 102 | 1 | 1 |
| 45 | C | 61 | 93 | 124 | 0 | 0 |

Totéž ve formátu CSV:

```csv
id,group,age,before,after,complication,screen
1,A,55,83,101,1,1
2,A,64,93,101,1,1
3,A,72,76,92,0,0
4,A,71,96,111,1,1
5,A,56,105,119,1,1
6,A,70,76,92,1,1
7,A,51,65,100,0,0
8,A,61,89,104,0,0
9,A,58,87,114,0,0
10,A,59,70,89,0,0
11,A,64,97,104,0,0
12,A,63,108,118,0,1
13,A,50,83,104,0,0
14,A,57,78,95,1,0
15,A,71,109,124,0,1
16,B,58,81,106,0,1
17,B,74,95,115,0,1
18,B,50,84,113,0,0
19,B,66,96,111,1,1
20,B,64,96,116,0,0
21,B,47,96,125,1,1
22,B,58,78,101,0,0
23,B,59,94,110,1,1
24,B,61,70,97,0,0
25,B,57,74,95,0,1
26,B,58,106,137,1,1
27,B,78,76,92,0,0
28,B,46,96,123,0,0
29,B,48,93,113,1,0
30,B,60,91,111,0,1
31,C,52,93,115,1,0
32,C,47,80,105,0,0
33,C,54,98,130,0,0
34,C,78,88,113,1,0
35,C,68,85,148,0,0
36,C,60,101,117,1,1
37,C,61,86,110,1,0
38,C,63,96,118,1,1
39,C,63,94,109,0,0
40,C,69,85,121,1,1
41,C,53,83,100,0,1
42,C,67,84,108,1,0
43,C,49,88,111,0,0
44,C,62,80,102,1,1
45,C,61,93,124,0,0
```

### Příklad 10: Popis zlepšení ve skupinách

Adresář: `cv12_mini_study`, import: `from spst_lib import describe`.

1. Pro každou skupinu spočítejte průměr, směrodatnou odchylku, medián a kvartily
   zlepšení (funkce `describe`, kvartily v konvenci `linear`).
2. Najděte odlehlé hodnoty podle pravidla $1{,}5 \cdot \mathrm{IQR}$.
3. Ověřte normalitu zlepšení v každé skupině a rozhodněte, ve které skupině je
   předpoklad normality pochybný.

### Příklad 11: Zlepšení ve skupině A

Adresář: `cv12_mini_study`, import: `from spst_lib import describe, intervals, nonparametric, twosample`.

1. Stanovte hypotézy o střední změně rozsahu ohybu ve skupině A (oboustranně) a ověřte
   předpoklad párového t-testu.
2. Proveďte párový t-test, spočítejte 95% interval spolehlivosti pro střední zlepšení
   a míru účinku $d_z$.
3. Proveďte jako kontrolu citlivosti Wilcoxonův párový test.

### Příklad 12: Program 1 proti standardní péči

Adresář: `cv12_mini_study`, import: `from spst_lib import describe, nonparametric, power, tables, twosample`.

1. Porovnejte zlepšení ve skupinách B a A Welchovým t-testem (oboustranně). Spočítejte
   95% interval spolehlivosti pro rozdíl středních hodnot (kritickou hodnotu funkcí
   `tables.critical_value`) a Cohenovo $d$.
2. Proveďte jako kontrolu citlivosti Mannův–Whitneyův test.
3. Navazující studie má odhalit rozdíl $d = 0{,}5$ dvou skupin se silou 0,8. Kolik
   pacientů potřebuje v každé skupině podle z-aproximace?

### Příklad 13: Tři skupiny

Adresář: `cv07_anova_nonparametric`, import: `from spst_lib import anova, nonparametric`.

1. Porovnejte zlepšení ve třech skupinách analýzou rozptylu a spočítejte $\eta^2$.
2. Proveďte Kruskalův–Wallisův test. Který z obou testů je vhodnější podle příkladu 10?
3. Porovnejte dvojice skupin Mannovým–Whitneyovým testem a p-hodnoty upravte Holmovou
   metodou (ručně).

### Příklad 14: Komplikace

Adresář: `cv08_categorical_data`, import: `from spst_lib import categorical`.

1. Sestavte tabulku skupina × komplikace a testujte $\chi^2$ testem nezávislosti, zda
   výskyt komplikací závisí na skupině. Ověřte předpoklad testu a spočítejte Cramérovo $V$.
2. Spočítejte poměr rizik a poměr šancí komplikace ve skupině C vůči skupině A
   s 95% intervaly spolehlivosti.

### Příklad 15: Věk a zlepšení – korelace

Adresář: `cv09_correlation`, import: `from spst_lib import correlation`.

1. Spočítejte Pearsonův a Spearmanův korelační koeficient věku a zlepšení u všech
   45 pacientů s testy $H_0\colon \rho = 0$ a 95% interval spolehlivosti pro Pearsonův
   koeficient.
2. Vysvětlete, proč se oba koeficienty liší.

### Příklad 16: Věk a zlepšení – regrese

Adresář: `cv10_linear_regression`, import: `from spst_lib import regression`.

1. Odhadněte regresní přímku zlepšení na věku ve skupinách A a B (30 pacientů)
   a testujte $H_0\colon \beta_1 = 0$.
2. Spočítejte 95% predikční interval zlepšení pro pacienta ve věku 70 let.
3. Které předpoklady regrese je třeba ověřit a proč skupina C není do modelu zahrnuta?

### Příklad 17: Vstupní dotazník

Adresář: `cv11_diagnostic_agreement`, import: `from spst_lib import diagnostic, intervals`.

1. Sestavte tabulku 2 × 2 komplikace (skutečnost) × dotazník (výsledek testu)
   a spočítejte senzitivitu a specificitu dotazníku s 95% Wilsonovými intervaly.
2. Spočítejte pozitivní a negativní prediktivní hodnotu při prevalenci komplikací
   $\pi = 10\,\%$.

