# Cvičení 1: Data a popisná statistika

Úvodní cvičení předmětu. Zavádí typy proměnných a měřicí škály, míry polohy a variability,
kvantily ve dvou konvencích, robustní míry (medián, mezikvartilové rozpětí, MAD)
a grafy rozdělení: histogram, krabicový graf a empirickou distribuční funkci. Před
výpočtem se data čistí podle předem stanovených pravidel (chybějící, nemožné a odlehlé
hodnoty, protokol čištění). Data jsou veřejná sada Palmer Penguins, která obsahuje
chybějící hodnoty, a měření z hodiny (délka chodidla, dominantní ruka, počet sourozenců).
Funkce pro průměr, rozptyl, kvantil, IQR a MAD, které v tomto cvičení napíšete, jsou
základem vlastní knihovny `spst-lib`.

## Obsah

1. [Cíle cvičení](#cíle-cvičení)
2. [Struktura cvičení](#struktura-cvičení)
3. [Instalace a spuštění](#instalace-a-spuštění)
4. [Knihovna spst-lib](#knihovna-spst-lib)
5. [Teoretický základ](#teoretický-základ)
6. [Měření](#měření)
7. [Data](#data)
8. [Pokyny k vypracování](#pokyny-k-vypracování)
9. [Lokální testování](#lokální-testování)
10. [Příklady k procvičení](#příklady-k-procvičení)
11. [Zdroje](#zdroje)

## Cíle cvičení

1. **Typy proměnných a škály.** Určit u každé proměnné typ (kategoriální, diskrétní,
   spojitá) a měřicí škálu a podle nich zvolit míry, které mají smysl.
2. **Čištění dat.** Stanovit pravidla pro chybějící a nemožné hodnoty před analýzou,
   použít je a výsledek zapsat do protokolu čištění.
3. **Míry polohy a variability.** Spočítat průměr, výběrový rozptyl a směrodatnou
   odchylku ze vzorců a pomocí stupňů volnosti vysvětlit rozdíl mezi dělením $n - 1$
   a $n$.
4. **Kvantily a robustní míry.** Spočítat kvartily ve dvou konvencích, mezikvartilové
   rozpětí a medián absolutních odchylek a posoudit jejich citlivost na odlehlou hodnotu.
5. **Grafy rozdělení.** Číst histogram, krabicový graf a empirickou distribuční funkci
   a ověřit z nich vypočtené míry.

## Struktura cvičení

```
cv01_descriptive_statistics/
├── cviceni_01.py              celé cvičení: nastavení, funkce (úkoly), fáze 1–6, main
├── README.md
├── requirements.txt
├── pytest.ini
├── data/
│   ├── measurement_template.csv   měření z hodiny: šablona
│   ├── measurement_example.csv    měření z hodiny: syntetická ukázka
│   ├── make_example.py            skript, který ukázku vyrobil
│   └── own/                       vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_01.py
└── test_data/
    └── reference_cv01.npz     referenční hodnoty pro testy
```

Cvičení je jediný soubor `cviceni_01.py`. Jeho části v pořadí, v jakém jsou v souboru:

| Část `cviceni_01.py` | Obsah | Úkol |
|---|---|---|
| Nastavení | konstanty `DATA_SOURCE`, `PUBLIC_SPECIES`, `QUANTILE_METHOD`, `OUTLIER_FACTOR`, `HIST_BINS` a tolerance kontroly | měnit jen při experimentech |
| Proměnné | typ, škála, jednotka a přípustný rozsah každé proměnné | ne |
| Studentské funkce | `clean_values` | ano (blok 1) |
| | `mean`, `var` | ano (blok 2) |
| | `quantile`, `iqr`, `mad` | ano (blok 3) |
| Rozšiřující úkoly | `trimmed_mean`, `skewness`, `frequency_mean_var` | nepovinné |
| Předvyplněné pomocné funkce | načtení dat, grafy, kontrola funkcí, hlášky | ne |
| Fáze pipeline a `main` | jízdní řád cvičení | ne |

Neupravujte předvyplněné části souboru `cviceni_01.py` ani testy; konstanty nastavení
měňte podle *Experimentů* a pak je vraťte na výchozí hodnoty.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_01.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_01.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_01.py
```

Pipeline proběhne až do konce i s nedokončenými úkoly. Nedokončený úkol vypíše hlášku
`[NENI HOTOVO] Úkol: …`; fáze, která funkci volá, a fáze na ní závislé se přeskočí
(`[PRESKOCENO]`), nezávislé fáze pokračují. Výpočet, který potřebuje nedokončenou funkci,
tedy neproběhne, dokud ji nedoplníte. Chyba v implementaci (jiná výjimka než
`NotImplementedError`) se vypíše jako `[CHYBA IMPLEMENTACE] <typ>: <zpráva>`. Grafy se
ukládají do `graphs/`. Čísla ve výpisu pipeline jsou s desetinnou tečkou (formát
Pythonu), v grafech s desetinnou čárkou.

## Knihovna spst-lib

Během semestru si budujete vlastní knihovnu statistických funkcí `spst-lib`. Každé
cvičení do ní přidá funkce, které napíšete podle vzorců z teorie; pozdější cvičení je
volají místo hotových funkcí `scipy`. Na konci semestru tak máte sadu funkcí, kterým
rozumíte a kterými si můžete ověřit i výpočty na papíře.

V tomto cvičení jsou funkce přímo v souboru `cviceni_01.py`. Ve cvičení 2 vznikne balík
`spst_lib` a pět funkcí z tabulky do jeho modulu `spst_lib\describe.py` zkopírujete;
postup popisuje README cvičení 2 a stránka webu *Jak pracovat se šablonami a knihovnou
spst-lib*.

| Funkce | Výsledek |
|---|---|
| `mean(x)` | výběrový průměr |
| `var(x, ddof=1)` | výběrový rozptyl, dělení $n - 1$ (`ddof=1`) nebo $n$ (`ddof=0`) |
| `quantile(x, q, method="linear")` | výběrový kvantil řádu $q$ v konvenci `"linear"` nebo `"weibull"` |
| `iqr(x, method="linear")` | mezikvartilové rozpětí $Q_3 - Q_1$ |
| `mad(x)` | medián absolutních odchylek od mediánu (bez škálovací konstanty) |

Pipeline počítá vždy vašimi funkcemi; záložní výpočet přes `numpy` nebo `scipy` není.
Fáze 6 (*Kontrola funkcí*) spustí každou funkci na pevných vstupech a porovná výsledek
s hotovou funkcí `numpy` nebo `scipy` se stejnou konvencí. U každé funkce vypíše shodu,
rozdíl nad tolerancí, nebo „není hotová“ s textem úkolu, který chybí.

## Teoretický základ

### 5.1 Typy proměnných a měřicí škály

Proměnná je **kategoriální**, když její hodnoty jsou kategorie (druh tučňáka, dominantní
ruka), a **numerická**, když jsou to čísla s významem velikosti. Numerická proměnná je
**diskrétní**, když nabývá jen oddělených hodnot, typicky počtů (počet sourozenců),
a **spojitá**, když může nabýt libovolné hodnoty z intervalu (délka, hmotnost); spojitou
veličinu omezuje jen rozlišení měřidla.

Měřicí škála určuje, které operace s hodnotami mají smysl:

| Škála | Co lze s hodnotami dělat | Příklad z cvičení | Smysluplné míry polohy |
|---|---|---|---|
| nominální | rozlišit, zda jsou stejné | druh, ostrov, pohlaví, dominantní ruka | modus |
| ordinální | navíc seřadit | stupeň bolesti 0–10 | modus, medián, kvantily |
| intervalová | navíc odečíst (rozdíl má význam), nula je dohodnutá | rok měření, teplota ve °C | navíc průměr |
| poměrová | navíc dělit (podíl má význam), nula je přirozená | délka, hmotnost, počet sourozenců | všechny |

Průměr dominantní ruky ani průměr kódu ostrova smysl nemají, i když je lze zakódovat
čísly. Pořadové číslo měření (`measurement_id`) je identifikátor, ne proměnná k popisu.
Fáze 1 vypíše typ a škálu každé proměnné a četnosti kategoriálních a diskrétních
proměnných včetně počtu chybějících hodnot.

### 5.2 Míry polohy

Pro výběr $x_1, \dots, x_n$ je **výběrový průměr**

$$\bar x = \frac{1}{n} \sum_{i=1}^{n} x_i.$$

**Medián** je prostřední hodnota seřazeného výběru $x_{(1)} \le x_{(2)} \le \dots \le
x_{(n)}$; při sudém $n$ průměr dvou prostředních hodnot. **Modus** je nejčastější
hodnota; u nominální proměnné je jedinou mírou polohy.

Průměr závisí na každé hodnotě, medián jen na pořadí. Příklad: doba čekání devíti
pacientů na vyšetření 57, 62, 66, 68, 70, 73, 75, 81 a 112 min má průměr
$\bar x = 73{,}78$ min a medián 70 min. Bez hodnoty 112 min je průměr 69,00 min;
kdyby se místo 112 zapsalo chybně 1120, průměr by vzrostl na 185,8 min, medián by
zůstal 70 min.

### 5.3 Míry variability

**Výběrový rozptyl** a **směrodatná odchylka** jsou

$$s^2 = \frac{1}{n - 1} \sum_{i=1}^{n} (x_i - \bar x)^2, \qquad s = \sqrt{s^2}.$$

Dělení $n - 1$ dává nestranný odhad rozptylu $\sigma^2$ populace, dělení $n$ (populační
vzorec) ho v průměru podhodnocuje; důvod vysvětlují podsekce *Stupně volnosti*
a *Odvození: proč se dělí n − 1* níže. Funkce `var(x, ddof)` dělí $n - \text{ddof}$;
`ddof=1` je výběrový rozptyl.

> Pozor na výchozí hodnoty knihoven: `numpy.var` a `numpy.std` mají `ddof=0`,
> metody `var` a `std` knihovny `pandas` mají `ddof=1`.

Rozptyl má jednotku na druhou (min²), směrodatná odchylka jednotku dat. Pro dobu čekání
devíti pacientů je $s^2 = 255{,}4$ min² a $s = 15{,}98$ min; bez hodnoty 112 min je
$s = 7{,}559$ min. Jediná vzdálená hodnota tedy směrodatnou odchylku více než
zdvojnásobí. **Rozpětí** $x_{(n)} - x_{(1)}$ závisí jen na dvou krajních hodnotách.

Pro výpočet na kalkulačce ze souhrnů $n$, $\sum x_i$ a $\sum x_i^2$ platí

$$s^2 = \frac{1}{n - 1} \left[ \sum_{i=1}^{n} x_i^2 - \frac{1}{n} \Big( \sum_{i=1}^{n} x_i \Big)^2 \right].$$

U hodnot s velkým společným základem se nejdřív odečte okrouhlá konstanta $c$
(např. $c = 70$ min): rozptyl hodnot $x_i - c$ je stejný jako rozptyl $x_i$, průměr je
o $c$ menší a rozdíl v hranaté závorce se nepočítá z velkých, téměř stejných čísel.

#### Stupně volnosti

**Stupně volnosti** (zkratka df, z anglického *degrees of freedom*) jsou počet
nezávislých údajů, které ve výběru zbývají pro odhad variability poté, co se z týchž dat
odhadly parametry, na kterých vzorec závisí. Výběrový rozptyl potřebuje průměr $\bar x$
spočítaný ze stejných $n$ hodnot, a odchylky od průměru proto mají vždy nulový součet:

$$\sum_{i=1}^{n} (x_i - \bar x) = \sum_{i=1}^{n} x_i - n \bar x = 0.$$

Libovolných $n - 1$ odchylek může vyjít jakkoli, poslední je však jimi určená: je to
součet ostatních s opačným znaménkem. Součet čtverců odchylek ve vzorci pro $s^2$ tedy
obsahuje jen $n - 1$ nezávislých údajů a výběrový rozptyl má $n - 1$ stupňů volnosti.
Každý další parametr odhadnutý z týchž dat ubere jeden stupeň volnosti.

Příklad: hodnoty 9, 11, 13, 13 a 14 ($n = 5$) mají průměr $\bar x = 12$ a odchylky
$-3$, $-1$, $1$, $1$ a $2$. Pátá odchylka plyne ze čtyř prvních: $-(-3 - 1 + 1 + 1) = 2$.
Součet čtverců odchylek je $9 + 1 + 1 + 1 + 4 = 16$, výběrový rozptyl $s^2 = 16/4 = 4$
a $s = 2$; dělení $n$ by dalo $16/5 = 3{,}2$.

Stupně volnosti se v kurzu objevují u testů a intervalů, které místo neznámého rozptylu
používají jeho odhad; kvantil a p-hodnota se pak berou z rozdělení s příslušným počtem
stupňů volnosti. Hlavní výskyty v kurzu:

| Cvičení | Postup | Stupně volnosti | Proč |
|---|---|---|---|
| 1 | výběrový rozptyl $s^2$ | $n - 1$ | z dat se odhaduje průměr $\bar x$ |
| 3, 4 | interval spolehlivosti a t-test pro střední hodnotu; interval a χ² test rozptylu | $n - 1$ | rozptyl jednoho výběru |
| 5 | Studentův t-test dvou nezávislých výběrů | $n_1 + n_2 - 2$ | dva výběry, každý odhaduje svůj průměr |
| 5 | Welchův t-test | Welchovy–Satterthwaiteovy stupně volnosti, obecně neceločíselné (aproximace) | rozptyly výběrů se odhadují zvlášť |
| 5 | párový t-test | $n - 1$, $n$ je počet párů | rozptyl rozdílů v párech |
| 5 | F-test shody rozptylů | $n_1 - 1$ a $n_2 - 1$ | rozptyl každého výběru se odhaduje zvlášť |
| 7 | analýza rozptylu | $k - 1$ a $N - k$ | $k$ skupin, celkem $N$ hodnot |
| 8 | χ² test dobré shody | $k - 1 - m$ | $k$ kategorií s daným součtem četností, $m$ parametrů odhadnutých z dat |
| 8 | χ² test nezávislosti | $(r - 1)(c - 1)$ | volné buňky tabulky $r \times c$ při daných okrajových součtech |
| 9, 10 | test korelace, regresní přímka | $n - 2$ | z dat se odhadují dva parametry přímky |
| 10 | vícenásobná regrese, reziduální stupně volnosti | $n - k - 1$ | z dat se odhaduje $k$ koeficientů prediktorů a úsek |

#### Odvození: proč se dělí n − 1

Předpoklady: $X_1, \dots, X_n$ jsou nezávislé náhodné veličiny se stejnou střední
hodnotou $\mu$ a stejným rozptylem $\sigma^2$; normální rozdělení se nepředpokládá.
Velká písmena ($X_i$, $\bar X$) označují náhodné veličiny, malá ($x_i$, $\bar x$)
pozorované hodnoty; $\mathrm{E}$ značí střední hodnotu a $\mathrm{D}$ rozptyl.
Bez důkazu se přebírá vztah rozptylu a střední hodnoty
$\mathrm{D}(X) = \mathrm{E}(X^2) - [\mathrm{E}(X)]^2$ a rozptyl průměru
$\mathrm{D}(\bar X) = \sigma^2/n$ (cvičení 3, sekce 5.1).

**Krok 1.** Součet čtverců odchylek se rozepíše stejně jako ve vzorci pro výpočet ze
souhrnů výše:

$$\sum_{i=1}^{n} (X_i - \bar X)^2 = \sum_{i=1}^{n} X_i^2 - n \bar X^2.$$

**Krok 2.** Ze vztahu rozptylu a střední hodnoty plyne střední hodnota druhé mocniny
jednoho pozorování i průměru:

$$\mathrm{E}(X_i^2) = \sigma^2 + \mu^2, \qquad \mathrm{E}(\bar X^2) = \frac{\sigma^2}{n} + \mu^2.$$

**Krok 3.** Střední hodnota součtu je součet středních hodnot; dosazením do kroku 1:

$$\mathrm{E}\Big[ \sum_{i=1}^{n} (X_i - \bar X)^2 \Big] = n (\sigma^2 + \mu^2) - n \Big( \frac{\sigma^2}{n} + \mu^2 \Big) = (n - 1)\, \sigma^2.$$

Člen $\mu^2$ se odečte a místo $n \sigma^2$ zbude $(n - 1)\, \sigma^2$: odchylky se
měří od průměru $\bar X$, ne od $\mu$, a průměr leží k datům blíž než $\mu$.

**Krok 4.** Dělení $n - 1$ proto dává nestranný odhad rozptylu, dělení $n$ odhad
v průměru menší:

$$\mathrm{E}\Big[ \frac{1}{n - 1} \sum_{i=1}^{n} (X_i - \bar X)^2 \Big] = \sigma^2, \qquad \mathrm{E}\Big[ \frac{1}{n} \sum_{i=1}^{n} (X_i - \bar X)^2 \Big] = \frac{n - 1}{n}\, \sigma^2.$$

Dělení $n$ podhodnocuje rozptyl v průměru o podíl $1/n$: pro $n = 5$ o pětinu, pro
$n = 10$ o desetinu. Nestranný je odhad rozptylu $s^2$; směrodatná odchylka
$s = \sqrt{s^2}$ odhaduje $\sigma$ v průměru mírně podhodnoceně, protože odmocnina
střední hodnotu nezachovává. Vzorec s dělením $n - 1$ počítá funkce `var(x, ddof=1)`
(úkol 3) a výběrový rozptyl s $n - 1$ stupni volnosti vstupuje do všech postupů
z tabulky výše.

### 5.4 Kvantily a jejich konvence

**Kvantil řádu $q$** ($0 \le q \le 1$) je hodnota, pod kterou leží podíl přibližně $q$
dat. Medián je kvantil řádu 0,5, **dolní a horní kvartil** $Q_1$ a $Q_3$ jsou kvantily
řádů 0,25 a 0,75. U konečného výběru kvantil obvykle padne mezi dvě seřazené hodnoty
a existuje několik konvencí, jak mezi nimi interpolovat. Cvičení používá dvě:
nejdřív se spočítá poloha $h$ v seřazeném výběru (číslováno od 1)

$$h_{\text{linear}} = (n - 1)\,q + 1, \qquad h_{\text{weibull}} = (n + 1)\,q,$$

poloha `weibull` se omezí na interval $[1;\ n]$ a s $k = \lfloor h \rfloor$ (celá část)
je kvantil lineární interpolací sousedních hodnot

$$Q(q) = x_{(k)} + (h - k)\,\big(x_{(k+1)} - x_{(k)}\big).$$

Konvence `linear` je výchozí v `numpy.quantile` a v metodě `quantile` knihovny `pandas`
(v klasifikaci Hyndmana a Fana typ 7), `weibull` je typ 6. Medián je v obou konvencích
stejný, kvartily se liší, a to tím víc, čím je výběr menší.

Doba čekání devíti pacientů ($n = 9$): v konvenci `linear` je pro $Q_1$ poloha
$h = 8 \cdot 0{,}25 + 1 = 3$, tedy $Q_1 = x_{(3)} = 66$ min, a $Q_3 = x_{(7)} = 75$ min.
V konvenci `weibull` je pro $Q_1$ poloha $h = 10 \cdot 0{,}25 = 2{,}5$, tedy
$Q_1 = 62 + 0{,}5 \cdot (66 - 62) = 64$ min, a $Q_3 = 78$ min. Jiné programy
a kalkulačky mohou používat jinou konvenci; před porovnáním výsledků zjistěte kterou.

### 5.5 Robustní míry a odlehlé hodnoty

Míra je **robustní**, když ji jedna nebo několik vzdálených hodnot změní jen málo.
Robustní mírou polohy je medián, robustními mírami variability jsou

$$\mathrm{IQR} = Q_3 - Q_1, \qquad \mathrm{MAD} = \operatorname{med}_i \lvert x_i - \operatorname{med} x \rvert.$$

**Mezikvartilové rozpětí** (IQR) je šířka prostřední poloviny dat. **Medián absolutních
odchylek** (MAD) je medián vzdáleností hodnot od mediánu. Pro data z normálního rozdělení
odhaduje $1{,}4826 \cdot \mathrm{MAD}$ směrodatnou odchylku $\sigma$, protože
$1/\Phi^{-1}(0{,}75) = 1{,}4826$, kde $\Phi^{-1}(0{,}75) = 0{,}674$ je horní kvartil
normovaného normálního rozdělení. Funkce `mad` vrací MAD bez této konstanty, stejně jako
`scipy.stats.median_abs_deviation` s výchozím nastavením.

Hodnota je **odlehlá** podle pravidla $1{,}5 \cdot \mathrm{IQR}$, když leží mimo meze

$$Q_1 - 1{,}5 \cdot \mathrm{IQR} \quad \text{a} \quad Q_3 + 1{,}5 \cdot \mathrm{IQR}.$$

Doba čekání devíti pacientů: v konvenci `linear` je IQR = 9 min a meze jsou 52,5
a 88,5 min, v konvenci `weibull` IQR = 14 min a meze 43 a 99 min; 112 min je odlehlá
v obou konvencích. Medián je 70 min, absolutní odchylky od něj seřazené jsou 0, 2, 3, 4,
5, 8, 11, 13 a 42 min a MAD = 5 min ($1{,}4826 \cdot \mathrm{MAD} = 7{,}413$ min,
zatímco $s = 15{,}98$ min). Medián, IQR ani MAD se nezmění, ani když se 112 přepíše na
1120.

> Odlehlá hodnota není automaticky chyba. Pravidlo ji jen označí; zda jde o chybu
> měření nebo zápisu, nebo o skutečnou neobvyklou hodnotu, se ověří (sekce 5.7). Metody
> hledání odlehlých hodnot podrobně probírá cvičení 2.

### 5.6 Grafy rozdělení

Fáze 5 kreslí tři grafy jedné numerické proměnné (`graphs\describe_public.png`, nebo
`graphs\describe_board.png`):

- **Histogram:** osa $x$ je rozdělená na třídy (intervaly) stejné šířky, výška sloupce je
  počet hodnot ve třídě. Tvar histogramu závisí na počtu tříd: málo tříd skryje
  podrobnosti, příliš mnoho tříd ukazuje náhodný šum. Výchozí pravidlo `"auto"` knihovny
  `numpy` volí menší z šířek tříd podle pravidel Sturgesova a Freedmanova–Diaconisova.
  Svislá čárkovaná čára je průměr.
- **Krabicový graf:** krabice sahá od $Q_1$ do $Q_3$, čára uvnitř je medián, vousy
  sahají k nejvzdálenější hodnotě uvnitř mezí $Q_1 - 1{,}5 \cdot \mathrm{IQR}$
  a $Q_3 + 1{,}5 \cdot \mathrm{IQR}$ a body za vousy jsou odlehlé hodnoty. Graf kreslí
  knihovna `matplotlib` s kvartily v konvenci `linear`.
- **Empirická distribuční funkce:** $\hat F(x)$ je podíl hodnot výběru, které jsou
  menší nebo rovny $x$ (vzorec níže).

$$\hat F(x) = \frac{\#\{i : x_i \le x\}}{n}.$$

Empirická distribuční funkce je schodovitá funkce, která v každé hodnotě výběru vyskočí
o $1/n$ (o násobek $1/n$ u opakované hodnoty). Medián a kvartily lze odečíst jako hodnoty
$x$, kde $\hat F$ dosáhne 0,5, 0,25 a 0,75. Na rozdíl od histogramu nezávisí na volbě
tříd.

### 5.7 Čištění dat

Data se čistí podle pravidel stanovených **před** analýzou, ne podle toho, jak vychází
výsledek. Rozlišují se tři druhy problematických hodnot:

1. **Chybějící hodnota** (prázdná buňka, v Pythonu `NaN`): údaj nebyl změřen nebo
   zapsán, nebo ho měřená osoba odmítla uvést. Do výpočtu nevstupuje; počet chybějících
   hodnot se uvede a u každé míry se uvádí $n$, ze kterého je spočítaná. Chybějící
   hodnotu nenahrazujte odhadem (např. průměrem), pokud k tomu není zapsaný důvod.
2. **Nemožná hodnota** leží mimo přípustný rozsah daný povahou veličiny nebo protokolem
   měření (záporná délka, délka chodidla 265 cm, 2,5 sourozence). Je to chyba měření
   nebo zápisu. Opraví se jen tehdy, když je správná hodnota zřejmá z původního záznamu
   (např. z papírového zápisu); jinak se vynechá a zapíše do protokolu.
3. **Odlehlá hodnota** je možná, ale od ostatních vzdálená (sekce 5.5). Nevynechává se
   automaticky: označí se, ověří a rozhodnutí se zapíše.

**Protokol čištění** zapisuje pravidla (přípustný rozsah každé proměnné, zacházení
s chybějícími a odlehlými hodnotami) a jejich výsledek: počet záznamů, počet chybějících
a nemožných hodnot, počet ponechaných hodnot a seznam vynechaných hodnot s důvodem. Fáze 2
tento protokol vypíše. Přípustné rozsahy jsou v souboru `cviceni_01.py` u popisu
proměnných: u tučňáků nezáporné délky a hmotnost, u měření z hodiny délka chodidla
10–40 cm a počet sourozenců celé číslo 0–20.

## Měření

Na první hodině se měří přímo ve třídě (10 minut): délka chodidla, dominantní ruka
a počet sourozenců, každý údaj od jednoho dobrovolníka, zhruba 10 osob. Tři proměnné
jsou tří typů (spojitá, kategoriální, diskrétní), na tabuli se z nich spočítají míry
z *Teoretického základu* a Python pak spočítá totéž. Obecné zásady měření (souhlas
měřené osoby, anonymizace, kvalita a zápis dat) uvádí stránka webu předmětu *Praktická
měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Počet sourozenců je
osobní údaj a uvádí se dobrovolně: kdo ho uvést nechce, nic nezdůvodňuje a v tabulce
zůstane prázdná buňka (chybějící hodnota, sekce 5.7). Naměřená data se nenahrávají do
repozitáře ani jinam.

### Délka chodidla, dominantní ruka a počet sourozenců (popisná statistika)

**Otázka a pravidla (předem).** Popisuje se skupina: jaká je typická délka chodidla
a jak se mezi osobami liší, jak často je dominantní levá ruka a kolik sourozenců osoby
ve skupině typicky mají. Test hypotézy se v tomto cvičení neprovádí. Před měřením se na
tabuli zapíšou pravidla čištění: délka chodidla v rozsahu 10–40 cm, dominantní ruka `L`
nebo `P`, počet sourozenců celé číslo 0–20, prázdná buňka je chybějící hodnota.

**Měření na hodině (10 minut).** Měří se dvojice dobrovolník a měřič, každý
dobrovolník jednou (asi 1 minuta na osobu).

- Pomůcky: svinovací metr nebo pravítko 30 cm, list papíru A4, tužka.
- Dobrovolník se postaví bez obuvi patou ke zdi na list papíru; měřič označí tužkou
  nejvzdálenější bod palce (nebo druhého prstu, je-li delší) a změří vzdálenost od zdi
  ke značce s rozlišením 0,5 cm. Měří se pravá noha u všech osob.
- Dobrovolník uvede dominantní ruku (ruka, kterou píše: `L` levá, `P` pravá) a počet
  sourozenců (celé číslo, nebo nic).

**Jednotky a očekávaný rozsah.** Délka chodidla v centimetrech s rozlišením 0,5 cm.
Očekávaný rozsah se nepřebírá z normy, odvodí se z prvních měření skupiny (v syntetické
ukázce `measurement_example.csv` je 24,0–29,0 cm); hodnotu, která se od ostatních
výrazně liší, před zápisem přeměřte; hodnota mimo 10–40 cm je nemožná. Počet sourozenců je bez jednotky, celé nezáporné číslo.

**Zdroje chyb.** Poloha paty u zdi, sklon tužky při označení, zaokrouhlení na 0,5 cm,
punčochy nebo ponožky, chybný zápis (posunutá desetinná čárka: 2,6 nebo 265 místo
26,5 cm; zapsaná čárka místo tečky v souboru CSV).

**Alternativní způsoby měření.** Pravítko nebo svinovací metr položený na podlahu podél
chodidla s patou opřenou o kolmou hranu (krabici, knihu); obkreslení chodidla na papír
a měření obrysu. Jiný způsob nebo jiné rozlišení se zapíše k datům.

**Zápis:** `data/measurement_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `foot_length_cm` | délka chodidla | cm |
| `dominant_hand` | dominantní ruka: `L` (levá), nebo `P` (pravá) | — |
| `siblings` | počet sourozenců; prázdná buňka = neuvedeno | — |

### Zápis do Pythonu

Zkopírujte šablonu do adresáře `data\own\` pod názvem `measurement.csv` a doplňte
hodnoty z tabule (jeden řádek na osobu, desetinná tečka):

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_template.csv data\own\measurement.csv
```

Na začátku souboru `cviceni_01.py` nastavte `DATA_SOURCE = "board"` a výsledek pipeline
porovnejte s výpočtem na tabuli. Dokud soubor `data\own\measurement.csv` neexistuje,
pipeline použije syntetickou ukázku a vypíše upozornění. Adresář `data\own\` je
v `.gitignore`.

Kontrola zpracování: bez vlastního souboru vypíše pipeline s `DATA_SOURCE = "board"` pro
ukázku délky chodidla $n = 10$, průměr 26,20 cm, $s = 1{,}844$ cm a medián 26,00 cm.

## Data

**Palmer Penguins** (`palmerpenguins.load_penguins()`, balík `palmerpenguins` 0.1.6, data
jsou jeho součástí): 344 dospělých tučňáků tří druhů (Adelie 152, Chinstrap 68,
Gentoo 124) z ostrovů Biscoe, Dream a Torgersen v souostroví Palmer poblíž stanice
Palmer (Antarktida), měřených v letech 2007–2009. Proměnné: `species` (druh), `island` (ostrov), `bill_length_mm` a
`bill_depth_mm` (délka a hloubka zobáku, mm), `flipper_length_mm` (délka ploutve, mm),
`body_mass_g` (hmotnost, g), `sex` (pohlaví) a `year` (rok měření). U dvou tučňáků
(jeden Adelie, jeden Gentoo) chybějí všechna čtyři tělesná měření a u 11 tučňáků pohlaví.
Výchozí nastavení `PUBLIC_SPECIES = "Adelie"` popisuje jen druh Adelie: míry spočítané ze
směsi druhů popisují směs, ne žádný z druhů (*Experimenty*).

- **Citace:** Horst, A. M., Hill, A. P., Gorman, K. B. (2020): palmerpenguins: Palmer
  Archipelago (Antarctica) penguin data. R package version 0.1.0.
  doi:10.5281/zenodo.3960218. Data: Gorman, K. B., Williams, T. D., Fraser, W. R.
  (2014): Ecological Sexual Dimorphism and Environmental Variability within a Community
  of Antarctic Penguins (Genus *Pygoscelis*). *PLoS ONE* 9(3): e90081,
  https://doi.org/10.1371/journal.pone.0090081.
- **Licence:** data CC0 (podle balíku: „Data are available by CC-0 license in
  accordance with the Palmer Station LTER Data Policy and the LTER Data Access Policy
  for Type I data“); balík `palmerpenguins` je pod licencí MIT. Data se v tomto
  repozitáři nešíří, načítají se z nainstalovaného balíku.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_example.csv` | 10 syntetických záznamů měření z hodiny, u jednoho chybí počet sourozenců | `data/make_example.py`, seed 20261210: délka chodidla z N(25,5; 1,8²) zaokrouhlená na 0,5 cm, dominantní ruka `P` nebo `L` s pravděpodobnostmi 0,9 a 0,1, počet sourozenců z Poissonova rozdělení se střední hodnotou 1,2 |
| `data/own/` | vlastní měření | není v repozitáři |

## Pokyny k vypracování

Všechny úkoly jsou v souboru `cviceni_01.py` v sekci *Studentské funkce*. Každá funkce
má docstring se vzorcem a odkazem do *Teoretického základu*; kontroly vstupu jsou
předvyplněné. Doplňte kód místo řádku `raise NotImplementedError("Úkol: …")`.

### Blok 1: čištění dat (`clean_values`)

**Úkol 1 – funkce `clean_values`.** Čištění jedné proměnné podle sekce 5.7.

1. Chybějící hodnoty (`numpy.isnan`) spočítejte a vynechejte.
2. Ze zbylých hodnot označte jako nemožné ty, které leží mimo interval
   $[\text{low};\ \text{high}]$ (meze jsou přípustné), a při `integer=True` také ty,
   které nejsou celé číslo.
3. Vraťte `CleanedValues(values, missing, impossible)`: ponechané hodnoty v původním
   pořadí, počet chybějících a pole nemožných hodnot. Odlehlé hodnoty se zde
   nevynechávají.
4. Kontrola: pro hodnoty 25, NaN, 2,6, 265 a 24,5 s rozsahem $[10;\ 40]$ zůstanou
   hodnoty 25 a 24,5, chybí jedna a nemožné jsou 2,6 a 265. Fáze 2 pak pro druh Adelie
   vypíše u každé numerické proměnné 152 záznamů, 1 chybějící a 151 ponechaných hodnot.

### Blok 2: průměr a rozptyl (`mean`, `var`)

**Úkol 2 – funkce `mean`.** Výběrový průměr podle sekce 5.2 (součet a počet hodnot,
ne `numpy.mean`).

**Úkol 3 – funkce `var`.** Výběrový rozptyl podle sekce 5.3 s dělením $n - \text{ddof}$.

Kontrola: pro dobu čekání devíti pacientů (sekce 5.2) je $\bar x = 73{,}78$ min,
$s^2 = 255{,}4$ min² s `ddof=1` a $227{,}1$ min² s `ddof=0`. Fáze 3 vypíše pro délku
ploutve druhu Adelie průměr 190,0 mm a $s = 6{,}539$ mm.

### Blok 3: kvantily a robustní míry (`quantile`, `iqr`, `mad`)

**Úkol 4 – funkce `quantile`.** Kvantil podle sekce 5.4.

1. Seřaďte výběr (`numpy.sort` vrací seřazenou kopii, vstup se nemění).
2. Spočítejte polohu $h$ podle konvence a omezte ji na interval $[1;\ n]$.
3. Interpolujte mezi $x_{(k)}$ a $x_{(k+1)}$; pozor, pole v Pythonu se indexují od 0,
   hodnota $x_{(k)}$ je tedy prvek s indexem $k - 1$. Pro $h = n$ další hodnota není
   a výsledek je $x_{(n)}$.

**Úkol 5 – funkce `iqr`.** $Q_3 - Q_1$ funkcí `quantile` se stejnou konvencí.

**Úkol 6 – funkce `mad`.** Medián absolutních odchylek od mediánu, oba mediány funkcí
`quantile(·, 0.5)` (sekce 5.5).

Kontrola: pro dobu čekání devíti pacientů vyjde $Q_1 = 66$ a $Q_3 = 75$ min v konvenci
`linear`, $Q_1 = 64$ a $Q_3 = 78$ min v konvenci `weibull` a MAD = 5 min.
Fáze 4 označí u druhu Adelie jako odlehlé hloubku zobáku 21,5 mm a délky ploutve 172
a 210 mm. Fáze 5 uloží graf `graphs\describe_public.png` a fáze 6 musí u všech pěti
funkcí hlásit shodu.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího nastavení na začátku `cviceni_01.py`.

| Změna na začátku `cviceni_01.py` | Co sledovat |
|---|---|
| `PUBLIC_SPECIES = None` | všech 342 tučňáků s měřením: délka ploutve má průměr 200,9 mm a $s = 14{,}06$ mm (Adelie 190,0 a 6,539 mm), IQR = 23 mm; histogram má dva vrcholy (směs druhů) a odlehlá hodnota žádná, odlehlé hodnoty jednotlivých druhů ve směsi zaniknou |
| `PUBLIC_SPECIES = "Gentoo"` | odlehlá délka zobáku 59,6 mm (meze 38,925 a 55,925 mm) |
| `PUBLIC_SPECIES = "Chinstrap"` | žádné chybějící hodnoty; odlehlé hmotnosti 2700 a 4800 g; $Q_1$ hmotnosti 3487,5 g (`linear`) a 3462,5 g (`weibull`), výpis 3488 a 3462 g (4 platné číslice, přesná pětka se zaokrouhlí k sudé číslici) |
| `QUANTILE_METHOD = "weibull"` | meze pro délku zobáku druhu Adelie 30,55 a 46,95 mm místo 30,75 a 46,75 mm; označené hodnoty se nezmění |
| `OUTLIER_FACTOR = 3` | žádná odlehlá hodnota; meze pro hloubku zobáku 13,00 a 23,50 mm |
| `HIST_BINS = 5` | histogram délky ploutve s 5 třídami místo 12 (`"auto"`): tvar rozdělení je hrubší |
| `DATA_SOURCE = "board"` | ukázka měření z hodiny: délka chodidla $Q_1 = 24{,}625$ cm (`linear`) a $24{,}5$ cm (`weibull`), $Q_3 = 27{,}875$ a $28{,}5$ cm; počet sourozenců $n = 9$ (jedna chybějící hodnota), průměr 1,444 |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–3 hotové. Funkce jsou v `cviceni_01.py`
v sekci *Rozšiřující úkoly*; pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `trimmed_mean`.** Useknutý průměr: z každého konce seřazeného výběru
se vynechá $\lfloor \text{proportion} \cdot n \rfloor$ hodnot a ze zbytku se spočítá
průměr funkcí `mean`. Kontrola: pro dobu čekání devíti pacientů s podílem 0,2 se vynechá
jedna hodnota z každého konce a useknutý průměr je 70,71 min; s podílem 0,1 se nevynechá
nic ($\lfloor 0{,}9 \rfloor = 0$) a výsledek je průměr 73,78 min.

**Úkol R2 – funkce `skewness`.** Výběrová šikmost

$$g_1 = \frac{m_3}{m_2^{3/2}}, \qquad m_k = \frac{1}{n} \sum_{i=1}^{n} (x_i - \bar x)^k.$$

Kladná šikmost znamená delší pravý konec rozdělení. Kontrola: doba čekání devíti
pacientů má $g_1 = 1{,}596$ (vliv hodnoty 112 min).

**Úkol R3 – funkce `frequency_mean_var`.** Průměr a rozptyl z tabulky četností: hodnota
$x_j$ se vyskytuje $n_j$-krát, $n = \sum n_j$,

$$\bar x = \frac{1}{n} \sum_j n_j x_j, \qquad s^2 = \frac{1}{n - 1} \sum_j n_j (x_j - \bar x)^2.$$

Kontrola: četnosti počtu sourozenců z ukázky (0 sourozenců 1krát, 1 sourozenec 5krát,
2 sourozenci 1krát, 3 sourozenci 2krát) dávají $\bar x = 1{,}444$ a $s^2 = 1{,}028$
jako funkce `mean` a `var` na původních hodnotách.

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestSettings` | konstanty nastavení a odmítnutí neplatných hodnot se jménem konstanty |
| `TestData` | šablona a ukázková data, náhrada vlastních dat ukázkou, chybný soubor, data Palmer Penguins |
| `TestClean` | čištění dat (úkol 1) |
| `TestDescribe` | průměr, rozptyl, kvantily v obou konvencích, IQR a MAD (úkoly 2–6) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestFunctionCheck` | kontrola funkcí (fáze 6): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: oba zdroje dat, nastavení odlehlých hodnot, přeskočení přesně závislých fází při nedokončené funkci, chybná data, chybné nastavení |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`). `FAILED` znamená chybný
výsledek. `ERROR` znamená, že se test nespustil, protože se nenačetl soubor
`cviceni_01.py` (např. syntaktická chyba; `python cviceni_01.py` ji vypíše s číslem
řádku). Testy porovnávají výsledky s hodnotami v `test_data/reference_cv01.npz`, které
jsou spočítané přesně (racionální aritmetikou) podle vzorců ze sekcí 5.2–5.5 a ověřené
proti `numpy` a `scipy`; tolerance je $10^{-12}$ relativně. Spusťte také
`python cviceni_01.py` a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani
`[CHYBA …]`.

Očekávané výsledky výchozího nastavení (druh Adelie) a ukázky měření z hodiny
(4 platné číslice; kvartily, které vyjdou přesně, jsou uvedené celé):

| Veličina | délka ploutve, Adelie | hmotnost, Adelie | délka chodidla, ukázka |
|---|---|---|---|
| záznamů; chybějících | 152; 1 | 152; 1 | 10; 0 |
| $n$ po čištění | 151 | 151 | 10 |
| průměr | 190,0 mm | 3701 g | 26,20 cm |
| $s$ | 6,539 mm | 458,6 g | 1,844 cm |
| medián | 190 mm | 3700 g | 26 cm |
| $Q_1$; $Q_3$ (`linear`) | 186; 195 mm | 3350; 4000 g | 24,625; 27,875 cm |
| $Q_1$; $Q_3$ (`weibull`) | 186; 195 mm | 3350; 4000 g | 24,5; 28,5 cm |
| IQR (`linear`) | 9 mm | 650 g | 3,25 cm |
| MAD | 5 mm | 300 g | 1,5 cm |
| odlehlé hodnoty (1,5·IQR, `linear`) | 172 a 210 mm | žádné | žádné |

Délka ploutve druhu Adelie je souměrně rozložená kolem 190 mm: průměr a medián se
shodují a $1{,}4826 \cdot \mathrm{MAD} = 7{,}413$ mm je blízko $s = 6{,}539$ mm. Dvě
označené hodnoty 172 a 210 mm leží těsně za mezemi 172,5 a 208,5 mm; jsou to možné
délky, v datech zůstávají a pravidlo je jen označuje k ověření. U velkých výběrů se
kvartily obou konvencí liší málo (u délky ploutve a hmotnosti vůbec), u ukázky s $n = 10$
se horní kvartil liší o 0,625 cm. Míry popisují tento výběr; zobecnění na populaci
tučňáků (odhad s nejistotou) je tématem cvičení 3.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 1: Data a popisná statistika](../../examples/ex01_descriptive_statistics.md) (typy
proměnných, průměr a rozptyl ze souhrnů, kvartily ve dvou konvencích, robustní míry,
protokol čištění, čtení grafů a výstupu programu).

## Zdroje

- Horst, A. M., Hill, A. P., Gorman, K. B. (2020): palmerpenguins: Palmer Archipelago
  (Antarctica) penguin data. R package version 0.1.0. doi:10.5281/zenodo.3960218.
- Gorman, K. B., Williams, T. D., Fraser, W. R. (2014): Ecological Sexual Dimorphism and
  Environmental Variability within a Community of Antarctic Penguins (Genus
  *Pygoscelis*). *PLoS ONE* 9(3): e90081, https://doi.org/10.1371/journal.pone.0090081.
- Hyndman, R. J., Fan, Y. (1996): Sample quantiles in statistical packages. *The
  American Statistician* 50(4), s. 361–365,
  https://doi.org/10.1080/00031305.1996.10473566 (klasifikace konvencí kvantilů).
- Metodika měření: materiály předmětu SPST.
