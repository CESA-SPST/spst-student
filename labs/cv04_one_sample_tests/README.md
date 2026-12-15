# Cvičení 4: Testování hypotéz, jednovýběrové testy

Cvičení navazuje na interval spolehlivosti ze cvičení 3. Zavádí test hypotézy: nulovou
a alternativní hypotézu, směr alternativy, kritický obor a p-hodnotu. Jednovýběrový
t-test o střední hodnotě se počítá třemi cestami (kritický obor, interval spolehlivosti,
p-hodnota), které vedou k témuž rozhodnutí. Dále se počítá χ² test rozptylu a simulací se
zkoumá rozdělení p-hodnot při platné nulové hypotéze. Data jsou vlastní měření (skok
z místa, hod na terč) a veřejná data Diabetes (průměrné BMI pacientů proti hranici
nadváhy 25 kg/m²). Do knihovny `spst-lib` přibývají moduly `tables` a `onesample`.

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

1. **Hypotézy a směr alternativy.** Formulovat $H_0$ a $H_1$ a zvolit směr alternativy
   podle otázky dříve, než se spočítá jakékoli číslo z dat.
2. **Kritický obor a p-hodnota.** Spočítat kritické hodnoty a p-hodnotu pro oboustrannou,
   levostrannou i pravostrannou alternativu a sestavit vlastní tabulku kritických hodnot.
3. **Tři cesty k rozhodnutí.** Ověřit, že kritický obor, interval spolehlivosti
   a p-hodnota vedou pro tentýž test ke stejnému rozhodnutí.
4. **Jednovýběrový t-test a χ² test rozptylu.** Implementovat oba testy ze vzorců, uvést
   jejich předpoklady a výsledek doplnit odhadem, intervalem spolehlivosti a mírou účinku.
5. **Rozdělení p-hodnot při platné $H_0$.** Simulací ověřit, že podíl zamítnutí odpovídá
   hladině $\alpha$, a posoudit odchylku pomocí Monte Carlo chyby.

## Struktura cvičení

```
cv04_one_sample_tests/
├── cviceni_04.py              vstupní skript = jízdní řád (fáze 1–6 a main)
├── config.yaml                veškeré nastavení (data, α, seed, prahy, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── analysis.py            postup testu: statistika, obor, interval, účinek
│   ├── three_ways.py          rozhodnutí třemi cestami (úkol)
│   ├── pvalue_simulation.py   p-hodnoty při platné H0 (úkol)
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr a rozptyl (ze cvičení 2)
│   ├── intervals.py           intervaly spolehlivosti (ze cvičení 3)
│   ├── tables.py              kritické hodnoty a p-hodnota (nový modul, úkoly)
│   └── onesample.py           t-test a χ² test rozptylu (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              data Diabetes a vlastní měření
│   └── plotting.py            grafy kritického oboru a p-hodnot
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravky výsledků mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 6)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_jump_template.csv    skok z místa: šablona
│   ├── measurement_jump_example.csv     skok z místa: syntetická ukázka
│   ├── measurement_throw_template.csv   hod na terč: šablona
│   ├── measurement_throw_example.csv    hod na terč: syntetická ukázka
│   ├── make_example.py                  skript, který ukázky vyrobil
│   └── own/                             vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_04.py
└── test_data/
    └── reference_cv04.npz     referenční hodnoty pro testy a fázi 6
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py` | `mean`, `var` | zkopírovat ze cvičení 2 |
| `spst_lib/intervals.py` | `mean_ci`, `var_ci` | zkopírovat ze cvičení 3 |
| `spst_lib/tables.py` | `critical_value`, `p_value`; předvyplněné `critical_table`, `format_critical_table` | ano (blok 1) |
| `spst_lib/onesample.py` | `ttest_1samp`, `chi2_var_test` | ano (blok 2) |
| `src/three_ways.py` | `decide` | ano (blok 3) |
| `src/pvalue_simulation.py` | `simulate_pvalues` | ano (blok 4) |
| `src/extensions.py` | `norm_cdf`, `bisect_quantile`, `simulate_t_statistics` | nepovinné (rozšiřující úkoly) |
| `src/analysis.py`, `spst_lib/core.py` | postup testu, přepravky výsledků | ne |
| `dataio/`, `utils/`, `cviceni_04.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_04.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_04.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_04.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_04.py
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
šablonami a knihovnou spst-lib*. Toto cvičení volá dva moduly z předchozích cvičení
a přidává dva nové:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `describe.py` | cvičení 2 | `mean(x)`<br>`var(x, ddof=1)` |
| `intervals.py` | cvičení 3 | `mean_ci(x, confidence_level, alternative)`<br>`var_ci(x, confidence_level, alternative)` |
| `tables.py` | nový | `critical_value(dist, alpha, alternative, df)`<br>`p_value(dist, statistic, alternative, df)` |
| `onesample.py` | nový | `ttest_1samp(x, popmean, alternative)`<br>`chi2_var_test(x, popvar, alternative)` |

Moduly `describe.py` a `intervals.py` jsou v šabloně jako stuby stejného tvaru; zkopírujte
do nich své soubory z předchozích cvičení (*Pokyny k vypracování*, *Předpoklad*). Funkce
testů vracejí výsledek jako neměnnou dataclass `HypothesisResult` s atributy `statistic`, `df`
a `pvalue` (stejná jména jako `scipy.stats.ttest_1samp`), interval jako
`ConfidenceInterval` (`low`, `high`) a kritický obor jako `CriticalRegion` (`low`,
`high`); všechny tři jsou v `spst_lib/core.py`.

Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scipy` není. Fáze 6
(*Kontrola knihovny*) spustí každou funkci knihovny na pevných vstupech uložených
v `test_data/reference_cv04.npz` a porovná výsledek s hotovou funkcí `scipy.stats`, kde
ji `scipy` má (`mean`, `var`, `mean_ci`, `ttest_1samp`), jinak s uloženými čísly
(`var_ci`, `critical_value`, `p_value`, `chi2_var_test`). U každé funkce vypíše shodu,
rozdíl nad tolerancí, nebo „není hotová“ s textem úkolu, který chybí (volá-li funkce jinou
nedokončenou funkci, je to úkol té volané). Ve `spst_lib` se ze `scipy.stats` používají jen
distribuční funkce a kvantily rozdělení (`cdf`, `sf`, `ppf`), nikoli hotové testy.

## Teoretický základ

### 5.1 Hypotézy a směr alternativy

Test hypotézy rozhoduje mezi nulovou hypotézou $H_0$ a alternativou $H_1$ o parametru
rozdělení, např. o střední hodnotě $\mu$:

| Alternativa | $H_0$ | $H_1$ | Otázka | `alternative` |
|---|---|---|---|---|
| oboustranná | $\mu = \mu_0$ | $\mu \ne \mu_0$ | liší se střední hodnota od $\mu_0$? | `two-sided` |
| levostranná | $\mu = \mu_0$ | $\mu < \mu_0$ | je střední hodnota menší než $\mu_0$? | `less` |
| pravostranná | $\mu = \mu_0$ | $\mu > \mu_0$ | je střední hodnota větší než $\mu_0$? | `greater` |

> **Směr alternativy se volí podle otázky před pohledem na data.** Volba strany podle
> toho, kam ukazuje výběrový průměr, zdvojnásobuje skutečnou pravděpodobnost chyby
> I. druhu. Otázka „změnil se výkon?“ vede na oboustrannou alternativu, otázka „zhoršil se
> výkon?“ na jednostrannou.

Hladina významnosti $\alpha$ je pravděpodobnost chyby I. druhu: zamítnutí $H_0$, která
platí. Volí se předem (zde $\alpha = 0{,}05$).

### 5.2 Testová statistika a její rozdělení při platné nulové hypotéze

Testová statistika $T$ je funkce výběru, jejíž rozdělení je při platné $H_0$ známé. Hodnoty
$T$, které jsou při $H_0$ málo pravděpodobné a svědčí ve prospěch $H_1$, tvoří kritický
obor. V tomto cvičení má statistika při $H_0$ Studentovo rozdělení $t(n-1)$ (t-test),
nebo rozdělení $\chi^2(n-1)$ (test rozptylu).

### 5.3 Kritický obor a tabulka kritických hodnot

Kritický obor na hladině $\alpha$ je určen kvantily rozdělení statistiky při $H_0$.
Kvantil $q_p$ je hodnota, pro kterou $P(T \le q_p) = p$. $H_0$ se zamítá, když
statistika padne do kritického oboru:

| `alternative` | kritický obor | `CriticalRegion(low, high)` |
|---|---|---|
| `two-sided` | $T \le q_{\alpha/2}$ nebo $T \ge q_{1-\alpha/2}$ | $(q_{\alpha/2},\ q_{1-\alpha/2})$ |
| `greater` | $T \ge q_{1-\alpha}$ | $(-\infty,\ q_{1-\alpha})$ |
| `less` | $T \le q_{\alpha}$ | $(q_{\alpha},\ +\infty)$ |

Pro symetrické rozdělení (normální, Studentovo) je $q_{\alpha/2} = -q_{1-\alpha/2}$
a oboustranný obor se zapisuje $\lvert T \rvert \ge q_{1-\alpha/2}$. Rozdělení $\chi^2$
symetrické není a obě meze se počítají zvlášť. Statistické tabulky uvádějí kvantily jen
pro vybrané hladiny a stupně volnosti; funkce `critical_table` ve fázi 2 vytiskne vlastní
tabulku pro hodnoty z `config.yaml` (sekce `tables`). Pojem stupňů volnosti a jejich hlavní
výskyty v kurzu vysvětluje cvičení 1 (sekce 5.3, podsekce *Stupně volnosti*).

### 5.4 p-hodnota

p-hodnota je pravděpodobnost, že statistika při platné $H_0$ vyjde stejně nebo více
v neprospěch $H_0$ než pozorovaná hodnota $t$. S distribuční funkcí $F$ rozdělení
statistiky při $H_0$:

| `alternative` | p-hodnota |
|---|---|
| `less` | $F(t)$ |
| `greater` | $1 - F(t)$ |
| `two-sided` | $\min\{1,\ 2 \min[F(t),\ 1 - F(t)]\}$ |

Pro symetrické rozdělení je oboustranná p-hodnota $2[1 - F(\lvert t \rvert)]$. $H_0$ se
zamítá, když $p \le \alpha$. p-hodnota není pravděpodobnost, že $H_0$ platí; je to
pravděpodobnost dat (nebo extrémnějších) za předpokladu, že $H_0$ platí. Z malé
p-hodnoty neplyne, že je rozdíl velký: velikost rozdílu popisuje odhad, interval
spolehlivosti a míra účinku.

### 5.5 Jednovýběrový t-test

Hypotéza $H_0\colon \mu = \mu_0$ pro výběr $x_1, \dots, x_n$ s výběrovým průměrem
$\bar x$ a výběrovou směrodatnou odchylkou $s$ (dělitel $n - 1$):

$$t = \frac{\bar x - \mu_0}{s / \sqrt{n}}, \qquad \mathrm{df} = n - 1.$$

**Předpoklady:** nezávislá pozorování z normálního rozdělení. Normalitu lze posoudit
graficky (Q-Q graf) a testem (Shapirův–Wilkův test ze cvičení 2, pipeline vypisuje jeho
p-hodnotu); nezamítnutí normality normalitu nedokazuje. Pro větší $n$ je t-test přibližně
platný i bez normality (centrální limitní věta), jde pak o aproximaci; jak dobrou, ukazuje
simulace v sekci 5.8. Nezávislost se testem neověří, vyplývá ze způsobu sběru dat.

**Míra účinku:** $d = (\bar x - \mu_0)/s$, rozdíl v jednotkách směrodatné odchylky
(orientačně 0,2 malý, 0,5 střední, 0,8 velký účinek podle Cohena).

### 5.6 χ² test rozptylu

Hypotéza $H_0\colon \sigma^2 = \sigma_0^2$ s výběrovým rozptylem $s^2$:

$$
\chi^2 = \frac{(n-1)\, s^2}{\sigma_0^2} = \frac{\sum_{i=1}^{n} (x_i - \bar x)^2}{\sigma_0^2},
\qquad \mathrm{df} = n - 1.
$$

**Předpoklady:** nezávislá pozorování z normálního rozdělení. Na porušení normality je test
rozptylu citlivější než t-test: rozdělení statistiky závisí na špičatosti dat i při
velkém $n$, takže centrální limitní věta zde normalitu nenahradí. Výsledek u výrazně
nenormálních dat je jen orientační. **Míra účinku:** poměr $s^2/\sigma_0^2$.

### 5.7 Tři cesty k rozhodnutí

Pro tentýž test, hladinu $\alpha$ a směr alternativy vedou k témuž rozhodnutí tři cesty:

1. **Kritický obor:** $H_0$ zamítáme, když statistika leží v kritickém oboru (sekce 5.3).
2. **Interval spolehlivosti** se spolehlivostí $1 - \alpha$ a stejným směrem jako
   alternativa: $H_0$ zamítáme, když hodnota z $H_0$ neleží uvnitř intervalu. Pro t-test
   je oboustranný interval $\bar x \pm q_{1-\alpha/2}\, s/\sqrt n$, pro `greater`
   $(\bar x - q_{1-\alpha}\, s/\sqrt n;\ \infty)$, pro `less`
   $(-\infty;\ \bar x + q_{1-\alpha}\, s/\sqrt n)$; pro rozptyl
   $\bigl((n-1)s^2/\chi^2_{1-\alpha/2};\ (n-1)s^2/\chi^2_{\alpha/2}\bigr)$, jednostranně
   s kvantily $\chi^2_{1-\alpha}$, resp. $\chi^2_{\alpha}$ (cvičení 3).
3. **p-hodnota:** $H_0$ zamítáme, když $p \le \alpha$.

Tato shoda plyne z konstrukce: hodnota $\mu_0$ leží mimo interval právě tehdy, když
statistika leží v kritickém oboru, a to nastává právě tehdy, když $p \le \alpha$. Na hranici (statistika
rovna kritické hodnotě, $\mu_0$ na mezi intervalu, $p = \alpha$) se $H_0$ zamítá všemi
třemi cestami. Neshoda cest ve výpisu znamená chybu v implementaci.

> Nezamítnutí $H_0$ se formuluje „$H_0$ nezamítáme“, nikdy „$H_0$ platí“: data jsou
> s $H_0$ slučitelná, ale mohou být slučitelná i s mnoha jinými hodnotami parametru
> (všemi hodnotami v intervalu spolehlivosti).

### 5.8 Rozdělení p-hodnot při platné nulové hypotéze

Platí-li $H_0$ a jsou-li splněné předpoklady testu se spojitou statistikou, má p-hodnota
rovnoměrné rozdělení na intervalu $(0;\ 1)$. Proto $P(p \le \alpha) = \alpha$: test
zamítá platnou $H_0$ právě s pravděpodobností $\alpha$. Simulace ve fázi 5 vygeneruje $N$
výběrů z rozdělení se střední hodnotou $\mu_0$ (tedy při platné $H_0$), u každého spočítá
p-hodnotu t-testu a odhadne skutečnou hladinu podílem $\hat p$ replikací s $p \le \alpha$.
Odhad má Monte Carlo chybu

$$\sqrt{\frac{\alpha(1-\alpha)}{N}},$$

pro $\alpha = 0{,}05$ a $N = 10\,000$ přibližně 0,0022. Odchylka $\hat p$ od $\alpha$ se
posuzuje v násobcích této chyby (`diagnostics.mc_tolerance`). Pro zešikmené rozdělení
(`simulation.distribution: exponential`) a malé $n$ se skutečná hladina od $\alpha$ liší:
předpoklad normality je porušený.

### 5.9 Typy testů

Jednovýběrový test porovnává jeden výběr s referenční hodnotou (střední hodnotou,
rozptylem nebo podílem cílové populace), dvouvýběrový test porovnává dva výběry.

| Jeden výběr | Dva výběry |
|---|---|
| test o střední hodnotě při známém rozptylu ($z$-test) | test o rozdílu středních hodnot dvou nezávislých výběrů při shodných rozptylech (dvouvýběrový t-test, cvičení 5) |
| test o střední hodnotě při neznámém rozptylu (jednovýběrový t-test, toto cvičení) | Welchův t-test při rozdílných rozptylech (cvičení 5) |
| test o rozptylu normálního rozdělení (χ² test, toto cvičení) | test o shodě rozptylů dvou nezávislých výběrů (F-test, cvičení 5) |
| párový t-test: jednovýběrový t-test rozdílů párových pozorování (cvičení 5) | Mannův–Whitneyův test (neparametrický, cvičení 7) |
| Wilcoxonův test (neparametrický, cvičení 7) | |

- **Párový a nepárový test:** párový test porovnává závislá pozorování (tentýž pacient
  před a po léčbě) a počítá s rozdíly v párech; nepárový test porovnává dvě nezávislé
  skupiny (kuřáci a nekuřáci).
- **Parametrický a neparametrický test:** parametrický test předpokládá typ rozdělení
  (např. normální) a při splněných předpokladech má vyšší sílu; neparametrický test
  pracuje nejčastěji s pořadím hodnot a předpoklad o typu rozdělení nemá.
- **Jednostranný a oboustranný test:** jednostranná alternativa se ptá „větší než“ nebo
  „menší než“, oboustranná „liší se“ (sekce 5.1).

## Měření

Ke cvičení patří dvě měření: skok z místa pro t-test (sekce 5.5) a hod na terč pro
χ² test rozptylu (sekce 5.6). Obě se měří na praktické výuce v týdnu před cvičením
a naměřené hodnoty přinesete zapsané v šabloně CSV. Pokud data nepřinesete, na začátku
cvičení proběhne náhradní měření téže veličiny ve stejném formátu CSV. Obecné zásady
(souhlas měřené osoby, anonymizace, kvalita a zápis dat) uvádí stránka webu předmětu
*Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Naměřená data se
nenahrávají do repozitáře ani jinam.

### Skok z místa (t-test)

**Otázka a hypotézy (předem).** Před měřením vyučující stanoví referenční hodnotu
$\mu_0$ (v cm) z publikovaných normových tabulek pro skok z místa a zdroj tabulek uvede
na tabuli spolu s $\mu_0$. Podle otázky zvolí směr alternativy. Otázka „Liší se průměrná
délka skoku skupiny od normové hodnoty $\mu_0$?“ vede k oboustranné alternativě, otázka
„Skáče skupina v průměru dál než $\mu_0$?“ k pravostranné; nulová hypotéza je v obou
případech $H_0\colon \mu = \mu_0$. Hodnota $\mu_0$ ani směr se nevolí podle naměřených
dat. Výchozí `mean_test.board.mu0` v `config.yaml` (200 cm) je ukázková hodnota pro
syntetická data, ne norma.

**Měření na praxi.** Skok z místa celé skupiny (zpravidla 10–30 osob) v tělocvičně nebo
na venkovním doskočišti.

- Pomůcky: pásmo nebo svinovací metr (alespoň 3 m), vyznačená čára odrazu.
- Odraz snožmo od čáry, dopad na obě nohy; měří se kolmo od čáry odrazu k zadní hraně
  nejbližší paty, s rozlišením 1 cm. Skok s pádem dozadu nebo s dotykem rukou za patami
  se opakuje.
- Každá osoba přispívá jednou hodnotou (pozorování musí být nezávislá). Předem se určí,
  zda se zapisuje první platný pokus, nebo nejlepší z několika pokusů, podle popisu testu
  ve zdroji normy; pravidlo platí pro všechny.
- K datům si poznamenejte podmínky: povrch (tartan, palubovka, žíněnka), obuv,
  rozcvičení a měřidlo.

**Náhradní měření na hodině (10 minut).** Tentýž skok ve třídě: čára odrazu z lepicí
pásky, svinovací metr, 8 dobrovolníků, každý jeden platný skok, stejná šablona CSV.
Skáče se jen na suchém, neklouzavém povrchu s volným prostorem pro dopad.

**Jednotky a očekávaný rozsah.** Centimetry, celá čísla. Hodnotu pod 100 cm nebo nad
300 cm před zápisem ověřte (záměna cm a m, měření od špičky místo od paty, chyba
v zápisu).

**Zdroje chyb.** Odečet místa dopadu (pata, ne špička), měření šikmo k čáře, přešlap čáry,
obuv a povrch, rozcvičení, únava, nestejná technika.

**Alternativní způsoby měření.** Místo dopadu lze ihned označit křídou nebo páskou
a vzdálenost změřit až po skoku. Pásmo položené podél doskočiště kolmo k čáře odrazu
umožní odečet bez přikládání metru ke každému skoku. Kratší metr se přikládá postupně od
značek po 1 m; každé přiložení přidává chybu.

**Zápis:** `data/measurement_jump_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `jump_cm` | délka skoku | cm |

### Hod na terč (χ² test rozptylu)

**Otázka a hypotézy (předem).** Otázka zní „Je hráč méně přesný, než požaduje
zadání?“. Před měřením se zapíše referenční rozptyl $\sigma_0^2$ (cm²), který zadání
představuje, a hypotézy $H_0\colon \sigma^2 = \sigma_0^2$,
$H_1\colon \sigma^2 > \sigma_0^2$. Hodnotu $\sigma_0^2$ zvolí vyučující podle vzdálenosti
a druhu hodu; výchozí `variance_test.var0` v `config.yaml` je 100 cm², ukázková
hodnota pro syntetická data.

**Měření na praxi.** Jeden dobrovolník hodí 10krát malým míčkem (například tenisovým) na
terč na zemi z pevné vzdálenosti; vzdálenost hodu se zvolí předem a zapíše.

- Pomůcky: terč (kruh nakreslený křídou nebo vyznačený páskou, případně střed vyznačený
  v pískovém doskočišti), pásmo nebo svinovací metr, křída nebo značky.
- Pozorovatel po každém hodu označí místo prvního dopadu míčku (míček odskakuje a kutálí
  se; v písku zůstane stopa) a změří vzdálenost značky od středu terče s rozlišením 1 cm.
- Hází se až na pokyn; v prostoru terče při hodu nikdo nestojí.
- K datům si poznamenejte vzdálenost hodu, druh míčku, povrch a vítr.

**Náhradní měření na hodině (5 minut).** Papírová koule (zmačkaný list A4) na terč
nakreslený na listu A3 nebo křídou na podlaze, jeden dobrovolník, 10 hodů ze
vzdálenosti 3 m; měří se vzdálenost středu dopadu koule od středu terče. Předem se
dohodne, zda se měří místo dopadu, nebo místo zastavení koule. Šipky ani jiné ostré
předměty se nepoužívají.

**Jednotky a očekávaný rozsah.** Centimetry, celá čísla, hodnoty nezáporné. U náhradního
měření ze 3 m jsou vzdálenosti řádově desítky centimetrů; hodnota větší než vzdálenost
hodu je chyba zápisu.

**Zdroje chyb.** Označení místa dopadu (odskok a odvalení míčku), únava a učení během
série (trend v pořadí hodů), vítr, nestejný postoj při hodu. Předpoklad normality
vzdáleností je slabé místo: vzdálenost je nezáporná a její rozdělení bývá zešikmené
(sekce 5.6).

**Alternativní způsoby měření.** Odchylky dopadu ve dvou na sebe kolmých směrech $x$
a $y$ od středu terče změřené dvěma pásmy dají vzdálenost $\sqrt{x^2 + y^2}$.
Soustředné kruhy po 5 cm umožní rychlý zápis, rozlišení je však jen 5 cm; tuto volbu
zapište k datům.

**Zápis:** `data/measurement_throw_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `throw` | pořadí hodu v sérii | — |
| `distance_cm` | vzdálenost dopadu od středu terče | cm |

### Zápis do Pythonu

Zkopírujte šablony do adresáře `data\own\` pod názvy `measurement_jump.csv`
a `measurement_throw.csv` a doplňte hodnoty (jeden řádek na měření):

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_jump_template.csv data\own\measurement_jump.csv
Copy-Item data\measurement_throw_template.csv data\own\measurement_throw.csv
```

V `config.yaml` nastavte `data.source: board`, do `mean_test.board` hodnotu $\mu_0$
a alternativu zapsané před měřením a do `variance_test` hodnotu $\sigma_0^2$. Výsledek
pipeline porovnejte s výpočtem na cvičení. Dokud soubor v `data\own\` neexistuje,
pipeline použije syntetickou ukázku a vypíše upozornění. Adresář `data\own\` je
v `.gitignore`.

Kontrola zpracování: bez vlastních souborů a s výchozími ukázkovými hodnotami
$\mu_0$ a $\sigma_0^2$ vypíše pipeline s `data.source: board` pro ukázku skoku $t = 0{,}4178$ a $p = 0{,}6886$ a pro ukázku hodu
$\chi^2 = 8{,}140$ a $p = 0{,}5201$.

## Data

**Diabetes** (`sklearn.datasets.load_diabetes(scaled=False)`, balík `scikit-learn`
1.9.1, data jsou jeho součástí): 442 pacientů s diabetem, u každého jedno měření věku,
pohlaví, indexu tělesné hmotnosti (BMI, kg/m²), průměrného krevního tlaku, šesti
krevních testů a ukazatele progrese nemoci po roce. Cvičení používá sloupec `bmi`
v původních jednotkách (kg/m²); s `scaled=True` by byl centrovaný a škálovaný.

- **Citace** (v rozsahu, v jakém ji uvádí stránka zdroje dat): Efron, B., Hastie, T.,
  Johnstone, I., Tibshirani, R. (2004): Least Angle Regression. *Annals of Statistics*,
  s. 407–499. Zdroj dat podle popisu v balíku: stránka B. Boose na NCSU
  (`www4.stat.ncsu.edu/~boos/var.select/diabetes.html`).
- **Licence:** primární zdroj licenci neuvádí. Data se v tomto repozitáři nešíří,
  načítají se z nainstalovaného balíku `scikit-learn` a používají se s citací.

**Otázka a směr alternativy.** Otázka zní: *Je průměrné BMI pacientů vyšší než hranice
nadváhy 25 kg/m²?* Hranici 25 kg/m² pro nadváhu u dospělých stanovuje Světová
zdravotnická organizace (viz *Zdroje*). Zajímá nás jen překročení hranice, proto
$H_0\colon \mu = 25$ kg/m², $H_1\colon \mu > 25$ kg/m² (`greater`). Směr je stanovený
z otázky před výpočtem; oboustranná varianta je experiment v *Pokynech k vypracování*.
Závěr se týká střední hodnoty BMI, ne podílu pacientů s nadváhou.

**Nezávislost pozorování (k diskusi).** Test předpokládá nezávislá pozorování. V datech
Diabetes je každý pacient jednou, opakovaná měření téže osoby v nich nejsou. Pacienti
však nejsou náhodným výběrem z populace: jde o pacienty jedné studie a závěr platí pro
populaci, kterou tento soubor reprezentuje. Diskutujte, proč by předpoklad nezávislosti
nebyl splněný například u věku držitelů zlatých olympijských medailí, kde jeden tým
v kolektivním sportu získá několik medailí najednou a sportovec může medaili získat
opakovaně.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_jump_example.csv` | 8 syntetických skoků (cm) | `data/make_example.py`, seed 20261208, výběr z N(205; 20²), zaokrouhlení na 1 cm |
| `data/measurement_throw_example.csv` | 10 syntetických hodů (cm) | `data/make_example.py`, seed 20261208, dopad N(0; 15²) v každé ose, vzdálenost zaokrouhlená na 1 cm |
| `data/own/` | vlastní měření | není v repozitáři |

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `seed` | seed generátoru `numpy.random.default_rng` pro simulaci |
| `paths` | vlastní a ukázkové soubory obou měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | `source: public` (Diabetes, sloupec `variable`), nebo `board` (skok z místa) |
| `mean_test` | `alpha` a pro každý zdroj dat $\mu_0$ (`mu0`) a směr alternativy |
| `variance_test` | `alpha`, $\sigma_0^2$ (`var0`, cm²) a směr alternativy testu rozptylu |
| `tables` | rozdělení, směr alternativy, hladiny a stupně volnosti vlastní tabulky |
| `simulation` | rozdělení (`normal`, `exponential`), $n$, $N$, $\mu_0$, $\sigma$, alternativa, $\alpha$ |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 6; povolená odchylka simulace v násobcích Monte Carlo chyby |
| `plotting` | rozlišení a velikost grafů |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig     (vlastnost hypothesis: mean_test.public, nebo .board)
├── seed: int
├── paths: PathsConfig
├── data: DataConfig
├── mean_test: MeanTestConfig
│   ├── public: MeanHypothesis
│   └── board: MeanHypothesis
├── variance_test: VarianceTestConfig
├── tables: TablesConfig
├── simulation: SimulationConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.mean_test.alpha`), ne přes slovníkové klíče
(`cfg["mean_test"]["alpha"]`): editor odhalí překlep v názvu atributu ihned, chybějící
klíč slovníku by se projevil až za běhu. Neznámý nebo chybějící klíč, hodnota nesprávného
typu a nepřípustná hodnota ukončí pipeline hláškou `[CHYBA KONFIGURACE] …` se jménem
klíče.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte svůj soubor `spst_lib\describe.py` ze cvičení 2 přes stub
   `spst_lib\describe.py` (cvičení volá `mean` a `var`).
2. Zkopírujte svůj soubor `spst_lib\intervals.py` ze cvičení 3 přes stub
   `spst_lib\intervals.py` (cvičení volá `mean_ci` a `var_ci` s parametrem
   `alternative`). Jednostranné meze intervalu jsou v sekci 5.7.
3. Spusťte `python -m pytest -v -k "Describe or Intervals"`: testy převzatých funkcí mají
   skončit `XPASS`.

Bez zkopírovaných modulů pipeline proběhne až do konce, ale fáze 3 a 4 (testy potřebují
průměr, rozptyl a intervaly) se přeskočí; fáze 6 vypíše převzaté funkce jako „není
hotová“.

### Blok 1: `spst_lib/tables.py`

**Úkol 1 – funkce `critical_value`.** Kritický obor podle sekce 5.3.

1. Pro `greater` vraťte `CriticalRegion(-math.inf, q)`, kde $q$ je kvantil $1 - \alpha$
   (funkce `quantile`).
2. Pro `less` vraťte `CriticalRegion(q, math.inf)` s kvantilem $\alpha$.
3. Pro `two-sided` vraťte kvantily $\alpha/2$ a $1 - \alpha/2$.
4. Spusťte `python cviceni_04.py` a porovnejte tabulku fáze 2 se statistickými tabulkami
   (např. $t_{0{,}975}(7) = 2{,}365$).

**Úkol 2 – funkce `p_value`.** p-hodnota podle sekce 5.4 z distribuční funkce `cdf`
a jejího doplňku `sf` rozdělení `distribution(dist, df)`.

### Blok 2: `spst_lib/onesample.py`

**Úkol 3 – funkce `ttest_1samp`.** Statistika a stupně volnosti podle sekce 5.5; průměr
a rozptyl funkcemi `describe.mean` a `describe.var`, p-hodnota funkcí `tables.p_value`
s rozdělením `"t"`. Vraťte `HypothesisResult(statistic, df, pvalue)`.

**Úkol 4 – funkce `chi2_var_test`.** Statistika podle sekce 5.6, p-hodnota funkcí
`tables.p_value` s rozdělením `"chi2"`.

Po doplnění bloku 2 vypíše fáze 3 t-test průměrného BMI a fáze 4 test rozptylu hodu na
terč; rozhodnutí třemi cestami se vypíše po doplnění bloku 3. Fáze 6 musí u všech funkcí
hlásit shodu.

### Blok 3: `src/three_ways.py`

**Úkol 5 – funkce `decide`.** Rozhodnutí kritickým oborem, intervalem spolehlivosti
a p-hodnotou podle sekce 5.7 (včetně pravidel pro hranici). Ve výpisu fází 3 a 4 ověřte,
že se všechny tři cesty shodují.

### Blok 4: `src/pvalue_simulation.py`

**Úkol 6 – funkce `simulate_pvalues`.** Pro každou z `repetitions` replikací vygenerujte
výběr funkcí `draw_sample` (generátor `rng` dostáváte hotový) a uložte p-hodnotu
`ttest(x, mu0, alternative).pvalue`; funkci `ttest` předá vstupní skript (vaše
`spst_lib.onesample.ttest_1samp`). Fáze 5 vypíše podíl zamítnutí
a uloží histogram p-hodnot do `graphs/pvalues_normal.png`; histogram má být přibližně
rovnoměrný.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.source: board` | t-test skoku z místa: $t = 0{,}4178$, $p = 0{,}6886$; shoda s výpočtem na cvičení |
| `mean_test.public.alternative: two-sided` | p-hodnota je dvojnásobná ($1{,}638 \cdot 10^{-10}$), kritický obor $\lvert t \rvert \ge 1{,}965$, interval (25,96; 26,79) kg/m² |
| `mean_test.public.alternative: less` | $p \doteq 1$: data svědčí proti $H_1\colon \mu < 25$; směr volený podle otázky, ne podle dat |
| `variance_test.alternative: two-sided` | $p = 0{,}9598$, obor $\chi^2 \le 2{,}700$ nebo $\chi^2 \ge 19{,}023$, interval (42,79; 301,4) cm² |
| `simulation.distribution: exponential` | podíl zamítnutí 0,0986 místo 0,05 (22 Monte Carlo chyb): při $n = 10$ a zešikmeném rozdělení t-test nedrží hladinu |
| `simulation.distribution: exponential`, `simulation.alternative: greater` | podíl 0,0133: jednostranný test je u zešikmeného rozdělení nesymetricky zkreslený |
| `simulation.distribution: exponential`, `simulation.alternative: less` | podíl 0,1342 |
| `simulation.distribution: exponential`, `simulation.n: 50` | podíl 0,0653: s rostoucím $n$ se hladina blíží $\alpha$ (centrální limitní věta) |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–4 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `norm_cdf`.** Distribuční funkce normovaného normálního rozdělení
pomocí chybové funkce `math.erf`:

$$\Phi(x) = \frac{1}{2}\left[1 + \operatorname{erf}\left(\frac{x}{\sqrt{2}}\right)\right].$$

Kontrola: $\Phi(1{,}96) = 0{,}9750$.

**Úkol R2 – funkce `bisect_quantile`.** Kvantil $x$, pro který $F(x) = q$, metodou
bisekce (půlení intervalu).

1. Začněte intervalem $[a;\ b]$, pro který platí $F(a) < q < F(b)$.
2. Spočítejte střed $m = (a + b)/2$. Je-li $F(m) < q$, pokračujte s intervalem
   $[m;\ b]$, jinak s $[a;\ m]$.
3. Opakujte, dokud je interval delší než `tol`, a vraťte jeho střed.

Z intervalu $[0;\ 10]$ s `tol` $= 10^{-10}$ stačí 37 kroků, protože
$10 \cdot 2^{-37} < 10^{-10}$. Kontrola: s distribuční funkcí
`tables.distribution("t", 7).cdf`, $q = 0{,}975$ a intervalem $[0;\ 10]$ vyjde
$t_{0{,}975}(7) = 2{,}365$ jako v tabulce fáze 2.

**Úkol R3 – funkce `simulate_t_statistics`.** Rozdělení t-statistiky simulací. Vygenerujte
`repetitions` výběrů rozsahu $n$ z rozdělení N(0; 1) (funkce `rng.standard_normal`) a pro
každý spočítejte $T = \bar x / (s/\sqrt{n})$. Při $n = 5$ porovnejte podíl hodnot
$\lvert T \rvert \ge 1{,}960$ (kvantil $z_{0{,}975}$ normálního rozdělení) s podílem
$\lvert T \rvert \ge t_{0{,}975}(4) = 2{,}776$; teoreticky jsou podíly 0,1216 a 0,05.
Kvantil normálního rozdělení je při malém $n$ příliš malá kritická hodnota: test by
zamítal platnou $H_0$ častěji, než odpovídá hladině (sekce 5.5).

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablony a ukázková data obou měření, náhrada vlastních dat ukázkou, data Diabetes |
| `TestCore` | kontroly vstupů v `spst_lib/core.py` |
| `TestDescribe`, `TestIntervals` | moduly ze cvičení 2 a 3 (předpoklad) |
| `TestTables` | kritické hodnoty, p-hodnoty a tabulka kritických hodnot (úkoly 1 a 2) |
| `TestOnesample` | t-test a χ² test rozptylu (úkoly 3 a 4) |
| `TestThreeWays` | rozhodnutí třemi cestami včetně hranice (úkol 5) |
| `TestSimulation` | podíl zamítnutí a rovnoměrnost p-hodnot při platné $H_0$ (úkol 6) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 6): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: oba zdroje dat, alternativa a prahy z konfigurace, přeskočení přesně závislých fází při nedokončené funkci, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`).
`FAILED` znamená chybný výsledek. `ERROR` znamená, že se test nespustil, protože se
nenačetl modul (např. syntaktická chyba v souboru knihovny; `python cviceni_04.py` ji
vypíše jako `[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hodnotami v
`test_data/reference_cv04.npz`: t-test, intervaly pro $\mu$, kritické hodnoty a
p-hodnoty pocházejí ze `scipy.stats` (relativní tolerance $10^{-12}$); χ² test rozptylu
a interval pro $\sigma^2$, pro které `scipy` hotovou funkci nemá, jsou spočítané
nezávisle numerickou integrací hustoty $\chi^2$ a inverzí testu (tolerance $10^{-10}$).
Simulace se posuzuje v násobcích Monte Carlo chyby. Spusťte také `python cviceni_04.py`
a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani `[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (4 platné číslice, kritické hodnoty na
3 desetinná místa):

| Veličina | t-test: BMI, Diabetes | test rozptylu: hod na terč (ukázka) |
|---|---|---|
| $H_0$, $H_1$ | $\mu = 25$ kg/m², $\mu > 25$ kg/m² | $\sigma^2 = 100$ cm², $\sigma^2 > 100$ cm² |
| $n$ | 442 | 10 |
| odhad | $\bar x = 26{,}38$ kg/m², $s = 4{,}418$ kg/m² | $s^2 = 90{,}44$ cm² |
| statistika, df | $t = 6{,}547$, df = 441 | $\chi^2 = 8{,}140$, df = 9 |
| p-hodnota | $8{,}189 \cdot 10^{-11}$ | 0,5201 |
| kritický obor | $t \ge 1{,}648$ | $\chi^2 \ge 16{,}919$ |
| 95% interval spolehlivosti | (26,03; ∞) kg/m² | (48,11; ∞) cm² |
| míra účinku | $d = 0{,}3114$ | $s^2/\sigma_0^2 = 0{,}9044$ |
| Shapirův–Wilkův test, p | $2{,}520 \cdot 10^{-7}$ | 0,1791 |
| závěr | $H_0$ zamítáme | $H_0$ nezamítáme |

Průměrné BMI je statisticky významně vyšší než 25 kg/m² ($p < 0{,}001$), účinek je však
malý až střední ($d = 0{,}31$) a dolní mez jednostranného 95% intervalu spolehlivosti pro
střední hodnotu je 26,03 kg/m². Shapirův–Wilkův test normalitu BMI zamítá; při $n = 442$
se t-test opírá o centrální limitní větu (aproximace). Simulace (10 000 výběrů,
seed 20261208): podíl zamítnutí 0,0479, tj. 0,96 násobku Monte Carlo chyby od
$\alpha = 0{,}05$.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 4: Jednovýběrové testy](../../examples/ex04_one_sample_tests.md) (t-test třemi
cestami, volba směru alternativy, test rozptylu, interpretace výstupu a p-hodnot).

## Zdroje

- World Health Organization (2026): *Obesity and overweight*. Informační list ze dne
  7. 10. 2026, `www.who.int/news-room/fact-sheets/detail/obesity-and-overweight`
  (citováno 10. 12. 2026): u dospělých je nadváha definována jako BMI alespoň
  25 kg/m².
- Efron, B., Hastie, T., Johnstone, I., Tibshirani, R. (2004): Least Angle Regression.
  *Annals of Statistics*, s. 407–499 (data Diabetes; citace podle stránky zdroje dat).
- Typologie testů a úlohy skok vysoký a střelba (sada 4) vycházejí z materiálů cvičení
  SPST 2021/22; směr alternativy v úloze skok vysoký je upraven podle otázky úlohy.
- Metodika měření: materiály předmětu SPST.
