# Cvičení 9: Korelace

Cvičení navazuje na testy hypotéz ze cvičení 4 a 5 a zkoumá vztah dvou číselných
proměnných téhož objektu. Počítá se Pearsonův korelační koeficient s t-testem nulové
korelace a intervalem spolehlivosti přes Fisherovu transformaci z, pořadový Spearmanův
koeficient (vhodný i pro pořadové proměnné) a pro srovnání Kendallovo τ. Na datech
Palmer Penguins se ukazuje Simpsonův paradox (korelace rozměrů zobáku je ve všech datech
záporná, v každém druhu kladná) a parciální korelace, na Anscombeho kvartetu vlivné body
a simulace ukazuje regresi k průměru. Data z měření jsou skok z místa a čas sprintu na
30 m, náhradní měření na hodině výška a rozpětí paží. Do knihovny `spst-lib` přibývá
modul `correlation`.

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

1. **Pearsonův korelační koeficient.** Spočítat koeficient $r$ z dvojic hodnot
   a vysvětlit, že měří sílu a směr *lineárního* vztahu.
2. **Test a interval spolehlivosti.** Otestovat $H_0\colon \rho = 0$ t-testem a doplnit
   odhad intervalem spolehlivosti pro $\rho$ přes Fisherovu transformaci z.
3. **Pořadové koeficienty.** Spočítat Spearmanův koeficient jako Pearsonův koeficient
   pořadí (s průměrným pořadím shod) a porovnat ho s Kendallovým τ.
4. **Graf před číslem.** Na Anscombeho kvartetu ukázat, že stejný koeficient může
   popisovat velmi různá data, a najít vlivné body.
5. **Třetí proměnná.** Rozpoznat Simpsonův paradox a spočítat parciální korelaci;
   vysvětlit, proč korelace neprokazuje příčinnou souvislost.
6. **Regrese k průměru.** Simulací ukázat, proč se výjimečné výsledky při opakovaném
   měření v průměru přibližují střední hodnotě.

## Struktura cvičení

```
cv09_correlation/
├── cviceni_09.py              vstupní skript = jízdní řád (fáze 1–7 a main)
├── config.yaml                veškeré nastavení (data, α, seed, prahy, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── analysis.py            postup analýzy, skupiny, parciální korelace (úkol)
│   ├── influence.py           Anscombeho kvarteto, vlivné body (úkol)
│   ├── regression_to_mean.py  simulace dvou měření (úkol)
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr a rozptyl (ze cvičení 2)
│   ├── tables.py              kvantil, kritické hodnoty, p-hodnota (ze cvičení 4 a 5)
│   ├── nonparametric.py       pořadí se shodami (ze cvičení 7)
│   └── correlation.py         koeficienty, test, interval (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              Palmer Penguins, měření, Anscombeho kvarteto
│   └── plotting.py            bodové grafy, skupiny, kvarteto, dvě měření
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravka dat mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 7)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_sprint_template.csv  skok a sprint: šablona
│   ├── measurement_sprint_example.csv   skok a sprint: syntetická ukázka
│   ├── measurement_span_template.csv    výška a rozpětí paží: šablona
│   ├── measurement_span_example.csv     výška a rozpětí paží: syntetická ukázka
│   ├── make_example.py                  skript, který ukázky vyrobil
│   └── own/                             vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_09.py
└── test_data/
    └── reference_cv09.npz     referenční hodnoty pro testy a fázi 7
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py` | `mean`, `var` | zkopírovat ze cvičení 2 |
| `spst_lib/tables.py` | `critical_value`, `p_value`; předvyplněné `distribution`, `quantile` | vložit dvě funkce ze cvičení 5 (*Předpoklad*) |
| `spst_lib/nonparametric.py` | `rankdata` | zkopírovat ze cvičení 7 (*Předpoklad*) |
| `spst_lib/correlation.py` | `correlation_test`, `pearsonr`, `spearmanr`, `fisher_ci` | ano (bloky 1–3) |
| `src/analysis.py` | `partial_correlation`; předvyplněný postup analýzy | ano (blok 4) |
| `src/influence.py` | `leave_one_out`; předvyplněné souhrny kvarteta | ano (blok 5) |
| `src/regression_to_mean.py` | `simulate_retest`; předvyplněný souhrn simulace | ano (blok 6) |
| `src/extensions.py` | `kendall_tau`, `fisher_z_test`, `spearman_formula` | nepovinné (rozšiřující úkoly) |
| `spst_lib/core.py` | přepravky výsledků | ne |
| `dataio/`, `utils/`, `cviceni_09.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_09.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_09.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_09.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_09.py
```

Pipeline proběhne až do konce i s nedokončenými úkoly. Nedokončený úkol vypíše hlášku
`[NENI HOTOVO] Úkol: …`; fáze, která funkci volá, a fáze na ní závislé se přeskočí
(`[PRESKOCENO]`), nezávislé fáze pokračují. Výpočet, který potřebuje nedokončenou funkci,
tedy neproběhne, dokud ji nedoplníte. Chyba v implementaci (jiná výjimka než
`NotImplementedError`) se vypíše jako `[CHYBA IMPLEMENTACE] <typ>: <zpráva>`. Grafy se
ukládají do `graphs/`. Čísla ve výpisu pipeline jsou s desetinnou tečkou (formát
Pythonu), v grafech s desetinnou čárkou.

## Knihovna spst-lib

Princip knihovny `spst-lib` je popsán ve cvičení 2 a na stránce webu *Jak pracovat se
šablonami a knihovnou spst-lib*. Toto cvičení volá tři moduly z předchozích cvičení
a přidává jeden nový:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `describe.py` | cvičení 2 | `mean(x)`<br>`var(x, ddof=1)` |
| `tables.py` | cvičení 4 a 5 (předvyplněná část jako ve cvičení 5) | `critical_value(dist, alpha, alternative, df)`<br>`p_value(dist, statistic, alternative, df)`<br>`quantile(dist, q, df)` (předvyplněná) |
| `nonparametric.py` | cvičení 7 (jen funkce `rankdata`) | `rankdata(x)` |
| `correlation.py` | nový | `correlation_test(r, n, alternative)`<br>`pearsonr(x, y, alternative)`<br>`spearmanr(x, y, alternative)`<br>`fisher_ci(r, n, confidence_level, alternative)` |

Moduly z předchozích cvičení jsou v šabloně jako stuby stejného tvaru; zkopírujte do nich
své funkce (*Pokyny k vypracování*, *Předpoklad*).

Funkce `rankdata`, `pearsonr` a `spearmanr` mají jména a parametry jako `scipy.stats`;
`spearmanr` počítá pořadí převzatou funkcí `nonparametric.rankdata`.
Korelace vrací `CorrelationResult` (`statistic`, `pvalue`), test korelace
`HypothesisResult` (`statistic`, `df`, `pvalue`) a interval `ConfidenceInterval`
(`low`, `high`); přepravky jsou v `spst_lib/core.py`. Rozdíl proti `scipy`: interval
spolehlivosti počítá samostatná funkce `fisher_ci(r, n, …)`, ve `scipy` metoda výsledku
`scipy.stats.pearsonr(x, y).confidence_interval(confidence_level)`. Konvence intervalu je
stejná: Fisherova z bez korekce vychýlení, jednostranný interval má mez −1, nebo 1.

Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scipy` není. Fáze 7
(*Kontrola knihovny*) spustí každou funkci knihovny na pevných vstupech uložených
v `test_data/reference_cv09.npz` a porovná výsledek s hotovou funkcí `scipy.stats`, kde
ji `scipy` má (`mean`, `var`, `rankdata`, `pearsonr`, `spearmanr`, `fisher_ci` proti
`pearsonr(...).confidence_interval`), jinak s uloženými čísly (`critical_value`,
`p_value`, `correlation_test`). U každé funkce vypíše shodu, rozdíl nad tolerancí, nebo
„není hotová“ s textem úkolu, který chybí. Ve `spst_lib` se ze `scipy.stats` používají
jen distribuční funkce a kvantily rozdělení (`cdf`, `sf`, `ppf`), nikoli hotové
koeficienty.

## Teoretický základ

### 5.1 Pearsonův korelační koeficient

Pro $n$ dvojic $(x_i, y_i)$ téhož objektu (osoby, tučňáka) s průměry $\bar x$, $\bar y$
a výběrovými směrodatnými odchylkami $s_x$, $s_y$ je výběrová kovariance a Pearsonův
korelační koeficient

$$
s_{xy} = \frac{1}{n-1}\sum_{i=1}^{n} (x_i - \bar x)(y_i - \bar y), \qquad
r = \frac{s_{xy}}{s_x\, s_y}.
$$

Při ručním výpočtu se používají součty:

$$
r = \frac{n\sum x_i y_i - \sum x_i \sum y_i}
{\sqrt{\left(n\sum x_i^2 - \left(\sum x_i\right)^2\right)\left(n\sum y_i^2 - \left(\sum y_i\right)^2\right)}}.
$$

Koeficient leží v intervalu $[-1;\ 1]$. Kladné $r$ znamená, že s rostoucím $x$ roste
v průměru i $y$, záporné, že klesá; $r = \pm 1$, právě když body leží na přímce.
Koeficient nezávisí na jednotkách (centimetry nebo metry dávají stejné $r$) a je
symetrický: korelace $x$ s $y$ je táž jako $y$ s $x$. Odhaduje populační korelační
koeficient $\rho$.

> **$r$ měří jen lineární vztah.** Silná nelineární závislost (např. $y = x^2$ pro
> hodnoty $x$ rozložené symetricky kolem nuly) může mít $r$ blízké nule. Nulová korelace
> proto neznamená nezávislost. Před výpočtem $r$ se vždy kreslí bodový graf
> (sekce 5.5).

### 5.2 Test nulové korelace

Hypotéza $H_0\colon \rho = 0$ (proměnné spolu lineárně nesouvisejí). Statistika

$$t = \frac{r\sqrt{n-2}}{\sqrt{1-r^2}}, \qquad \mathrm{df} = n - 2,$$

má při platné nulové hypotéze Studentovo rozdělení $t(n-2)$ (pojem stupňů volnosti
vysvětluje cvičení 1, sekce 5.3, podsekce *Stupně volnosti*). Kritický obor a p-hodnota
se určí jako u t-testů ve cvičení 4: oboustranně $\lvert t \rvert \ge t_{1-\alpha/2}(n-2)$,
pro alternativu $\rho > 0$ (`greater`) $t \ge t_{1-\alpha}(n-2)$, pro $\rho < 0$ (`less`)
$t \le -t_{1-\alpha}(n-2)$. Ekvivalentně lze porovnat přímo $\lvert r \rvert$ s kritickou
hodnotou

$$r_{\mathrm{krit}} = \frac{t_{\mathrm{krit}}}{\sqrt{n - 2 + t_{\mathrm{krit}}^2}};$$

například pro $n = 10$ a oboustrannou alternativu na hladině $\alpha = 0{,}05$ je
$t_{0{,}975}(8) = 2{,}306$ a $r_{\mathrm{krit}} = 0{,}632$. Pipeline vypisuje obě kritické
hodnoty.

**Předpoklady:** dvojice jsou navzájem nezávislé (každá osoba jednou) a $(X, Y)$ má
dvourozměrné normální rozdělení; graficky se posoudí bodový graf (elipsovitý mrak bez
odlehlých bodů) a normalita obou proměnných zvlášť (pipeline vypisuje Shapirův–Wilkův
test; nezamítnutí normality normalitu nedokazuje). Pro větší $n$ je test hypotézy
nezávislosti přibližně platný i bez normality. Při odlehlých bodech nebo pořadových datech se použije
Spearmanův koeficient (sekce 5.3).

> **Statisticky významná korelace nemusí být silná.** Při $n = 342$ (data Palmer
> Penguins) je kritická hodnota $\lvert r \rvert \ge 0{,}106$, takže i slabá korelace
> vyjde statisticky významná. Velikost vztahu popisuje $r$ s intervalem spolehlivosti;
> p-hodnota o velikosti vztahu nevypovídá.

### 5.3 Spearmanův a Kendallův koeficient

**Spearmanův koeficient** $r_S$ je Pearsonův koeficient spočítaný z pořadí: hodnoty $x$
se nahradí pořadími $1, \dots, n$ (nejmenší hodnota má pořadí 1), stejně hodnoty $y$.
Shodné hodnoty dostanou průměr pořadí, která obsadily: hodnoty 3, 5, 5, 8 mají pořadí
1; 2,5; 2,5; 4. Koeficient měří sílu *monotónního* vztahu (nemusí být lineární),
je odolný vůči odlehlým hodnotám a hodí se i pro pořadové proměnné (známky, pořadí
v soutěži, stupeň bolesti). Bez shod platí vzorec pro ruční výpočet

$$r_S = 1 - \frac{6\sum d_i^2}{n(n^2-1)},$$

kde $d_i$ je rozdíl pořadí $x_i$ a $y_i$; se shodami dává mírně jinou hodnotu než
Pearsonův koeficient pořadí (rozšiřující úkol R3). Test $H_0\colon \rho_S = 0$ používá
stejnou statistiku $t$ jako sekce 5.2 s $r_S$ místo $r$; pro malé $n$ jde o aproximaci
(stejně jako ve `scipy.stats.spearmanr`).

**Kendallovo τ** porovnává všechny dvojice bodů: dvojice je souhlasná, když se $x$ i $y$
změní stejným směrem, nesouhlasná, když opačným. Bez shod je
$\tau = (C - D)/\binom{n}{2}$, kde $C$ a $D$ jsou počty souhlasných a nesouhlasných
dvojic; varianta $\tau_b$ opravuje jmenovatel na shody. Hodnota τ je v absolutní hodnotě
zpravidla menší než $r_S$ a má přímý výklad (rozdíl pravděpodobností souhlasu
a nesouhlasu). Pipeline ji počítá funkcí `scipy.stats.kendalltau` jen pro srovnání,
vlastní výpočet je rozšiřující úkol R1.

### 5.4 Interval spolehlivosti přes Fisherovu z

Rozdělení $r$ je pro $\rho \ne 0$ nesymetrické a závisí na $\rho$, proto se interval
nepočítá jako $r \pm$ násobek chyby. Fisherova transformace

$$z = \operatorname{artanh} r = \frac{1}{2}\ln\frac{1+r}{1-r}$$

má přibližně normální rozdělení se směrodatnou chybou $\mathrm{SE} = 1/\sqrt{n-3}$.
Interval se spočítá na stupnici $z$ a převede zpět funkcí $\tanh$:

$$
\left(\tanh\left(z - z_{1-\alpha/2}\,\mathrm{SE}\right);\
\tanh\left(z + z_{1-\alpha/2}\,\mathrm{SE}\right)\right),
$$

kde $z_{1-\alpha/2}$ je kvantil normovaného normálního rozdělení ($z_{0{,}975} = 1{,}960$).
Jednostranný interval k alternativě $\rho > 0$ je $(\tanh(z - z_{1-\alpha}\mathrm{SE});\ 1)$,
k alternativě $\rho < 0$ je $(-1;\ \tanh(z + z_{1-\alpha}\mathrm{SE}))$. Interval je
nesymetrický kolem $r$ a nikdy nepřesáhne hranice $\pm 1$. Interval je aproximace
a předpokládá dvourozměrnou normalitu. Interval neobsahuje 0 přibližně tehdy, když
test ze sekce 5.2 zamítá $H_0$; protože test i interval jsou aproximace odvozené různě,
mohou se na hranici výjimečně rozejít.

### 5.5 Anscombeho kvarteto a vlivné body

Anscombeho kvarteto (Anscombe, 1973; *Zdroje*) jsou čtyři sady po 11 bodech se stejnými
průměry, rozptyly a korelačním koeficientem na 2–3 platné číslice ($\bar x = 9$,
$s_x^2 = 11$, $\bar y \approx 7{,}50$, $r \approx 0{,}816$), ale zcela odlišným tvarem:
lineární vztah s rozptylem (sada 1), oblouk (sada 2), přímka s jedním odlehlým bodem
(sada 3) a svislý sloupec bodů s jedním vzdáleným bodem (sada 4). Čísla bez grafu proto
nestačí.

**Vlivný bod** je bod, jehož vynechání výrazně změní výsledek. Vliv se posoudí
koeficientem bez $i$-tého bodu $r_{(-i)}$: bod s největší změnou $\lvert r_{(-i)} - r \rvert$
je nejvlivnější. V sadě 3 dá vynechání odlehlého bodu téměř přesnou přímku
($r_{(-i)} > 0{,}9999$), v sadě 4 je celá korelace dána jediným bodem: bez něj mají
všechny body stejné $x$ a $r$ nelze spočítat. Vlivný bod se nevyřazuje jen proto, že
mění výsledek; ověří se, zda nejde o chybu měření, a výsledek se uvede s ním i bez něj.

### 5.6 Korelace ve skupinách a Simpsonův paradox

Spojením skupin, které se liší úrovní obou proměnných, může vzniknout korelace jiného
znaménka, než má každá skupina. V datech Palmer Penguins je korelace délky a hloubky
zobáku ve všech datech záporná, v každém ze tří druhů kladná (fáze 3): druh Gentoo má
dlouhý a mělký zobák, Adelie krátký a hluboký, a rozdíl mezi druhy převáží vztah uvnitř
druhů. Výsledek pro spojená data tak popisuje rozdíl druhů, ne vztah rozměrů jedince.
Pokud data pocházejí z různých skupin, počítá se korelace v každé skupině zvlášť,
případně se skupina zahrne do modelu (cvičení 10).

### 5.7 Parciální korelace

Parciální korelace $r_{xy\cdot z}$ měří vztah $x$ a $y$ při pevné hodnotě třetí
proměnné $z$: je to korelace zbytků $x$ a $y$ po odečtení jejich lineární závislosti na
$z$. Ze tří Pearsonových koeficientů:

$$r_{xy\cdot z} = \frac{r_{xy} - r_{xz}\, r_{yz}}{\sqrt{\left(1 - r_{xz}^2\right)\left(1 - r_{yz}^2\right)}}.$$

Test $H_0\colon \rho_{xy\cdot z} = 0$ používá statistiku ze sekce 5.2 s počtem stupňů
volnosti $n - 3$ (jeden se spotřebuje na proměnnou $z$). Fáze 4 počítá parciální
korelaci délky a hloubky zobáku při pevné hmotnosti: záporná korelace ze spojených dat
zmizí. Parciální korelace odstraní jen *lineární* vliv uvedené proměnné; vliv
proměnných, které v datech nejsou, neodstraní.

### 5.8 Regrese k průměru

Naměřená hodnota je skutečná hodnota plus chyba měření. Simulace ve fázi 6 vytvoří
skutečné hodnoty $T \sim N(\mu;\ \sigma_T^2)$ a dvě měření $X_1 = T + e_1$,
$X_2 = T + e_2$ s nezávislými chybami $e \sim N(0;\ \sigma_e^2)$. Korelace obou měření
je

$$\rho = \frac{\sigma_T^2}{\sigma_T^2 + \sigma_e^2},$$

a očekávaná hodnota druhého měření osoby s prvním měřením $x_1$ je
$\mu + \rho\,(x_1 - \mu)$: blíž střední hodnotě, pokud $\rho < 1$. Osoby vybrané podle
výjimečně dobrého prvního výsledku měly v průměru i kladnou chybu, která se ve druhém
měření neopakuje. Proto se nejlepší v průměru zhorší a nejhorší zlepší, i když se nic
nezměnilo. Při $\sigma_T = 20$ a $\sigma_e = 10$ je $\rho = 0{,}8$.

> **Regrese k průměru napodobuje účinek.** Kdo vybere nejhorší studenty a po
> doučování je změří znovu, uvidí zlepšení i bez účinku doučování. Účinek zásahu se proto
> posuzuje proti kontrolní skupině vybrané stejně.

### 5.9 Korelace a příčinná souvislost

Korelace neprokazuje, že jedna proměnná ovlivňuje druhou. Souvislost může způsobit
společná příčina (třetí proměnná, sekce 5.6 a 5.7), opačný směr působení, výběr
pozorování nebo náhoda. Příčinnou souvislost lze ověřit plánovaným pokusem
s náhodným přiřazením zásahu.

| Data a otázka | Koeficient | Předpoklady a jejich ověření |
|---|---|---|
| dvě spojité proměnné, lineární vztah | Pearsonův $r$, t-test, interval přes Fisherovu z | nezávislé dvojice, dvourozměrná normalita (bodový graf, normalita obou proměnných), bez vlivných bodů |
| monotónní vztah, odlehlé hodnoty, pořadová data | Spearmanův $r_S$ | nezávislé dvojice; test je pro malé $n$ aproximace |
| totéž, výklad přes souhlasné dvojice | Kendallovo τ | nezávislé dvojice |
| vztah při pevné třetí proměnné | parciální $r_{xy\cdot z}$ | jako Pearsonův koeficient, lineární vliv $z$ |

Výsledek se uvádí s koeficientem, intervalem spolehlivosti, p-hodnotou a bodovým
grafem. Nezamítnutí $H_0$ se formuluje „$H_0$ nezamítáme“, nikdy „proměnné spolu
nesouvisejí“.

## Měření

Ke cvičení patří dvojice měření téže osoby: skok z místa a čas sprintu na 30 m. Měří se
na praktické výuce v týdnu před cvičením a naměřené hodnoty přinesete zapsané v šabloně
CSV. Pokud data nepřinesete, na začátku cvičení proběhne náhradní měření: dobrovolně
výška a rozpětí paží. Sprint ve třídě změřit nelze, proto má náhradní měření jiné
veličiny a vlastní šablonu. Obecné zásady (souhlas měřené osoby, anonymizace, kvalita
a zápis dat) uvádí stránka webu předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Naměřená data se
nenahrávají do repozitáře ani jinam.

### Skok z místa a čas sprintu na 30 m (Pearsonův a Spearmanův koeficient)

**Otázka a hypotézy (předem).** Otázka zní: *Mají osoby s delším skokem z místa kratší
čas sprintu na 30 m?* Oba výkony závisejí na odrazové síle, očekává se proto záporná
korelace: $H_0\colon \rho = 0$, $H_1\colon \rho < 0$ (`less`). Otázka „Souvisí skok se
sprintem?“ by vedla k oboustranné alternativě. Směr se zapíše před měřením a nevolí se
podle naměřených dat.

**Měření na praxi.** Celá skupina (zpravidla 10–30 osob, každá osoba jednou)
v tělocvičně nebo na venkovní dráze; každá osoba skočí i běží.

- Pomůcky: pásmo nebo svinovací metr (alespoň 3 m pro skok, 30 m pro dráhu), vyznačená
  čára odrazu, startovní a cílová čára, stopky (telefon) s rozlišením 0,01 s.
- **Skok z místa:** odraz snožmo od čáry se švihem paží, dopad na obě nohy; měří se
  kolmo od čáry odrazu k zadní hraně nejbližší paty s rozlišením 1 cm. Dva platné pokusy,
  zapisuje se lepší.
- **Sprint na 30 m:** polovysoký start za startovní čarou, běh naplno až za cílovou čáru.
  Měřič stojí v úrovni cílové čáry, spouští stopky na povel nebo první pohyb a zastavuje
  při průchodu trupu cílovou čarou. Dva pokusy s odpočinkem, zapisuje se lepší (kratší)
  čas.
- Před výkony se skupina rozcvičí; skáče a běží se jen na suchém, neklouzavém povrchu.
- K datům si poznamenejte podmínky: povrch, obuv, vítr, způsob startu a měřidlo.

**Náhradní měření na hodině (10 minut).** Výška a rozpětí paží (podsekce níže); sprint
na 30 m ve třídě změřit nelze.

**Jednotky a očekávaný rozsah.** Skok v centimetrech (celá čísla), hodnotu pod 100 cm
nebo nad 300 cm před zápisem ověřte. Čas v sekundách se dvěma desetinnými místy
(desetinná tečka v CSV), hodnotu pod 3,5 s nebo nad 8 s ověřte (záměna pokusů, chybné
spuštění stopek).

**Zdroje chyb.** Ruční stopky: reakční doba měřiče při spuštění i zastavení (řádově
desetiny sekundy, výrazně víc než rozlišení 0,01 s), různí měřiči u různých osob,
nestejný start. U skoku odečet místa dopadu a přešlap čáry. Únava: pořadí skoku a
sprintu je pro všechny stejné. Skupina s různou úrovní trénovanosti může korelaci
zesílit (třetí proměnná).

**Alternativní způsoby měření.** Fotobuňky nebo videozáznam cílové čáry s počítáním
snímků (při 30 snímcích za sekundu rozlišení přibližně 0,03 s); start na zvukový signál
viditelný i pro měřiče v cíli. Místo dopadu skoku lze označit křídou a změřit až po
skoku.

**Zápis:** `data/measurement_sprint_template.csv`, jeden řádek na osobu:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `jump_cm` | lepší ze dvou skoků z místa | cm |
| `sprint_s` | lepší ze dvou časů sprintu na 30 m | s |

### Výška a rozpětí paží (náhradní měření, dobrovolně)

Tělesné míry měří jen dobrovolníci, kteří souhlasí; nikdo nemusí své hodnoty uvádět
nahlas a data zůstávají anonymní.

**Otázka a hypotézy (předem).** *Mají vyšší osoby větší rozpětí paží?*
$H_0\colon \rho = 0$, $H_1\colon \rho > 0$ (`greater`).

**Náhradní měření na hodině (10 minut).** Přibližně 10 dobrovolníků, svinovací metr
(2 m), lepicí páska na zeď, pravítko jako vodorovná značka.

- Výška: dobrovolník stojí bez obuvi zády ke zdi, měřič položí pravítko vodorovně na
  temeno a označí výšku na pásce; měří se s rozlišením 1 cm.
- Rozpětí paží: dobrovolník stojí čelem ke zdi s rozpaženýma rukama ve výšce ramen;
  měří se vzdálenost konců prostředníčků s rozlišením 1 cm.

**Jednotky a očekávaný rozsah.** Centimetry, celá čísla. Výšku nebo rozpětí pod
140 cm nebo nad 210 cm a rozdíl rozpětí a výšky větší než 15 cm před zápisem ověřte.

**Zdroje chyb.** Držení těla, nevodorovné pravítko, nenapnuté paže, odečet pásky,
obuv. Shodné hodnoty (zaokrouhlení na 1 cm) jsou běžné; Spearmanův koeficient je řeší
průměrným pořadím.

**Alternativní způsoby měření.** Výškoměr (stadiometr) s rozlišením 0,1 cm; rozpětí
paží na zemi vleže podél pásma.

**Zápis:** `data/measurement_span_template.csv`, jeden řádek na osobu:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `height_cm` | výška bez obuvi | cm |
| `arm_span_cm` | rozpětí paží (konce prostředníčků) | cm |

### Zápis do Pythonu

Zkopírujte šablonu do adresáře `data\own\` pod názvem `measurement_sprint.csv`
(výška a rozpětí: `measurement_span.csv`) a doplňte hodnoty:

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_sprint_template.csv data\own\measurement_sprint.csv
Copy-Item data\measurement_span_template.csv data\own\measurement_span.csv
```

V `config.yaml` nastavte `data.source: board` a druh měření `data.measurement: sprint`,
nebo `span`; směr alternativy je v `correlation_test.board.sprint`, resp.
`correlation_test.board.span`. Dokud vlastní soubor neexistuje, fáze 2 použije
syntetickou ukázku s upozorněním. Výsledek pipeline porovnejte s výpočtem na cvičení.
Adresář `data\own\` je v `.gitignore`.

Kontrola zpracování: bez vlastních souborů vypíše fáze 2 pro ukázku skoku a sprintu
$r = -0{,}8379$ a $p = 4{,}816 \cdot 10^{-5}$ a s `data.measurement: span` pro ukázku
výšky a rozpětí paží $r = 0{,}9284$ a $p = 5{,}266 \cdot 10^{-5}$.

## Data

**Palmer Penguins** (`palmerpenguins.load_penguins()`, balík `palmerpenguins` 0.1.6, data
jsou jeho součástí): 344 tučňáků tří druhů (Adelie, Chinstrap, Gentoo) ze tří ostrovů
souostroví Palmer v Antarktidě, roky 2007–2009. Pro každého tučňáka délka a hloubka zobáku
(mm), délka ploutve (mm), hmotnost (g) a pohlaví. Cvičení počítá korelaci délky
(`bill_length_mm`) a hloubky zobáku (`bill_depth_mm`), korelaci v jednotlivých druzích
a parciální korelaci při pevné hmotnosti (`body_mass_g`); tučňáci bez některé z těchto
hodnot se vynechají a pipeline jejich počet vypíše.

- **Citace:** Horst, A. M., Hill, A. P., Gorman, K. B. (2020): palmerpenguins: Palmer
  Archipelago (Antarctica) penguin data. R package version 0.1.0.
  doi:10.5281/zenodo.3960218. Data: Gorman, K. B., Williams, T. D., Fraser, W. R.
  (2014): Ecological sexual dimorphism and environmental variability within a community
  of Antarctic penguins (genus *Pygoscelis*). *PLoS ONE* 9(3): e90081,
  https://doi.org/10.1371/journal.pone.0090081.
- **Licence:** data jsou k dispozici pod licencí CC0 v souladu s pravidly Palmer Station
  LTER; balík `palmerpenguins` má licenci MIT.

**Otázka a směr alternativy.** Výchozí otázka zní: *Souvisí délka zobáku tučňáka s jeho
hloubkou?* Otázka nepředjímá směr, proto $H_0\colon \rho = 0$, $H_1\colon \rho \ne 0$
(`two-sided`). Stejná alternativa platí pro korelace v druzích (fáze 3) a pro
parciální korelaci (fáze 4).

**Anscombeho kvarteto** (hodnoty přímo v souboru `dataio/loader.py`): Anscombe, F. J.
(1973). Graphs in statistical analysis. *The American Statistician*, 27(1), 17–21.
https://doi.org/10.1080/00031305.1973.10478966. Hodnoty jsou převzaté z přepisu dat
v jazyce R (datová sada `anscombe`); s původním článkem nebyly porovnány a licence nebyla
ověřena [neověřeno].

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_sprint_example.csv` | 15 syntetických osob, skok z místa (cm) a čas sprintu na 30 m (s) | `data/make_example.py`, seed 20270112, skok N(205; 25²), čas 4,95 s − 0,0075 s/cm · (skok − 205 cm) plus N(0; 0,15²), zaokrouhlení na 1 cm a 0,01 s |
| `data/measurement_span_example.csv` | 10 syntetických osob, výška a rozpětí paží (cm) | `data/make_example.py`, seed 20270112, výška N(174; 9²), rozpětí výška plus N(1; 4²), zaokrouhlení na 1 cm |
| `data/own/` | vlastní měření | není v repozitáři |

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `seed` | seed generátoru `numpy.random.default_rng` pro simulaci regrese k průměru |
| `paths` | vlastní a ukázkové soubory obou měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | zdroj dat korelační analýzy (`source`: `public`, `board`), data Palmer Penguins (`species`: `Adelie`, `Chinstrap`, `Gentoo`, `all`; proměnné `x_variable`, `y_variable` a `control_variable` pro parciální korelaci) a druh měření (`measurement`: `sprint`, `span`) |
| `correlation_test` | `alpha` a směr alternativy pro veřejná data (`public`) a pro každé měření (`board`) |
| `regression_to_mean` | počet osob $n$, $\mu$, $\sigma_T$, $\sigma_e$ a podíl vybraných nejlepších a nejhorších osob |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 7; povolená odchylka simulace v násobcích Monte Carlo chyby |
| `plotting` | rozlišení a velikost grafů |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig     (vlastnost hypothesis: public, nebo board.sprint / board.span)
├── seed: int
├── paths: PathsConfig
├── data: DataConfig
├── correlation_test: CorrelationTestConfig
│   ├── public: CorrelationHypothesis
│   └── board: BoardHypotheses
│       ├── sprint: CorrelationHypothesis
│       └── span: CorrelationHypothesis
├── regression_to_mean: RegressionToMeanConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.correlation_test.alpha`), ne přes slovníkové
klíče (`cfg["correlation_test"]["alpha"]`): editor odhalí překlep v názvu atributu ihned,
chybějící klíč slovníku by se projevil až za běhu. Neznámý nebo chybějící klíč, hodnota
nesprávného typu a nepřípustná hodnota ukončí pipeline hláškou `[CHYBA KONFIGURACE] …` se
jménem klíče.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte svůj soubor `spst_lib\describe.py` ze cvičení 2 přes stub
   `spst_lib\describe.py` (cvičení volá `mean` a `var`).
2. **Soubor `spst_lib\tables.py` nepřepisujte.** Otevřete svůj `tables.py` ze cvičení 5
   (nebo 4), zkopírujte z něj jen celé funkce `critical_value` a `p_value` a nahraďte
   jimi stejně pojmenované stuby v `spst_lib\tables.py` tohoto cvičení. Ostatní funkce
   (`distribution`, `quantile`) jsou předvyplněné.
3. **Soubor `spst_lib\nonparametric.py` nepřepisujte.** Otevřete svůj `nonparametric.py`
   ze cvičení 7, zkopírujte z něj jen celou funkci `rankdata` (pořadí s průměrným
   pořadím shod) a nahraďte jí stejně pojmenovaný stub. Ostatní funkce modulu cvičení 9
   nevolá.
4. Spusťte `python -m pytest -v -k "Describe or Tables or Nonparametric"`: testy
   převzatých funkcí mají skončit `XPASS`.

Bez zkopírovaných modulů pipeline proběhne až do konce, ale fáze, které převzaté funkce
volají, se přeskočí; fáze 7 vypíše převzaté funkce jako „není hotová“.

### Blok 1: Pearsonův koeficient a test v `spst_lib/correlation.py`

**Úkol 1 – funkce `correlation_test`.** Statistika $t$ a stupně volnosti podle sekce 5.2,
p-hodnota funkcí `tables.p_value` s rozdělením `"t"`. Vraťte
`HypothesisResult(statistic, df, pvalue)`. Případ $\lvert r \rvert = 1$ je předvyplněný.

**Úkol 2 – funkce `pearsonr`.** Koeficient $r$ podle sekce 5.1 (průměry a rozptyly
funkcemi `describe.mean` a `describe.var`), p-hodnota funkcí `correlation_test`. Vraťte
`CorrelationResult(statistic, pvalue)`.

Po doplnění bloku 1 vypíše fáze 2 koeficient, test a kritický obor, fáze 3 korelace
v druzích a fáze 5 souhrn Anscombeho kvarteta. Místo intervalu a Spearmanova
koeficientu vypíše fáze 2 hlášky úkolů 3 a 4.

### Blok 2: Spearmanův koeficient

**Úkol 3 – funkce `spearmanr`.** Spearmanův koeficient podle sekce 5.3 jako `pearsonr`
použitý na pořadí obou proměnných; pořadí s průměrným pořadím shod počítá převzatá
funkce `nonparametric.rankdata` (*Předpoklad*).

### Blok 3: interval spolehlivosti

**Úkol 4 – funkce `fisher_ci`.** Interval přes Fisherovu z podle sekce 5.4; kvantil
normovaného normálního rozdělení funkcí `tables.quantile("norm", q)`, transformace
funkcemi `math.atanh` a `math.tanh`. Jednostranný interval má mez −1, nebo 1 (ne
nekonečno).

### Blok 4: `src/analysis.py`

**Úkol 5 – funkce `partial_correlation`.** Vzorec ze sekce 5.7. Fáze 4 z něj spočítá
parciální korelaci délky a hloubky zobáku při pevné hmotnosti a její test.

### Blok 5: `src/influence.py`

**Úkol 6 – funkce `leave_one_out`.** Koeficient bez každého bodu podle sekce 5.5 a
docstringu; funkci `pearsonr` předá vstupní skript (vaše
`spst_lib.correlation.pearsonr`). Konstantní zbytek dat ohlásí `pearsonr` výjimkou
`ValueError`; zapište pak `math.nan`. Fáze 5 vypíše nejvlivnější bod každé sady.

### Blok 6: `src/regression_to_mean.py`

**Úkol 7 – funkce `simulate_retest`.** Skutečné hodnoty a dvě měření podle sekce 5.8
v pořadí z docstringu (pořadí volání generátoru určuje výsledek). Fáze 6 vypíše průměry
nejlepších a nejhorších osob v obou měřeních a uloží graf `graphs/regression_to_mean.png`.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.source: board` | ukázka skoku a sprintu ($n = 15$, `less`): $r = -0{,}8379$, $t = -5{,}535$, kritický obor $t \le -1{,}771$ ($r \le -0{,}441$), 95% interval $(-1;\ -0{,}6287)$; Spearmanův $r_S = -0{,}8847$ |
| `data.source: board`, `data.measurement: span` | ukázka výšky a rozpětí ($n = 10$, `greater`): $r = 0{,}9284$, $t = 7{,}068$, interval $(0{,}7719;\ 1)$; Spearmanův $r_S = 0{,}8476$ |
| `data.species: Gentoo` | jen jeden druh: $r = 0{,}6434$ místo $-0{,}2351$; parciální korelace při pevné hmotnosti $0{,}3141$ ($p = 0{,}0004265$) |
| `data.control_variable: flipper_length_mm` | parciální korelace při pevné délce ploutve $0{,}2417$ ($p = 6{,}375 \cdot 10^{-6}$): délka ploutve odstraní zápornou korelaci také |
| `data.x_variable: flipper_length_mm`, `data.y_variable: body_mass_g`, `data.control_variable: bill_length_mm` | délka ploutve a hmotnost: $r = 0{,}8712$ ve všech datech, v druzích 0,4682 až 0,7027; Simpsonův paradox nenastává |
| `correlation_test.public.alternative: less` | p-hodnota fáze 2 je poloviční ($p = 5{,}598 \cdot 10^{-6}$), interval $(-1;\ -0{,}1491)$; v druzích je $r > 0$, proto $p = 1{,}000$ a $H_0$ se nezamítá |
| `regression_to_mean.sd_error: 20.0` | $\rho = 0{,}5$: nejlepší 10 % mají v 1. měření průměr 252,9, ve 2. měření 225,8 (silnější regrese) |
| `regression_to_mean.sd_error: 2.0` | $\rho = 0{,}9901$: nejlepší 238,6 a 237,7, regrese téměř zmizí |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–6 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `kendall_tau`.** Kendallovo $\tau_b$ ze všech dvojic bodů:

$$
\tau_b = \frac{\sum_{i \lt j} \operatorname{sgn}(x_i - x_j)\operatorname{sgn}(y_i - y_j)}
{\sqrt{\sum_{i \lt j} \operatorname{sgn}(x_i - x_j)^2 \cdot \sum_{i \lt j} \operatorname{sgn}(y_i - y_j)^2}}.
$$

Kontrola: pro ukázku skoku a sprintu je $\tau_b = -0{,}7273$ (jako `scipy.stats.kendalltau`).

**Úkol R2 – funkce `fisher_z_test`.** Test $H_0\colon \rho = \rho_0$ pro $\rho_0 \ne 0$
přes Fisherovu z:

$$z = \left(\operatorname{artanh} r - \operatorname{artanh} \rho_0\right)\sqrt{n - 3},$$

při platné nulové hypotéze přibližně $N(0;\ 1)$. Kontrola: ukázka výšky a rozpětí paží,
$H_0\colon \rho = 0{,}5$ proti $\rho > 0{,}5$: $z = 2{,}904$, $p = 0{,}001844$.

**Úkol R3 – funkce `spearman_formula`.** Spearmanův koeficient vzorcem
$1 - 6\sum d_i^2/(n(n^2-1))$ ze sekce 5.3. Bez shod dává přesně `spearmanr`. Kontrola:
pro ukázku výšky a rozpětí paží (shody ve výšce) je $\sum d_i^2 = 25$ a vzorec dává
0,8485 místo 0,8476.

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, přepnutí zdroje a měření, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablony a ukázková data obou měření, náhrada vlastních dat ukázkou, data Palmer Penguins, Anscombeho kvarteto |
| `TestCore` | kontroly vstupů a přepravky v `spst_lib/core.py` |
| `TestDescribe`, `TestTables`, `TestNonparametric` | moduly ze cvičení 2, 4, 5 a 7 (předpoklad) |
| `TestCorrelation` | koeficienty, test korelace a interval (úkoly 1–4) |
| `TestAnalysis` | parciální korelace (úkol 5), kritická hodnota $r$ |
| `TestInfluence` | koeficient bez jednoho bodu (úkol 6) |
| `TestRegressionToMean` | simulace dvou měření (úkol 7) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 7): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: oba zdroje a obě měření, hodnoty z konfigurace, přeskočení přesně závislých fází při nedokončené funkci, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`).
`FAILED` znamená chybný výsledek. `ERROR` znamená, že se test nespustil, protože se
nenačetl modul (např. syntaktická chyba v souboru knihovny; `python cviceni_09.py` ji
vypíše jako `[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hodnotami
v `test_data/reference_cv09.npz`: koeficienty, pořadí, intervaly, kritické hodnoty
a p-hodnoty pocházejí ze `scipy.stats` (relativní tolerance $10^{-12}$), test korelace je
spočítaný jinou cestou ze sklonu regresní přímky a parciální korelace z reziduí
(tolerance $10^{-10}$). Simulace se posuzuje v násobcích Monte Carlo chyby. Spusťte také
`python cviceni_09.py` a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani
`[CHYBA …]`.

Očekávané výsledky výchozí konfigurace, délka a hloubka zobáku všech tučňáků
($n = 342$; 4 platné číslice, kritické hodnoty na 3 desetinná místa):

| Veličina | Hodnota |
|---|---|
| Pearsonův koeficient | $r = -0{,}2351$ |
| test $H_0\colon \rho = 0$ | $t = -4{,}459$, df = 340, $p = 1{,}120 \cdot 10^{-5}$ |
| kritický obor | $\lvert t \rvert \ge 1{,}967$, tj. $\lvert r \rvert \ge 0{,}106$ |
| 95% interval pro $\rho$ | $(-0{,}3328;\ -0{,}1323)$ |
| Spearmanův koeficient | $r_S = -0{,}2217$, $p = 3{,}512 \cdot 10^{-5}$ |
| Kendallovo $\tau_b$ | $-0{,}1229$, $p = 0{,}0007864$ |
| Shapirův–Wilkův test, p | $1{,}120 \cdot 10^{-5}$ (délka), $4{,}419 \cdot 10^{-6}$ (hloubka) |

| Druh | $n$ | $r$ | p-hodnota |
|---|---|---|---|
| všechna data | 342 | −0,2351 | $1{,}120 \cdot 10^{-5}$ |
| Adelie | 151 | 0,3915 | $6{,}674 \cdot 10^{-7}$ |
| Chinstrap | 68 | 0,6535 | $1{,}526 \cdot 10^{-9}$ |
| Gentoo | 123 | 0,6434 | $1{,}016 \cdot 10^{-15}$ |

Korelace ve všech datech je slabá a záporná, v každém druhu středně silná a kladná
(Simpsonův paradox). Parciální korelace při pevné hmotnosti je
$r_{xy\cdot z} = 0{,}06463$ ($r_{xz} = 0{,}5951$, $r_{yz} = -0{,}4719$), $t = 1{,}192$,
df = 339, $p = 0{,}2340$: $H_0$ nezamítáme. Normalita obou proměnných se zamítá, protože
data jsou směsí tří druhů; Spearmanův koeficient vede k témuž závěru jako Pearsonův.

Anscombeho kvarteto: ve všech sadách $\bar x = 9$, $s_x^2 = 11$, $\bar y$ je 7,501 (sady 1,
2 a 4) a 7,500 (sada 3), $r$ je 0,8164; 0,8162; 0,8163 a 0,8165. Nejvlivnější bod sady 3
je bod 3 $(13;\ 12{,}74)$, bez něj $r = 1{,}000$; v sadě 4 bod 8 $(19;\ 12{,}5)$, bez kterého
$r$ nelze spočítat.

Regrese k průměru (1000 osob, $\mu = 200$, $\sigma_T = 20$, $\sigma_e = 10$, seed
20270112): korelace měření v simulaci $r = 0{,}7957$ (teoreticky 0,8); nejlepších
100 osob má v 1. měření průměr 242,8 a ve 2. měření 233,9 (očekáváno 234,2), nejhorších
100 osob 162,1 a 171,9 (očekáváno 169,7).

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 9: Korelace](../../examples/ex09_correlation.md) (Pearsonův koeficient ze součtů,
test korelace, Spearmanův koeficient se shodami, interval přes Fisherovu z, vlivný bod,
parciální korelace, regrese k průměru).

## Zdroje

- Horst, A. M., Hill, A. P., Gorman, K. B. (2020): palmerpenguins: Palmer Archipelago
  (Antarctica) penguin data. R package version 0.1.0. doi:10.5281/zenodo.3960218.
- Gorman, K. B., Williams, T. D., Fraser, W. R. (2014): Ecological sexual dimorphism and
  environmental variability within a community of Antarctic penguins (genus
  *Pygoscelis*). *PLoS ONE* 9(3): e90081, https://doi.org/10.1371/journal.pone.0090081.
- Anscombe, F. J. (1973). Graphs in statistical analysis. *The American Statistician*,
  27(1), 17–21. https://doi.org/10.1080/00031305.1973.10478966
- Metodika měření: materiály předmětu SPST.
