# Cvičení 7: ANOVA a neparametrické testy

Cvičení navazuje na dvouvýběrové testy ze cvičení 5 a na mnohonásobné testování ze
cvičení 6. Porovnává střední hodnotu jedné veličiny ve více skupinách jednofaktorovou
analýzou rozptylu (ANOVA): tabulka součtů čtverců, F-test, míra účinku $\eta^2$, ověření
předpokladů a Tukeyho metoda pro dvojice skupin. Druhá polovina cvičení zavádí pořadové
(neparametrické) testy: pořadí se shodami, znaménkový test, Wilcoxonův test
jednovýběrový a párový, Mannův–Whitneyův test a Kruskalův–Wallisův test, a simulací
ukazuje, kdy je neparametrický test vhodnější než t-test. Data jsou hmotnost tří druhů
tučňáků (Palmer Penguins), rozměry květů kosatců (Iris) a vlastní měření doletu ve třech
skupinách. Do knihovny `spst-lib` přibývají moduly `anova` a `nonparametric`.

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

1. **Analýza rozptylu.** Rozložit celkovou variabilitu na část mezi skupinami a uvnitř
   skupin, sestavit tabulku ANOVA (SS, df, MS, F, p) i ze souhrnů skupin a rozhodnout
   o shodě středních hodnot.
2. **Míra účinku a předpoklady.** Spočítat $\eta^2$, ověřit normalitu ve skupinách a na
   reziduích a shodu rozptylů a posoudit, co porušení předpokladů znamená.
3. **Párová porovnání.** Vyložit Tukeyho metodu a rozdíl mezi celkovým F-testem
   a porovnáním dvojic skupin.
4. **Pořadí a shody.** Přidělit pořadí s průměrnými pořadími shod a vysvětlit, proč
   pořadové testy nezávisí na tvaru rozdělení.
5. **Pořadové testy.** Provést znaménkový test, Wilcoxonův test jednovýběrový a párový,
   Mannův–Whitneyův a Kruskalův–Wallisův test s přesným rozdělením i normální
   aproximací a rozlišit konvence statistik.
6. **Volba testu.** Simulací porovnat hladinu a sílu t-testu, Wilcoxonova a znaménkového
   testu pro normální rozdělení a rozdělení s těžšími chvosty.

## Struktura cvičení

```
cv07_anova_nonparametric/
├── cviceni_07.py              vstupní skript = jízdní řád (fáze 1–6 a main)
├── config.yaml                veškeré nastavení (data, α, simulace, seed, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── anova_analysis.py      souhrny skupin, předpoklady, ANOVA, Tukey
│   ├── rank_analysis.py       Kruskal–Wallis, párové Mannovy–Whitneyovy testy
│   ├── simulation.py          t-test proti pořadovým testům simulací (úkol)
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr a rozptyl (ze cvičení 2)
│   ├── tables.py              kritické hodnoty a p-hodnota (ze cvičení 5)
│   ├── onesample.py           jednovýběrový t-test (ze cvičení 4)
│   ├── power.py               binomický test (ze cvičení 6)
│   ├── anova.py               tabulka ANOVA a η² (nový modul, úkoly)
│   └── nonparametric.py       pořadí a pořadové testy (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              Palmer Penguins, Iris, dolet ve skupinách
│   └── plotting.py            skupiny, Q-Q graf reziduí, podíly zamítnutí
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravka výsledku simulace
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 6)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_template.csv   šablona: skupina a dolet
│   ├── measurement_example.csv    syntetická ukázka (3 skupiny po 4)
│   ├── make_example.py            skript, který ukázku vyrobil
│   └── own/                       vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_07.py
└── test_data/
    └── reference_cv07.npz     referenční hodnoty pro testy a fázi 6
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py` | `mean`, `var` | zkopírovat ze cvičení 2 |
| `spst_lib/tables.py` | `critical_value`, `p_value`; předvyplněné `distribution`, `quantile`, `critical_table`, `format_critical_table` | zkopírovat ze cvičení 5 |
| `spst_lib/onesample.py` | `ttest_1samp` | zkopírovat ze cvičení 4 |
| `spst_lib/power.py` | `binomtest`; předvyplněné `binom_pmf` | zkopírovat ze cvičení 6 |
| `spst_lib/anova.py` | `sum_of_squares`, `f_test`, `eta_squared`; předvyplněné `anova_summary`, `f_oneway`, `format_anova_table` | ano (blok 1) |
| `spst_lib/nonparametric.py` | `rankdata`, `sign_test`, `wilcoxon`, `mannwhitneyu`, `kruskal`; předvyplněné `tie_term`, `signed_rank_pmf`, `rank_sum_pmf`, `exact_pvalue`, `normal_pvalue` | ano (bloky 2 a 3) |
| `src/simulation.py` | `LocationStudy.replicate`; předvyplněné `draw`, `exact_levels` | ano (blok 4) |
| `src/extensions.py` | `welch_anova`, `dunn`, `friedman` | nepovinné (rozšiřující úkoly) |
| `src/anova_analysis.py`, `src/rank_analysis.py`, `spst_lib/core.py` | postup analýzy, přepravky výsledků | ne |
| `dataio/`, `utils/`, `cviceni_07.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_07.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_07.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_07.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_07.py
```

Pipeline proběhne až do konce i s nedokončenými úkoly. Nedokončený úkol vypíše hlášku
`[NENI HOTOVO] Úkol: …`; fáze, která funkci volá, a fáze na ní závislé se přeskočí
(`[PRESKOCENO]`), nezávislé fáze pokračují. Výpočet, který potřebuje nedokončenou funkci,
tedy neproběhne, dokud ji nedoplníte. Chyba v implementaci (jiná výjimka než
`NotImplementedError`) se vypíše jako `[CHYBA IMPLEMENTACE] <typ>: <zpráva>`. Grafy se
ukládají do `graphs/`. Čísla ve výpisu pipeline jsou s desetinnou tečkou (formát
Pythonu), v grafech s desetinnou čárkou. Simulace s výchozím nastavením trvá několik
sekund.

## Knihovna spst-lib

Princip knihovny `spst-lib` je popsán ve cvičení 2 a na stránce webu *Jak pracovat se
šablonami a knihovnou spst-lib*. Toto cvičení volá čtyři moduly z předchozích cvičení
a přidává dva nové:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `describe.py` | cvičení 2 | `mean(x)`<br>`var(x, ddof=1)` |
| `tables.py` | cvičení 5 (s rozdělením F) | `critical_value(dist, alpha, alternative, df)`<br>`p_value(dist, statistic, alternative, df)` |
| `onesample.py` | cvičení 4 | `ttest_1samp(x, popmean, alternative)` |
| `power.py` | cvičení 6 | `binomtest(k, n, p, alternative)` |
| `anova.py` | nový | `sum_of_squares(nobs, means, variances)`<br>`f_test(ss_between, ss_within, n_groups, n_total)`<br>`eta_squared(ss_between, ss_within)`<br>`f_oneway(*groups)` |
| `nonparametric.py` | nový | `rankdata(x)`<br>`sign_test(x, y, alternative)`<br>`wilcoxon(x, y, alternative, method)`<br>`mannwhitneyu(x, y, alternative, method)`<br>`kruskal(*groups)` |

Moduly z předchozích cvičení jsou v šabloně jako stuby stejného tvaru; zkopírujte do nich
své funkce (*Pokyny k vypracování*, *Předpoklad*). Funkci `rankdata` budete potřebovat
znovu ve cvičení 9 (Spearmanův koeficient).

Funkce nových modulů mají výsledky jako `scipy.stats`: `f_oneway` vrací přepravku
`AnovaTable` se statistikou a p-hodnotou jako `scipy.stats.f_oneway` a navíc se součty
čtverců a stupni volnosti; pořadové testy vracejí `RankTestResult` (`statistic`,
`pvalue`) jako `scipy.stats.wilcoxon` a `mannwhitneyu`, znaménkový test
`BinomTestResult` binomického testu a Kruskalův–Wallisův test `HypothesisResult`
(`statistic`, `df`, `pvalue`). Konvence statistik a p-hodnot popisují sekce 5.8 až 5.10.
Přepravky jsou v `spst_lib/core.py`.

Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scipy` není. Fáze 6
(*Kontrola knihovny*) spustí každou funkci knihovny na pevných vstupech uložených
v `test_data/reference_cv07.npz` a porovná výsledek s hotovou funkcí `scipy.stats`, kde
ji `scipy` má (`tmean`, `tvar`, `ttest_1samp`, `binomtest`, `f_oneway`, `rankdata`,
`wilcoxon`, `mannwhitneyu`, `kruskal`), jinak s uloženými čísly (kritické hodnoty
a p-hodnoty; součty čtverců, F-test a $\eta^2$ ze `statsmodels`). U každé funkce vypíše
shodu, rozdíl nad tolerancí, nebo „není hotová“ s textem úkolu, který chybí. Ve
`spst_lib` se ze `scipy.stats` používají jen distribuční funkce, kvantily
a pravděpodobnosti binomického rozdělení, nikoli hotové testy.

## Teoretický základ

### 5.1 Jednofaktorová analýza rozptylu

Veličina se měří v $k$ skupinách (úrovních jednoho faktoru): skupina $j$ má $n_j$ hodnot
$x_{1j}, \dots, x_{n_j j}$, celkem je $N = \sum_j n_j$ hodnot. Model předpokládá, že
hodnoty skupiny $j$ jsou nezávislé a mají rozdělení $N(\mu_j; \sigma^2)$ se stejným
rozptylem ve všech skupinách. Hypotézy jsou

$$H_0\colon \mu_1 = \mu_2 = \dots = \mu_k, \qquad H_1\colon \text{aspoň dvě střední hodnoty se liší}.$$

Proč ne $\binom{k}{2}$ dvouvýběrových t-testů: každý test má hladinu $\alpha$ a pro tři
skupiny jsou to tři testy, takže pravděpodobnost aspoň jednoho chybného zamítnutí
přesáhne $\alpha$ (cvičení 6). Analýza rozptylu odpoví jedním testem na otázku, zda se
střední hodnoty liší vůbec; které dvojice se liší, řeší až párová porovnání (sekce 5.5).
Pro dvě skupiny je analýza rozptylu totéž co Studentův t-test: $F = t^2$ a p-hodnoty se
rovnají.

### 5.2 Tabulka analýzy rozptylu

Celkový průměr je $\bar x = \frac{1}{N}\sum_j n_j \bar x_j$, kde $\bar x_j$ je průměr
skupiny $j$. Celková variabilita se rozkládá na dvě části:

$$\underbrace{\sum_j \sum_i (x_{ij} - \bar x)^2}_{SS_T} = \underbrace{\sum_j n_j (\bar x_j - \bar x)^2}_{SS_A} + \underbrace{\sum_j \sum_i (x_{ij} - \bar x_j)^2}_{SS_E}.$$

$SS_A$ (součet čtverců mezi skupinami, faktor A) měří, jak se liší průměry skupin,
$SS_E$ (uvnitř skupin, reziduální) rozptýlení hodnot kolem průměru vlastní skupiny.
Protože $\sum_i (x_{ij} - \bar x_j)^2 = (n_j - 1) s_j^2$, stačí ke všemu souhrny skupin
$n_j$, $\bar x_j$ a $s_j^2$:

$$SS_E = \sum_j (n_j - 1)\, s_j^2.$$

Součty čtverců se dělí stupni volnosti (pojem vysvětluje cvičení 1, sekce 5.3, podsekce
*Stupně volnosti*) a vznikají střední čtverce (MS):

| Zdroj variability | SS | df | MS | F |
|---|---|---|---|---|
| mezi skupinami (A) | $SS_A$ | $k - 1$ | $MS_A = SS_A/(k-1)$ | $F = MS_A/MS_E$ |
| uvnitř skupin (E) | $SS_E$ | $N - k$ | $MS_E = SS_E/(N-k)$ | |
| celkem (T) | $SS_T$ | $N - 1$ | | |

$MS_E$ je sdružený odhad rozptylu $\sigma^2$ (zobecnění sdruženého rozptylu ze cvičení 5)
a platí vždy; $MS_A$ odhaduje $\sigma^2$ jen při platné $H_0$, jinak je v průměru větší.
Při platné $H_0$ má statistika $F$ Fisherovo–Snedecorovo rozdělení $F(k-1;\ N-k)$.
Test je pravostranný: $H_0$ se zamítá pro velké $F$, tj. pro $F \ge F_{1-\alpha}(k-1;\ N-k)$,
p-hodnota je $P(F \ge F_{\text{poz}})$. Malé $F$ (průměry skupin bližší, než odpovídá
rozptylu uvnitř skupin) žádnou alternativu nepodporuje.

### 5.3 Míra účinku η²

Výsledek F-testu závisí na rozsahu skupin: při velkém $N$ vyjde významný i zanedbatelný
rozdíl. Velikost účinku popisuje podíl variability vysvětlený skupinami

$$\eta^2 = \frac{SS_A}{SS_T} = \frac{SS_A}{SS_A + SS_E}, \qquad 0 \le \eta^2 \le 1.$$

$\eta^2 = 0$, když mají všechny skupiny stejný průměr; $\eta^2 = 1$, když jsou hodnoty
uvnitř každé skupiny stejné. Výběrové $\eta^2$ účinek v populaci mírně nadhodnocuje,
zvlášť u malých skupin. Výsledek analýzy rozptylu se uvádí s $F$, oběma stupni volnosti,
p-hodnotou a $\eta^2$, například $F(2;\ 339) = 343{,}6$, $p < 0{,}001$, $\eta^2 = 0{,}6697$.

### 5.4 Předpoklady analýzy rozptylu

| Předpoklad | Jak se ověří | Co při porušení |
|---|---|---|
| nezávislá pozorování | z plánu měření (každá hodnota jiná osoba, jiný předmět) | test nelze zachránit výpočtem |
| normalita v každé skupině | Shapirův–Wilkův test a Q-Q graf ve skupinách, u malých skupin na reziduích $e_{ij} = x_{ij} - \bar x_j$ | při větších $n_j$ málo citlivé; jinak Kruskalův–Wallisův test |
| shoda rozptylů | Leveneův test (varianta s mediánem), poměr největší a nejmenší směrodatné odchylky | Welchova analýza rozptylu (rozšiřující úkol R1) |

Rezidua všech skupin mají při platném modelu rozdělení $N(0; \sigma^2)$, proto se
normalita u malých skupin posuzuje na všech $N$ reziduích najednou: tři skupiny po
čtyřech hodnotách dají 12 reziduí, ve skupině jsou jen 4 hodnoty. Leveneův test je
analýza rozptylu absolutních odchylek $|x_{ij} - \tilde x_j|$ od mediánu skupiny
(`scipy.stats.levene` s `center="median"`). Shapirův–Wilkův i Leveneův test počítá
pipeline hotovými funkcemi `scipy.stats`; jsou jen kontrolou, knihovna je nemá.

> Nezamítnutí $H_0$ testu normality ani testu shody rozptylů předpoklad nedokazuje:
> u malých skupin mají tyto testy malou sílu, u velkých zamítnou i nepodstatnou odchylku.
> Rozhoduje plán měření, graf a velikost odchylky, ne jen p-hodnota.

### 5.5 Tukeyho metoda mnohonásobného porovnání

Zamítne-li analýza rozptylu $H_0$, následuje otázka, které dvojice skupin se liší. Tukeyho
metoda (HSD, *honestly significant difference*) porovná všechny dvojice $(i, j)$ tak,
aby pravděpodobnost aspoň jednoho chybného zamítnutí ve všech porovnáních byla nejvýše
$\alpha$. Pro dvojici spočítá rozdíl průměrů $\bar x_i - \bar x_j$ a simultánní interval
spolehlivosti

$$\bar x_i - \bar x_j \pm q_{1-\alpha}(k;\ N-k)\, \sqrt{\frac{MS_E}{2}\left(\frac{1}{n_i} + \frac{1}{n_j}\right)},$$

kde $q_{1-\alpha}$ je kvantil studentizovaného rozpětí. Interval, který neobsahuje nulu,
odpovídá upravené p-hodnotě nejvýše $\alpha$. Pipeline volá hotovou funkci
`scipy.stats.tukey_hsd`; cvičení metodu jen vykládá. Celkový F-test a Tukeyho porovnání
se nemusejí shodovat: F-test může zamítnout, i když žádná dvojice samostatně nevyjde, a
naopak.

### 5.6 Pořadí a shody

Pořadové testy nepracují s hodnotami, ale s jejich pořadím. Výběr se seřadí vzestupně,
nejmenší hodnota dostane pořadí 1 a největší $n$. Shodné hodnoty (shody, *ties*) dostanou
průměr pořadí, která by jinak obsadily: hodnoty 3, 5, 5, 8 mají pořadí 1; 2,5; 2,5; 4.
Součet pořadí je vždy $n(n+1)/2$.

Pořadí se nezmění žádnou rostoucí transformací dat (logaritmus, převod jednotek), proto
pořadové testy nezávisí na tvaru rozdělení a odlehlá hodnota je ovlivní nejvýš tím, že
dostane krajní pořadí. Za tuto odolnost se platí ztrátou části informace: o kolik je
hodnota větší, test nevidí.

Shody mění rozptyl pořadových statistik. Korekce se počítá ze součtu

$$\sum (t^3 - t)$$

přes všechny skupiny shodných hodnot, kde $t$ je počet hodnot ve skupině shod; hodnoty
3, 5, 5, 8 mají jednu skupinu $t = 2$ a součet $2^3 - 2 = 6$. Bez shod je součet 0.

### 5.7 Znaménkový test

Znaménkový test je nejjednodušší test o mediánu. Pro párová data $(x_i, y_i)$ se
počítají rozdíly $d_i = x_i - y_i$, pro jeden výběr přímo hodnoty $d_i = x_i$. Hypotéza
$H_0$: medián rozdílů je 0, tj. kladný a záporný rozdíl jsou stejně pravděpodobné.
Nulové rozdíly se vynechají; z $n$ nenulových rozdílů je $k$ kladných. Při platné $H_0$
má $k$ binomické rozdělení $\mathrm{Bi}(n; 1/2)$, test je tedy binomický test ze
cvičení 6 s $p_0 = 0{,}5$. Alternativa `greater` znamená medián rozdílů větší než 0.

Test předpokládá jen nezávislé páry a spojitou veličinu (nulové rozdíly jsou výjimkou).
Nevyužívá velikost rozdílů, jen jejich znaménko, proto má ze tří testů této sekce
nejmenší sílu, pokud jsou data přibližně normální.

### 5.8 Wilcoxonův test

Wilcoxonův test (jednovýběrový, pro párová data na rozdílech) využije i velikost
rozdílů. Nulové rozdíly se vynechají, $n$ je počet nenulových rozdílů. Absolutní hodnoty
$|d_i|$ dostanou pořadí (sekce 5.6) a

$$T^+ = \sum_{d_i > 0} \text{pořadí}(|d_i|), \qquad T^- = \sum_{d_i < 0} \text{pořadí}(|d_i|), \qquad T^+ + T^- = \frac{n(n+1)}{2}.$$

$H_0$: rozdělení rozdílů je symetrické kolem 0. Při platné $H_0$ má každé pořadí
nezávisle s pravděpodobností 1/2 kladné znaménko. Z toho plyne **přesné rozdělení**
$T^+$ (bez shod; funkce `signed_rank_pmf`) a jeho střední hodnota a rozptyl:

$$E(T^+) = \frac{n(n+1)}{4}, \qquad D(T^+) = \frac{n(n+1)(2n+1)}{24} - \frac{\sum (t^3 - t)}{48}.$$

Druhý člen rozptylu je korekce na shody v $|d_i|$. p-hodnota se počítá z $T^+$:
pro alternativu `greater` (posun nad 0) $P(T^+ \ge t^+)$, pro `less` $P(T^+ \le t^+)$,
oboustranně dvojnásobek menšího z obou chvostů (rozdělení je symetrické), nejvýše 1.

- **Přesné rozdělení** (`method="exact"`) platí jen bez shod; při shodách funkce vyvolá
  `ValueError`.
- **Normální aproximace** (`method="asymptotic"`) použije
  $z = (T^+ - E(T^+) - 0{,}5\,c)/\sqrt{D(T^+)}$, kde $c = 1$ pro `greater`, $c = -1$
  pro `less` a $c$ je znaménko $T^+ - E(T^+)$ oboustranně. Posun o 0,5 je **korekce na
  spojitost**: statistika je diskrétní a posun k $E(T^+)$ p-hodnotu mírně zvětší. Výpočet
  dělá předvyplněná funkce `normal_pvalue` přes vaši `tables.p_value`.

**Konvence statistiky.** Funkce vrací statistiku jako `scipy.stats.wilcoxon`:
oboustranně $\min(T^+, T^-)$, jednostranně $T^+$. Statistické tabulky kritických hodnot
uvádějí $T = \min(T^+, T^-)$ a zamítají pro malé $T$. Porovnání se `scipy` platí pro
`scipy.stats.wilcoxon(x, y, zero_method="wilcox", correction=True, method=…)`; pozor,
výchozí nastavení `scipy` je `correction=False` a `method="auto"`.

Test předpokládá nezávislé páry a symetrické rozdělení rozdílů. Je-li rozdělení
nesymetrické, test může zamítat $H_0$ i při mediánu 0, a pak je vhodnější znaménkový
test.

### 5.9 Mannův–Whitneyův test

Mannův–Whitneyův test (také Wilcoxonův test pořadových součtů) porovnává dva nezávislé
výběry $x$ ($n_1$ hodnot) a $y$ ($n_2$ hodnot). Všech $N = n_1 + n_2$ hodnot dostane
společná pořadí, $R_1$ je součet pořadí výběru $x$ a

$$U_1 = R_1 - \frac{n_1(n_1+1)}{2}, \qquad U_2 = n_1 n_2 - U_1.$$

$U_1$ je počet dvojic $(x_i, y_j)$ s $x_i > y_j$ (shoda se počítá jako 1/2). $H_0$: oba
výběry pocházejí ze stejného rozdělení; alternativa `greater` znamená, že hodnoty $x$
bývají větší než hodnoty $y$. Při platné $H_0$:

$$E(U_1) = \frac{n_1 n_2}{2}, \qquad D(U_1) = \frac{n_1 n_2}{12}\left((N + 1) - \frac{\sum (t^3 - t)}{N(N-1)}\right),$$

součet je přes skupiny shod všech $N$ hodnot. Přesné rozdělení $U_1$ (bez shod) dává
předvyplněná funkce `rank_sum_pmf`, normální aproximace s korekcí na spojitost je
stejná jako v sekci 5.8.

**Konvence statistiky.** Funkce vrací $U_1$ prvního výběru pro každý směr alternativy
(jako `scipy.stats.mannwhitneyu(x, y, use_continuity=True, method=…)`). Statistické
tabulky uvádějí $\min(U_1, U_2)$ a zamítají pro malé hodnoty.

Mannův–Whitneyův test není testem shody mediánů bez dalšího předpokladu: zamítnutí
znamená, že hodnoty jednoho výběru bývají větší. O mediánech vypovídá, jen když mají obě
rozdělení stejný tvar a liší se posunem.

### 5.10 Kruskalův–Wallisův test

Kruskalův–Wallisův test je pořadová obdoba analýzy rozptylu pro $k$ nezávislých skupin.
Všech $N$ hodnot dostane společná pořadí, $R_j$ je součet pořadí ve skupině $j$:

$$H = \frac{12}{N(N+1)} \sum_j \frac{R_j^2}{n_j} - 3(N+1), \qquad C = 1 - \frac{\sum (t^3 - t)}{N^3 - N}.$$

Statistika s korekcí na shody je $H/C$ (bez shod $C = 1$). $H_0$: všechny skupiny
pocházejí ze stejného rozdělení. Velké $H$ znamená, že se průměrná pořadí skupin
$R_j/n_j$ liší víc, než odpovídá náhodě. Při platné $H_0$ a ne příliš malých skupinách
má $H$ přibližně rozdělení $\chi^2(k - 1)$; zamítá se pro
$H \ge \chi^2_{1-\alpha}(k - 1)$. Pro velmi malé skupiny (např. tři skupiny po čtyřech)
je aproximace jen přibližná a statistické tabulky uvádějí přesné kritické hodnoty.
Výsledek pipeline se proto označuje jako aproximace. Pro dvě skupiny je $H$ druhá
mocnina z-statistiky Mannova–Whitneyova testu bez korekce na spojitost.

Pipeline vždy vypíše i párová porovnání dvojic skupin Mannovým–Whitneyovým testem na
Bonferroniho hladině $\alpha/m$, kde $m = k(k-1)/2$ je počet dvojic (cvičení 6); vykládají
se jen po zamítnutí $H_0$ Kruskalovým–Wallisovým testem.
Rozšiřující úkol R2 ukazuje Dunnův test, který k tomu používá pořadí ze společného
pořadí všech skupin.

### 5.11 Kdy volit neparametrický test

| Situace | Parametrický test | Pořadový test |
|---|---|---|
| jeden výběr, párová data | t-test (cvičení 4, 5) | Wilcoxonův test, znaménkový test |
| dva nezávislé výběry | Studentův, Welchův t-test (cvičení 5) | Mannův–Whitneyův test |
| $k$ nezávislých skupin | analýza rozptylu | Kruskalův–Wallisův test |
| $k$ podmínek u týchž subjektů | analýza rozptylu s opakovaným měřením (mimo cvičení) | Friedmanův test (R3) |

Pořadový test je na místě, když je veličina pořadová (stupnice hodnocení), když jsou
v datech odlehlé hodnoty, které nelze vyloučit, nebo když je rozdělení zjevně
nenormální a skupiny jsou malé (u velkých skupin jsou t-test a analýza rozptylu díky
centrální limitní větě přibližně platné i bez normality). Při normálních datech má
pořadový test o něco menší sílu než parametrický.

Fáze 5 to ukazuje simulací. Výběr $n = 18$ hodnot se střední hodnotou $\delta\sigma$
a $\sigma = 1$ z normálního rozdělení, nebo z Laplaceova rozdělení (oboustranně
exponenciální, těžší chvosty), se testuje třemi testy $H_0$: medián je 0. Podíl
zamítnutí při $\delta = 0$ odhaduje skutečnou hladinu, jinak sílu. Wilcoxonův
a znaménkový test mají diskrétní statistiku, a proto skutečnou hladinu menší než
$\alpha$; pro $n = 18$ oboustranně 0,04828 a 0,03088 (`exact_levels`). Výsledek fáze 5
(2000 replikací, seed 20261229) je v sekci *Lokální testování*: pro normální rozdělení
a $\delta = 0{,}5$ je t-test nejsilnější (0,5185), Wilcoxonův test jen o málo slabší
(0,4960) a znaménkový test výrazně slabší (0,2940). Pro Laplaceovo rozdělení je
Wilcoxonův test silnější než t-test (0,6010 proti 0,5430).

Teorie to vyjadřuje asymptotickou relativní eficiencí (poměr rozsahů výběru potřebných
ke stejné síle pro velké $n$): Wilcoxonův test proti t-testu má pro normální rozdělení
eficienci $3/\pi = 0{,}9549$, pro Laplaceovo 1,5; znaménkový test $2/\pi = 0{,}6366$
a 2. Pro $n = 18$ je znaménkový test u Laplaceova rozdělení dokonce slabší
než t-test (0,5130 proti 0,5430), mimo jiné proto, že jeho skutečná hladina je jen
0,03088.

## Měření

Ke cvičení patří jedno měření: dolet ve třech skupinách (hod míčkem třemi technikami na
praxi, náhradou papírové vlaštovky tří konstrukcí na hodině). Na praktické výuce
v týdnu před cvičením se měří dolet hodu míčkem; naměřená data přinesete zapsaná
v šabloně CSV. Pokud data nepřinesete, na začátku cvičení proběhne náhradní měření
s papírovými vlaštovkami. Obě měření mají stejný tvar dat (skupina A, B, nebo C a dolet
v metrech), proto používají jednu šablonu. Obecné zásady (souhlas měřené osoby,
anonymizace, kvalita a zápis dat) uvádí stránka webu předmětu *Praktická měření
v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, skupina a dolet, žádná jména ani jiné údaje, podle kterých lze osobu určit.
Naměřená data se nenahrávají do repozitáře ani jinam. Výsledek slouží jen jako příklad
k výpočtu, nehodnotí se.

### Hod míčkem třemi technikami (analýza rozptylu)

**Otázka a hypotézy (předem).** *Liší se střední dolet hodu míčkem při třech technikách
hodu?* Techniky se stanoví před měřením, například A hod z místa čelně, B hod z místa
z postavení bokem, C hod ze tří kroků rozběhu. $H_0\colon \mu_A = \mu_B = \mu_C$,
$H_1$: aspoň dvě střední hodnoty se liší; $\alpha = 0{,}05$. Kruskalův–Wallisův test se
na stejných datech ptá, zda dolety některé skupiny bývají větší nebo menší.

**Měření na praxi.** Celá skupina na hřišti nebo v tělocvičně, alespoň 12 házejících
(3 × 4, více je lepší).

- Pomůcky: tenisový míček (všichni házejí stejným), pásmo, páska na čáru hodu.
- Každý házející hází jen jednou technikou; techniku přidělí los tak, aby skupiny měly
  stejný počet osob. Různí házející dělají skupiny nezávislými.
- Každý provede dva zkušební hody a jeden měřený hod; zapisuje se jen měřený hod
  (jedna hodnota na osobu).
- Dolet se měří od čáry hodu k místu prvního dopadu kolmo na čáru, s rozlišením 10 cm.
  Přešlap čáry znamená opakování hodu.
- Hází se jen na volné ploše ve vyznačeném směru; kdo nehází ani neměří, stojí za čárou
  hodu.

**Náhradní měření na hodině (15 minut).** Dolet papírových vlaštovek tří konstrukcí A, B,
C, z každé 4 vlaštovky, každá vlaštovka jeden hod (3 × 4 = 12 hodnot). Skupina složí
12 vlaštovek ze stejného papíru A4 a očísluje je. Všechny tři konstrukce vycházejí ze
stejné šipky, takže se liší jen jedním prvkem:

- **A – šipka:** list A4 na výšku přeložit podélně napůl a rozložit; oba horní rohy
  přehnout ke středové čáře; vzniklé šikmé hrany přehnout ještě jednou ke středové
  čáře; vlaštovku složit podél středové čáry; obě křídla přehnout dolů tak, aby jejich
  hrana byla rovnoběžná se spodní hranou trupu ve výšce asi 2 cm.
- **B – šipka s ohnutými konci křídel:** jako A, navíc se zadní 2 cm každého křídla
  (u odtokové hrany) ohnou nahoru o přibližně 45°.
- **C – šipka se zatíženou špičkou:** jako A, navíc se na špičku trupu nasune jedna
  kancelářská sponka.

Pořadí hodů se určí losem, aby se konstrukce nestřídaly pravidelně. Hází jeden student ze
stejného místa, ve stejné výšce a se stejnou silou. Dolet se měří od čáry hodu k místu
prvního dopadu s rozlišením 10 cm a zapisuje do stejné šablony CSV. Každá vlaštovka je
samostatná experimentální jednotka: čtyři hody jedné vlaštovky by nebyly nezávislá
opakování.

**Jednotky a očekávaný rozsah.** Dolet v metrech s jedním desetinným místem (rozlišení
0,1 m). Hod míčkem zhruba 10–60 m, vlaštovka zhruba 2–12 m; hodnotu mimo rozsah
před zápisem ověřte.

**Zdroje chyb.** Rozdíly v síle a zručnosti házejících (u míčku hlavní zdroj variability
uvnitř skupin), únava, vítr a proudění vzduchu, kvalita skládání vlaštovek, odečet místa
dopadu (míček se odrazí, vlaštovka sklouzne). Rozlišení 10 cm vytváří shody, proto
pipeline u pořadových testů počítá s korekcí na shody. Při čtyřech hodnotách ve skupině
nelze normalitu ve skupinách prakticky ověřit; posuzuje se na reziduích (sekce 5.4).

**Pomůcky (vlaštovky):** 12 listů stejného papíru A4, 4 kancelářské sponky, svinovací
metr, lepicí páska na čáru hodu.

**Alternativní způsoby měření.** Hod do dálky jinými předměty (frisbee, papírová koule),
skok z místa třemi způsoby odrazu; jiný počet skupin nebo jiný rozsah skupin pipeline
zpracuje bez změny kódu.

**Zápis:** `data/measurement_template.csv`, jeden řádek na hod:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `group` | skupina: technika hodu nebo konstrukce vlaštovky (`A`, `B`, `C`) | — |
| `distance_m` | dolet | m |

### Zápis do Pythonu

Zkopírujte šablonu do adresáře `data\own\` pod názvem `measurement.csv` a doplňte
naměřené hodnoty:

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_template.csv data\own\measurement.csv
```

V `config.yaml` nastavte `data.source: board`. Fáze 1 pak čte soubor
`data\own\measurement.csv`, a dokud neexistuje, syntetickou ukázku s upozorněním.
Výsledek pipeline porovnejte s výpočtem na cvičení. Adresář `data\own\` je
v `.gitignore`.

Kontrola zpracování: bez vlastního souboru vypíše pipeline s `data.source: board` pro
ukázku $F = 8{,}003$, $p = 0{,}01007$ a $H = 7{,}758$, $p = 0{,}02067$.

## Data

**Palmer Penguins** (`palmerpenguins.load_penguins()`, balík `palmerpenguins` 0.1.6, data
jsou jeho součástí): 344 tučňáků tří druhů (Adelie, Chinstrap, Gentoo) ze tří ostrovů
souostroví Palmer v Antarktidě, roky 2007–2009. Pro každého tučňáka délka a hloubka zobáku
(mm), délka ploutve (mm), hmotnost (g) a pohlaví. Skupiny jsou druhy; tučňáci bez
hodnoty zvolené proměnné se vynechají a pipeline jejich počet vypíše (u hmotnosti 2).

- **Citace:** Horst, A. M., Hill, A. P., Gorman, K. B. (2020): palmerpenguins: Palmer
  Archipelago (Antarctica) penguin data. R package version 0.1.0.
  doi:10.5281/zenodo.3960218. Data: Gorman, K. B., Williams, T. D., Fraser, W. R.
  (2014): Ecological sexual dimorphism and environmental variability within a community
  of Antarctic penguins (genus *Pygoscelis*). *PLoS ONE* 9(3): e90081,
  https://doi.org/10.1371/journal.pone.0090081.
- **Licence:** data jsou k dispozici pod licencí CC0 v souladu s pravidly Palmer Station
  LTER; balík `palmerpenguins` má licenci MIT.

**Iris** (`sklearn.datasets.load_iris()`, balík `scikit-learn` 1.9.1, data jsou jeho
součástí): 150 květů kosatců tří druhů (setosa, versicolor, virginica), 50 od každého
druhu; délka a šířka kališního lístku (`sepal_length`, `sepal_width`) a korunního
lístku (`petal_length`, `petal_width`), vše v cm.

- **Citace:** Fisher, R. A. (1936). The use of multiple measurements in taxonomic
  problems. *Annals of Eugenics*, 7(2), 179–188.
  https://doi.org/10.1111/j.1469-1809.1936.tb02137.x (popis dat v balíku uvádí
  název časopisu chybně jako „Annual Eugenics“).
- **Licence:** CC BY 4.0 (UCI Machine Learning Repository, DOI 10.24432/C56C76); balík
  `scikit-learn` má licenci BSD-3-Clause. Data se v tomto repozitáři nešíří, načítají se
  z nainstalovaného balíku `scikit-learn`.

**Otázka a směr alternativy.** Výchozí otázka zní: *Liší se střední hmotnost tří druhů
tučňáků?* $H_0\colon \mu_{\text{Adelie}} = \mu_{\text{Chinstrap}} = \mu_{\text{Gentoo}}$,
$H_1$: aspoň dvě střední hodnoty se liší. Analýza rozptylu ani Kruskalův–Wallisův test
směr nemají; směr rozdílu dvojic ukazují až párová porovnání.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_example.csv` | 12 syntetických hodů: skupiny A, B, C po 4, dolet v m | `data/make_example.py`, seed 20261229, normální rozdělení se středními hodnotami 4,5 m, 6,0 m a 5,0 m a $\sigma = 0{,}8$ m, zaokrouhleno na 0,1 m |
| `data/own/` | vlastní měření | není v repozitáři |

Ukázka má průměry skupin 3,825 m, 6,425 m a 4,725 m; ve skupině A je hodnota 1,9 m,
výrazně menší než ostatní, a dvě shodné hodnoty 4,2 m. Pořadí středních hodnot
ukázky (B > C > A) je zvolené pro generátor; o tom, která konstrukce nebo technika ve
skutečném měření doletí dál, nevypovídá.

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `seed` | seed generátoru `numpy.random.default_rng` pro simulaci |
| `paths` | vlastní a ukázkový soubor měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | zdroj dat `source` (`public`, nebo `board`), veřejná data `dataset` (`penguins`, `iris`) a proměnná `variable` |
| `anova` | hladina $\alpha$ F-testu; Tukeyho intervaly mají spolehlivost $1 - \alpha$ |
| `rank_tests` | hladina $\alpha$ Kruskalova–Wallisova testu a metoda párových Mannových–Whitneyových testů (`auto`, `exact`, `asymptotic`) |
| `simulation` | rozsah výběru, posuny $\delta$, rozdělení (`normal`, `laplace`), $\alpha$, alternativa a počet replikací simulace ve fázi 5 |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 6; povolená odchylka simulace v násobcích Monte Carlo chyby |
| `plotting` | rozlišení a velikost grafů |

Volba `auto` použije přesné rozdělení $U$, když dvojice skupin nemá shody a obsahuje
nejvýše 50 hodnot, jinak normální aproximaci. Konfiguraci načte
`dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig
├── seed: int
├── paths: PathsConfig
├── data: DataConfig
├── anova: AnovaConfig
├── rank_tests: RankTestsConfig
├── simulation: SimulationConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.anova.alpha`), ne přes slovníkové klíče
(`cfg["anova"]["alpha"]`): editor odhalí překlep v názvu atributu ihned, chybějící
klíč slovníku by se projevil až za běhu. Neznámý nebo chybějící klíč, hodnota nesprávného
typu a nepřípustná hodnota ukončí pipeline hláškou `[CHYBA KONFIGURACE] …` se jménem
klíče.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte svůj soubor `spst_lib\describe.py` ze cvičení 2 přes stub
   `spst_lib\describe.py` (cvičení volá `mean` a `var`).
2. Zkopírujte svůj soubor `spst_lib\tables.py` ze cvičení 5 přes stub
   `spst_lib\tables.py` (cvičení volá `critical_value` a `p_value` rozdělení F, $\chi^2$,
   normálního a t).
3. Zkopírujte svou funkci `ttest_1samp` ze cvičení 4 do `spst_lib\onesample.py`.
4. Zkopírujte svou funkci `binomtest` ze cvičení 6 do `spst_lib\power.py` (soubor
   v tomto cvičení nese jen binomický test; celý soubor ze cvičení 6 lze zkopírovat také).
5. Spusťte `python -m pytest -v -k "Describe or Tables or Onesample or Binomtest"`: testy
   převzatých funkcí mají skončit `XPASS`.

Bez zkopírovaných modulů pipeline proběhne až do konce, ale fáze, které převzaté funkce
volají, se přeskočí; fáze 6 vypíše převzaté funkce jako „není hotová“.

### Blok 1: tabulka ANOVA v `spst_lib/anova.py`

**Úkol 1 – funkce `sum_of_squares`.** Součty čtverců $SS_A$ a $SS_E$ ze souhrnů skupin
podle sekce 5.2; vstupy jsou pole $n_j$, $\bar x_j$ a $s_j^2$.

**Úkol 2 – funkce `f_test`.** Stupně volnosti, střední čtverce a statistika $F$ podle
sekce 5.2; p-hodnota je `tables.p_value("f", F, "greater", (df1, df2))`. Vraťte
`FTestResult(statistic, df1, df2, pvalue)`.

**Úkol 3 – funkce `eta_squared`.** Vzorec ze sekce 5.3.

Předvyplněná funkce `anova_summary` volá úkoly 1 a 2 a výsledek uloží do `AnovaTable`;
`f_oneway` spočítá souhrny surových dat vašimi funkcemi `describe.mean` a `describe.var`.
Po doplnění bloku 1 vypíše fáze 3 tabulku ANOVA, $\eta^2$, kritickou hodnotu a Tukeyho
porovnání. Kontrola: tři skupiny po čtyřech hodnotách s průměry 2, 3 a 7 a rozptyly 1,
2 a 3 dávají $SS_A = 56$, $SS_E = 18$, $F = 14$, $p = 0{,}001727$ a $\eta^2 = 0{,}7568$.

### Blok 2: pořadí v `spst_lib/nonparametric.py`

**Úkol 4 – funkce `rankdata`.** Pořadí s průměrnými pořadími shod podle sekce 5.6.
Pomůže `numpy.argsort(x, kind="stable")` (pozice hodnot v seřazeném výběru): projděte
seřazené hodnoty, najděte úsek shodných hodnot a všem jeho pozicím přiřaďte průměr
pořadí úseku. Pořadí vraťte ve stejném pořadí jako vstup. Funkci budete potřebovat
i ve cvičení 9. Fáze 4 vypíše součty a průměrná pořadí skupin.

### Blok 3: pořadové testy v `spst_lib/nonparametric.py`

**Úkol 5 – funkce `sign_test`.** Znaménkový test podle sekce 5.7: vynechejte nulové
rozdíly a zavolejte `power.binomtest(k, n, 0.5, alternative)`.

**Úkol 6 – funkce `wilcoxon`.** Wilcoxonův test podle sekce 5.8. Součet
$\sum (t^3 - t)$ dává předvyplněná funkce `tie_term`, přesné rozdělení
`signed_rank_pmf(n)`, p-hodnotu `exact_pvalue(pmf, T⁺, alternative)` nebo
`normal_pvalue(T⁺, E, D, alternative)`. Statistiku vraťte podle konvence `scipy`.

**Úkol 7 – funkce `mannwhitneyu`.** Mannův–Whitneyův test podle sekce 5.9; přesné
rozdělení dává `rank_sum_pmf(n1, n2)`.

**Úkol 8 – funkce `kruskal`.** Kruskalův–Wallisův test podle sekce 5.10; p-hodnota je
`tables.p_value("chi2", H, "greater", k - 1)`. Vraťte `HypothesisResult(H, k - 1, p)`.

Po doplnění bloku 3 vypíše fáze 4 Kruskalův–Wallisův test a párová porovnání. Kontrola:
pro $d = 1, -2, 3, 4$ je $T^+ = 8$, $T^- = 2$, oboustranná statistika 2 a přesná
p-hodnota 0,3750.

### Blok 4: simulace v `src/simulation.py`

**Úkol 9 – metoda `LocationStudy.replicate`.** Jedna replikace podle sekce 5.11
a docstringu: jeden výběr `draw(rng, distribution, shift, nobs)` a na něm tři testy
(t-test, Wilcoxonův test s přesným rozdělením, znaménkový test); výsledek je pole tří
čísel 1.0 (zamítnutí), nebo 0.0. Funkce testů dostane studie hotové (vaše funkce
`spst_lib`). Fáze 5 vypíše podíly zamítnutí, porovná je při $\delta = 0$ s přesnou
hladinou a uloží `graphs/rejection_rates.png`.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.source: board` | ukázka měření (3 × 4): $F(2;\ 9) = 8{,}003$, $p = 0{,}01007$, $\eta^2 = 0{,}6401$; Kruskal–Wallis $H = 7{,}758$, $p = 0{,}02067$; Tukeyho metoda odliší jen dvojici A – B ($p = 0{,}008606$), párové Mannovy–Whitneyovy testy na hladině 0,01667 žádnou |
| `data.dataset: iris` a `data.variable: sepal_width` | $F = 49{,}16$, $\eta^2 = 0{,}4008$; Leveneův test $p = 0{,}5555$; Tukeyho metoda odliší všechny tři dvojice, nejslabší versicolor – virginica ($p = 0{,}008780$) |
| `data.dataset: iris` a `data.variable: petal_length` | poměr směrodatných odchylek 3,178, Leveneův test $p = 3{,}129 \cdot 10^{-8}$: rozptyly se liší, vhodná je Welchova analýza rozptylu (R1) |
| `data.variable: flipper_length_mm` | Shapirův–Wilkův test zamítá normalitu ve skupině Gentoo ($p = 0{,}001620$), na reziduích ne ($p = 0{,}2609$); $\eta^2 = 0{,}7782$ |
| `simulation.nobs: 40` | normální rozdělení, $\delta = 0{,}5$: síla t-testu 0,8650, Wilcoxonova testu 0,8490, znaménkového 0,6525; Laplaceovo rozdělení: 0,8530, 0,9260 a 0,8910 |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–4 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `welch_anova`.** Welchova analýza rozptylu nepředpokládá shodu
rozptylů; každá skupina má váhu $w_j = n_j/s_j^2$ a stupně volnosti jmenovatele vycházejí
neceločíselné (vzorce v docstringu; jako `scipy.stats.f_oneway(*groups,
equal_var=False)`). Kontrola: hmotnost tří druhů tučňáků dává $F = 317{,}6$
a $p = 3{,}094 \cdot 10^{-61}$.

**Úkol R2 – funkce `dunn`.** Dunnův test porovná dvojice skupin z průměrných pořadí
ve společném pořadí všech skupin (jako `scikit_posthocs.posthoc_dunn` bez korekce).
Kontrola: na ukázce měření je p-hodnota dvojice A – B 0,007997.

**Úkol R3 – funkce `friedman`.** Friedmanův test pro $k$ podmínek měřených u týchž
subjektů: pořadí se přidělují uvnitř každého subjektu. Kontrola: pět subjektů a tři
podmínky s hodnotami (5,1; 5,6; 5,4), (4,8; 5,0; 5,2), (6,0; 6,4; 6,9), (5,5; 5,9; 6,1)
a (4,9; 5,3; 5,8) dávají $Q = 8{,}400$ a $p = 0{,}01500$.

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablona a ukázková data, náhrada vlastních dat ukázkou, chybné řádky, veřejná data |
| `TestCore` | kontroly vstupů a přepravky v `spst_lib/core.py` |
| `TestDescribe`, `TestTables`, `TestOnesample`, `TestBinomtest` | moduly ze cvičení 2, 5, 4 a 6 (předpoklad) |
| `TestAnova` | součty čtverců, F-test a $\eta^2$ (úkoly 1–3) |
| `TestRanks` | pořadí se shodami (úkol 4) a předvyplněná přesná rozdělení |
| `TestSignTest`, `TestWilcoxon`, `TestMannWhitney`, `TestKruskal` | pořadové testy (úkoly 5–8) |
| `TestAnalysis` | předpoklady, Tukeyho metoda, volba metody a párová porovnání |
| `TestSimulation` | simulace hladiny a síly (úkol 9) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 6): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: přeskočení přesně závislých fází při nedokončené funkci, data z tabule, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`).
`FAILED` znamená chybný výsledek. `ERROR` znamená, že se test nespustil, protože se
nenačetl modul (např. syntaktická chyba v souboru knihovny; `python cviceni_07.py` ji
vypíše jako `[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hotovými
funkcemi `scipy.stats` a s hodnotami v `test_data/reference_cv07.npz` (kritické hodnoty
a p-hodnoty ze `scipy.stats`, tabulka ANOVA ze `statsmodels`) s relativní tolerancí
$10^{-12}$. Simulace se posuzují v násobcích Monte Carlo chyby. Spusťte také
`python cviceni_07.py` a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani
`[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (hmotnost tří druhů tučňáků; 4 platné číslice,
kritické hodnoty na 3 desetinná místa):

| Fáze | Veličina | Hodnota |
|---|---|---|
| 1 | rozsahy skupin Adelie, Chinstrap, Gentoo | 151, 68, 123 ($N = 342$) |
| 2 | průměry [g] | 3701; 3733; 5076 |
| 2 | směrodatné odchylky [g] | 458,6; 384,3; 504,1 |
| 2 | Shapirův–Wilkův test reziduí | $p = 0{,}05118$ |
| 2 | Leveneův test | $W = 5{,}120$, $p = 0{,}006445$ |
| 3 | $SS_A$, $SS_E$ | $1{,}469 \cdot 10^{8}$; $7{,}244 \cdot 10^{7}$ |
| 3 | $F(2;\ 339)$, p-hodnota | 343,6; $2{,}892 \cdot 10^{-82}$ |
| 3 | kritická hodnota $F_{0{,}95}(2;\ 339)$ | 3,022 |
| 3 | $\eta^2$ | 0,6697 |
| 3 | Tukey Adelie – Chinstrap: rozdíl [g], interval, p | −32,43; (−191,4; 126,5); 0,8807 |
| 4 | průměrná pořadí | 110,6; 116,4; 276,7 |
| 4 | $H$ (s korekcí na shody), p-hodnota | 217,6; $5{,}610 \cdot 10^{-48}$ |
| 4 | kritická hodnota $\chi^2_{0{,}95}(2)$ | 5,991 |
| 4 | Mann–Whitney Adelie – Chinstrap: $U_1$, p | 4831; 0,4855 |

Simulace (fáze 5, $n = 18$, $\sigma = 1$, oboustranně, $\alpha = 0{,}05$, 2000 replikací
pro každý scénář, seed 20261229), podíl zamítnutí $H_0$:

| Rozdělení | $\delta$ | t-test | Wilcoxon | znaménkový |
|---|---|---|---|---|
| normální | 0 | 0,05350 | 0,05200 | 0,03250 |
| normální | 0,5 | 0,5185 | 0,4960 | 0,2940 |
| Laplaceovo | 0 | 0,04650 | 0,04850 | 0,03050 |
| Laplaceovo | 0,5 | 0,5430 | 0,6010 | 0,5130 |

Přesné hladiny Wilcoxonova a znaménkového testu jsou 0,04828 a 0,03088; podíly při
$\delta = 0$ leží do 4 Monte Carlo chyb od nich (t-test u normálního rozdělení od
$\alpha$). Tučňáci se v hmotnosti liší ($p < 0{,}001$, $\eta^2 = 0{,}6697$): rozdíl
způsobuje druh Gentoo, dvojice Adelie – Chinstrap se neliší ani podle Tukeyho metody, ani
podle Mannova–Whitneyova testu. Analýza rozptylu a Kruskalův–Wallisův test vedou ke
stejnému závěru. Leveneův test zamítá shodu rozptylů ($p = 0{,}006445$), poměr
směrodatných odchylek je ale jen 1,312; Welchova analýza rozptylu (R1) dává stejný
závěr. p-hodnota Kruskalova–Wallisova testu je aproximace $\chi^2$.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 7: ANOVA a neparametrické testy](../../examples/ex07_anova_nonparametric.md)
(tabulka ANOVA ze surových dat i ze souhrnů, $\eta^2$, pořadí se shodami, znaménkový,
Wilcoxonův, Mannův–Whitneyův a Kruskalův–Wallisův test).

## Zdroje

- Data Palmer Penguins a Iris: citace a licence v sekci *Data*.
- Konvence funkcí: dokumentace `scipy.stats.f_oneway`, `scipy.stats.rankdata`,
  `scipy.stats.wilcoxon`, `scipy.stats.mannwhitneyu`, `scipy.stats.kruskal`,
  `scipy.stats.tukey_hsd`, `scipy.stats.levene`, `scipy.stats.friedmanchisquare`
  a `scikit_posthocs.posthoc_dunn` (verze v `requirements.txt`).
- Metodika měření: materiály předmětu SPST.
