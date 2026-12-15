# Cvičení 8: Kategoriální data

Cvičení se zabývá daty, která zapisují kategorii, ne číslo: dominantní ruka, zásah či
mine, druh tučňáka. Navazuje na testy hypotéz ze cvičení 4 a na interval spolehlivosti pro
podíl ze cvičení 3. Z kontingenční tabulky se počítají očekávané četnosti, χ² test dobré
shody a nezávislosti, Fisherův exaktní test pro malé četnosti a McNemarův test pro párová
data; síla asociace se popisuje Cramérovým $V$, poměrem rizik a poměrem šancí
s intervaly spolehlivosti. Na stratifikovaných datech se ukáže Simpsonův paradox
a Mantelův–Haenszelův společný poměr šancí. Data jsou Palmer Penguins, tabulky kouření
a rakoviny plic z osmi čínských měst a dvě měření: zásahy terče šipkou dominantní
a nedominantní rukou a dominantní ruka × dominantní oko. Do knihovny `spst-lib` přibývá modul
`categorical`.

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

1. **Kontingenční tabulka a očekávané četnosti.** Sestavit tabulku četností dvou
   kategoriálních proměnných a spočítat očekávané četnosti při nezávislosti.
2. **χ² testy.** Implementovat χ² test dobré shody a χ² test nezávislosti, určit stupně
   volnosti a rozhodnout kritickou hodnotou i p-hodnotou.
3. **Předpoklady a exaktní testy.** Posoudit předpoklad dostatečných očekávaných četností,
   vysvětlit Yatesovu korekci a při malých četnostech použít Fisherův exaktní test.
4. **Párová data.** Odlišit tabulku párů od tabulky dvou nezávislých skupin a použít
   McNemarův test.
5. **Míry asociace.** Spočítat Cramérovo $V$, poměr rizik a poměr šancí s intervaly
   spolehlivosti a vysvětlit, kdy je který vhodný.
6. **Stratifikace.** Ukázat Simpsonův paradox a spočítat Mantelův–Haenszelův společný
   poměr šancí.

## Struktura cvičení

```
cv08_categorical_data/
├── cviceni_08.py              vstupní skript = jízdní řád (fáze 1–8 a main)
├── config.yaml                veškeré nastavení (data, hladiny, korekce, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── paired.py              tabulka párových výsledků (úkol)
│   ├── exact.py               Fisherův exaktní test (úkoly)
│   ├── stratified.py          souhrnná tabulka, Mantel–Haenszel (úkol)
│   ├── assumptions.py         očekávané četnosti a korekce +0,5
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── intervals.py           interval pro podíl (ze cvičení 3)
│   ├── tables.py              kvantil, kritické hodnoty, p-hodnota (ze cvičení 4 a 5)
│   └── categorical.py         kategoriální data (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              Palmer Penguins, China smoking, měření
│   └── plotting.py            grafy četností, profilů, podílů a poměrů šancí
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravky výsledků mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 8)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_throw_template.csv        zásahy: šablona
│   ├── measurement_throw_example.csv         zásahy: syntetická ukázka
│   ├── measurement_laterality_template.csv   ruka × oko: šablona
│   ├── measurement_laterality_example.csv    ruka × oko: syntetická ukázka
│   ├── make_example.py                       skript, který ukázky vyrobil
│   └── own/                                  vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_08.py
└── test_data/
    └── reference_cv08.npz     referenční hodnoty pro testy a fázi 8
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/intervals.py` | `proportion_ci` | zkopírovat ze cvičení 3 |
| `spst_lib/tables.py` | `critical_value`, `p_value`; předvyplněné `distribution`, `quantile` | zkopírovat dvě funkce ze cvičení 4 nebo pozdějšího, nebo celý soubor ze cvičení 5 a novějšího (*Předpoklad*) |
| `spst_lib/categorical.py` | `expected_frequencies`, `chi2_gof`, `chi2_independence`, `cramers_v`, `mcnemar`, `relative_risk`, `odds_ratio` | ano (blok 1) |
| `src/exact.py` | `table_probability`, `fisher_exact` | ano (blok 2) |
| `src/paired.py` | `paired_table` | ano (blok 3) |
| `src/stratified.py` | `mantel_haenszel_or`; předvyplněné `as_strata`, `crude_table` | ano (blok 4) |
| `src/extensions.py` | `simulate_gof_rejection`, `cmh_test`, `fisher_one_sided` | nepovinné (rozšiřující úkoly) |
| `src/assumptions.py`, `spst_lib/core.py` | souhrn očekávaných četností, korekce +0,5, přepravky výsledků | ne |
| `dataio/`, `utils/`, `cviceni_08.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_08.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_08.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_08.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_08.py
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
šablonami a knihovnou spst-lib*. Toto cvičení volá funkce ze dvou modulů předchozích
cvičení a přidává jeden nový:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `intervals.py` | cvičení 3 | `proportion_ci(count, nobs, confidence_level, method)` |
| `tables.py` | cvičení 4 a 5 (předvyplněná část jako ve cvičení 5) | `critical_value(dist, alpha, alternative, df)`<br>`p_value(dist, statistic, alternative, df)`<br>`quantile(dist, q)` (předvyplněná) |
| `categorical.py` | nový | `expected_frequencies(table)`<br>`chi2_gof(observed, expected, ddof)`<br>`chi2_independence(table, correction)`<br>`cramers_v(table)`<br>`mcnemar(table, exact, correction)`<br>`relative_risk(table, confidence_level)`<br>`odds_ratio(table, confidence_level)` |

Modul `intervals.py` nese jen funkci `proportion_ci` a modul `tables.py` jen funkce, které
cvičení volá; obě jsou v šabloně jako stuby stejného tvaru (*Pokyny k vypracování*,
*Předpoklad*). Modul `categorical.py` budete potřebovat i v dalších cvičeních. Testy
vracejí přepravku `HypothesisResult` (`statistic`, `df`, `pvalue`), poměr rizik a poměr
šancí přepravku `RatioEstimate` (`estimate`, `low`, `high`; `spst_lib/core.py`).
Parametry a výsledky odpovídají hotovým funkcím: `chi2_gof` funkci
`scipy.stats.chisquare`, `chi2_independence` funkci `scipy.stats.chi2_contingency` (včetně
výchozí Yatesovy korekce u tabulky 2 × 2), `cramers_v` funkci
`scipy.stats.contingency.association`, `mcnemar` funkci `mcnemar` ze
`statsmodels.stats.contingency_tables` a `relative_risk`, `odds_ratio` funkcím
`scipy.stats.contingency.relative_risk` a `odds_ratio`.

Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scipy` není. Fáze 8
(*Kontrola knihovny*) spustí každou funkci knihovny na pevných vstupech uložených
v `test_data/reference_cv08.npz` a porovná výsledek s hotovou funkcí `scipy` nebo
`statsmodels`, kde existuje, jinak s uloženými čísly (kritické hodnoty a p-hodnoty podle
směru alternativy). U každé funkce vypíše shodu, rozdíl nad tolerancí, nebo „není hotová“
s textem úkolu, který chybí. Ve `spst_lib` se ze `scipy.stats` používají jen distribuční
funkce a kvantily (přes modul `tables`), nikoli hotové testy.

Fisherův exaktní test a Mantelův–Haenszelův odhad nejsou součástí knihovny; jsou látkou
tohoto cvičení v `src/` a kontrolují je testy proti `scipy.stats.fisher_exact`
a `statsmodels` `StratifiedTable`.

## Teoretický základ

### 5.1 Kontingenční tabulka a očekávané četnosti

Kategoriální proměnná zapisuje příslušnost ke kategorii (nominální: druh, ostrov;
binární: zásah, mine). Dvě kategoriální proměnné se shrnou do kontingenční tabulky
četností $n_{ij}$ s $r$ řádky a $c$ sloupci; $n_{i\cdot}$ je součet $i$-tého řádku,
$n_{\cdot j}$ součet $j$-tého sloupce a $n$ součet celé tabulky. Jsou-li řádková
a sloupcová proměnná nezávislé, je pravděpodobnost buňky součinem okrajových
pravděpodobností a očekávaná četnost je

$$
e_{ij} = \frac{n_{i\cdot}\, n_{\cdot j}}{n}.
$$

Očekávané četnosti mají stejné řádkové a sloupcové součty jako pozorovaná tabulka.
Řádkové profily (podíly $n_{ij}/n_{i\cdot}$ v každém řádku) jsou při nezávislosti
přibližně stejné; graf profilů ukládá fáze 3.

#### Odvození: očekávané četnosti při nezávislosti

Předpoklady: $n$ pozorování je nezávislých a každé padne do právě jedné buňky tabulky;
buňka $(i, j)$ má pravděpodobnost $\pi_{ij}$, řádek $i$ okrajovou pravděpodobnost
$\pi_{i\cdot}$ a sloupec $j$ okrajovou pravděpodobnost $\pi_{\cdot j}$. Bez důkazu se
přebírá, že střední hodnota binomického rozdělení $Bi(n;\ \pi)$ je $n\pi$ a že
relativní četnost odhaduje pravděpodobnost (výběrový podíl, cvičení 3).

**Krok 1.** Jev $A_i$ (pozorování padne do řádku $i$) a jev $B_j$ (pozorování padne do
sloupce $j$) jsou při platné nulové hypotéze nezávislé, takže

$$
\pi_{ij} = P(A_i \cap B_j) = P(A_i)\,P(B_j) = \pi_{i\cdot}\,\pi_{\cdot j}.
$$

**Krok 2.** Počet pozorování v buňce $(i, j)$ má binomické rozdělení
$Bi(n;\ \pi_{ij})$. Jeho střední hodnota je

$$
n\,\pi_{ij} = n\,\pi_{i\cdot}\,\pi_{\cdot j}.
$$

**Krok 3.** Okrajové pravděpodobnosti nejsou známé, odhadnou se okrajovými relativními
četnostmi:

$$
\hat\pi_{i\cdot} = \frac{n_{i\cdot}}{n}, \qquad \hat\pi_{\cdot j} = \frac{n_{\cdot j}}{n}.
$$

**Krok 4.** Dosazením odhadů do střední hodnoty z kroku 2 vychází očekávaná četnost:

$$
e_{ij} = n \cdot \frac{n_{i\cdot}}{n} \cdot \frac{n_{\cdot j}}{n} = \frac{n_{i\cdot}\, n_{\cdot j}}{n}.
$$

**Krok 5.** Součet očekávaných četností v řádku $i$ je

$$
\sum_{j=1}^{c} e_{ij} = \frac{n_{i\cdot}}{n} \sum_{j=1}^{c} n_{\cdot j} = n_{i\cdot}
$$

a obdobně pro sloupce. Očekávané četnosti mají proto stejné okrajové součty jako
pozorovaná tabulka.

Vzorec se použije v úkolu 1 (funkce `expected_frequencies`), v χ² testu nezávislosti
(sekce 5.3, úkol 3) a ve fázích 3 a 4.

### 5.2 χ² test dobré shody

Test dobré shody porovnává četnosti $O_i$ jedné kategoriální proměnné s $k$ kategoriemi
s očekávanými četnostmi $E_i = n p_i$ při hypotéze $H_0$, která předepisuje
pravděpodobnosti kategorií $p_1, \dots, p_k$ (u hrací kostky $p_i = 1/6$):

$$
\chi^2 = \sum_{i=1}^{k} \frac{(O_i - E_i)^2}{E_i}, \qquad df = k - 1 - m,
$$

kde $m$ je počet parametrů odhadnutých z dat (parametr `ddof`; u pevně zadaných
pravděpodobností $m = 0$). Při platné nulové hypotéze má statistika přibližně rozdělení
$\chi^2(df)$. Velká statistika svědčí proti $H_0$, kritický obor je proto jen pravostranný:
$\chi^2 \ge \chi^2_{1-\alpha}(df)$ a p-hodnota je pravý chvost (funkce
`tables.p_value(..., "greater", df)`). Pro $\alpha = 0{,}05$ je
$\chi^2_{0{,}95}(1) = 3{,}841$, $\chi^2_{0{,}95}(4) = 9{,}488$
a $\chi^2_{0{,}95}(5) = 11{,}070$. Předpokladem je nezávislost pozorování: každé
pozorování patří do právě jedné kategorie a nezávisí na ostatních.

### 5.3 χ² test nezávislosti

Hypotézy jsou $H_0$: řádková a sloupcová proměnná jsou nezávislé, $H_1$: jsou závislé.
Statistika sčítá přes všechny buňky tabulky:

$$
\chi^2 = \sum_{i=1}^{r} \sum_{j=1}^{c} \frac{(n_{ij} - e_{ij})^2}{e_{ij}}, \qquad
df = (r - 1)(c - 1).
$$

Stupně volnosti odpovídají počtu buněk, které lze volně zvolit při daných okrajových
součtech (odvození níže). Závěr testu nezávislosti neříká, jak silná asociace je
(sekce 5.9), ani jakým směrem působí.

**Yatesova korekce na spojitost.** Četnosti $n_{ij}$ jsou celá čísla, statistika
$\chi^2$ proto nabývá jen konečně mnoha hodnot, kdežto p-hodnota se počítá ze spojitého
rozdělení $\chi^2(df)$. U tabulky 2 × 2 je $df = 1$ a tato aproximace diskrétní
statistiky spojitým rozdělením je nejméně přesná. Yatesova korekce zmenší každé
$\lvert n_{ij} - e_{ij} \rvert$ o 0,5 (nejvýše na nulu), tedy o polovinu kroku, o který
se četnost v buňce může změnit:

$$
\chi^2_{Y} = \sum_{i,j} \frac{\left(\max(\lvert n_{ij} - e_{ij} \rvert - 0{,}5;\ 0)\right)^2}{e_{ij}}.
$$

Korigovaná statistika není nikdy větší než nekorigovaná, její p-hodnota je proto stejná
nebo větší. Korekce je konzervativní: test zamítá méně často a skutečná pravděpodobnost
chyby I. druhu bývá menší než $\alpha$.

Funkce `chi2_independence` korekci použije jen u tabulky 2 × 2 a jen při
`correction=True`. Výchozí hodnota je `True` (`independence.correction: true`
v `config.yaml`) ze dvou důvodů: výsledky souhlasí s výchozím nastavením funkce
`scipy.stats.chi2_contingency` a při malých četnostech, kdy je aproximace nejméně
přesná, konzervativní test méně často chybně zamítne platnou nulovou hypotézu.

Nastavení `independence.correction` mění jen χ² test ve fázi 3, a to jen u tabulky
2 × 2, tedy při `data.source: board` (tabulka ruka × oko); tabulka druh × ostrov má
$df = 4$ a korekce se na ni nepoužije. Fáze 4 vypisuje statistiku bez korekce i s korekcí
v každém nastavení; při splněném předpokladu (sekce 5.4) rozhoduje varianta s korekcí,
jinak Fisherův exaktní test.

Korekci je vhodné vypnout (`independence.correction: false`) pro srovnání fáze 3
s výpočtem na tabuli, kde se obvykle počítá statistika bez korekce. Při velkých
četnostech je relativní rozdíl obou variant malý: při stejných podílech rostou rozdíly
$\lvert n_{ij} - e_{ij} \rvert$ úměrně rozsahu $n$, kdežto korekce zůstává 0,5, takže
statistika se korekcí zmenší zhruba o stejnou hodnotu, ale tato hodnota tvoří stále
menší část statistiky. Pro tabulku $\begin{pmatrix} 3 & 6 \\ 8 & 2 \end{pmatrix}$
(kontrola úkolů 1 a 3) zmenší korekce statistiku z 4,232 na 2,534 (o 40,1 %) a změní
i závěr na hladině 0,05 ($p = 0{,}03967$ bez korekce, $p = 0{,}1114$ s korekcí); pro
tabulku s desetinásobnými četnostmi zmenší statistiku z 42,32 na 40,43 (o 4,47 %).
U první tabulky jsou ale některé očekávané četnosti menší než 5, takže nerozhoduje ani
jedna z variant χ² testu, ale Fisherův exaktní test (sekce 5.4 a 5.5).

#### Odvození: stupně volnosti testu nezávislosti

Předpoklady: tabulka má $r$ řádků a $c$ sloupců; očekávané četnosti se počítají
z okrajových součtů (sekce 5.1), takže okrajové součty $n_{i\cdot}$, $n_{\cdot j}$
a součet $n$ jsou při výpočtu statistiky pevné. Bez důkazu se přebírá, že statistika
$\chi^2$ má při platné nulové hypotéze přibližně rozdělení $\chi^2$ s tolika stupni
volnosti, kolik buněk lze při pevných okrajových součtech zvolit volně. Stejná úvaha
vede u výběrového rozptylu k dělení $n - 1$ (viz cvičení 1, výběrový rozptyl).

**Krok 1.** Tabulka má $rc$ buněk. Řádkové součty dávají $r$ podmínek:

$$
\sum_{j=1}^{c} n_{ij} = n_{i\cdot}, \qquad i = 1, \dots, r.
$$

**Krok 2.** Sloupcové součty dávají dalších $c$ podmínek, jedna z nich však plyne
z ostatních, protože součet všech řádkových součtů i součet všech sloupcových součtů je
$n$:

$$
\sum_{i=1}^{r} n_{i\cdot} = \sum_{j=1}^{c} n_{\cdot j} = n.
$$

Nezávislých podmínek je tedy $r + c - 1$.

**Krok 3.** Počet volně zvolitelných buněk je počet buněk zmenšený o počet nezávislých
podmínek:

$$
df = rc - (r + c - 1) = (r - 1)(c - 1).
$$

Volně lze zvolit například buňky v prvních $r - 1$ řádcích a prvních $c - 1$ sloupcích;
poslední řádek a poslední sloupec se dopočítají z okrajových součtů. U tabulky 2 × 2
stačí zvolit $n_{11}$, proto $df = 1$.

**Krok 4.** Ke stejnému výsledku vede vzorec $df = k - 1 - m$ testu dobré shody (sekce
5.2). Kategorií je $k = rc$ a z dat se odhaduje $m = (r - 1) + (c - 1)$ okrajových
pravděpodobností (poslední pravděpodobnost v řádcích i ve sloupcích se dopočítá, protože
jejich součet je 1):

$$
df = rc - 1 - (r - 1) - (c - 1) = (r - 1)(c - 1).
$$

Stupně volnosti určují kritickou hodnotu $\chi^2_{1-\alpha}(df)$ a p-hodnotu v úkolu 3
(funkce `chi2_independence`): tabulka druh × ostrov (3 × 3) má $df = 4$, tabulka
ruka × oko (2 × 2) $df = 1$.

### 5.4 Předpoklady χ² testů a malé očekávané četnosti

Rozdělení $\chi^2$ je jen aproximace, která je dobrá při dostatečných **očekávaných**
četnostech (ne pozorovaných). Cvičení používá přísné pravidlo: všechny očekávané
četnosti $e_{ij} \ge 5$ (`diagnostics.min_expected`). Rozšířené mírnější pravidlo
(Cochranovo) dovoluje nejvýše 20 % buněk s očekávanou četností menší než 5 a žádnou
menší než 1. Pokud předpoklad splněn není:

- sloučí se sousední nebo věcně příbuzné kategorie (např. málo četné kategorie do
  kategorie „ostatní“); slučuje se podle významu kategorií, ne podle výsledku testu;
- u tabulky 2 × 2 se použije Fisherův exaktní test (sekce 5.5);
- u testu dobré shody se přesná pravděpodobnost spočítá z multinomického rozdělení nebo
  simulací (rozšiřující úkol R1).

Kolmogorovův–Smirnovův test se pro kategoriální data nehodí: předpokládá spojité
rozdělení.

### 5.5 Fisherův exaktní test

Fisherův test tabulky 2 × 2 $\begin{pmatrix} a & b \\ c & d \end{pmatrix}$ vychází
z pevných řádkových a sloupcových součtů. Při platné nulové hypotéze nezávislosti má
levá horní buňka hypergeometrické rozdělení a pravděpodobnost pozorované tabulky je

$$
P = \frac{\binom{a+b}{a} \binom{c+d}{c}}{\binom{n}{a+c}}
  = \frac{(a+b)!\,(c+d)!\,(a+c)!\,(b+d)!}{n!\,a!\,b!\,c!\,d!}.
$$

Toto číslo je pravděpodobnost jediné tabulky, **není** to p-hodnota. Oboustranná
p-hodnota je součet pravděpodobností všech tabulek se stejnými okrajovými součty, které
nejsou pravděpodobnější než pozorovaná tabulka. Levá horní buňka těchto tabulek probíhá
hodnoty od $\max(0;\ (a+c) - (c+d))$ do $\min(a+b;\ a+c)$; ostatní buňky se dopočítají
z okrajů. Test nepotřebuje velké četnosti, výsledek je přesný (p-hodnota nepoužívá
aproximaci). Je však konzervativní: skutečná pravděpodobnost chyby I. druhu bývá menší
než $\alpha$, protože p-hodnota nabývá jen několika hodnot.

### 5.6 Interval spolehlivosti pro podíl

Podíl zásahů nebo podíl jedné kategorie se odhaduje výběrovým podílem $\hat p = k/n$.
Cvičení používá Wilsonův interval ze cvičení 3 (funkce `intervals.proportion_ci`,
`estimation.proportion_method: wilson`), který na rozdíl od Waldova intervalu drží
spolehlivost i pro malé $n$ a podíl blízko 0 nebo 1:

$$
\frac{\hat p + \dfrac{z^2}{2n}}{1 + \dfrac{z^2}{n}} \pm
\frac{z}{1 + \dfrac{z^2}{n}} \sqrt{\frac{\hat p (1 - \hat p)}{n} + \frac{z^2}{4n^2}},
\qquad z = z_{1-\alpha/2}.
$$

### 5.7 McNemarův test (párová data)

Když titíž lidé hází dominantní i nedominantní rukou, výsledky nejsou dvě nezávislé
skupiny, ale páry. Do tabulky 2 × 2 se zapisují osoby podle dvojice výsledků:

| | nedominantní zásah | nedominantní mine |
|---|---|---|
| **dominantní zásah** | $a$ | $b$ |
| **dominantní mine** | $c$ | $d$ |

Součet tabulky je počet osob $n$, ne počet hodů $2n$. Podíl zásahů dominantní rukou je
$(a + b)/n$, nedominantní $(a + c)/n$ a jejich rozdíl $(b - c)/n$ závisí jen na
nesouhlasných párech $b$ a $c$. Hypotézy: $H_0$: pravděpodobnost zásahu je pro obě ruce
stejná, $H_1$: liší se. Při platné nulové hypotéze je každý nesouhlasný pár se stejnou
pravděpodobností typu $b$ i $c$, takže $b$ má binomické rozdělení $Bi(b + c;\ 0{,}5)$.

- **Exaktní test:** p-hodnota je součet binomických pravděpodobností
  $\binom{b+c}{j} / 2^{b+c}$ všech výsledků $j$, které nejsou pravděpodobnější než
  pozorovaný (pro $b \ne c$ dvojnásobek menšího chvostu, nejvýše 1).
- **χ² aproximace** s korekcí na spojitost, $df = 1$:

$$
\chi^2 = \frac{(\lvert b - c \rvert - 1)^2}{b + c};
$$

  bez korekce se v čitateli odečítá 0 místo 1. Při malém počtu nesouhlasných párů
  $b + c$ je aproximace nepřesná, proto ve výchozí konfiguraci rozhoduje exaktní test
  (`mcnemar.exact: true`) a χ² aproximace se vypisuje pro srovnání.

Chybou by bylo použít na párová data χ² test nezávislosti nebo test dvou nezávislých
podílů: ty párování ignorují a testují jinou hypotézu.

### 5.8 Poměr rizik a poměr šancí

Tabulka 2 × 2 má v řádcích skupiny (exponovaní, neexponovaní) a ve sloupcích výskyt jevu
(ano, ne): $\begin{pmatrix} a & b \\ c & d \end{pmatrix}$. **Poměr rizik** (relativní
riziko) porovnává pravděpodobnosti jevu ve skupinách, **poměr šancí** šance
$p/(1 - p)$:

$$
RR = \frac{a/(a+b)}{c/(c+d)}, \qquad OR = \frac{a\,d}{b\,c}.
$$

Hodnota 1 znamená žádnou asociaci. Intervaly spolehlivosti vycházejí z přibližně
normálního rozdělení logaritmu odhadu:

$$
SE(\ln RR) = \sqrt{\frac{1}{a} - \frac{1}{a+b} + \frac{1}{c} - \frac{1}{c+d}}, \qquad
SE(\ln OR) = \sqrt{\frac{1}{a} + \frac{1}{b} + \frac{1}{c} + \frac{1}{d}},
$$

$$
\left(\exp(\ln \theta - z_{1-\alpha/2}\, SE);\ \exp(\ln \theta + z_{1-\alpha/2}\, SE)\right),
$$

kde $\theta$ je $RR$ nebo $OR$ a $z_{0{,}975} = 1{,}960$. Interval je nesymetrický kolem
odhadu. Obsahuje-li hodnotu 1, nelze na hladině $\alpha$ tvrdit, že asociace existuje.
Při nulové buňce není logaritmus definován; přičte se 0,5 ke všem buňkám (korekce +0,5,
`src/assumptions.py`).

Poměr rizik vyžaduje, aby četnosti jevu ve skupinách odpovídaly populaci (kohortová
studie, průřezové šetření). Ve studii případů a kontrol volí výzkumník počet případů
a kontrol, podíl jevu ve skupině proto nic neodhaduje a smysl má jen poměr šancí. U vzácného
jevu jsou $OR$ a $RR$ přibližně stejné.

### 5.9 Cramérovo V

Statistika $\chi^2$ roste s rozsahem $n$, a proto sama o síle asociace nevypovídá.
Cramérovo $V$ ji normuje do intervalu $[0;\ 1]$:

$$
V = \sqrt{\frac{\chi^2}{n\,(\min(r, c) - 1)}},
$$

kde $\chi^2$ je statistika bez Yatesovy korekce. $V = 0$ znamená stejné profily všech
řádků, $V = 1$ úplnou závislost (z kategorie jedné proměnné lze určit kategorii druhé).
U tabulky 2 × 2 je $V$ absolutní hodnota korelačního koeficientu $\varphi$.

### 5.10 Simpsonův paradox a Mantelův–Haenszelův odhad

Asociace v souhrnné tabulce se může lišit od asociace ve všech vrstvách, nebo být
dokonce opačná, pokud třetí proměnná (vrstva) souvisí s expozicí i s výsledkem. Ukázka
se syntetickými daty: léčba A a B u mladších a starších pacientů, úspěch / neúspěch.

| Vrstva | A: úspěch / celkem | B: úspěch / celkem | $OR$ (A proti B) |
|---|---|---|---|
| mladší | 45 / 50 (0,9) | 80 / 100 (0,8) | 2,25 |
| starší | 30 / 100 (0,3) | 5 / 25 (0,2) | 1,714 |
| souhrnná tabulka | 75 / 150 (0,5) | 85 / 125 (0,68) | 0,4706 |

V obou vrstvách je léčba A úspěšnější, v souhrnné tabulce méně úspěšná: léčbu A
dostali častěji starší pacienti, u kterých je úspěch méně častý. Řešením je
stratifikovaná analýza. Mantelův–Haenszelův odhad společného poměru šancí z $K$ vrstev
s tabulkami $\begin{pmatrix} a_k & b_k \\ c_k & d_k \end{pmatrix}$ a součty $n_k$ je

$$
OR_{MH} = \frac{\sum_{k=1}^{K} a_k d_k / n_k}{\sum_{k=1}^{K} b_k c_k / n_k};
$$

v ukázce $OR_{MH} = 1{,}976$. Odhad předpokládá přibližně stejný poměr šancí ve všech
vrstvách. Liší-li se souhrnný a Mantelův–Haenszelův poměr šancí výrazně, vrstva
asociaci zkresluje (zavádějící proměnná).

## Měření

Ke cvičení patří dvě měření. Na praktické výuce v týdnu před cvičením se u hodu šipkou
na terč dominantní a nedominantní rukou měří vzdálenost hrotu od středu terče a z ní se
určí zásah či mine; každý účastník hází oběma rukama (párová data, McNemarův test).
Náhradní měření na hodině je dominantní ruka × dominantní oko všech přítomných (tabulka
2 × 2 dvou nezávislých proměnných, χ² test a Fisherův test). Obě měření mají jinou
strukturu dat, proto má každé vlastní šablonu CSV.
Obecné zásady (souhlas měřené osoby, anonymizace, kvalita a zápis dat) uvádí stránka webu
předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Naměřená data se
nenahrávají do repozitáře ani jinam.

### Zásahy terče dominantní a nedominantní rukou (McNemarův test)

**Otázka a hypotézy (předem).** Otázka zní: *Liší se pravděpodobnost zásahu terče
dominantní a nedominantní rukou?* Před měřením se zapíše nastavení terče (výška středu
terče, vzdálenost odhodové čáry), poloměr zásahu $R$, hladina $\alpha = 0{,}05$ a hypotézy
$H_0$: pravděpodobnost zásahu je pro obě ruce stejná, $H_1$: liší se (oboustranná
alternativa; směr se neodvozuje z naměřených dat).

**Měření na praxi.** Celá skupina (přibližně 15–30 osob), každý účastník jeden hod
šipkou dominantní a jeden hod nedominantní rukou.

- Pomůcky: terč na šipky, šipky (ocelové pro sisalový terč, softové s plastovým hrotem
  pro elektronický terč), pásmo nebo pravítko s milimetrovým dělením, páska na vyznačení
  odhodové čáry, mince. Všichni házejí stejnými šipkami.
- Nastavení: obvykle se terč zavěšuje tak, aby jeho střed byl ve výšce 1,73 m nad
  podlahou, a odhodová čára se vyznačí ve vodorovné vzdálenosti 2,37 m od čela terče.
  Jde o běžné nastavení při hře šipek, ne o požadavek předmětu; vyučující může vzdálenost
  zkrátit. Nastavení je pro všechny stejné a zapíše se před měřením.
- U každého hodu se změří vzdálenost hrotu šipky od středu terče a zapíše se v cm
  s rozlišením 0,5 cm. Šipka mimo terč, odražená nebo vypadlá je mine a vzdálenost se
  u ní nezapisuje.
- Zásah je šipka, jejíž hrot je od středu terče nejvýše $R$; vzdálenost rovná $R$ je
  zásah. Poloměr $R$ se stanoví před měřením a během měření se nemění. Výchozí
  $R = 10$ cm leží na standardním terči přibližně v pásu trojnásobků; zvolené $R$
  zapište do `throw.hit_radius_cm` v `config.yaml`. Poloměr se volí tak, aby dominantní rukou zasáhla přibližně polovina až dvě
  třetiny skupiny: když zasáhnou téměř všichni nebo téměř nikdo, je nesouhlasných párů
  málo a McNemarův test má malou sílu. Podle zkušebních hodů před měřením lze $R$
  zvětšit nebo zmenšit; změnu je nutné zapsat předem, ne podle naměřených dat.
- Rozptyl zásahů v ploše (vzdálenost hrotu od středu) je spojitá veličina; cvičení z ní
  dělá binární zásah, protože McNemarův test pracuje s párovými binárními výsledky, a jiné
  zpracování vzdáleností je jen možné rozšíření mimo úkoly cvičení.
- Dominantní ruka je ruka, kterou účastník píše. Pořadí rukou určí hod mincí (u poloviny
  skupiny začíná dominantní ruka), aby výsledek nezkreslilo učení ani únava. Před měřením
  je jeden zkušební hod každou rukou, který se nezapisuje.
- Vzdálenost měří a zapisuje pozorovatel, ne házející, dříve než se šipka z terče
  vytáhne; k terči jde až na pokyn, když nikdo nehází. Pásmo přiloží ke středu terče
  a odečte vzdálenost k místu, kde je zabodnutý hrot.
- Bezpečnost: hází vždy jen jeden účastník a jen na pokyn. Nikdo nestojí před odhodovou
  čarou ani v dráze hodu a kolem terče nikdo neprochází. Šipky se z terče vytahují až na
  pokyn, když nikdo nehází, a předávají se z ruky do ruky, nehází se.
- Každá osoba přispívá jedním řádkem (dvojicí výsledků). K datům si poznamenejte výšku
  terče, vzdálenost odhodové čáry, druh šipek a terče a poloměr zásahu $R$.

**Náhradní měření na hodině (5 minut).** Dominantní ruka a dominantní oko každého
přítomného (viz další měření). Hod na hodině lze nahradit hodem papírové koule
(zmačkaný list A4) do koše ze vzdálenosti 3 m každou rukou; zapisují se jen sloupce
zásahu, sloupce vzdálenosti zůstanou prázdné.

**Jednotky a očekávaný rozsah.** Vzdálenost se zapisuje v cm s rozlišením 0,5 cm
a desetinnou tečkou (například `7.5`); je to nezáporné číslo. Výsledek hodu ve sloupci
zásahu je 1 (zásah) nebo 0 (mine); jiná hodnota je chyba zápisu. Počet řádků je počet
osob.

**Zdroje chyb.** Chyba odečtu vzdálenosti (pásmo není přiložené ke středu, šipka
zabodnutá šikmo), zvlášť u šipky blízko hranice $R$, kde rozhoduje o zásahu; učení
a únava (proto los pořadí), různé šipky nebo různá vzdálenost u různých osob.
Test předpokládá nezávislé osoby: jedna osoba nesmí přispět více řádky. Při malém počtu
nesouhlasných párů $b + c$ je χ² aproximace nepřesná a rozhoduje exaktní test (sekce 5.7).

**Alternativní způsoby měření.** Místo jednoho hodu lze zapsat úspěch série (například
aspoň 2 zásahy ze 3 hodů každou rukou); výsledek je opět binární a tabulka párů má stejný
tvar. Bez terče na šipky lze házet tenisovým míčkem do obruče nebo kruhu vyznačeného
páskou (průměr přibližně 1 m, vzdálenost orientačně 6–8 m; zásah je první dopad míčku
uvnitř kruhu nebo na jeho okraji, v prostoru cíle při hodu nikdo nestojí), papírovou
koulí do koše (jako náhradní měření) nebo basketbalovým míčem na koš (trestný hod).
Zvolený způsob zapište k datům.

**Zápis:** `data/measurement_throw_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo osoby (žádné jméno) | — |
| `dominant_hit` | hod dominantní rukou: 1 zásah, 0 mine; může zůstat prázdné, je-li zapsaná vzdálenost | — |
| `nondominant_hit` | hod nedominantní rukou: 1 zásah, 0 mine; může zůstat prázdné, je-li zapsaná vzdálenost | — |
| `dominant_distance_cm` | nepovinné: vzdálenost hrotu od středu terče při hodu dominantní rukou; u šipky mimo terč prázdné | cm |
| `nondominant_distance_cm` | nepovinné: totéž pro nedominantní ruku | cm |

Je-li vzdálenost zapsaná a sloupec zásahu prázdný, pipeline zásah odvodí: zásah je
vzdálenost nejvýše `throw.hit_radius_cm`. Jsou-li vyplněné oba sloupce, pipeline
zkontroluje, že si odpovídají, a při rozporu ohlásí chybu dat s číslem řádku. Šipka mimo
terč má zásah 0 a prázdnou vzdálenost; prázdný zásah i vzdálenost téhož hodu je chyba
zápisu. Sloupce vzdálenosti lze ze souboru vynechat; pak se zapisují jen zásahy.

### Dominantní ruka × dominantní oko (χ² test a Fisherův test)

**Otázka a hypotézy (předem).** Otázka zní: *Souvisí dominantní oko s dominantní rukou?*
Hypotézy $H_0$: dominantní ruka a dominantní oko jsou nezávislé, $H_1$: jsou závislé;
$\alpha = 0{,}05$.

**Měření na praxi.** Měří se na hodině (náhradní měření) a lze ho provést i na praxi
se stejným postupem.

**Náhradní měření na hodině (5 minut).** Každý přítomný student, pomůckou je list papíru
s otvorem o průměru přibližně 3 cm.

1. Dominantní ruka je ruka, kterou student píše (`P` pravá, `L` levá).
2. Dominantní oko (Portův test): student drží papír s otvorem v natažených rukou a oběma
   očima se dívá otvorem na vzdálený bod (například roh tabule). Zavře levé oko: zůstane-li
   bod v otvoru, je dominantní pravé oko (`P`), jinak levé (`L`). Výsledek ověří zavřením
   druhého oka.
3. Každý student zapíše dvojici anonymně do jedné ze čtyř buněk tabulky na tabuli.

**Jednotky a očekávaný rozsah.** Hodnoty `P` nebo `L`. Ve skupině o 15–25 studentech
bývá levorukých málo, takže některé očekávané četnosti klesnou pod 5 a rozhoduje
Fisherův test.

**Zdroje chyb.** Nejednoznačný výsledek testu oka (zopakovat), smíšená lateralita
(zapisuje se ruka, kterou student píše), ovlivnění odpovědí při hlasování nahlas.

**Alternativní způsoby měření.** Dominantní oko lze určit také pohledem jedním okem do
ruličky z papíru (kaleidoskopový test); dominantní nohu (kopnutí do míče) lze zapsat
místo oka. Zvolený test zapište k datům.

**Zápis:** `data/measurement_laterality_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo studenta (žádné jméno) | — |
| `hand` | dominantní ruka: `P` nebo `L` | — |
| `eye` | dominantní oko: `P` nebo `L` | — |

### Zápis do Pythonu

Zkopírujte šablony do adresáře `data\own\` pod názvy `measurement_throw.csv`
a `measurement_laterality.csv` a doplňte hodnoty (jeden řádek na osobu):

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_throw_template.csv data\own\measurement_throw.csv
Copy-Item data\measurement_laterality_template.csv data\own\measurement_laterality.csv
```

Měření zásahů zpracuje fáze 5, měření ruka × oko fáze 4 a 6. V `config.yaml` nastavte
`data.source: board`, aby i χ² test nezávislosti ve fázi 3 počítal s tabulkou ruka × oko
místo dat Palmer Penguins. Výsledek pipeline porovnejte s výpočtem na cvičení. Dokud
soubor v `data\own\` neexistuje, pipeline použije syntetickou ukázku a vypíše upozornění.
Adresář `data\own\` je v `.gitignore`.

Kontrola zpracování: bez vlastních souborů vypíše pipeline pro ukázku zásahů (zásahy
odvozené ze vzdáleností s výchozím poloměrem $R$) tabulku
párů s $b = 7$ a $c = 1$ a exaktní p-hodnotu McNemarova testu 0,07031, pro ukázku
ruka × oko tabulku $\begin{pmatrix} 16 & 5 \\ 1 & 2 \end{pmatrix}$ a p-hodnotu Fisherova
testu 0,1937.

## Data

**Palmer Penguins** (`palmerpenguins.load_penguins()`, balík `palmerpenguins` 0.1.6,
data jsou jeho součástí): 344 tučňáků tří druhů (`species`: Adelie, Chinstrap, Gentoo) ze
tří ostrovů souostroví Palmer v Antarktidě (`island`: Biscoe, Dream, Torgersen),
s pohlavím (`sex`: female, male; u 11 tučňáků chybí) a rozměry těla. Cvičení používá jen
kategoriální proměnné; tučňáci s chybějící hodnotou zvolené proměnné se vynechají
a pipeline jejich počet vypíše.

- **Citace:** Horst, A. M., Hill, A. P., Gorman, K. B. (2020): palmerpenguins: Palmer
  Archipelago (Antarctica) penguin data. R package version 0.1.0.
  doi:10.5281/zenodo.3960218. Data: Gorman, K. B., Williams, T. D., Fraser, W. R.
  (2014): Ecological sexual dimorphism and environmental variability within a community
  of Antarctic penguins (genus *Pygoscelis*). *PLoS ONE* 9(3): e90081,
  doi:10.1371/journal.pone.0090081.
- **Licence:** data CC0 (podle README balíku, v souladu s pravidly Palmer Station LTER).

**China smoking** (`statsmodels.datasets.china_smoking`, balík `statsmodels` 0.15.0, data
jsou jeho součástí): studie případů a kontrol v 8 čínských městech; v každém městě
tabulka 2 × 2 kouření (ano, ne) × rakovina plic (ano, ne). Pipeline z ní počítá poměr
šancí pro každé město, poměr šancí souhrnné tabulky a Mantelův–Haenszelův společný poměr
šancí (fáze 7).

- **Citace** (podle popisu datové sady v balíku): Liu, Z. (1992): Smoking and Lung Cancer
  Incidence in China. *International Journal of Epidemiology*, 21, s. 197–201.
- **Licence:** balík uvádí jen zdroj publikace, licenci pro šíření neuvádí. Data se
  v tomto repozitáři nešíří, načítají se z nainstalovaného balíku `statsmodels`
  a používají se s citací.

**Hod kostkou** (fáze 2): četnosti stěn 1–6 ze 73 hodů, převzaté z uloženého výstupu původního
cvičení předmětu (`goodness_of_fit.observed`); původní cvičení hody simulovalo náhodnými
čísly bez seedu, proto se přebírají pevné četnosti.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_throw_example.csv` | 20 syntetických osob, vzdálenost hrotu od středu terče (cm) dominantní a nedominantní rukou; zásah jen u šipek mimo terč (0), jinak ho pipeline odvodí | `data/make_example.py`, seed 20261214, dvojice výsledků z multinomického rozdělení s pravděpodobnostmi 0,35; 0,35; 0,05; 0,25 (oba zásah; jen dominantní; jen nedominantní; oba mine), k nim vzdálenosti: u zásahu nejvýše $R$, u mine větší než $R$, nebo šipka mimo terč |
| `data/measurement_laterality_example.csv` | 24 syntetických studentů, dominantní ruka a oko (P/L) | `data/make_example.py`, seed 20261214, ruka P s pravděpodobností 0,85, oko P s pravděpodobností 0,7 u praváků a 0,35 u leváků |
| `data/own/` | vlastní měření | není v repozitáři |

Ukázková data obou měření jsou syntetická; zvolené pravděpodobnosti a vzdálenosti
nepředpovídají výsledek měření skupiny.

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `paths` | vlastní a ukázkové soubory obou měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | `source: public` (Palmer Penguins, proměnné `row` a `column` z `species`, `island`, `sex`), nebo `board` (ruka × oko) pro χ² test nezávislosti ve fázi 3 |
| `goodness_of_fit` | pozorované četnosti `observed`, relativní váhy kategorií `weights` při $H_0$ ($p_i = w_i / \sum w$) a hladina `alpha` (fáze 2) |
| `independence` | hladina `alpha` (fáze 3 a 4) a Yatesova korekce `correction` χ² testu ve fázi 3 (jen tabulka 2 × 2, tedy `data.source: board`): `true` jako výchozí nastavení `scipy.stats.chi2_contingency`, `false` bez korekce jako výpočet na tabuli; fáze 4 vypisuje obě varianty (sekce 5.3) |
| `throw` | poloměr zásahu `hit_radius_cm` v cm (výchozí 10, musí být kladný): zásah je vzdálenost hrotu od středu nejvýše $R$; použije se u řádků se zapsanou vzdáleností (fáze 1, sekce Měření) |
| `mcnemar` | hladina `alpha`, rozhodující varianta `exact` (exaktní test, nebo χ² aproximace) a korekce na spojitost `correction` (fáze 5) |
| `estimation` | spolehlivost `confidence_level` a metoda intervalu pro podíl `proportion_method` (`normal` = Waldův, `wilson`; fáze 5–7) |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 8; nejmenší očekávaná četnost `min_expected` |
| `plotting` | rozlišení a velikost grafů |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig
├── paths: PathsConfig
├── data: DataConfig
├── goodness_of_fit: GoodnessOfFitConfig
├── independence: IndependenceConfig
├── throw: ThrowConfig
├── mcnemar: McNemarConfig
├── estimation: EstimationConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.independence.alpha`), ne přes slovníkové
klíče: editor odhalí překlep v názvu atributu ihned, chybějící klíč slovníku by se
projevil až za běhu. Neznámý nebo chybějící klíč, hodnota nesprávného typu (např.
`correction: "yes"` místo `true`) a nepřípustná hodnota ukončí pipeline hláškou
`[CHYBA KONFIGURACE] …` se jménem klíče.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte svou funkci `proportion_ci` ze souboru `spst_lib\intervals.py` cvičení 3
   do stubu `spst_lib\intervals.py` (nahraďte jen tělo funkce). Celý soubor nekopírujte:
   ostatní funkce modulu potřebují modul `describe`, který toto cvičení nemá.
2. Zkopírujte své funkce `critical_value` a `p_value` (ze cvičení 4 nebo pozdějšího) do
   stubu `spst_lib\tables.py`, nebo celý soubor `spst_lib\tables.py` ze cvičení 5
   a novějšího. Soubor ze cvičení 4 rozdělení F nezná, proto ho celý nekopírujte.
3. Spusťte `python -m pytest -v -k "Tables or Intervals"`: testy převzatých funkcí mají
   skončit `XPASS`.

Bez zkopírovaných funkcí pipeline proběhne až do konce, ale fáze, které je volají, se
přeskočí; fáze 8 vypíše převzaté funkce jako „není hotová“.

### Blok 1: `spst_lib/categorical.py`

**Úkol 1 – funkce `expected_frequencies`.** Očekávané četnosti podle sekce 5.1 jako
vnější součin řádkových a sloupcových součtů dělený $n$ (`numpy.outer`). Kontrola: pro
tabulku $\begin{pmatrix} 3 & 6 \\ 8 & 2 \end{pmatrix}$ vyjde
$e_{11} = 5{,}211$ a $e_{22} = 4{,}211$.

**Úkol 2 – funkce `chi2_gof`.** Test dobré shody podle sekce 5.2; p-hodnotu spočítejte
funkcí `tables.p_value("chi2", statistic, "greater", df)`. Bez `expected` jsou
kategorie stejně pravděpodobné. Fáze 2 pak vypíše test hodu kostkou a uloží graf
`graphs/goodness_of_fit.png`.

**Úkol 3 – funkce `chi2_independence`.** Test nezávislosti podle sekce 5.3 s očekávanými
četnostmi z úkolu 1. Yatesovu korekci použijte jen při `correction=True` a $df = 1$.
Kontrola: pro tabulku z úkolu 1 vyjde bez korekce $\chi^2 = 4{,}232$ ($p = 0{,}03967$),
s korekcí $\chi^2 = 2{,}534$ ($p = 0{,}1114$).

**Úkol 4 – funkce `cramers_v`.** Cramérovo $V$ podle sekce 5.9 ze statistiky bez korekce
(volejte `chi2_independence(table, correction=False)`). Kontrola: pro tabulku z úkolu 1
vyjde $V = 0{,}4719$.

**Úkol 5 – funkce `mcnemar`.** McNemarův test podle sekce 5.7. Exaktní p-hodnotu sečtěte
z binomických pravděpodobností (`math.comb(m, j) / 2**m`) s relativní tolerancí
$1 + 10^{-7}$ jako v úkolu 9; statistika exaktního testu je $\min(b, c)$ a $df$ je
`math.nan`. Kontrola: pro tabulku párů $\begin{pmatrix} 20 & 12 \\ 4 & 9 \end{pmatrix}$
vyjde exaktní $p = 0{,}07681$ a s χ² aproximací s korekcí $\chi^2 = 3{,}0625$
($p = 0{,}08012$).

**Úkol 6 – funkce `relative_risk`** a **úkol 7 – funkce `odds_ratio`.** Odhady
a intervaly podle sekce 5.8; kvantil $z_{1-\alpha/2}$ spočítejte funkcí
`tables.quantile("norm", ...)`. Kontrola: pro tabulku
$\begin{pmatrix} 40 & 60 \\ 25 & 75 \end{pmatrix}$ vyjde $RR = 1{,}6$ s 95% intervalem
(1,056; 2,425) a $OR = 2$ s intervalem (1,093; 3,659).

### Blok 2: `src/exact.py`

**Úkol 8 – funkce `table_probability`.** Pravděpodobnost tabulky podle sekce 5.5
z kombinačních čísel `math.comb`. Kontrola: pro tabulku z úkolu 1 vyjde $P = 0{,}05001$.

**Úkol 9 – funkce `fisher_exact`.** Oboustranná p-hodnota podle sekce 5.5:

1. Spočítejte řádkové součty $r_1$, $r_2$ a první sloupcový součet $c_1$.
2. Pro každé $a$ od $\max(0;\ c_1 - r_2)$ do $\min(r_1;\ c_1)$ sestavte tabulku
   $\begin{pmatrix} a & r_1 - a \\ c_1 - a & r_2 - c_1 + a \end{pmatrix}$ a spočítejte
   její pravděpodobnost funkcí `table_probability`.
3. Sečtěte pravděpodobnosti tabulek, pro které je $P \le P_{\mathrm{pozorovaná}} \cdot
   (1 + 10^{-7})$; tolerance započítá i tabulky stejně pravděpodobné jako pozorovaná,
   které se od ní liší jen zaokrouhlovací chybou.

Kontrola: pro tabulku z úkolu 1 vyjde $p = 0{,}06978$. Fáze 4 pak porovná χ² test
s korekcí a bez ní s Fisherovým testem pro tabulku ruka × oko a podle očekávaných
četností vypíše, který test rozhoduje.

### Blok 3: `src/paired.py`

**Úkol 10 – funkce `paired_table`.** Tabulka párů podle sekce 5.7: řádky jsou výsledek
dominantní ruky (1, 0), sloupce výsledek nedominantní ruky (1, 0), v buňce je počet osob
s danou dvojicí. Kontrola: pro výsledky `[1, 1, 0, 1, 0]` a `[1, 0, 0, 0, 1]` vyjde
$\begin{pmatrix} 1 & 2 \\ 1 & 1 \end{pmatrix}$. Fáze 5 pak vypíše podíly zásahů
s intervaly, McNemarův test a uloží graf `graphs/hits_by_hand.png`.

### Blok 4: `src/stratified.py`

**Úkol 11 – funkce `mantel_haenszel_or`.** Společný poměr šancí podle sekce 5.10 z pole
tvaru `(K, 2, 2)`. Kontrola: pro ukázku Simpsonova paradoxu v sekci 5.10 vyjde
$OR_{MH} = 1{,}976$. Fáze 7 pak vypíše poměry šancí v 8 městech, souhrnný a společný
poměr šancí a uloží graf `graphs/forest_china_smoking.png`.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.source: board` | fáze 3 počítá s tabulkou ruka × oko: dvě ze čtyř očekávaných četností jsou menší než 5, $\chi^2 = 0{,}7203$ s korekcí ($p = 0{,}3960$), $V = 0{,}3118$; závěr je jen orientační |
| `data.column: sex` | druh × pohlaví (11 tučňáků vynecháno): $\chi^2 = 0{,}04861$, $df = 2$, $p = 0{,}9760$, $V = 0{,}01208$; profily řádků jsou téměř stejné |
| `independence.correction: false` | ve fázi 3 se nic nezmění (tabulka 3 × 3, $df = 4$); s `data.source: board` vyjde bez korekce $\chi^2 = 2{,}334$ ($p = 0{,}1266$) |
| `mcnemar.exact: false` | rozhoduje χ² aproximace s korekcí: $\chi^2 = 3{,}125$, $p = 0{,}07710$, $H_0$ nezamítáme stejně jako exaktní test ($p = 0{,}07031$) |
| `mcnemar: {exact: false, correction: false}` | $\chi^2 = 4{,}5$, $p = 0{,}03389$: bez korekce test při $b + c = 8$ zamítá, ačkoli exaktní test nezamítá |
| `estimation.proportion_method: normal` | Waldovy intervaly pro podíl zásahů (0,4992; 0,9008) a (0,1853; 0,6147) jsou symetrické kolem odhadu |
| `goodness_of_fit.observed: [1, 4, 3, 2, 1, 4]` | všechny očekávané četnosti jsou 2,5, předpoklad není splněn; $\chi^2 = 3{,}8$, $p = 0{,}5786$ je jen orientační |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–4 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `simulate_gof_rejection`.** Skutečná hladina χ² testu dobré shody při
malých očekávaných četnostech: vygenerujte `repetitions` výběrů z multinomického
rozdělení (`rng.multinomial(n, p, size=repetitions)`), u každého spočítejte p-hodnotu
testu `gof` a vraťte podíl p-hodnot nejvýše $\alpha$. Kontrola: pro pravděpodobnosti
$(0{,}6;\ 0{,}2;\ 0{,}1;\ 0{,}1)$, $n = 12$ a $\alpha = 0{,}05$ je přesná skutečná hladina
(součet multinomických pravděpodobností všech výsledků, ve kterých test zamítá) 0,06032,
tedy vyšší než $\alpha$. Simulace 4 000 výběrů se od ní liší nejvýše o několik
Monte Carlo chyb $\sqrt{0{,}06032 \cdot 0{,}9397 / 4000} \doteq 0{,}003764$.

**Úkol R2 – funkce `cmh_test`.** Cochranův–Mantelův–Haenszelův test hypotézy, že společný
poměr šancí všech vrstev je 1:

$$
\chi^2_{MH} = \frac{\left(\left\lvert \sum_k (a_k - E_k) \right\rvert - k_c\right)^2}{\sum_k V_k},
\quad E_k = \frac{r_{1k}\, c_{1k}}{n_k}, \quad
V_k = \frac{r_{1k}\, r_{2k}\, c_{1k}\, c_{2k}}{n_k^2\,(n_k - 1)},
$$

kde $k_c = 0{,}5$ s korekcí na spojitost, jinak 0, a $df = 1$. Kontrola: pro data China
smoking vyjde bez korekce $\chi^2_{MH} = 280{,}1$ a s korekcí $279{,}4$.

**Úkol R3 – funkce `fisher_one_sided`.** Jednostranná p-hodnota Fisherova testu:
součet pravděpodobností tabulek s levou horní buňkou nejvýše $a$ (`less`), nebo aspoň $a$
(`greater`). Kontrola: pro ukázku ruka × oko vyjde pro `greater` $p = 0{,}1937$ a pro
`less` $p = 0{,}9827$; součet obou je 1 plus pravděpodobnost pozorované tabulky
($P = 0{,}1764$).

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablony a ukázková data obou měření, náhrada vlastních dat ukázkou, chybná data, odvození zásahu ze vzdálenosti a kontrola shody, Palmer Penguins a China smoking |
| `TestCore` | kontroly vstupů v `spst_lib/core.py` |
| `TestTables`, `TestIntervals` | funkce ze cvičení 3 a 4 (předpoklad) |
| `TestCategorical` | očekávané četnosti, χ² testy, Cramérovo $V$, McNemarův test, poměr rizik a šancí (úkoly 1–7) |
| `TestExact` | pravděpodobnost tabulky a Fisherův test (úkoly 8 a 9) |
| `TestPaired` | tabulka párů (úkol 10) |
| `TestStratified` | souhrnná tabulka a Mantelův–Haenszelův odhad (úkol 11) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 8): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: oba zdroje dat, korekce a varianta McNemarova testu z konfigurace, korekce +0,5, přeskočení přesně závislých fází při nedokončené funkci, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`). `FAILED` znamená chybný
výsledek. `ERROR` znamená, že se test nespustil, protože se nenačetl modul (např.
syntaktická chyba v souboru knihovny; `python cviceni_08.py` ji vypíše jako
`[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hodnotami
v `test_data/reference_cv08.npz` ze `scipy.stats` a `statsmodels` (relativní tolerance
$10^{-12}$); χ² test hodu kostkou se navíc porovná s uloženým výstupem původního cvičení.
Simulace rozšiřujícího úkolu R1 se posuzuje v násobcích Monte Carlo chyby. Spusťte také
`python cviceni_08.py` a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani
`[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (4 platné číslice, kritické hodnoty na 3 desetinná
místa; ukázková data měření, seed 20261214):

| Fáze | Veličina | Výsledek |
|---|---|---|
| 2 | hod kostkou, $n = 73$, $E_i = 12{,}17$ | $\chi^2 = 12{,}40$, $df = 5$, $p = 0{,}02973$; $\chi^2_{0{,}95}(5) = 11{,}070$, $H_0$ zamítáme |
| 3 | druh × ostrov, $n = 344$, nejmenší $e_{ij} = 10{,}28$ | $\chi^2 = 299{,}6$, $df = 4$, $p = 1{,}355 \cdot 10^{-63}$; $\chi^2_{0{,}95}(4) = 9{,}488$; $V = 0{,}6598$ |
| 4 | ruka × oko $\begin{pmatrix} 16 & 5 \\ 1 & 2 \end{pmatrix}$, nejmenší $e_{ij} = 0{,}875$ | $\chi^2 = 2{,}334$ ($p = 0{,}1266$), s korekcí $0{,}7203$ ($p = 0{,}3960$); $P = 0{,}1764$; Fisherův test $p = 0{,}1937$, $H_0$ nezamítáme |
| 5 | páry $\begin{pmatrix} 7 & 7 \\ 1 & 5 \end{pmatrix}$, $n = 20$ | zásahy dominantní 0,7 (0,4810; 0,8545), nedominantní 0,4 (0,2188; 0,6134); $\chi^2 = 3{,}125$ ($p = 0{,}07710$); exaktní $p = 0{,}07031$, $H_0$ nezamítáme |
| 6 | oko P podle ruky | $RR = 2{,}286$ (0,4532; 11,53), $OR = 6{,}4$ (0,4744; 86,34) |
| 7 | China smoking | $OR$ měst od 1,588 do 2,850; souhrnná tabulka $OR = 2{,}136$ (1,950; 2,338); $OR_{MH} = 2{,}174$ |

Interpretace. Hod kostkou zamítá rovnoměrné rozdělení stěn ($p = 0{,}02973$), ale
p-hodnota blízko hladiny u 73 hodů říká jen, že odchylka by při férové kostce byla
nepravděpodobná; neříká, která stěna je zvýhodněná. Druh a ostrov tučňáků jsou silně
závislé ($V = 0{,}6598$): druh Chinstrap žije jen na ostrově Dream, Gentoo jen na Biscoe.
V tabulce ruka × oko není předpoklad χ² testu splněn a rozhoduje Fisherův test; interval
pro poměr šancí (0,4744; 86,34) je kvůli malým četnostem velmi široký a obsahuje 1.
McNemarův test ukázky nezamítá, i když dominantní rukou zasáhlo 14 osob a nedominantní
8: rozhodují jen nesouhlasné páry ($b + c = 8$). V datech China smoking je poměr šancí
ve všech městech větší než 1 a souhrnný poměr šancí se od Mantelova–Haenszelova liší
málo, takže město asociaci kouření a rakoviny plic nezkresluje. Data pocházejí ze
studie případů a kontrol, proto se odhaduje poměr šancí, ne poměr rizik.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 8: Kategoriální data](../../examples/ex08_categorical_data.md)
(test dobré shody, test nezávislosti, slučování kategorií, Fisherův test, McNemarův test,
poměr rizik a šancí, Simpsonův paradox).

## Zdroje

- Data Palmer Penguins: Horst, A. M., Hill, A. P., Gorman, K. B. (2020), palmerpenguins,
  doi:10.5281/zenodo.3960218; Gorman, K. B., Williams, T. D., Fraser, W. R. (2014),
  *PLoS ONE* 9(3): e90081, doi:10.1371/journal.pone.0090081.
- Data China smoking: Liu, Z. (1992): Smoking and Lung Cancer Incidence in China.
  *International Journal of Epidemiology*, 21, s. 197–201 (citace podle popisu datové
  sady v balíku `statsmodels`).
- Metodika měření: materiály předmětu SPST (protokoly měření ve třídě).
- Hod kostkou (test dobré shody) a postupy χ² testu nezávislosti, Fisherova
  a McNemarova testu: původní cvičení předmětu SPST.
- Výpočty: dokumentace funkcí `scipy.stats.chisquare`, `scipy.stats.chi2_contingency`,
  `scipy.stats.fisher_exact`, `scipy.stats.contingency` (`association`,
  `relative_risk`, `odds_ratio`) a `statsmodels.stats.contingency_tables` (`mcnemar`,
  `StratifiedTable`).
