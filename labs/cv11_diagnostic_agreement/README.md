# Cvičení 11: Diagnostické testy a shoda metod

Cvičení se zabývá dvěma otázkami: jak dobře binární test rozlišuje nemocné a zdravé a jak
dobře se shodují dvě metody měření nebo dva hodnotitelé. Navazuje na kategoriální data
a tabulky 2 × 2 ze cvičení 8 a na interval spolehlivosti pro podíl ze cvičení 3. Počítá
se senzitivita a specificita s intervaly spolehlivosti, prediktivní hodnoty v závislosti
na prevalenci (Bayesova věta), ROC křivka, plocha pod ní a volba prahu Youdenovým
indexem, Cohenova kappa shody dvou hodnotitelů a meze shody Blanda a Altmana pro dvě
metody měření. Data jsou Wisconsin Breast Cancer (ROC jednoho znaku buněčných jader)
a dvě měření: tep palpací a oxymetrem (nebo čas sprintu ručně a elektronicky)
a hodnocení dvojic úseček dvěma hodnotiteli. Do knihovny `spst-lib` přibývá modul
`diagnostic`.

## Obsah

1. [Cíle cvičení](#cíle-cvičení)
2. [Struktura cvičení](#struktura-cvičení)
3. [Instalace a spuštění](#instalace-a-spuštění)
4. [Knihovna spst-lib](#knihovna-spst-lib)
5. [Teoretický základ](#teoretický-základ)
6. [Měření](#měření)
7. [Data](#data)
8. [Konfigurace projektu](#konfigurace-projektu)
9. [Pokyny k vypracování](#pokyny-k-vypracování)
10. [Lokální testování](#lokální-testování)
11. [Příklady k procvičení](#příklady-k-procvičení)
12. [Zdroje](#zdroje)

## Cíle cvičení

1. **Senzitivita a specificita.** Sestavit tabulku 2 × 2 výsledku testu proti
   skutečnosti, spočítat senzitivitu a specificitu a doplnit je intervaly spolehlivosti.
2. **Prediktivní hodnoty.** Spočítat pozitivní a negativní prediktivní hodnotu
   z prevalence Bayesovou větou a vysvětlit, proč tentýž test dává při nízké prevalenci
   převahu falešně pozitivních výsledků.
3. **ROC křivka a volba prahu.** Sestrojit ROC křivku spojitého znaku, spočítat plochu
   pod ní a zvolit práh Youdenovým indexem.
4. **Shoda hodnotitelů.** Spočítat Cohenovu kappu z tabulky shody, vysvětlit roli shody
   očekávané náhodou a odlišit shodu hodnotitelů od správnosti hodnocení.
5. **Shoda dvou metod.** Sestrojit Blandův–Altmanův graf, spočítat průměrný rozdíl
   a meze shody, posoudit proporcionální chybu a vysvětlit, proč korelace shodu
   neměří.

## Struktura cvičení

```
cv11_diagnostic_agreement/
├── cviceni_11.py              vstupní skript = jízdní řád (fáze 1–7 a main)
├── config.yaml                veškeré nastavení (data, práh, prevalence, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── threshold.py           binární test podle prahu, Youdenův index (úkol)
│   ├── agreement.py           proporcionální chyba (úkol)
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── intervals.py           interval pro podíl (ze cvičení 3)
│   └── diagnostic.py          diagnostické testy a shoda (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              Wisconsin Breast Cancer, měření
│   └── plotting.py            grafy prediktivních hodnot, ROC a Blanda–Altmana
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravky výsledků mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 7)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_methods_template.csv   dvě metody: šablona
│   ├── measurement_methods_example.csv    dvě metody: syntetická ukázka (tep)
│   ├── measurement_rating_template.csv    dva hodnotitelé: šablona
│   ├── measurement_rating_example.csv     dva hodnotitelé: syntetická ukázka
│   ├── muller_lyer_sheet.png              ukázkový list 15 dvojic úseček
│   ├── make_stimuli.py                    skript, který vyrábí listy
│   ├── make_example.py                    skript, který ukázky vyrobil
│   └── own/                               vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_11.py
└── test_data/
    └── reference_cv11.npz     referenční hodnoty pro testy a fázi 7
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/intervals.py` | `proportion_ci` | zkopírovat ze cvičení 3 |
| `spst_lib/diagnostic.py` | `confusion_table`, `sensitivity`, `specificity`, `predictive_values`, `roc_curve`, `roc_auc`, `cohens_kappa`, `limits_of_agreement` | ano (blok 1) |
| `src/threshold.py` | `youden_threshold`; předvyplněné `classify` | ano (blok 2) |
| `src/agreement.py` | `proportional_bias` | ano (blok 3) |
| `src/extensions.py` | `weighted_kappa`, `likelihood_ratios`, `agreement_limits_ci` | nepovinné (rozšiřující úkoly) |
| `spst_lib/core.py` | přepravky výsledků a kontroly vstupů | ne |
| `dataio/`, `utils/`, `data/make_*.py`, `cviceni_11.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny, ukázková data | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_11.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_11.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_11.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_11.py
```

Pipeline proběhne až do konce i s nedokončenými úkoly. Nedokončený úkol vypíše hlášku
`[NENI HOTOVO] Úkol: …`; fáze, která funkci volá, a fáze na ní závislé se přeskočí
(`[PRESKOCENO]`), nezávislé fáze pokračují. Výpočet, který potřebuje nedokončenou funkci,
tedy neproběhne, dokud ji nedoplníte. Chyba v implementaci (jiná výjimka než
`NotImplementedError`) se vypíše jako `[CHYBA IMPLEMENTACE] <typ>: <zpráva>`. Grafy se
ukládají do `graphs/`. Čísla ve výpisu pipeline jsou s desetinnou tečkou (formát
Pythonu), v grafech s desetinnou čárkou. Cvičení nepoužívá náhodná čísla.

## Knihovna spst-lib

Princip knihovny `spst-lib` je popsán ve cvičení 2 a na stránce webu *Jak pracovat se
šablonami a knihovnou spst-lib*. Toto cvičení volá funkci z jednoho modulu předchozích
cvičení a přidává jeden nový:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `intervals.py` | cvičení 3 | `proportion_ci(count, nobs, confidence_level, method)` |
| `diagnostic.py` | nový | `confusion_table(truth, test)`<br>`sensitivity(table)`<br>`specificity(table)`<br>`predictive_values(sensitivity, specificity, prevalence)`<br>`roc_curve(truth, scores)`<br>`roc_auc(fpr, tpr)`<br>`cohens_kappa(table)`<br>`limits_of_agreement(a, b, coverage)` |

Modul `intervals.py` nese jen funkci `proportion_ci`; je v šabloně jako stub stejného
tvaru (*Pokyny k vypracování*, *Předpoklad*). Funkce modulu `diagnostic.py` vracejí čísla,
pole nebo přepravky ze `spst_lib/core.py`: `PredictiveValues` (`ppv`, `npv`), `RocCurve`
(`fpr`, `tpr`, `thresholds`), `KappaResult` (`p_observed`, `p_expected`, `kappa`)
a `AgreementLimits` (`bias`, `sd`, `low`, `high`). Parametry a výsledky odpovídají
hotovým funkcím: `confusion_table` funkci `sklearn.metrics.confusion_matrix`
s `labels=[1, 0]`, `roc_curve` funkci `sklearn.metrics.roc_curve`
s `drop_intermediate=False`, `roc_auc` funkci `sklearn.metrics.roc_auc_score`,
`cohens_kappa` funkci `sklearn.metrics.cohen_kappa_score` a `limits_of_agreement` mezím
v grafu `mean_diff_plot` ze `statsmodels.graphics.agreement` (s rozdílem v dělitelu
směrodatné odchylky, sekce 5.6).

Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scikit-learn` není.
Fáze 7 (*Kontrola knihovny*) spustí každou funkci knihovny na pevných vstupech uložených
v `test_data/reference_cv11.npz` a porovná výsledek s hotovou funkcí `scikit-learn`,
`statsmodels` nebo `scipy`. U každé funkce vypíše shodu, rozdíl nad tolerancí, nebo
„není hotová“ s textem úkolu, který chybí. Ve `spst_lib` se ze `scipy.stats` používá jen
kvantil normálního rozdělení.

Volba prahu Youdenovým indexem a posouzení proporcionální chyby nejsou součástí knihovny;
jsou látkou tohoto cvičení v `src/`.

## Teoretický základ

### 5.1 Binární test, senzitivita a specificita

Binární test (diagnostický test, hodnotitel, rozhodovací pravidlo) dává výsledek
pozitivní (1) nebo negativní (0). Porovnává se se skutečností zjištěnou spolehlivější
metodou (referenční standard: histologie, měření pravítkem). Dvojice (skutečnost,
výsledek testu) se shrnou do tabulky 2 × 2 s řádky podle skutečnosti a sloupci podle
výsledku testu:

| | test pozitivní | test negativní |
|---|---|---|
| nemoc ano | $TP$ (správně pozitivní) | $FN$ (falešně negativní) |
| nemoc ne | $FP$ (falešně pozitivní) | $TN$ (správně negativní) |

Senzitivita je podíl pozitivních výsledků mezi nemocnými, specificita podíl negativních
výsledků mezi zdravými:

$$
Se = \frac{TP}{TP + FN}, \qquad Sp = \frac{TN}{TN + FP}.
$$

Obě jsou podíly v podskupině, a proto mají interval spolehlivosti pro podíl ze cvičení 3
(Wilsonův interval z $TP$ úspěchů v $TP + FN$ pokusech a z $TN$ úspěchů v $TN + FP$
pokusech). Senzitivita a specificita nezávisejí na tom, kolik nemocných ve výběru je;
jsou vlastností testu v populaci, ze které výběr pochází (stejné spektrum závažnosti
nemoci). Test s vysokou senzitivitou málokdy přehlédne nemocného, test s vysokou
specificitou málokdy označí zdravého za nemocného.

### 5.2 Prediktivní hodnoty a prevalence

Pacienta a lékaře zajímá opačná podmíněná pravděpodobnost: jaká je pravděpodobnost
nemoci při pozitivním výsledku (pozitivní prediktivní hodnota, $PPV$) a pravděpodobnost,
že nemoc není přítomna, při negativním výsledku ($NPV$). Z Bayesovy věty s prevalencí
$p$ (pravděpodobností nemoci před testem):

$$
PPV = \frac{Se \cdot p}{Se \cdot p + (1 - Sp)(1 - p)}, \qquad
NPV = \frac{Sp\,(1 - p)}{Sp\,(1 - p) + (1 - Se)\, p}.
$$

Prediktivní hodnoty závisejí na prevalenci. Při nízké prevalenci je zdravých mnoho,
a i malý podíl falešně pozitivních mezi nimi převýší počet správně pozitivních: pro
test se $Se = 0{,}9$ a $Sp = 0{,}95$ při prevalenci 2 % vyjde $PPV = 0{,}2687$ (jen
asi čtvrtina pozitivních je nemocná) a $NPV = 0{,}9979$. Prediktivní hodnoty spočítané
přímo z tabulky ($TP/(TP + FP)$, $TN/(TN + FN)$) platí jen pro prevalenci ve výběru;
ve studii, kde výzkumník volí počet nemocných a zdravých, prevalenci populace
neodhadují. Graf $PPV$ a $NPV$ v závislosti na prevalenci ukládá fáze 3.

### 5.3 ROC křivka a plocha pod ní

Mnoho testů měří spojitou veličinu (skóre) a pozitivní výsledek určuje práh $c$: test je
pozitivní, když skóre $\ge c$. Zvýšením prahu klesá senzitivita a roste specificita.
ROC křivka (receiver operating characteristic) zobrazuje pro všechny prahy dvojice
$(1 - Sp;\ Se)$, tedy podíl falešně pozitivních mezi zdravými a podíl správně
pozitivních mezi nemocnými. Prahy jsou všechny různé hodnoty skóre sestupně a navíc
práh $+\infty$ (žádný pozitivní výsledek, bod $(0;\ 0)$); nejnižší práh dává bod
$(1;\ 1)$. Test, který nemocné a zdravé nerozlišuje, leží na diagonále.

Plocha pod ROC křivkou ($AUC$) se spočítá lichoběžníkovým pravidlem z bodů
$(x_k;\ y_k)$ seřazených podle $x$:

$$
AUC = \sum_{k} (x_{k+1} - x_k)\, \frac{y_{k+1} + y_k}{2}.
$$

$AUC$ je pravděpodobnost, že náhodně vybraný nemocný má vyšší skóre než náhodně vybraný
zdravý (shodná skóre se počítají napůl). $AUC = 0{,}5$ odpovídá náhodnému testu,
$AUC = 1$ dokonalému rozlišení; $AUC < 0{,}5$ znamená, že vyšší skóre svědčí spíše pro
zdravé. $AUC$ popisuje test přes všechny prahy najednou; o vhodnosti jednoho prahu
nevypovídá.

### 5.4 Youdenův index a volba prahu

Youdenův index prahu $c$ (Youden 1950) je

$$
J(c) = Se(c) + Sp(c) - 1 = tpr(c) - fpr(c),
$$

svislá vzdálenost bodu ROC křivky od diagonály. Práh s největším $J$ dává
senzitivitě a specificitě stejnou váhu. Taková volba je jen jednou z možností: práh se
v praxi volí podle důsledků chyb (přehlédnutý nemocný proti zbytečnému dalšímu
vyšetření) a podle prevalence, kterou Youdenův index nezohledňuje. Práh zvolený na
týchž datech, na kterých se pak hodnotí, dává příliš optimistický odhad (zejména
$J = Se + Sp - 1$); spolehlivý odhad dá až nezávislý výběr.

### 5.5 Shoda hodnotitelů: Cohenova kappa

Dva hodnotitelé zařadí tytéž položky do $k$ kategorií. Tabulka shody má v řádcích
kategorie prvního a ve sloupcích kategorie druhého hodnotitele; shodná hodnocení leží na
diagonále. Podíl shod $p_0 = \sum_i n_{ii}/n$ je zkreslený shodou, která vznikne
náhodou: i hodnotitelé, kteří odpovídají nezávisle na položce, se často shodnou.
Shoda očekávaná při nezávislých hodnotitelích se spočítá z okrajových součtů a Cohenova
kappa (Cohen 1960) ji od $p_0$ odečte:

$$
p_e = \sum_{i=1}^{k} \frac{n_{i\cdot}\, n_{\cdot i}}{n^2}, \qquad
\kappa = \frac{p_0 - p_e}{1 - p_e}.
$$

$\kappa = 1$ znamená úplnou shodu, $\kappa = 0$ shodu, jakou dají nezávislí hodnotitelé,
a záporná kappa shodu menší než náhodnou. Pro slovní popis síly shody se často používá
stupnice Landise a Kocha (1977); anglické názvy kategorií jsou v závorce, české
překlady jsou volbou předmětu:

| $\kappa$ | Síla shody |
|---|---|
| menší než 0 | horší než náhodná (poor) |
| 0–0,20 | nepatrná (slight) |
| 0,21–0,40 | mírná (fair) |
| 0,41–0,60 | střední (moderate) |
| 0,61–0,80 | značná (substantial) |
| 0,81–1 | téměř dokonalá (almost perfect) |

Hranice kategorií jsou převzaté z citací článku; proti tabulce v článku nebyly
ověřeny [neověřeno]. Autoři hranice podle citací sami označují za arbitrární
[neověřeno]; hranice jsou úsudkem, ne odvozením z vlastností kappy. Táž slovní
kategorie proto neznamená tutéž kvalitu hodnocení u tabulek s různými okrajovými součty
(paradox kappy níže); hodnota kappy se má uvádět spolu s $p_0$ a s tabulkou.

> Kappa závisí na okrajových součtech. Při velmi nerovnoměrném zastoupení kategorií je
> $p_e$ velké a kappa malá i při vysoké shodě: tabulka
> $\begin{pmatrix} 40 & 3 \\ 4 & 3 \end{pmatrix}$ má $p_0 = 0{,}86$, ale
> $p_e = 0{,}7736$ a $\kappa = 0{,}3816$ (paradox kappy). Vysoká kappa navíc znamená jen
> shodu hodnotitelů navzájem: dva hodnotitelé, které stejně klame optický klam, se shodnou
> a přesto oba hodnotí špatně. Správnost hodnocení posuzuje senzitivita a specificita
> proti skutečnosti (sekce 5.1).

### 5.6 Shoda dvou metod: Blandův–Altmanův graf

Dvě metody měří tutéž veličinu u $n$ objektů (osob), $a_i$ metodou A a $b_i$ metodou B.
Otázka zní, zda metody lze zaměňovat, tedy jak velký rozdíl mezi nimi lze u jednoho
měření očekávat (Bland a Altman 1986). Pracuje se s rozdíly $d_i = a_i - b_i$ (vždy
A − B; směr se uvádí u výsledku) a s průměry $m_i = (a_i + b_i)/2$. Průměrný rozdíl
$\bar d$ je systematická chyba metody A proti B, výběrová směrodatná odchylka rozdílů
$s_d$ (dělitel $n - 1$) popisuje náhodnou složku. Meze shody

$$
\bar d - z\, s_d \quad \text{a} \quad \bar d + z\, s_d, \qquad z = z_{(1 + q)/2},
$$

ohraničují interval, ve kterém leží přibližně podíl $q$ rozdílů; pro $q = 0{,}95$ je
$z_{0{,}975} = 1{,}960$. Knihovna bere kvantil přesně ze `scipy.stats.norm.ppf`, na
tabuli se počítá s $1{,}96$ (rozdíl obou hodnot je menší než $0{,}0001$).
Funkce `mean_diff_plot` ze `statsmodels` počítá $s_d$ s dělitelem $n$; její meze jsou
proto užší o faktor $\sqrt{(n-1)/n}$.

Blandův–Altmanův graf zobrazuje $d_i$ proti $m_i$ s vodorovnými čarami $\bar d$ a mezí
shody. Meze předpokládají přibližně normálně rozdělené rozdíly a rozdíl nezávislý na
velikosti měřené veličiny. Roste-li rozdíl s průměrem (proporcionální chyba), meze
neplatí pro celý rozsah; proporcionální chybu naznačí směrnice přímky $d$ proti $m$
významně různá od nuly. Zda jsou meze přijatelné, se rozhoduje věcně, podle největšího
přijatelného rozdílu $\Delta$ daného před měřením, ne statistickým testem: metody lze
z hlediska mezí shody zaměňovat, když obě meze leží mezi $-\Delta$ a $\Delta$ (včetně
krajních hodnot). Závěr platí, jen pokud se nepotvrdí proporcionální chyba; jinak meze
pro celý rozsah neplatí. Hodnota $\Delta$ je v `config.yaml` (`agreement.max_difference`,
sekce *Měření*); fáze 6 s ní obě meze porovná a vypíše závěr. Meze jsou odhady; při
malém $n$ je jejich nejistota velká (rozšiřující úkol R3).

### 5.7 Proč korelace není shoda

Korelační koeficient (cvičení 9) měří, jak těsně leží body na přímce, ne zda leží na
přímce $a = b$. Metoda, která systematicky měří o 10 % více, nebo o konstantu více,
koreluje s druhou metodou dokonale, a přesto se s ní neshoduje. Korelace navíc roste
s rozsahem měřených hodnot: tytéž dvě metody vykážou vyšší korelaci ve skupině
s velkým rozpětím tepu než ve skupině s malým, ačkoli rozdíly jednotlivých měření se
nezmění. Shodu proto popisuje průměrný rozdíl a meze shody, ne korelace.

## Měření

Ke cvičení patří dvě měření. Na praktické výuce v týdnu před cvičením se měří čas sprintu
současně ruční stopkou a elektronicky (shoda dvou metod) a dva rozhodčí nezávisle
hodnotí provedení startu (shoda hodnotitelů). Náhradní měření na hodině jsou tep
palpací a prstovým oxymetrem a posouzení 15 dvojic úseček s Müllerovou-Lyerovou iluzí
dvěma hodnotiteli. Měření na praxi i náhradní měření téhož druhu používají stejnou
šablonu CSV. Obecné zásady (souhlas měřené osoby, anonymizace, kvalita a zápis dat)
uvádí stránka webu předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí; měření tepu je dobrovolné. Do souboru se
zapisuje jen pořadové číslo měření, žádná jména ani jiné údaje, podle kterých lze osobu
určit. Naměřená data se nenahrávají do repozitáře ani jinam.

### Shoda dvou metod měření (Bland–Altman)

**Otázka a hypotézy (předem).** Otázka zní: *Lze ruční měření času nahradit
elektronickým (u tepu palpaci oxymetrem), aniž by se výsledek podstatně změnil?* Před
měřením se zapíše, která metoda je A a která B (rozdíl je A − B). Největší přijatelný
rozdíl jednoho měření $\Delta$ je dán předem v `config.yaml` (`agreement.max_difference`)
jako volba předmětu, ne jako norma: u sprintu na 30 m 0,1 s, tj. zhruba 2 % času
běhu (přibližně 5 s), u tepu 5 tepů/min, tj. o něco víc než dvojnásobek rozlišení
palpace 2 tepy/min. Hodnotu lze v konfiguraci změnit, ale jen před měřením, ne podle
výsledku. Fáze 6 porovná meze shody s $\Delta$ a vypíše závěr.
Proporcionální chyba se testuje s hypotézami $H_0$: směrnice přímky rozdílů proti
průměrům je 0, $H_1$: je různá od 0; $\alpha = 0{,}05$.

**Měření na praxi.** Sprint na 30 m (délka trati je volbou předmětu a přijatelný
rozdíl 0,1 s platí pro ni), přibližně 10–20 běžců, každý jeden běh.

- Pomůcky: elektronická časomíra (fotobuňky) nebo aplikace v telefonu, která čas určí
  ze záznamu videa; ruční stopky.
- Týž běh měří obě metody současně. Ruční časoměřič stojí v cíli, stopky spouští při
  pohybu startéra (záblesk, mávnutí, zvuk) a zastaví je, když běžec protne cílovou
  čáru trupem; elektronický čas se odečte až po zápisu ručního.
- Všechny běhy měří tentýž časoměřič a týmž postupem; čas se zapisuje s rozlišením
  0,01 s. Každý běžec přispívá jedním řádkem.
- V `config.yaml` nastavte `agreement.method_a: ruční stopky`,
  `agreement.method_b: elektronická časomíra`, `agreement.unit: s`
  a `agreement.max_difference: 0.1`.

**Náhradní měření na hodině (10 minut).** Tep přibližně 8 dobrovolníků současně dvěma
metodami; pomůckami jsou prstový oxymetr a stopky v telefonu.

1. Dobrovolník sedí 2 minuty v klidu s oxymetrem na prstu.
2. Měřič počítá tep na zápěstí druhé ruky 30 s a výsledek vynásobí dvěma; ve stejném
   okamžiku, kdy počítání končí, druhý měřič odečte tep z oxymetru.
3. Údaj o saturaci kyslíkem se neodečítá ani nezapisuje.

Výchozí nastavení `config.yaml` (`palpace`, `oxymetr`, `tepy/min`, přijatelný rozdíl
`5.0`) odpovídá tomuto měření.

**Jednotky a očekávaný rozsah.** Čas sprintu v sekundách s rozlišením 0,01 s; rozdíl
ruční a elektronické metody v řádu desetin sekundy. Tep v tepech za minutu; palpace má
rozlišení 2 tepy/min (počet za 30 s krát dva), oxymetr 1 tep/min. Rozdíl metod
v jednotkách tepů za minutu.

**Zdroje chyb.** U sprintu reakční doba časoměřiče na startu (stopky se spouštějí
pozdě a čas vychází kratší) a v cíli (zastavení pozdě prodlužuje čas), pozice
časoměřiče vůči cílové čáře. U tepu rozlišení palpace, zpoždění a průměrování údaje
oxymetru, nesoučasné odečtení a změna tepu během měření. Meze shody předpokládají
nezávislé osoby: každá osoba přispívá jedním řádkem.

**Alternativní způsoby měření.** Čas lze měřit dvěma ručními časoměřiči (shoda dvou
časoměřičů, ne metod) nebo ručně a ze záznamu videa s vysokou snímkovou frekvencí.
Tep lze počítat 15 s (rozlišení 4 tepy/min) nebo 60 s (rozlišení 1 tep/min, delší
měření). Zvolený způsob zapište k datům.

**Zápis:** `data/measurement_methods_template.csv` (sloupce jsou obecné, protože táž
šablona slouží pro čas sprintu i pro tep; jednotka se zapisuje do `agreement.unit`):

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo osoby (žádné jméno) | — |
| `method_a` | měření metodou A (ruční stopky, palpace) | s, nebo tepy/min |
| `method_b` | měření metodou B (elektronická časomíra, oxymetr) | s, nebo tepy/min |

### Shoda dvou hodnotitelů (Cohenova kappa)

**Otázka a hypotézy (předem).** Otázka zní: *Shodují se dva hodnotitelé více, než by se
shodli náhodou, a hodnotí správně?* Před měřením se zapíše hodnocená otázka a význam
odpovědí 1 a 0. Kappa se uvádí jako odhad bez testu hypotézy; u iluze se navíc porovná
hodnocení se skutečností (senzitivita a specificita hodnotitele 1).

**Měření na praxi.** Dva rozhodčí nezávisle posoudí nízký start každého běžce
předchozího měření: start proveden správně (1), nebo chybně (0). Start je správný, když
splňuje všechna tři kritéria (volba předmětu; vyučující je vysvětlí před měřením):

1. před signálem jsou ruce i chodidla za startovní čarou a čáry se nedotýkají;
2. od povelu „pozor“ do signálu jsou ruce i trup bez pohybu;
3. první krok následuje do 1 s po signálu.

Nesplněné kritérium, kterékoli z nich, znamená chybný start (0). Rozhodčí stojí odděleně
a výsledky si nesdělují.
Pokud se běhy natáčejí, může skutečnost (sloupec `truth`) určit vyučující ze
zpomaleného záznamu; jinak zůstane sloupec `truth` prázdný a senzitivita a specificita
hodnotitele se nepočítají.

**Náhradní měření na hodině (5 minut).** Dva studenti jako hodnotitelé, list
s 15 dvojicemi úseček, který rozdá vyučující, vytištěný ve skutečné velikosti (100 %),
a pravítko s milimetrovou stupnicí. Soubor `data/muller_lyer_sheet.png` je ukázkový
list téhož tvaru, ke kterému patří ukázková data hodnocení; na hodině se hodnotí jiný
list, aby výsledek nebyl předem známý.

1. Hodnotitelé pracují odděleně a nevidí odpovědi druhého. U každé z 15 dvojic
   odpovědí na otázku „Je úsečka A delší než úsečka B?“ ano (1), nebo ne (0); na
   dvojici mají přibližně 5 s.
2. Teprve po zápisu obou hodnocení se každá dvojice změří pravítkem; skutečnost
   (`truth`) je 1, když je úsečka A delší.

**Jednotky a očekávaný rozsah.** Hodnoty 1 a 0. Úsečky se liší o 3–6 mm a jedna úsečka
dvojice má šipky obrácené ven, což ji opticky prodlužuje; u části dvojic proto úsudek
okem neodpovídá měření pravítkem.

**Zdroje chyb.** Spolupráce nebo napovídání hodnotitelů, rozdílná doba prohlížení, tisk
v jiném měřítku (poměr délek se nemění, list je přesto lepší tisknout ve skutečné
velikosti), chyba odečtu u velmi podobných délek. U startu rozdílný výklad kritérií
(zejména odhad 1 s u prvního kroku) a rozdílné místo, odkud rozhodčí start sledují.

**Alternativní způsoby měření.** Dvojici hodnotitelů lze nahradit tímž hodnotitelem ve
dvou kolech (opakovatelnost hodnocení; listy v jiném pořadí). U startu lze hodnotit
na stupnici 1–3 a shodu popsat váženou kappou (rozšiřující úkol R1).

**Zápis:** `data/measurement_rating_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | číslo dvojice úseček, nebo pořadové číslo běžce (žádné jméno) | — |
| `rater_1` | hodnocení prvního hodnotitele: 1 ano / správně, 0 ne / chybně | — |
| `rater_2` | hodnocení druhého hodnotitele, stejný význam | — |
| `truth` | skutečnost (pravítko, videozáznam): 1, nebo 0; celý sloupec smí být prázdný | — |

### Zápis do Pythonu

Zkopírujte šablony do adresáře `data\own\` pod názvy `measurement_methods.csv`
a `measurement_rating.csv` a doplňte hodnoty (jeden řádek na osobu nebo dvojici úseček;
desetinná tečka):

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_methods_template.csv data\own\measurement_methods.csv
Copy-Item data\measurement_rating_template.csv data\own\measurement_rating.csv
```

Měření dvěma metodami zpracuje fáze 6, hodnocení fáze 5. V `config.yaml` nastavte
`data.source: board`, aby fáze 2 a 3 počítaly senzitivitu, specificitu a prediktivní
hodnoty hodnotitele 1 proti sloupci `truth` místo testu na datech Wisconsin Breast
Cancer. U sprintu změňte v sekci `agreement` i názvy metod, jednotku a přijatelný rozdíl
(`max_difference: 0.1`). Výsledek pipeline porovnejte s výpočtem na cvičení. Dokud
soubor v `data\own\` neexistuje, pipeline použije syntetickou ukázku a vypíše
upozornění. Adresář `data\own\` je v `.gitignore`.

Kontrola zpracování: bez vlastních souborů vypíše pipeline pro ukázku tepu průměrný
rozdíl palpace − oxymetr −2,875 tepu/min a meze shody (−5,918; 0,1681) tepu/min
(dolní mez leží mimo ±5 tepů/min, metody nelze zaměňovat), pro
ukázku hodnocení tabulku shody $\begin{pmatrix} 7 & 2 \\ 1 & 5 \end{pmatrix}$
a $\kappa = 0{,}5946$.

## Data

**Wisconsin Breast Cancer (Diagnostic)** (`sklearn.datasets.load_breast_cancer`, balík
`scikit-learn` 1.9.1, data jsou jeho součástí): 569 vzorků tkáně z punkce prsní léze
tenkou jehlou, u každého 30 charakteristik buněčných jader spočítaných z digitalizovaného
snímku a diagnóza: 212 zhoubných a 357 nezhoubných nálezů. Cvičení bere zhoubný nález
jako „nemoc“ (1) a jeden znak (`diagnostic_test.feature`, výchozí `mean radius`,
průměrný poloměr jader) jako skóre testu. Popis dat jednotky neuvádí.

- **Citace** (podle popisu dat v balíku): Street, W. N., Wolberg, W. H., Mangasarian,
  O. L. (1993): Nuclear feature extraction for breast tumor diagnosis. *IS&T/SPIE 1993
  International Symposium on Electronic Imaging: Science and Technology*, sv. 1905,
  s. 861–870.
- **Licence:** CC BY 4.0 (UCI Machine Learning Repository, DOI 10.24432/C5DW2B). Data se
  v tomto repozitáři nešíří, načítají se z nainstalovaného balíku `scikit-learn`.

Prevalence zhoubných nálezů ve výběru (0,3726) je dána sestavením souboru, ne výskytem
v populaci; prediktivní hodnoty pro jiné prevalence počítá fáze 3 Bayesovou větou.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_methods_example.csv` | 8 syntetických osob, tep palpací (`method_a`) a oxymetrem (`method_b`) [tepy/min] | `data/make_example.py`, seed 20261211; oxymetr celé číslo z $N(74;\ 9^2)$, palpace = oxymetr − 2 + šum $N(0;\ 3^2)$, zaokrouhleno na sudé číslo |
| `data/measurement_rating_example.csv` | 15 dvojic úseček, odpovědi dvou syntetických hodnotitelů a skutečnost | `data/make_example.py`, seed 20261211; hodnotitel odpoví ano, když $A - B + 5 s + \varepsilon > 0$ [mm], $s = \pm 1$ podle šipek, $\varepsilon \sim N(0;\ 2{,}5^2)$ |
| `data/muller_lyer_sheet.png` | ukázkový list A4 s 15 navzájem různými dvojicemi úseček (k ukázce hodnocení) | `data/make_stimuli.py`, seed 20261211; délky 40–64 mm, rozdíl ±3 až ±6 mm |
| `data/own/` | vlastní měření | není v repozitáři |

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `paths` | vlastní a ukázkové soubory obou měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | `source: public` (test „znak ≥ práh“ na datech Wisconsin Breast Cancer), nebo `board` (hodnotitel 1 proti sloupci `truth`) pro fáze 2 a 3 |
| `diagnostic_test` | znak `feature` (sloupec dat Wisconsin Breast Cancer pro fáze 2 a 4), práh `threshold` (test pozitivní, když znak ≥ práh) a seznam prevalencí `prevalences` pro tabulku ve fázi 3 |
| `estimation` | spolehlivost `confidence_level` a metoda intervalu pro senzitivitu a specificitu `proportion_method` (`normal` = Waldův, `wilson`; fáze 2) |
| `agreement` | názvy metod `method_a`, `method_b` a jednotka `unit` (popisky výpisu a grafu), pokrytí mezí shody `coverage`, hladina `alpha` testu proporcionální chyby a největší přijatelný rozdíl jednoho měření `max_difference` (kladné číslo v jednotce `unit`, závěr fáze 6) |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 7 |
| `plotting` | rozlišení a velikost grafů |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig
├── paths: PathsConfig
├── data: DataConfig
├── diagnostic_test: DiagnosticTestConfig
├── estimation: EstimationConfig
├── agreement: AgreementConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.agreement.coverage`), ne přes slovníkové
klíče: editor odhalí překlep v názvu atributu ihned, chybějící klíč slovníku by se
projevil až za běhu. Neznámý nebo chybějící klíč, hodnota nesprávného typu (např.
`threshold: "14"` místo `14.0`) a nepřípustná hodnota ukončí pipeline hláškou
`[CHYBA KONFIGURACE] …` se jménem klíče. Neznámý znak `feature` ohlásí fáze 1 jako
`[CHYBA DAT]`.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte svou funkci `proportion_ci` ze souboru `spst_lib\intervals.py` cvičení 3
   (nebo cvičení 8) do stubu `spst_lib\intervals.py` (nahraďte jen tělo funkce). Celý
   soubor ze cvičení 3 nekopírujte: ostatní funkce modulu potřebují modul `describe`,
   který toto cvičení nemá.
2. Spusťte `python -m pytest -v -k Intervals`: testy převzaté funkce mají skončit
   `XPASS`.

Bez zkopírované funkce pipeline proběhne až do konce, ale fáze 2 a 3 se přeskočí;
fáze 7 vypíše převzatou funkci jako „není hotová“.

### Blok 1: `spst_lib/diagnostic.py`

**Úkol 1 – funkce `confusion_table`.** Tabulka 2 × 2 podle sekce 5.1: řádky jsou
skutečnost v pořadí 1, 0, sloupce výsledek testu v pořadí 1, 0; v buňce je počet
dvojic. Kontrola: pro skutečnost `[1, 1, 0, 0, 0]` a výsledek `[1, 0, 1, 0, 0]` vyjde
$\begin{pmatrix} 1 & 1 \\ 1 & 2 \end{pmatrix}$. Táž funkce sestaví ve fázi 5 tabulku
shody dvou hodnotitelů.

**Úkol 2 – funkce `sensitivity`** a **úkol 3 – funkce `specificity`.** Podíly podle
sekce 5.1 z tabulky `[[TP, FN], [FP, TN]]`. Kontrola: pro tabulku
$\begin{pmatrix} 45 & 5 \\ 10 & 140 \end{pmatrix}$ vyjde $Se = 0{,}9$
a $Sp = 0{,}9333$. Fáze 2 pak vypíše tabulku testu „`mean radius` ≥ 14“ se senzitivitou
a specificitou a jejich Wilsonovými intervaly.

**Úkol 4 – funkce `predictive_values`.** $PPV$ a $NPV$ podle sekce 5.2. Funkce má
fungovat pro číslo i pro pole prevalencí (`numpy.asarray`); pro číslo vraťte čísla
typu `float`. Kontrola: pro $Se = 0{,}9$, $Sp = 0{,}95$ a prevalenci 0,02 vyjde
$PPV = 0{,}2687$ a $NPV = 0{,}9979$. Fáze 3 pak vypíše tabulku prediktivních hodnot pro
prevalence z `config.yaml` a uloží graf `graphs/predictive_values_public.png`.

**Úkol 5 – funkce `roc_curve`.** Body ROC křivky podle sekce 5.3:

1. Prahy jsou `numpy.inf` a za ním všechny různé hodnoty skóre sestupně
   (`numpy.unique` vrací vzestupně).
2. Pro každý práh $c$ spočítejte podíl nemocných se skóre $\ge c$ (`tpr`) a podíl
   zdravých se skóre $\ge c$ (`fpr`).

Kontrola: pro skutečnost `[1, 1, 0, 1, 0, 0, 1, 0]` a skóre
`[0.9, 0.8, 0.8, 0.6, 0.55, 0.3, 0.3, 0.1]` vyjde 7 bodů s prahy
$\infty$; 0,9; 0,8; 0,6; 0,55; 0,3; 0,1, `fpr` = 0; 0; 0,25; 0,25; 0,5; 0,75; 1
a `tpr` = 0; 0,25; 0,5; 0,75; 0,75; 1; 1.

**Úkol 6 – funkce `roc_auc`.** Plocha pod křivkou lichoběžníkovým pravidlem podle
sekce 5.3. Kontrola: pro body z úkolu 5 vyjde $AUC = 0{,}75$. Fáze 4 pak vypíše
$AUC$ znaku `mean radius`.

**Úkol 7 – funkce `cohens_kappa`.** $p_0$, $p_e$ a $\kappa$ podle sekce 5.5 pro
čtvercovou tabulku $k \times k$ (`numpy.trace`, řádkové a sloupcové součty). Kontrola:
pro tabulku $\begin{pmatrix} 28 & 9 \\ 6 & 57 \end{pmatrix}$ vyjde $p_0 = 0{,}85$,
$p_e = 0{,}5416$ a $\kappa = 0{,}6728$. Fáze 5 pak vypíše kappu dvou hodnotitelů
a shodu každého z nich se skutečností.

**Úkol 8 – funkce `limits_of_agreement`.** Průměrný rozdíl, směrodatná odchylka rozdílů
(`ddof=1`) a meze shody podle sekce 5.6; kvantil $z$ spočítejte
`stats.norm.ppf(0.5 + coverage / 2)`. Kontrola: pro A = 10,1; 9,8; 12,4; 11,0; 10,6
a B = 9,9; 10,1; 12,0; 11,3; 10,2 vyjde $\bar d = 0{,}08$, $s_d = 0{,}3564$ a meze
(−0,6185; 0,7785).

### Blok 2: `src/threshold.py`

**Úkol 9 – funkce `youden_threshold`.** Práh s největším $J = tpr - fpr$ podle
sekce 5.4 (`numpy.argmax`; při shodě vybere první, tedy nejvyšší práh). Vraťte práh,
senzitivitu $tpr$, specificitu $1 - fpr$ a $J$. Kontrola: pro znak `mean radius` vyjde
práh 15,05 se $Se = 0{,}7594$, $Sp = 0{,}9692$ a $J = 0{,}7286$. Fáze 4 pak uloží graf
`graphs/roc.png` s vyznačeným Youdenovým prahem a prahem z `config.yaml`.

### Blok 3: `src/agreement.py`

**Úkol 10 – funkce `proportional_bias`.** Spočítejte průměry $m_i$ a rozdíly $d_i$
podle sekce 5.6 a proložte přímku funkcí `stats.linregress(m, d)`. Kontrola: pro data
z úkolu 8 vyjde směrnice 0,1154 s p-hodnotou 0,6157. Fáze 6 pak vypíše meze shody
a jejich porovnání s přijatelným rozdílem, test směrnice a uloží graf
`graphs/bland_altman.png`.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.source: board` | fáze 2 hodnotí hodnotitele 1 proti pravítku: tabulka $\begin{pmatrix} 5 & 3 \\ 4 & 3 \end{pmatrix}$, $Se = 0{,}625$ (0,3057; 0,8632), $Sp = 0{,}4286$ (0,1582; 0,7495); intervaly z 15 dvojic jsou velmi široké |
| `diagnostic_test.threshold: 15.05` | Youdenův práh: $Se$ klesne na 0,7594, $Sp$ vzroste na 0,9692; při prevalenci 0,01 vzroste $PPV$ z 0,05561 na 0,1993 |
| `diagnostic_test: {feature: mean texture, threshold: 20.0}` | slabší znak: $AUC = 0{,}7758$, Youdenův práh 19,32 s $J = 0{,}4718$; při prahu 20 je $Se = 0{,}6698$, $Sp = 0{,}7675$ |
| `diagnostic_test: {feature: mean fractal dimension, threshold: 0.06}` | znak, který nádory nerozlišuje: $AUC = 0{,}4845$, pipeline upozorní na $AUC < 0{,}5$; při prahu 0,06 je $J$ záporné (−0,01808) |
| `diagnostic_test.prevalences: [0.001, 0.01, 0.1, 0.3726]` | při prevalenci ve výběru (0,3726) vyjdou tytéž $PPV$ a $NPV$ jako ve fázi 2 (0,7759 a 0,9050) |
| `agreement.coverage: 0.99` | $z = 2{,}576$, meze shody se rozšíří na (−6,874; 1,124) tepu/min |
| `estimation.proportion_method: normal` | Waldovy intervaly (0,8009; 0,8972) a (0,8177; 0,8909) jsou symetrické kolem $Se$ a $Sp$ |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–3 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `weighted_kappa`.** Vážená kappa pro uspořádanou stupnici
(hodnocení startu 1–3): nesouhlas o jednu kategorii se trestá méně než o dvě. S vahami
$w_{ij} = |i - j|$ (`linear`), nebo $w_{ij} = (i - j)^2$ (`quadratic`) a očekávanými
četnostmi $e_{ij} = n_{i\cdot} n_{\cdot j}/n$:

$$
\kappa_w = 1 - \frac{\sum_{i,j} w_{ij}\, n_{ij}}{\sum_{i,j} w_{ij}\, e_{ij}}.
$$

Kontrola: pro tabulku
$\begin{pmatrix} 12 & 3 & 1 \\ 2 & 15 & 4 \\ 0 & 3 & 10 \end{pmatrix}$ vyjde
$\kappa_w = 0{,}6605$ (lineární) a $0{,}7247$ (kvadratické váhy), Cohenova kappa téže
tabulky je 0,6037.

**Úkol R2 – funkce `likelihood_ratios`.** Věrohodnostní poměry
$LR^+ = Se/(1 - Sp)$ a $LR^- = (1 - Se)/Sp$. Šance nemoci po testu jsou šance před
testem $p/(1 - p)$ krát $LR$; převodem šancí $o$ na pravděpodobnost $o/(1 + o)$ vyjde
$PPV$ ze sekce 5.2. Kontrola: pro $Se = 0{,}9$ a $Sp = 0{,}95$ vyjde $LR^+ = 18$
a $LR^- = 0{,}1053$.

**Úkol R3 – funkce `agreement_limits_ci`.** Přibližné intervaly spolehlivosti pro obě
meze shody: mez $\pm\, t_{1-\alpha/2}(n - 1)\, SE$ se

$$
SE = s_d \sqrt{\frac{1}{n} + \frac{z^2}{2(n - 1)}},
$$

kde první člen pochází z rozptylu $\bar d$ a druhý z přibližného rozptylu $s_d$
u normálně rozdělených rozdílů. Kontrola: pro ukázku tepu vyjde 95% interval dolní meze
(−8,238; −3,598) a horní meze (−2,152; 2,488) tepu/min; při 8 osobách jsou meze
shody velmi nejisté.

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, odmítnutí neplatných hodnot (např. nekladného přijatelného rozdílu) a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablony a ukázková data obou měření, list s iluzí, náhrada vlastních dat ukázkou, prázdný sloupec `truth`, chybná data, Wisconsin Breast Cancer |
| `TestCore` | kontroly vstupů v `spst_lib/core.py` |
| `TestIntervals` | funkce ze cvičení 3 (předpoklad) |
| `TestDiagnostic` | tabulka 2 × 2, senzitivita, specificita, prediktivní hodnoty (úkoly 1–4) |
| `TestRoc` | ROC křivka a $AUC$ (úkoly 5 a 6) |
| `TestKappa` | Cohenova kappa (úkol 7) |
| `TestAgreementLimits` | meze shody a směr rozdílu A − B (úkol 8) |
| `TestThreshold` | binární test podle prahu a Youdenův práh (úkol 9) |
| `TestProportionalBias` | přímka rozdílů proti průměrům (úkol 10) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 7): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: oba zdroje dat, práh a pokrytí z konfigurace, závěr porovnání mezí shody s přijatelným rozdílem, chybějící skutečnost, přeskočení přesně závislých fází při nedokončené funkci, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`). `FAILED` znamená chybný
výsledek. `ERROR` znamená, že se test nespustil, protože se nenačetl modul (např.
syntaktická chyba v souboru knihovny; `python cviceni_11.py` ji vypíše jako
`[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hodnotami
v `test_data/reference_cv11.npz` ze `scikit-learn`, `statsmodels`, `scipy` a z přesného
výpočtu se zlomky (relativní tolerance $10^{-12}$). Spusťte také `python cviceni_11.py`
a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani `[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (4 platné číslice; ukázková data měření, seed
20261211):

| Fáze | Veličina | Výsledek |
|---|---|---|
| 2 | `mean radius` ≥ 14, tabulka $\begin{pmatrix} 180 & 32 \\ 52 & 305 \end{pmatrix}$ | $Se = 0{,}8491$ (0,7947; 0,8910), $Sp = 0{,}8543$ (0,8140; 0,8872); při prevalenci ve výběru 0,3726 $PPV = 0{,}7759$, $NPV = 0{,}9050$ |
| 3 | prevalence 0,01; 0,05; 0,2; 0,5 | $PPV$ = 0,05561; 0,2348; 0,5930; 0,8536; $NPV$ = 0,9982; 0,9908; 0,9577; 0,8499 |
| 4 | ROC `mean radius`, 457 bodů | $AUC = 0{,}9375$; Youdenův práh 15,05 ($Se = 0{,}7594$, $Sp = 0{,}9692$, $J = 0{,}7286$); práh 14: $J = 0{,}7034$ |
| 5 | hodnotitelé $\begin{pmatrix} 7 & 2 \\ 1 & 5 \end{pmatrix}$ | $p_0 = 0{,}8$, $p_e = 0{,}5067$, $\kappa = 0{,}5946$; se skutečností: hodnotitel 1 $p_0 = 0{,}5333$ ($\kappa = 0{,}05405$), hodnotitel 2 $p_0 = 0{,}6$ ($\kappa = 0{,}1964$) |
| 6 | tep palpace − oxymetr, $n = 8$ | $\bar d = -2{,}875$ tepu/min, $s_d = 1{,}553$ tepu/min, meze (−5,918; 0,1681), dolní mez mimo ±5 tepů/min, metody nelze zaměňovat; směrnice 0,02143, $p = 0{,}7823$, $H_0$ nezamítáme |

Interpretace. Test „průměrný poloměr jader ≥ 14“ má senzitivitu i specificitu kolem
0,85, ale při prevalenci 1 % by bylo zhoubných jen přibližně 6 % pozitivních
nálezů ($PPV = 0{,}05561$); vysoká $NPV$ při nízké prevalenci je dána hlavně prevalencí.
Youdenův práh 15,05 zvyšuje specificitu na úkor senzitivity; zda je to výhodné,
rozhodují důsledky přehlédnutého zhoubného nálezu, ne index. Syntetičtí hodnotitelé se
shodují více než náhodou ($\kappa = 0{,}5946$), se skutečností
se však shodují jen o málo více než náhodou (hodnotitel 1 $\kappa = 0{,}05405$,
hodnotitel 2 $\kappa = 0{,}1964$): oba klame stejná iluze. Palpace v ukázce měří systematicky nižší tep než oxymetr
(průměrný rozdíl −2,875 tepu/min) a jednotlivá měření se mohou lišit až o 6 tepů/min,
tedy víc než přijatelných 5 tepů/min: palpaci a oxymetr v ukázce zaměňovat nelze;
proporcionální chyba se nepotvrdila, ale při 8 osobách test odhalí jen výraznou
závislost.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 11: Diagnostické testy a shoda metod](../../examples/ex11_diagnostic_agreement.md)
(senzitivita a specificita, prediktivní hodnoty a prevalence, čtení ROC křivky, Cohenova
kappa, meze shody Blanda a Altmana, korelace a shoda).

## Zdroje

- Street, W. N., Wolberg, W. H., Mangasarian, O. L. (1993): Nuclear feature extraction
  for breast tumor diagnosis. *IS&T/SPIE 1993 International Symposium on Electronic
  Imaging: Science and Technology*, sv. 1905, s. 861–870 (data Wisconsin Breast Cancer;
  citace podle popisu dat v balíku `scikit-learn`).
- Breast Cancer Wisconsin (Diagnostic). UCI Machine Learning Repository,
  DOI 10.24432/C5DW2B, licence CC BY 4.0 (stránka zdroje přečtena 8. 12. 2026).
- Bland, J. M., Altman, D. G. (1986): Statistical methods for assessing agreement between
  two methods of clinical measurement. *The Lancet* 1(8476), s. 307–310,
  DOI 10.1016/S0140-6736(86)90837-8 (meze shody, sekce 5.6).
- Cohen, J. (1960): A coefficient of agreement for nominal scales. *Educational and
  Psychological Measurement* 20(1), s. 37–46, DOI 10.1177/001316446002000104 (kappa,
  sekce 5.5).
- Youden, W. J. (1950): Index for rating diagnostic tests. *Cancer* 3(1), s. 32–35,
  DOI `10.1002/1097-0142(1950)3:1<32::AID-CNCR2820030106>3.0.CO;2-3` (Youdenův index,
  sekce 5.4).
- Landis, J. R., Koch, G. G. (1977): The measurement of observer agreement for
  categorical data. *Biometrics* 33(1), s. 159–174 (slovní stupnice síly kappy,
  sekce 5.5; hranice kategorií [neověřeno]).
- Metodika měření: materiály předmětu SPST (protokoly měření ve třídě). Délka trati
  30 m, přijatelný rozdíl 0,1 s (sprint) a 5 tepů/min (tep) a kritéria správného
  startu jsou volbou předmětu, ne normou.
- Výpočty: dokumentace funkcí `sklearn.metrics` (`confusion_matrix`, `recall_score`,
  `precision_score`, `roc_curve`, `roc_auc_score`, `cohen_kappa_score`),
  `statsmodels.stats.inter_rater.cohens_kappa`,
  `statsmodels.graphics.agreement.mean_diff_plot` a `scipy.stats.linregress`.
