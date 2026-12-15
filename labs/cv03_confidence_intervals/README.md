# Cvičení 3: Výběrová rozdělení a intervaly spolehlivosti

Cvičení zavádí výběrové rozdělení průměru a interval spolehlivosti. Simulací se ověří, jak
se rozdělení výběrového průměru s rostoucím rozsahem výběru blíží normálnímu rozdělení
(centrální limitní věta) a jak klesá jeho směrodatná chyba. Ze vzorců se počítají
intervaly spolehlivosti pro střední hodnotu, rozptyl a podíl, oboustranné i jednostranné,
a percentilový bootstrapový interval. Simulace pokrytí ukazuje, co znamená spolehlivost
95 %: podíl intervalů, které skutečnou hodnotu obsahují. Data jsou měření času (ruční
časomíra jednoho běhu, odhad 30 s bez hodinek) a syntetické výběry ze známého rozdělení.
Do knihovny `spst-lib` přibývá modul `intervals`.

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

1. **Výběrové rozdělení průměru.** Simulací ověřit, že výběrový průměr má střední hodnotu
   $\mu$ a směrodatnou odchylku $\sigma/\sqrt{n}$ a že se jeho rozdělení s rostoucím $n$
   blíží normálnímu i u zešikmeného rozdělení dat.
2. **Směrodatná chyba.** Odlišit směrodatnou odchylku dat $s$ od směrodatné chyby průměru
   $s/\sqrt{n}$ a odhadnout, jak se chyba mění s rozsahem výběru.
3. **Intervaly spolehlivosti.** Implementovat oboustranné a jednostranné intervaly pro
   střední hodnotu, rozptyl a směrodatnou odchylku normálního rozdělení a Waldův
   a Wilsonův interval pro podíl; uvést jejich předpoklady.
4. **Percentilový bootstrap.** Sestavit interval spolehlivosti převzorkováním výběru
   a porovnat ho s intervalem z t-rozdělení.
5. **Pokrytí a Monte Carlo chyba.** Simulací odhadnout skutečné pokrytí intervalů,
   posoudit odchylku od deklarované spolehlivosti pomocí Monte Carlo chyby a vysvětlit,
   proč Waldův interval pro podíl spolehlivost nedrží.

## Struktura cvičení

```
cv03_confidence_intervals/
├── cviceni_03.py              vstupní skript = jízdní řád (fáze 1–7 a main)
├── config.yaml                veškeré nastavení (data, spolehlivost, seed, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── estimation.py          odhady a intervaly z jednoho výběru
│   ├── sampling.py            výběry a výběrové rozdělení průměru (úkol)
│   ├── coverage.py            pokrytí intervalů simulací (úkoly)
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr a rozptyl (ze cvičení 2)
│   └── intervals.py           intervaly spolehlivosti (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              měření času a syntetický výběr
│   └── plotting.py            grafy intervalu, průměrů a pokrytí
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravky výsledků mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 7)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_template.csv   měření času: šablona
│   ├── measurement_example.csv    měření času: syntetická ukázka
│   ├── make_example.py            skript, který ukázku vyrobil
│   └── own/                       vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_03.py
└── test_data/
    └── reference_cv03.npz     referenční hodnoty pro testy a fázi 7
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py` | `mean`, `var` | zkopírovat ze cvičení 2 |
| `spst_lib/intervals.py` | `mean_ci`, `var_ci`, `proportion_ci`, `bootstrap_ci` | ano (blok 1) |
| `src/sampling.py` | `simulate_means`; předvyplněné `draw_sample`, `population_sd`, `skewness` | ano (blok 2) |
| `src/coverage.py` | `simulate_intervals`, `covers`; předvyplněné `coverage_rate`, `mc_standard_error`, `exact_proportion_coverage` | ano (blok 3) |
| `src/extensions.py` | `sample_size_for_margin`, `clopper_pearson_ci`, `bootstrap_standard_error` | nepovinné (rozšiřující úkoly) |
| `src/estimation.py`, `spst_lib/core.py` | odhady z jednoho výběru, přepravky výsledků | ne |
| `dataio/`, `utils/`, `cviceni_03.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_03.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_03.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_03.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_03.py
```

Pipeline proběhne až do konce i s nedokončenými úkoly. Nedokončený úkol vypíše hlášku
`[NENI HOTOVO] Úkol: …`; fáze, která funkci volá, a fáze na ní závislé se přeskočí
(`[PRESKOCENO]`), nezávislé fáze pokračují. Výpočet, který potřebuje nedokončenou funkci,
tedy neproběhne, dokud ji nedoplníte. Chyba v implementaci (jiná výjimka než
`NotImplementedError`) se vypíše jako `[CHYBA IMPLEMENTACE] <typ>: <zpráva>`. Grafy se
ukládají do `graphs/`. Čísla ve výpisu pipeline jsou s desetinnou tečkou (formát
Pythonu), v grafech s desetinnou čárkou.

Simulace ve fázích 4–6 trvají na běžném počítači několik sekund. Každá fáze s náhodností
dostane vlastní generátor odvozený ze seedu v `config.yaml`, takže její výsledek nezávisí
na tom, zda předchozí fáze proběhly.

## Knihovna spst-lib

Princip knihovny `spst-lib` je popsán ve cvičení 2 a na stránce webu *Jak pracovat se
šablonami a knihovnou spst-lib*. Toto cvičení volá jeden modul z předchozího cvičení
a přidává jeden nový:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `describe.py` | cvičení 2 | `mean(x)`<br>`var(x, ddof=1)` |
| `intervals.py` | nový | `mean_ci(x, confidence_level, alternative)`<br>`var_ci(x, confidence_level, alternative)`<br>`proportion_ci(count, nobs, confidence_level, method, alternative)`<br>`bootstrap_ci(x, statistic, rng, confidence_level, alternative, n_resamples)` |

Modul `describe.py` je v šabloně jako stub stejného tvaru; zkopírujte do něj svůj soubor
ze cvičení 2 (*Pokyny k vypracování*, *Předpoklad*). Modul `intervals.py` budete
potřebovat i v dalších cvičeních: cvičení 4 volá `mean_ci` a `var_ci`, pozdější cvičení
interval pro podíl. Všechny funkce vracejí interval jako neměnnou dataclass
`ConfidenceInterval` s atributy `low` a `high` (`spst_lib/core.py`). Parametry mají stejná
jména jako odpovídající hotové funkce: `confidence_level` a `alternative` jako
`scipy.stats.bootstrap`, `count`, `nobs` a `method` jako
`statsmodels.stats.proportion.proportion_confint`.

Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scipy` není. Fáze 7
(*Kontrola knihovny*) spustí každou funkci knihovny na pevných vstupech uložených
v `test_data/reference_cv03.npz` a porovná výsledek s hotovou funkcí, kde existuje
(`scipy.stats.tmean`, `tvar`, `ttest_1samp(...).confidence_interval`,
`statsmodels` `proportion_confint`, `scipy.stats.binomtest(...).proportion_ci`,
`scipy.stats.bootstrap`), jinak s uloženými čísly (`var_ci`). U každé funkce vypíše shodu,
rozdíl nad tolerancí, nebo „není hotová“ s textem úkolu, který chybí. Ve `spst_lib` se
ze `scipy.stats` používají jen kvantily rozdělení (`ppf`), nikoli hotové intervaly.

## Teoretický základ

### 5.1 Výběrové rozdělení průměru a centrální limitní věta

Výběrový průměr $\bar X = \frac{1}{n}\sum_{i=1}^{n} X_i$ nezávislých pozorování je
náhodná veličina: každý nový výběr dá jiný průměr. Jeho rozdělení se nazývá výběrové
rozdělení průměru. Mají-li pozorování střední hodnotu $\mu$ a rozptyl $\sigma^2$, platí

$$
\mathrm{E}(\bar X) = \mu, \qquad \mathrm{D}(\bar X) = \frac{\sigma^2}{n}, \qquad
\sigma_{\bar X} = \frac{\sigma}{\sqrt{n}}.
$$

Pro normální rozdělení dat je $\bar X$ přesně normální. Pro jiné rozdělení
s konečným rozptylem říká **centrální limitní věta**, že rozdělení $\bar X$ se
s rostoucím $n$ blíží normálnímu rozdělení $N(\mu;\ \sigma^2/n)$. Jak velké $n$ stačí,
závisí na tvaru rozdělení dat. Exponenciální rozdělení má šikmost 2 a šikmost průměru
klesá jako $2/\sqrt{n}$; fáze 5 to ověří simulací: pro každé $n$ z `clt.sizes`
vygeneruje $N$ výběrů, spočítá jejich průměry a porovná směrodatnou odchylku průměrů
s $\sigma/\sqrt{n}$. Šikmost výběru je
$\frac{1}{n}\sum (x_i - \bar x)^3 \big/ \bigl[\frac{1}{n}\sum (x_i - \bar x)^2\bigr]^{3/2}$
(0 pro symetrické rozdělení).

### 5.2 Směrodatná chyba

Směrodatná odchylka $s$ popisuje rozptýlení jednotlivých hodnot, **směrodatná chyba**
průměru $s/\sqrt{n}$ nejistotu průměru jako odhadu $\mu$. S rostoucím $n$ se $s$ nemění
(odhaduje $\sigma$), směrodatná chyba klesá: čtyřnásobný rozsah výběru ji zmenší na
polovinu. Ve výsledcích se uvádí, která z obou veličin je uvedena.

### 5.3 Interval spolehlivosti pro střední hodnotu

Interval spolehlivosti se spolehlivostí $1 - \alpha$ je interval spočítaný z výběru
postupem, který při opakování výběru obsahuje skutečnou hodnotu parametru s
pravděpodobností $1 - \alpha$. Pro výběr z normálního rozdělení s neznámým $\sigma$:

$$
\bar x \pm t_{1-\alpha/2}(n-1)\,\frac{s}{\sqrt{n}},
$$

kde $t_{1-\alpha/2}(n-1)$ je kvantil Studentova rozdělení s $n - 1$ stupni volnosti
(`stats.t.ppf`). Pro $n = 10$ a $1 - \alpha = 0{,}95$ je $t_{0{,}975}(9) = 2{,}262$.

**Předpoklady:** nezávislá pozorování z normálního rozdělení. Pro větší $n$ je interval
přibližně platný i bez normality (centrální limitní věta, aproximace); jak dobrá je
aproximace pro konkrétní rozdělení a $n$, ukazuje simulace pokrytí (sekce 5.8).

> **Interpretace.** Spolehlivost 95 % je vlastnost postupu, ne jednoho intervalu.
> Spočítaný interval skutečnou hodnotu buď obsahuje, nebo neobsahuje; nelze říci, že ji
> obsahuje s pravděpodobností 0,95. Ze 100 intervalů spočítaných ze 100 nezávislých
> výběrů jich skutečnou hodnotu obsahuje v průměru 95.

#### Odvození: interval spolehlivosti s rozdělením t

Předpoklady: $X_1, \dots, X_n$ jsou nezávislé a mají normální rozdělení
$N(\mu;\ \sigma^2)$, $\mu$ i $\sigma$ jsou neznámé. $S$ označuje výběrovou
směrodatnou odchylku jako náhodnou veličinu; pro konkrétní výběr nabývá hodnoty $s$.
Bez důkazu se přebírají tři vlastnosti normálního rozdělení:

- průměr nezávislých normálních veličin je normální, $\bar X \sim N(\mu;\ \sigma^2/n)$
  (sekce 5.1);
- veličina $(n-1)S^2/\sigma^2$ má rozdělení $\chi^2(n-1)$ a je nezávislá na $\bar X$
  (tentýž fakt používá sekce 5.4);
- je-li $Z \sim N(0;\ 1)$ nezávislá na $V \sim \chi^2(k)$, má podíl $Z/\sqrt{V/k}$
  Studentovo rozdělení $t(k)$ (definice rozdělení $t$).

**Krok 1.** Při známém $\sigma$ by stačila standardizace průměru:

$$Z = \frac{\bar X - \mu}{\sigma / \sqrt{n}} \sim N(0;\ 1).$$

**Krok 2.** Neznámé $\sigma$ se nahradí odhadem $S$. Po vydělení čitatele i jmenovatele
veličinou $\sigma/\sqrt{n}$ má výsledek tvar z definice rozdělení $t$ a $\sigma$ se
zkrátí:

$$T = \frac{\bar X - \mu}{S / \sqrt{n}} = \frac{Z}{\sqrt{\dfrac{(n-1)S^2/\sigma^2}{n-1}}} \sim t(n-1).$$

Stupně volnosti $n - 1$ jsou stupně volnosti odhadu $S^2$ (cvičení 1, sekce 5.3).
Rozdělení $t$ má těžší chvosty než $N(0;\ 1)$, protože jmenovatel obsahuje náhodný odhad
$S$; s rostoucím $n$ se k $N(0;\ 1)$ blíží ($t_{0{,}975}(9) = 2{,}262$ proti
$z_{0{,}975} = 1{,}960$).

**Krok 3.** Rozdělení veličiny $T$ nezávisí na $\mu$ ani na $\sigma$ (veličina
s touto vlastností se nazývá pivot). Meze, mezi kterými leží s pravděpodobností
$1 - \alpha$, lze proto určit předem; rozdělení $t$ je symetrické kolem nuly:

$$P\big(-t_{1-\alpha/2}(n-1) \le T \le t_{1-\alpha/2}(n-1)\big) = 1 - \alpha.$$

**Krok 4.** Nerovnosti se vyřeší vzhledem k $\mu$ (vynásobení kladným $S/\sqrt{n}$,
odečtení $\bar X$ a změna znaménka, která prohodí meze):

$$P\Big(\bar X - t_{1-\alpha/2}(n-1)\,\frac{S}{\sqrt{n}} \le \mu \le \bar X + t_{1-\alpha/2}(n-1)\,\frac{S}{\sqrt{n}}\Big) = 1 - \alpha.$$

Náhodné jsou meze, ne $\mu$. Dosazením pozorovaných $\bar x$ a $s$ vznikne interval ze
začátku sekce a pravděpodobnost $1 - \alpha$ patří postupu, ne jednomu spočítanému
intervalu (*Interpretace* výše). Interval počítá funkce `intervals.mean_ci` (úkol 1).
Jednostranné intervaly v sekci 5.5 vzniknou z téže veličiny $T$ s jedinou mezí
$t_{1-\alpha}(n-1)$, interval pro rozptyl v sekci 5.4 obdobně z veličiny
$(n-1)S^2/\sigma^2$ a t-test ve cvičení 4 používá statistiku $T$ s hodnotou $\mu_0$
z nulové hypotézy.

### 5.4 Interval spolehlivosti pro rozptyl a směrodatnou odchylku

Pro výběr z normálního rozdělení má $(n-1)s^2/\sigma^2$ rozdělení $\chi^2(n-1)$. Odtud

$$
\left(\frac{(n-1)\,s^2}{\chi^2_{1-\alpha/2}(n-1)};\
\frac{(n-1)\,s^2}{\chi^2_{\alpha/2}(n-1)}\right),
$$

kde $\chi^2_{p}(n-1)$ je kvantil rozdělení $\chi^2$ (`stats.chi2.ppf`); pro $n = 10$ je
$\chi^2_{0{,}025}(9) = 2{,}700$ a $\chi^2_{0{,}975}(9) = 19{,}023$; interval není
symetrický kolem $s^2$. Interval pro směrodatnou odchylku $\sigma$ dostaneme odmocněním
obou mezí.

**Předpoklady:** nezávislá pozorování z normálního rozdělení. Na porušení normality je
interval pro rozptyl citlivý i při velkém $n$: jeho skutečné pokrytí závisí na špičatosti
rozdělení dat a centrální limitní věta zde normalitu nenahradí (experiment v *Pokynech
k vypracování*).

### 5.5 Jednostranné intervaly

Jednostranný interval omezuje parametr jen z jedné strany. Parametr `alternative` má
stejný význam jako ve `scipy.stats` a ve cvičení 4: `greater` dává dolní mez
(alternativa „parametr je větší“), `less` horní mez. Celá pravděpodobnost $\alpha$ je na
jedné straně, proto se používá kvantil $1 - \alpha$ místo $1 - \alpha/2$:

| `alternative` | střední hodnota | rozptyl |
|---|---|---|
| `two-sided` | $\bar x \pm t_{1-\alpha/2}(n-1)\,s/\sqrt{n}$ | sekce 5.4 |
| `greater` | $\bigl(\bar x - t_{1-\alpha}(n-1)\,s/\sqrt{n};\ \infty\bigr)$ | $\bigl((n-1)s^2/\chi^2_{1-\alpha}(n-1);\ \infty\bigr)$ |
| `less` | $\bigl(-\infty;\ \bar x + t_{1-\alpha}(n-1)\,s/\sqrt{n}\bigr)$ | $\bigl(0;\ (n-1)s^2/\chi^2_{\alpha}(n-1)\bigr)$ |

Jednostranný interval se volí podle otázky před výpočtem (např. „Jaká je nejmenší
průměrná doba, kterou data připouštějí?“), ne podle toho, na kterou stranu ukazují data.

### 5.6 Interval spolehlivosti pro podíl

Z $k$ úspěchů v $n$ nezávislých pokusech je výběrový podíl $\hat p = k/n$. Waldův
interval vychází z normální aproximace binomického rozdělení:

$$
\hat p \pm z\,\sqrt{\frac{\hat p(1-\hat p)}{n}},
$$

kde $z = z_{1-\alpha/2}$ je kvantil normovaného normálního rozdělení
($z_{0{,}975} = 1{,}960$). Wilsonův interval vznikne inverzí testu se směrodatnou
chybou spočítanou z testované hodnoty $p$ místo $\hat p$:

$$
\frac{\hat p + \dfrac{z^2}{2n}}{1 + \dfrac{z^2}{n}}
\pm \frac{z}{1 + \dfrac{z^2}{n}}\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}.
$$

Meze obou intervalů se oříznou na interval $[0;\ 1]$. Jednostranný interval používá
$z = z_{1-\alpha}$ ($z_{0{,}95} = 1{,}645$) a vrací pro `greater` $(\text{dolní mez};\ 1)$,
pro `less` $(0;\ \text{horní mez})$.

Waldův interval je jednoduchý, ale deklarovanou spolehlivost nedrží; nejvýrazněji pro
malé $n$ a podíl blízko 0 nebo 1, pro $\hat p = 0$ nebo $\hat p = 1$ má nulovou šířku.
Brown, Cai a DasGupta (2001) srovnávají Waldův interval s dalšími intervaly pro podíl
a ukazují, že jeho pokrytí je nepravidelné a nespolehlivé nejen pro malé $n$ nebo $p$
blízko 0 či 1, ale i pro větší $n$. Autoři doporučují pro malé $n$ Wilsonův interval
(vzorec výše) nebo Jeffreysův interval s pravděpodobností $\alpha/2$ v každém chvostu
a pro větší $n$ Agrestiho–Coullův interval. Cvičení počítá Wilsonův interval (úkol 3);
Jeffreysův ani Agrestiho–Coullův interval nepočítá. Wilsonův interval má střed posunutý
k 1/2 a pokrytí bližší deklarované spolehlivosti, přesně ji však nedrží ani on (sekce
5.8). Pro velké $n$ se meze obou intervalů blíží. **Předpoklady:** nezávislé pokusy se
stejnou pravděpodobností úspěchu.

#### Odvození: Waldův interval pro podíl

Předpoklady: počet úspěchů $K$ v $n$ nezávislých pokusech se stejnou pravděpodobností
úspěchu $p$ má binomické rozdělení se střední hodnotou $np$ a rozptylem $np(1-p)$;
tyto vlastnosti binomického rozdělení se přebírají bez důkazu.

**Krok 1.** Výběrový podíl $\hat P = K/n$ (náhodná veličina s hodnotou $\hat p$) má
střední hodnotu a rozptyl

$$\mathrm{E}(\hat P) = p, \qquad \mathrm{D}(\hat P) = \frac{p(1-p)}{n}.$$

**Krok 2.** Podle centrální limitní věty má standardizovaný podíl pro velké $n$
přibližně normované normální rozdělení (první aproximace):

$$\frac{\hat P - p}{\sqrt{p(1-p)/n}} \approx N(0;\ 1).$$

**Krok 3.** Waldův interval nahradí neznámé $p$ ve jmenovateli odhadem $\hat P$ (druhá
aproximace) a nerovnosti vyřeší vzhledem k $p$ stejně jako v kroku 4 sekce 5.3:

$$P\Big(\hat P - z\,\sqrt{\frac{\hat P(1-\hat P)}{n}} \le p \le \hat P + z\,\sqrt{\frac{\hat P(1-\hat P)}{n}}\Big) \approx 1 - \alpha.$$

Nepřesnost obou aproximací je zvlášť výrazná pro malé $n$ a $p$ blízko 0 nebo 1, odtud
slabiny popsané výše. Wilsonův interval druhou aproximaci nepoužije: ponechá $p$ ve
jmenovateli a meze jsou kořeny kvadratické rovnice $(\hat p - p)^2 = z^2 p(1-p)/n$
(vzorec výše). Oba intervaly počítá funkce `intervals.proportion_ci` (úkol 3).

### 5.7 Percentilový bootstrap

Bootstrap nahrazuje neznámé rozdělení dat výběrem samotným. Z výběru $x_1, \dots, x_n$
se vytvoří $B$ bootstrapových výběrů rozsahu $n$ výběrem s vracením (některé hodnoty se
opakují, jiné chybějí), u každého se spočítá statistika (průměr, medián) a meze
intervalu jsou kvantily těchto $B$ hodnot:

| `alternative` | interval |
|---|---|
| `two-sided` | $(q_{\alpha/2};\ q_{1-\alpha/2})$ |
| `greater` | $(q_{\alpha};\ \infty)$ |
| `less` | $(-\infty;\ q_{1-\alpha})$ |

Metoda nepotřebuje vzorec pro směrodatnou chybu statistiky, a hodí se proto i pro
medián. Je však přibližná: pro malé $n$ bývá percentilový interval užší, než odpovídá
spolehlivosti, protože bootstrapové výběry nemohou obsahovat hodnoty mimo rozsah
původního výběru. Funkce `scipy.stats.bootstrap` počítá stejný interval s parametrem
`method="percentile"`; její výchozí metoda (BCa) je jiná.

### 5.8 Pokrytí intervalu a Monte Carlo chyba

Pokrytí je pravděpodobnost, že interval obsahuje skutečnou hodnotu parametru. Simulace
ve fázi 6 vygeneruje $N$ výběrů ze známého rozdělení, z každého spočítá interval a odhadne
pokrytí podílem $\hat c$ intervalů, které skutečnou hodnotu obsahují. Odhad má Monte Carlo
chybu

$$\sqrt{\frac{(1-\alpha)\,\alpha}{N}},$$

pro $1 - \alpha = 0{,}95$ a $N = 10\,000$ přibližně 0,0022. Odchylka $\hat c$ od
$1 - \alpha$ se posuzuje v násobcích této chyby; práh je `diagnostics.mc_tolerance`
(výchozí 4). Odchylka do prahu je ve výpisu „v toleranci“: simulace pokrytí od
deklarované spolehlivosti neodliší. Odchylka nad prahem je „mimo toleranci“ a svědčí
o tom, že skutečné pokrytí se od deklarované spolehlivosti liší: při pokrytí rovném
$1 - \alpha$ má odchylka větší než 4 Monte Carlo chyby pravděpodobnost přibližně
$6{,}3 \cdot 10^{-5}$ (normální aproximace).

Počet úspěchů nabývá jen hodnot $0, 1, \dots, n$, proto lze pokrytí intervalu pro podíl
spočítat přesně: součet pravděpodobností $P(K = k)$ binomického rozdělení přes ta $k$,
jejichž interval obsahuje $p$. U intervalů pro podíl proto pipeline porovná se
spolehlivostí přesné pokrytí (rozdíl bez Monte Carlo chyby) a simulované pokrytí posoudí
proti přesnému pokrytí $c$ s chybou $\sqrt{c(1-c)/N}$. Verdikt „simulace v toleranci“
je tak kontrola simulace (úkoly 6 a 7), ne vlastnost intervalu. Pokrytí intervalů pro
podíl kolísá s $n$ a $p$ (diskrétní rozdělení) a ani Wilsonův interval nemá pokrytí
přesně $1 - \alpha$.

## Měření

Ke cvičení patří měření času: na praktické výuce v týdnu před cvičením měří jeden běh
současně několik časoměřičů ručními stopkami, náhradní měření na hodině je odhad 30 s
bez hodinek. Obě měření dávají soubor časů v sekundách ve stejném formátu CSV, ze kterého
se počítá interval spolehlivosti pro střední hodnotu a posuzuje se, zda obsahuje
skutečnou hodnotu. Obecné zásady (souhlas měřené osoby, anonymizace, kvalita a zápis
dat) uvádí stránka webu předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Naměřená data se
nenahrávají do repozitáře ani jinam.

### Měření času (interval spolehlivosti pro střední hodnotu)

**Otázka a hypotézy (předem).** Otázka zní: *Obsahuje 95% interval spolehlivosti pro
střední hodnotu naměřeného času skutečnou dobu?* Skutečná doba je u ruční časomíry čas
běhu změřený elektronicky (je-li k dispozici), u náhradního měření 30 s. Před měřením
se zapíše skutečná hodnota (nebo skutečnost, že známá není), spolehlivost a směr
intervalu. Oboustranný interval odpovídá otázce „Liší se průměrný naměřený čas od
skutečné doby?“, jednostranný horní interval (`less`) otázce „Měří časoměřiči v průměru
kratší čas, než je skutečný?“. Volba se neodvozuje z naměřených dat.

**Měření na praxi.** Jeden běh jednoho dobrovolného běžce (například sprint na rovince)
měří současně 8–10 časoměřičů ručními stopkami.

- Pomůcky: stopky nebo stopky v telefonu pro každého časoměřiče, praporek nebo jiný
  viditelný startovní signál, vyznačená startovní a cílová čára.
- Časoměřiči stojí u cílové čáry na její prodloužené ose. Stopky spouštějí na viditelný
  startovní signál a zastavují v okamžiku, kdy běžec trupem protne cílovou čáru.
- Každý časoměřič zapíše svůj čas samostatně s rozlišením 0,01 s, dříve než uvidí časy
  ostatních. Každý časoměřič přispívá jednou hodnotou.
- Je-li k dispozici elektronická časomíra (fotobuňky), zapíše se její čas jako skutečná
  hodnota (`data.board_reference`). Jinak se skutečná hodnota nezapisuje (`null`)
  a interval popisuje jen průměrný ručně naměřený čas.
- K datům si poznamenejte délku úseku, druh stopek a postavení časoměřičů.

Všichni časoměřiči měří tentýž běh, proto se hodnoty liší jen chybou měření. Interval
spolehlivosti se týká střední hodnoty ručně naměřeného času. Mají-li všichni časoměřiči
stejnou systematickou chybu (například zpoždění reakce při zastavení stopek, které
naměřený čas prodlužuje), interval skutečnou dobu neobsahuje, i když je spočítán
správně: interval zachycuje náhodnou chybu, ne systematickou.

**Náhradní měření na hodině (5 minut).** Každý z přibližně 10 dobrovolníků odhadne bez
hodinek uplynutí 30 s.

1. Dobrovolník zavře oči nebo se otočí od hodin; počítat nahlas ani klepat se nesmí.
2. Měřič řekne „teď“ a spustí stopky; dobrovolník řekne „stop“, až podle sebe uplyne
   30 s.
3. Měřič zapíše naměřený čas s rozlišením 0,1 s. Dobrovolníci výsledky ostatních
   neslyší (odcházejí stranou), aby se odhady neovlivňovaly.

Skutečná hodnota je známá (30 s), lze tedy ověřit, zda ji interval obsahuje. Zápis je
stejný jako u měření na praxi (šablona `measurement_template.csv`, sloupec `time_s`).

**Jednotky a očekávaný rozsah.** Sekundy s desetinnou tečkou. U ruční časomíry se časy
jednoho běhu liší řádově o desetiny sekundy; hodnotu, která se od ostatních liší o více
než 1 s, před zápisem ověřte (záměna minut a sekund, chyba v zápisu, zapomenuté
zastavení stopek). U odhadu 30 s ověřte hodnotu pod 10 s nebo nad 60 s.

**Zdroje chyb.** Ruční časomíra: reakční doba časoměřiče při spuštění a zastavení stopek
(řádově desetiny sekundy), předbíhání zastavení v cíli, pohled na cílovou čáru šikmo,
nestejná aplikace stopek. Odhad 30 s: reakční doba měřiče, vzájemné ovlivnění odhadů,
počítání v duchu (je dovoleno, ale mění rozptyl odhadů). Interval pro rozptyl
předpokládá normální rozdělení; jedna chybně zapsaná hodnota ho výrazně rozšíří.

**Alternativní způsoby měření.** Ruční časomíru lze nahradit časem z videozáznamu běhu
(počet snímků mezi startem a cílem dělený počtem snímků za sekundu); jeho chybu určuje
snímková frekvence. Odhad 30 s lze provést i s otevřenýma očima bez pohledu na hodiny,
nebo jako odhad jiné doby (například 60 s); zvolenou variantu zapište k datům.

**Zápis:** `data/measurement_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `time_s` | naměřený čas | s |

### Zápis do Pythonu

Zkopírujte šablonu do adresáře `data\own\` pod názvem `measurement.csv` a doplňte
hodnoty (jeden řádek na měření):

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_template.csv data\own\measurement.csv
```

V `config.yaml` nastavte `data.source: board` a do `data.board_reference` skutečnou
hodnotu zapsanou před měřením (30 pro odhad 30 s, čas elektronické časomíry, nebo
`null`, není-li známá). Spolehlivost a směr intervalu nastavte v sekci `estimation`.
Výsledek pipeline porovnejte s výpočtem na cvičení. Dokud soubor v `data\own\`
neexistuje, pipeline použije syntetickou ukázku a vypíše upozornění. Adresář
`data\own\` je v `.gitignore`.

Kontrola zpracování: bez vlastního souboru a s výchozí konfigurací vypíše pipeline
s `data.source: board` pro ukázku $\bar x = 31{,}67$ s, $s = 3{,}922$ s a 95% interval
pro $\mu$ (28,86; 34,48) s, který 30 s obsahuje.

## Data

Výchozí data jsou syntetická: výběr z rozdělení se známou střední hodnotou a směrodatnou
odchylkou (`data.population`), vygenerovaný ve fázi 1 generátorem se seedem
z `config.yaml`. Výchozí rozdělení $N(30;\ 4^2)$ s rozsahem $n = 10$ napodobuje odhady
30 s; skutečná hodnota je střední hodnota rozdělení. Protože skutečná hodnota je známá,
lze u syntetických dat ověřit, zda ji interval obsahuje, a simulací (fáze 5 a 6) zkoumat
chování odhadů při opakování výběru. Simulace ve fázích 5 a 6 mají vlastní rozdělení
(`clt.population`, `coverage.population`).

**Podíl ve fázi 3.** Interval pro podíl se počítá pro podíl hodnot menších než skutečná
hodnota: u odhadu 30 s je to podíl dobrovolníků, kteří řekli „stop“ dříve než za 30 s,
u ruční časomíry podíl časoměřičů, kteří naměřili kratší čas než elektronická časomíra.
Bez skutečné hodnoty (`data.board_reference: null`) se fáze 3 přeskočí.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_example.csv` | 10 syntetických odhadů 30 s (s) | `data/make_example.py`, seed 20261210, výběr z N(30; 4²), zaokrouhlení na 0,1 s |
| `data/own/` | vlastní měření | není v repozitáři |

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `seed` | seed generátoru `numpy.random.default_rng` pro data a simulace |
| `paths` | vlastní a ukázkový soubor měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | `source: synthetic` (výběr z rozdělení `population` rozsahu `n`), nebo `board` (měření); `board_reference` je skutečná hodnota pro měření, nebo `null` |
| `estimation` | spolehlivost `confidence_level` a směr `alternative` intervalů (fáze 2–4 a 6) |
| `bootstrap` | statistika (`mean`, `median`) a počet bootstrapových výběrů $B$ |
| `clt` | rozdělení (`normal`, `exponential`, `uniform`), rozsahy výběru $n$ a počet výběrů $N$ pro fázi 5 |
| `coverage` | rozdělení a $n$ pro intervaly pro $\mu$ a $\sigma^2$, počet replikací $N$, počet pokusů a pravděpodobnost $p$ pro interval pro podíl |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 7; povolená odchylka pokrytí v násobcích Monte Carlo chyby |
| `plotting` | rozlišení a velikost grafů |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig     (vlastnost reference_value: skutečná hodnota pro data)
├── seed: int
├── paths: PathsConfig
├── data: DataConfig
│   └── population: PopulationConfig
├── estimation: EstimationConfig
├── bootstrap: BootstrapConfig
├── clt: CltConfig
│   └── population: PopulationConfig
├── coverage: CoverageConfig
│   └── population: PopulationConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.estimation.confidence_level`), ne přes
slovníkové klíče: editor odhalí překlep v názvu atributu ihned, chybějící klíč slovníku
by se projevil až za běhu. Neznámý nebo chybějící klíč, hodnota nesprávného typu
a nepřípustná hodnota ukončí pipeline hláškou `[CHYBA KONFIGURACE] …` se jménem klíče.
Exponenciální rozdělení je určeno jediným parametrem, proto u něj musí být `sd` rovno
`mean`.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte svůj soubor `spst_lib\describe.py` ze cvičení 2 přes stub
   `spst_lib\describe.py` (cvičení volá `mean` a `var`).
2. Spusťte `python -m pytest -v -k Describe`: testy převzatých funkcí mají skončit
   `XPASS`.

Bez zkopírovaného modulu pipeline proběhne až do konce, ale fáze 2, 4 a 6 (intervaly
potřebují průměr a rozptyl) se přeskočí; fáze 7 vypíše převzaté funkce jako „není
hotová“.

### Blok 1: `spst_lib/intervals.py`

**Úkol 1 – funkce `mean_ci`.** Interval pro střední hodnotu podle sekcí 5.3 a 5.5.
Průměr a rozptyl spočítejte funkcemi `describe.mean` a `describe.var`, kvantil funkcí
`stats.t.ppf`. Pro `greater` vraťte `ConfidenceInterval(low, math.inf)`, pro `less`
`ConfidenceInterval(-math.inf, high)`.

**Úkol 2 – funkce `var_ci`.** Interval pro rozptyl podle sekcí 5.4 a 5.5, kvantily
funkcí `stats.chi2.ppf`. Pro `less` je dolní mez 0. Interval pro $\sigma$ (odmocnění
mezí) počítá předvyplněný `src/estimation.py`.

Po doplnění úkolů 1 a 2 vypíše fáze 2 odhady a intervaly a uloží graf
`graphs/interval_synthetic.png`; věta, zda interval obsahuje skutečnou hodnotu, se
vypíše po doplnění úkolu 7.

**Úkol 3 – funkce `proportion_ci`.** Waldův (`method="normal"`) a Wilsonův
(`method="wilson"`) interval podle sekce 5.6 s kvantilem `stats.norm.ppf`. Nezapomeňte
oříznout meze na $[0;\ 1]$. Kontrola: pro 18 úspěchů z 90 pokusů je 95% Waldův
interval (0,1174; 0,2826) a Wilsonův (0,1304; 0,2941).

**Úkol 4 – funkce `bootstrap_ci`.** Percentilový bootstrap podle sekce 5.7.

1. Vygenerujte matici indexů tvaru `(n_resamples, n)` jedním voláním
   `rng.integers(0, n, size=(n_resamples, n))`; řádek matice je jeden bootstrapový
   výběr (`sample[row]`).
2. Pro každý řádek spočítejte `statistic(sample[row])`.
3. Meze jsou kvantily těchto hodnot (`numpy.quantile`) podle tabulky v sekci 5.7.

Pořadí volání generátoru je předepsané, aby výsledek se stejným seedem souhlasil se
`scipy.stats.bootstrap` ve fázi 7. Fáze 4 porovná bootstrapový interval s intervalem
z t-rozdělení.

### Blok 2: `src/sampling.py`

**Úkol 5 – funkce `simulate_means`.** Vygenerujte jedním voláním
`draw_sample(rng, distribution, mean, sd, (repetitions, n))` matici výběrů (řádek = jeden
výběr) a vraťte průměry řádků. Fáze 5 vypíše tabulku a uloží histogramy průměrů
s hustotou $N(\mu;\ \sigma^2/n)$ do `graphs/means_exponential.png`. Ověřte, že
směrodatná odchylka průměrů odpovídá $\sigma/\sqrt{n}$ a šikmost klesá k nule
(sekce 5.1).

### Blok 3: `src/coverage.py`

**Úkol 6 – funkce `simulate_intervals`.** Pro každou z `repetitions` replikací
vygenerujte data funkcí `draw(rng)` a spočítejte `interval(data)`. Vraťte dvojici polí
dolních a horních mezí. Funkce `draw` a `interval` předá vstupní skript (výběr ze
zadaného rozdělení a vaše funkce z bloku 1), stejná funkce tak simuluje pokrytí všech
intervalů.

**Úkol 7 – funkce `covers`.** Vraťte, zda interval obsahuje hodnotu
(`low <= value <= high`); pro pole mezí vraťte pole logických hodnot, pro čísla jednu
logickou hodnotu. Fáze 6 vypíše pokrytí čtyř intervalů a uloží graf prvních 50 intervalů
pro $\mu$ do `graphs/coverage_mean.png` (intervaly, které skutečnou hodnotu neobsahují,
jsou červené).

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.source: board` | ukázková data: interval pro $\mu$ (28,86; 34,48) s obsahuje 30 s; 4 hodnoty z 10 jsou menší než 30 s, Wilsonův interval (0,1682; 0,6873); shoda s výpočtem na cvičení |
| `estimation.confidence_level: 0.99` | interval pro $\mu$ je širší, (28,14; 33,16) s; pokrytí pro $\mu$ 0,9903 |
| `estimation.alternative: greater` | dolní mez 29,24 s je větší než dolní mez oboustranného intervalu (28,91 s): kvantil $t_{0{,}95}$ místo $t_{0{,}975}$ |
| `data.n: 40` | směrodatná chyba 0,5638 s místo 0,7723 s; bootstrapový interval (šířka 2,197 s) se blíží intervalu z t-rozdělení (2,281 s) |
| `bootstrap.statistic: median` | interval pro medián (28,99; 32,86) s je širší než interval pro průměr |
| `clt.population.distribution: uniform` | šikmost průměrů je blízko 0 už pro $n = 1$; směrodatná odchylka průměrů opět odpovídá $\sigma/\sqrt{n}$ |
| `coverage.population: {distribution: exponential, mean: 30.0, sd: 30.0}` | pokrytí intervalu pro $\mu$ 0,8998 a pro $\sigma^2$ jen 0,7657: předpoklad normality je porušený |
| totéž a navíc `coverage.n: 50` | pokrytí pro $\mu$ 0,9333 se blíží 0,95 (centrální limitní věta), pro $\sigma^2$ 0,7039 se nezlepší (sekce 5.4) |
| `coverage.proportion_p: 0.5` | Waldův interval má přesné pokrytí 0,9586 (simulace 0,9577): pro $p$ uprostřed intervalu je normální aproximace dobrá |
| `coverage.proportion_nobs: 100` | přesné pokrytí Waldova intervalu 0,9324, Wilsonova 0,9364: ani při $n = 100$ a $p = 0{,}1$ nedrží pokrytí přesně 0,95 |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–3 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `sample_size_for_margin`.** Nejmenší rozsah výběru, pro který má
oboustranný interval pro střední hodnotu při známém $\sigma$ polovinu šířky nejvýše $E$:

$$n = \left\lceil \left(\frac{z_{1-\alpha/2}\,\sigma}{E}\right)^2 \right\rceil.$$

Kontrola: pro $\sigma = 5$ s, $E = 2$ s a spolehlivost 0,95 vyjde $n = 25$.

**Úkol R2 – funkce `clopper_pearson_ci`.** Clopperův–Pearsonův („exaktní“) interval pro
podíl z kvantilů beta rozdělení (`stats.beta.ppf`):

$$
\left(B_{\alpha/2}(k,\ n-k+1);\ B_{1-\alpha/2}(k+1,\ n-k)\right),
$$

kde $B_p(a,\ b)$ je kvantil rozdělení $\mathrm{Beta}(a,\ b)$; pro $k = 0$ je dolní mez 0,
pro $k = n$ horní mez 1. Kontrola: pro 0 úspěchů z 25 pokusů vyjde (0; 0,1372).
Porovnejte interval s Wilsonovým intervalem a jeho pokrytí s pokrytím z fáze 6.

**Úkol R3 – funkce `bootstrap_standard_error`.** Bootstrapová směrodatná chyba
statistiky: výběrová směrodatná odchylka (dělitel $B - 1$) hodnot statistiky
z `n_resamples` bootstrapových výběrů vygenerovaných stejně jako v úkolu 4. Pro průměr
ji porovnejte s $\hat\sigma/\sqrt{n}$, kde $\hat\sigma$ je směrodatná odchylka
s dělitelem $n$; pro ukázková data je tato hodnota 1,177 s.

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablona a ukázková data měření, náhrada vlastních dat ukázkou, chybná data |
| `TestCore` | kontroly vstupů v `spst_lib/core.py` |
| `TestDescribe` | modul ze cvičení 2 (předpoklad) |
| `TestIntervals` | intervaly pro $\mu$, $\sigma^2$, podíl a bootstrap (úkoly 1–4) |
| `TestSampling` | výběry ze tří rozdělení a výběrové rozdělení průměru (úkol 5) |
| `TestCoverage` | simulace intervalů, pokrytí a přesné pokrytí intervalu pro podíl (úkoly 6 a 7) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 7): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: oba zdroje dat, spolehlivost a směr z konfigurace, přeskočení přesně závislých fází při nedokončené funkci, nezávislost fází, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`). `FAILED` znamená chybný
výsledek. `ERROR` znamená, že se test nespustil, protože se nenačetl modul (např.
syntaktická chyba v souboru knihovny; `python cviceni_03.py` ji vypíše jako
`[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hodnotami
v `test_data/reference_cv03.npz`: intervaly pro $\mu$ pocházejí ze `scipy.stats`,
intervaly pro podíl ze `statsmodels` a `scipy.stats`, bootstrap ze `scipy.stats.bootstrap`
(relativní tolerance $10^{-12}$); interval pro $\sigma^2$, pro který `scipy` hotovou
funkci nemá, je spočítaný nezávisle numerickou integrací hustoty $\chi^2$ a inverzí testu
(tolerance $10^{-10}$). Simulace se posuzuje v násobcích Monte Carlo chyby. Spusťte také
`python cviceni_03.py` a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani
`[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (4 platné číslice; syntetický výběr $n = 10$
z $N(30;\ 4^2)$, seed 20261210):

| Veličina | Výsledek |
|---|---|
| průměr, směrodatná odchylka | $\bar x = 30{,}65$ s, $s = 2{,}442$ s |
| směrodatná chyba průměru | 0,7723 s |
| 95% interval pro $\mu$ | (28,91; 32,40) s, obsahuje 30 s |
| 95% interval pro $\sigma^2$ | (2,822; 19,88) s² |
| 95% interval pro $\sigma$ | (1,680; 4,459) s |
| hodnoty menší než 30 s | 5 z 10 |
| 95% Waldův interval pro podíl | (0,1901; 0,8099) |
| 95% Wilsonův interval pro podíl | (0,2366; 0,7634) |
| 95% percentilový bootstrap (průměr) | (29,16; 32,07) s, šířka 2,902 s (t-rozdělení 3,494 s) |

Výběrové rozdělení průměru (fáze 5, exponenciální rozdělení s $\mu = \sigma = 1$,
10 000 výběrů pro každé $n$):

| $n$ | směrodatná odchylka průměrů | $\sigma/\sqrt{n}$ | šikmost průměrů | $2/\sqrt{n}$ |
|---|---|---|---|---|
| 1 | 0,9904 | 1 | 1,98 | 2 |
| 2 | 0,7168 | 0,7071 | 1,40 | 1,414 |
| 5 | 0,4406 | 0,4472 | 0,798 | 0,8944 |
| 30 | 0,1809 | 0,1826 | 0,352 | 0,3651 |

Pokrytí (fáze 6, 10 000 replikací; intervaly pro $\mu$ a $\sigma^2$ z výběrů $n = 10$
z $N(30;\ 4^2)$, intervaly pro podíl pro $n = 20$ a $p = 0{,}1$):

| Interval | Simulované pokrytí | Přesné pokrytí | Odchylka simulace v Monte Carlo chybách |
|---|---|---|---|
| pro $\mu$ | 0,9489 | — | 0,50 (od 0,95) |
| pro $\sigma^2$ | 0,9485 | — | 0,69 (od 0,95) |
| Waldův pro podíl | 0,8771 | 0,8760 | 0,32 (od přesného pokrytí) |
| Wilsonův pro podíl | 0,9591 | 0,9568 | 1,1 (od přesného pokrytí) |

Intervaly pro $\mu$ a $\sigma^2$ normálního rozdělení drží spolehlivost v rámci
Monte Carlo chyby (v toleranci). Waldův interval pro podíl má pro $n = 20$ a
$p = 0{,}1$ přesné pokrytí jen 0,8760, o 0,07396 nižší než 0,95. Wilsonův interval má
přesné pokrytí 0,9568, o 0,006826 vyšší než 0,95; odchylka plyne z diskrétnosti
binomického rozdělení (sekce 5.8). Simulace obou intervalů pro podíl je v toleranci
od přesného pokrytí.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 3: Intervaly spolehlivosti](../../examples/ex03_confidence_intervals.md)
(směrodatná chyba a centrální limitní věta, intervaly pro střední hodnotu, rozptyl
a podíl, rozsah výběru, interpretace spolehlivosti a bootstrap).

## Zdroje

- Metodika měření: materiály předmětu SPST (protokoly měření ve třídě).
- Wilsonův interval a jeho srovnání s Waldovým intervalem: dokumentace funkcí
  `statsmodels.stats.proportion.proportion_confint` a
  `scipy.stats.binomtest` (metoda `wilson`).
- Brown, L. D., Cai, T. T., DasGupta, A. (2001): Interval estimation for a binomial
  proportion. *Statistical Science* 16(2), s. 101–133,
  https://doi.org/10.1214/ss/1009213286 (slabiny Waldova intervalu, srovnání intervalů
  pro podíl, doporučené intervaly).
- Percentilový bootstrap: dokumentace funkce `scipy.stats.bootstrap`.
