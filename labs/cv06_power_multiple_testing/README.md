# Cvičení 6: Síla testu a mnohonásobné testování

Cvičení navazuje na jednovýběrové a dvouvýběrové testy ze cvičení 4 a 5 a ptá se, jak
často test rozhodne správně. Zavádí chyby I. a II. druhu a sílu testu, počítá sílu
z-testu a potřebný rozsah výběru z-aproximací a ověřuje je simulací t-testu. Druhá
polovina cvičení řeší mnoho testů najednou: pravděpodobnost aspoň jednoho chybného
zamítnutí (FWER), korekce Bonferroni a Holm, metodu Benjaminiho–Hochberga, která řídí
podíl chybných objevů (FDR), a simulaci p-hackingu. Data jsou vlastní měření (počet
úspěchů z 20 hodů na koš, na cíl nebo šipkou na terč, nebo z 20 hodů mincí, binomický
test pro každou osobu)
a syntetická data generovaná se seedem. Do knihovny `spst-lib` přibývají moduly `power`
a `multiple`.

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

1. **Chyby I. a II. druhu.** Popsat obě chyby testu, jejich pravděpodobnosti $\alpha$
   a $\beta$ a sílu testu $1 - \beta$.
2. **Síla a rozsah výběru.** Spočítat sílu z-testu pro jeden i dva výběry a rozsah
   výběru, který zaručí požadovanou sílu, včetně druhého chvostu oboustranného testu.
3. **Síla simulací.** Odhadnout sílu t-testu Monte Carlo simulací, porovnat ji
   s přesnou hodnotou a se z-aproximací a posoudit odchylku Monte Carlo chybou.
4. **Binomický test.** Otestovat podíl úspěchů jedné osoby proti $p_0$ a vysvětlit, proč
   má test s diskrétním rozdělením skutečnou hladinu menší než $\alpha$.
5. **Mnohonásobné testování.** Spočítat FWER pro $m$ testů a použít korekce Bonferroni,
   Holm a Benjamini–Hochberg; rozlišit řízení FWER a FDR.
6. **p-hacking.** Simulací ukázat, jak testování více veličin a průběžné nahlížení do
   dat zvyšují pravděpodobnost falešného objevu.

## Struktura cvičení

```
cv06_power_multiple_testing/
├── cviceni_06.py              vstupní skript = jízdní řád (fáze 1–8 a main)
├── config.yaml                veškeré nastavení (scénář síly, α, seed, prahy, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── power_analysis.py      síla a rozsah výběru pro scénář, přesná síla t-testu
│   ├── monte_carlo.py         Monte Carlo studie: síla, korekce, p-hacking (úkoly)
│   ├── binomial.py            binomický test ve skupině, kritický obor, hladina
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr a rozptyl (ze cvičení 2)
│   ├── tables.py              kritické hodnoty a p-hodnota (ze cvičení 5)
│   ├── onesample.py           jednovýběrový t-test (ze cvičení 4)
│   ├── power.py               síla, rozsah výběru, binomický test (nový modul, úkoly)
│   └── multiple.py            FWER a korekce (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              počty úspěchů ze souboru CSV
│   └── plotting.py            křivky síly, počty úspěchů, korekce
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravky výsledků mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 8)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_template.csv   šablona: počet úspěchů na osobu
│   ├── measurement_example.csv    syntetická ukázka (16 osob, 20 hodů mincí)
│   ├── make_example.py            skript, který ukázku vyrobil
│   └── own/                       vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_06.py
└── test_data/
    └── reference_cv06.npz     referenční hodnoty pro testy a fázi 8
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py` | `mean`, `var` | zkopírovat ze cvičení 2 |
| `spst_lib/tables.py` | `critical_value`, `p_value`; předvyplněné `distribution`, `quantile`, `critical_table`, `format_critical_table` | zkopírovat ze cvičení 5 |
| `spst_lib/onesample.py` | `ttest_1samp` | zkopírovat ze cvičení 4 |
| `spst_lib/power.py` | `z_power`, `z_sample_size`, `binomtest`; předvyplněné `effective_nobs`, `binom_pmf` | ano (bloky 1 a 2) |
| `spst_lib/multiple.py` | `fwer`, `bonferroni`, `holm`, `fdr_bh`; předvyplněné `correction`, `multipletests` | ano (blok 3) |
| `src/monte_carlo.py` | `PowerStudy.replicate`, `OptionalStoppingStudy.replicate`; předvyplněné ostatní studie | ano (blok 4) |
| `src/extensions.py` | `binom_power`, `sidak`, `z_min_effect` | nepovinné (rozšiřující úkoly) |
| `src/power_analysis.py`, `src/binomial.py`, `spst_lib/core.py` | postup výpočtů, přepravky výsledků | ne |
| `dataio/`, `utils/`, `cviceni_06.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_06.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_06.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_06.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_06.py
```

Pipeline proběhne až do konce i s nedokončenými úkoly. Nedokončený úkol vypíše hlášku
`[NENI HOTOVO] Úkol: …`; fáze, která funkci volá, a fáze na ní závislé se přeskočí
(`[PRESKOCENO]`), nezávislé fáze pokračují. Výpočet, který potřebuje nedokončenou funkci,
tedy neproběhne, dokud ji nedoplníte. Chyba v implementaci (jiná výjimka než
`NotImplementedError`) se vypíše jako `[CHYBA IMPLEMENTACE] <typ>: <zpráva>`. Grafy se
ukládají do `graphs/`. Čísla ve výpisu pipeline jsou s desetinnou tečkou (formát
Pythonu), v grafech s desetinnou čárkou. Simulace s výchozím nastavením trvají několik
sekund.

## Knihovna spst-lib

Princip knihovny `spst-lib` je popsán ve cvičení 2 a na stránce webu *Jak pracovat se
šablonami a knihovnou spst-lib*. Toto cvičení volá tři moduly z předchozích cvičení
a přidává dva nové:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `describe.py` | cvičení 2 | `mean(x)`<br>`var(x, ddof=1)` |
| `tables.py` | cvičení 5 (s rozdělením F) | `critical_value(dist, alpha, alternative, df)`<br>`p_value(dist, statistic, alternative, df)`<br>`quantile(dist, q, df)` |
| `onesample.py` | cvičení 4 | `ttest_1samp(x, popmean, alternative)` |
| `power.py` | nový | `z_power(effect_size, nobs1, alpha, ratio, alternative)`<br>`z_sample_size(effect_size, power, alpha, ratio, alternative)`<br>`binomtest(k, n, p, alternative)` |
| `multiple.py` | nový | `fwer(alpha, m)`<br>`bonferroni(pvals)`<br>`holm(pvals)`<br>`fdr_bh(pvals)`<br>`multipletests(pvals, alpha, method)` |

Moduly z předchozích cvičení jsou v šabloně jako stuby stejného tvaru; zkopírujte do nich
své funkce (*Pokyny k vypracování*, *Předpoklad*).

Funkce nových modulů mají jména parametrů a výsledky jako `statsmodels` a `scipy`.
`z_power` odpovídá `statsmodels.stats.power.NormalIndPower().power`, `z_sample_size`
funkci `zt_ind_solve_power` s neznámým rozsahem; jednovýběrový test se zadá
`ratio=0`, dva výběry s rozsahy $n_1$ a $n_2 = \text{ratio} \cdot n_1$ hodnotou
`ratio > 0`. Směr alternativy má konvenci `scipy` (`two-sided`, `less`, `greater`;
ve `statsmodels` `larger`, `smaller`). `binomtest` vrací `BinomTestResult` (`k`, `n`,
`statistic`, `pvalue`) jako `scipy.stats.binomtest`; korekce vracejí upravené
p-hodnoty jako `statsmodels.stats.multitest.multipletests` a `multipletests` přepravku
`MultipleTestResult` (`reject`, `pvals_corrected`). Přepravky jsou v `spst_lib/core.py`.

Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scipy` není. Fáze 8
(*Kontrola knihovny*) spustí každou funkci knihovny na pevných vstupech uložených
v `test_data/reference_cv06.npz` a porovná výsledek s hotovou funkcí, kde ji `scipy`
nebo `statsmodels` má (`mean`, `var`, `ttest_1samp`, `binomtest`,
`false_discovery_control`; `NormalIndPower`, `multipletests`), jinak s uloženými čísly
(`critical_value`, `p_value`, `fwer`). Rozsah výběru se kontroluje zpětně: síla podle
`NormalIndPower` při vráceném rozsahu se musí rovnat požadované síle. U každé funkce
vypíše shodu, rozdíl nad tolerancí, nebo „není hotová“ s textem úkolu, který chybí. Ve
`spst_lib` se ze `scipy.stats` používají jen distribuční funkce, kvantily a pravděpodobnosti
binomického rozdělení, nikoli hotové testy.

## Teoretický základ

### 5.1 Chyby I. a II. druhu a síla testu

Test hypotézy rozhoduje mezi nulovou hypotézou $H_0$ a alternativou $H_1$ podle
náhodného výběru, a proto se může splést dvěma způsoby:

| Skutečnost | $H_0$ nezamítáme | $H_0$ zamítáme |
|---|---|---|
| $H_0$ platí | správné rozhodnutí, pravděpodobnost $1 - \alpha$ | chyba I. druhu, pravděpodobnost $\alpha$ |
| $H_0$ neplatí | chyba II. druhu, pravděpodobnost $\beta$ | správné rozhodnutí, pravděpodobnost $1 - \beta$ |

Hladina významnosti $\alpha$ je pravděpodobnost chyby I. druhu, kterou si volíme předem.
**Síla testu** je pravděpodobnost, že test zamítne $H_0$, když platí alternativa:

$$1 - \beta = P(\text{zamítnout } H_0 \mid H_1 \text{ platí}).$$

Síla není jedno číslo: závisí na skutečné velikosti účinku, na rozptylu dat, na rozsahu
výběru, na hladině $\alpha$ a na směru alternativy. Velký účinek, malý rozptyl a velký
výběr dávají velkou sílu; přísnější hladina sílu zmenšuje. Jednostranný test má ve
zvoleném směru větší sílu než oboustranný, ale účinek v opačném směru neodhalí.

> Nezamítnutí $H_0$ při malé síle testu není důkazem, že účinek neexistuje: test měl
> malou šanci účinek odhalit. Proto se síla a rozsah výběru počítají **před** sběrem
> dat.

### 5.2 Síla z-testu

Jednovýběrový z-test hypotézy $H_0\colon \mu = \mu_0$ při známém $\sigma$ používá
statistiku $Z = (\bar X - \mu_0)/(\sigma/\sqrt n)$. Je-li skutečná střední hodnota
$\mu = \mu_0 + \delta$, má $Z$ normální rozdělení se střední hodnotou $d\sqrt n$
a rozptylem 1, kde

$$d = \frac{\delta}{\sigma}$$

je standardizovaný účinek (Cohenovo $d$, cvičení 5). Síla je pravděpodobnost, že $Z$
padne do kritického oboru. Pro oboustranný test s kritickým oborem
$|z| \ge z_{1-\alpha/2}$ ($\Phi$ je distribuční funkce normovaného normálního
rozdělení)

$$1 - \beta = 1 - \Phi\left(z_{1-\alpha/2} - d\sqrt n\right) + \Phi\left(-z_{1-\alpha/2} - d\sqrt n\right),$$

pro pravostranný test (`greater`) jen první chvost s kvantilem $z_{1-\alpha}$:

$$1 - \beta = 1 - \Phi\left(z_{1-\alpha} - d\sqrt n\right).$$

Druhý chvost oboustranného testu (zamítnutí „na špatné straně“) je pro rozumně velký
účinek zanedbatelný, ve vzorci ale zůstává: při $d = 0$ vychází síla přesně $\alpha$.

Dva nezávislé výběry o rozsazích $n_1$ a $n_2$ mají statistiku se střední hodnotou
$d\sqrt{n_{\mathrm{ef}}}$, kde efektivní rozsah je

$$n_{\mathrm{ef}} = \frac{1}{1/n_1 + 1/n_2} = \frac{n_1 \cdot \text{ratio}}{1 + \text{ratio}}, \qquad n_2 = \text{ratio} \cdot n_1.$$

Dvě skupiny po $n$ mají tedy $n_{\mathrm{ef}} = n/2$: k odhalení stejného rozdílu
potřebují dohromady čtyřikrát víc měření než jeden výběr.

Výchozí scénář v `config.yaml` je **ukázkový** (hodnoty nepocházejí z publikovaného
zdroje): trénink prodlouží skok z místa o $\delta = 6$ cm, směrodatná odchylka skoku je
$\sigma = 15$ cm, tedy $d = 0{,}4$; oboustranný test na hladině $\alpha = 0{,}05$
s kritickými hodnotami $\pm 1{,}960$. Jeden výběr $n = 20$ osob má sílu 0,4322
($\beta = 0{,}5678$), dvě skupiny po 20 osobách jen 0,2441.

### 5.3 Rozsah výběru pro danou sílu

Z jednostranného vzorce síly plyne $d\sqrt{n} = z_{1-\alpha} + z_{1-\beta}$, tedy

$$n = \left(\frac{z_{1-\alpha} + z_{1-\beta}}{d}\right)^2.$$

Oboustranný test má místo $z_{1-\alpha}$ kvantil $z_{1-\alpha/2}$. Protože druhý chvost
sílu nepatrně zvyšuje, potřebný rozsah je o něco menší: funkce `z_sample_size` odečte
pravděpodobnost druhého chvostu od požadované síly a výpočet opakuje, dokud se druhý
chvost nemění. Výsledek je reálné číslo; potřebný počet měření je nejbližší vyšší celé
číslo. Pro dva výběry se spočítá $n_{\mathrm{ef}}$ a převede na
$n_1 = n_{\mathrm{ef}}(1 + \text{ratio})/\text{ratio}$.

Ve výchozím scénáři vychází pro sílu 0,8 jeden výběr $n = 49{,}06$, tedy 50 měření,
a dvě skupiny $n = 98{,}11$, tedy 99 osob v každé.

### 5.4 Síla simulací

Vzorec z-testu předpokládá známé $\sigma$. t-test $\sigma$ odhaduje a má kritické
hodnoty rozdělení t, které jsou větší než kvantily normálního rozdělení, proto má
o něco menší sílu. Jeho přesnou sílu dává necentrální rozdělení t (v pipeline
`scipy.stats.nct`); obecný postup, který funguje pro jakýkoli test, je **Monte Carlo
simulace**:

1. vygenerovat výběr ze zvoleného rozdělení, ve kterém $H_1$ platí (zde
   $N(\delta; \sigma^2)$),
2. spočítat test a zapsat, zda zamítl $H_0$,
3. opakovat $N$krát; podíl zamítnutí je odhad síly.

Odhad podílu $p$ z $N$ replikací má Monte Carlo chybu $\sqrt{p(1-p)/N}$; pro
$N = 2000$ a $p = 0{,}5$ je přibližně 0,011. Fáze 3 porovná podíl zamítnutí
s přesnou silou t-testu a odchylku vyjádří v násobcích Monte Carlo chyby; z-aproximaci
vypíše pro srovnání. Při $\delta = 0$ simulace odhaduje hladinu testu.

Všechny simulace cvičení sdílejí stejnou smyčku replikací (třída `MonteCarloStudy`,
vzor *šablonová metoda*): metoda `run` zavolá $N$krát metodu `replicate`, která vytvoří
data jedné replikace a vrátí její výsledek. Jednotlivé studie (síla, korekce, p-hacking)
se liší jen metodou `replicate`. Generátor náhodných čísel a funkci testu dostávají
studie hotové zvenku, takže testy mohou dosadit hotový test ze `scipy`.

### 5.5 Binomický test

Osoba provede $n$ pokusů (hody na koš, hody mincí) a $k$ z nich je úspěšných. Při
nezávislých pokusech se stejnou pravděpodobností úspěchu $\pi$ má počet úspěchů
binomické rozdělení

$$P(X = k) = \binom{n}{k} \pi^k (1 - \pi)^{n-k}, \qquad k = 0, 1, \dots, n.$$

Test hypotézy $H_0\colon \pi = p_0$ počítá p-hodnotu z pravděpodobností při platné
nulové hypotéze. Jednostranně je to $P(X \ge k)$ (`greater`), resp. $P(X \le k)$
(`less`). Oboustranná p-hodnota (konvence `scipy.stats.binomtest`) sčítá pravděpodobnosti
všech výsledků, které nejsou pravděpodobnější než pozorovaný:

$$p = \sum_{i:\ P(X = i) \le P(X = k)} P(X = i).$$

Pro $p_0 = 0{,}5$ je rozdělení symetrické a výsledek je dvojnásobek menšího chvostu; pro
$p_0 \ne 0{,}5$ obecně ne. Funkce `tables.p_value` ze cvičení 4 je jen pro spojitá
rozdělení, proto má binomický test vlastní funkci.

**Skutečná hladina.** Rozdělení počtu úspěchů je diskrétní: kritický obor tvoří celá
čísla $k$ s $p \le \alpha$ a jeho pravděpodobnost při platné $H_0$ je obvykle menší než
$\alpha$. Pro $n = 20$, $p_0 = 0{,}5$, oboustranně a $\alpha = 0{,}05$ se zamítá pro
$k \le 5$ nebo $k \ge 15$ a skutečná hladina testu je

$$P(X \le 5) + P(X \ge 15) = 0{,}04139.$$

Hodnoty $k = 6$ a $k = 14$ mají p-hodnotu 0,1153; obor nelze rozšířit, aniž by hladina
překročila $\alpha$.

### 5.6 Mnoho testů najednou: FWER

Provedeme-li $m$ nezávislých testů na hladině $\alpha$ a platí-li všechny nulové
hypotézy, je pravděpodobnost aspoň jednoho chybného zamítnutí (*family-wise error rate*)

$$\mathrm{FWER} = 1 - (1 - \alpha)^m$$

a čekaný počet chybných zamítnutí $m\alpha$. Pro $m = 16$ a $\alpha = 0{,}05$ je
FWER 0,5599. Skupina 16 osob, z nichž každá hází 20krát férovou mincí, je přesně tato
situace se skutečnou hladinou jednoho testu 0,04139: čekaný počet „falešných mincí“ je
$16 \cdot 0{,}04139 = 0{,}6622$ a pravděpodobnost, že se aspoň jedna najde, je
$1 - (1 - 0{,}04139)^{16} = 0{,}4915$. Jedno zamítnutí ve skupině tedy nic neříká
o tom, že by některá mince byla falešná.

### 5.7 Bonferroniho a Holmova korekce

Korekce pro mnohonásobné testování upraví rozhodovací pravidlo tak, aby FWER
nepřekročila $\alpha$ (pro jakoukoli závislost mezi testy). Výsledek se zapisuje
**upravenými p-hodnotami** $\tilde p_i$: $H_0$ $i$-tého testu se zamítá, když
$\tilde p_i \le \alpha$.

- **Bonferroni:** každý test na hladině $\alpha/m$, tedy $\tilde p_i = \min(1,\ m\, p_i)$.
  Pro $m = 16$ je hladina jednoho testu $0{,}05/16 = 0{,}003125$.
- **Holm (sestupná metoda):** p-hodnoty se seřadí vzestupně,
  $p_{(1)} \le p_{(2)} \le \dots \le p_{(m)}$, a postupně se porovnávají s hladinami
  $\alpha/m,\ \alpha/(m-1),\ \dots,\ \alpha$. Zamítá se, dokud test vychází; při prvním
  nezamítnutí se postup zastaví. Upravené p-hodnoty jsou

    $$\tilde p_{(j)} = \min\left(1,\ \max_{i \le j}\ (m - i + 1)\, p_{(i)}\right).$$

Holmova metoda zamítá vždy aspoň totéž co Bonferroniho a FWER řídí stejně, proto je
lepší volbou. Obě korekce sílu jednotlivých testů výrazně snižují.

### 5.8 FDR a metoda Benjaminiho–Hochberga

Při velkém počtu testů (stovky genů, desítky veličin) je řízení FWER příliš přísné.
**FDR** (*false discovery rate*) je čekaný podíl chybných zamítnutí mezi všemi
zamítnutími: když ze 100 objevů je 5 falešných, je podíl 0,05. Metoda
Benjaminiho–Hochberga (BH) seřadí p-hodnoty vzestupně, najde největší $j$, pro které
$p_{(j)} \le j\,\alpha/m$, a zamítne $H_0$ u $j$ nejmenších p-hodnot (vzestupná metoda).
Upravené p-hodnoty jsou

$$\tilde p_{(j)} = \min\left(1,\ \min_{i \ge j}\ \frac{m\, p_{(i)}}{i}\right).$$

Pro nezávislé testy je FDR metody BH rovna přesně $m_0\,\alpha/m$, kde $m_0$ je počet
platných nulových hypotéz. Platí-li všechny ($m_0 = m$), je každé zamítnutí chybné
a FDR se rovná FWER.

Fáze 6 simuluje 2000 studií po $m = 16$ nezávislých oboustranných z-testech, z nichž
u 5 nulová hypotéza neplatí (z-statistika posunutá o 3). Přesné hodnoty, se kterými
fáze simulaci porovnává: bez korekce FWER $1 - 0{,}95^{11} = 0{,}4312$ a síla jednoho
testu 0,8508, s Bonferroniho korekcí FWER $1 - (1 - 0{,}003125)^{11} = 0{,}03384$, metoda
BH má FDR $11 \cdot 0{,}05/16 = 0{,}034375$. Simulace dává:

| Metoda | FWER | FDR | Průměrná síla |
|---|---|---|---|
| bez korekce | 0,4200 | 0,09649 | 0,8535 |
| Bonferroni | 0,03200 | 0,01030 | 0,5258 |
| Holm | 0,04100 | 0,01182 | 0,5469 |
| Benjamini–Hochberg | 0,1410 | 0,03268 | 0,6889 |

BH připustí víc chybných zamítnutí než Holm (FWER je větší než $\alpha$), ale udrží
jejich podíl pod $\alpha$ a odhalí víc skutečných účinků.

### 5.9 p-hacking

p-hacking je souhrnný název postupů, kterými výzkumník (často nevědomky) zvyšuje
pravděpodobnost „významného“ výsledku. Hlášená p-hodnota pak neodpovídá skutečné
pravděpodobnosti chyby I. druhu. Fáze 7 simuluje dva postupy při platné $H_0$:

- **Více výsledků:** změří se 5 nezávislých veličin a za objev se vydá kterýkoli test
  s $p \le 0{,}05$. Pravděpodobnost falešného objevu je $1 - 0{,}95^5 = 0{,}2262$.
  Výběr podskupin (muži, ženy, mladší, starší, …) funguje stejně.
- **Průběžné nahlížení do dat:** test po 10 měřeních, a když nevyjde, dalších 5 měření
  a nový test, nejvýše do 50 měření (9 testů). Testy na stále rostoucích datech jsou
  silně závislé, vzorec FWER neplatí. Pravděpodobnost falešného objevu je podle simulace
  s milionem replikací přibližně 0,173, více než trojnásobek $\alpha$; fáze 7 s 2000
  replikacemi dává 0,1820.

Obrana: hypotézy, veličiny, rozsah výběru a analýza se stanoví předem (registrace
studie), hlásí se všechny provedené testy a při více testech se použije korekce.

## Měření

Ke cvičení patří jedno měření: počet úspěchů z 20 pokusů pro každou osobu. Na praktické
výuce v týdnu před cvičením hází každý 20krát na koš, na cíl nebo šipkou na terč;
naměřené počty
přinesete zapsané v šabloně CSV. Pokud data nepřinesete, na začátku cvičení proběhne
náhradní měření: každý hodí 20krát mincí. Obě měření mají stejný tvar dat (jeden počet
úspěchů z 20 na osobu), proto používají jednu šablonu a liší se jen nulovou hypotézou
v `config.yaml`. Obecné zásady (souhlas měřené osoby, anonymizace, kvalita a zápis dat)
uvádí stránka webu předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Naměřená data se
nenahrávají do repozitáře ani jinam. Výsledek testu jednotlivce slouží jen jako příklad
k výpočtu, nehodnotí se.

### 20 hodů na koš, na cíl nebo na terč (binomický test)

**Otázka a hypotézy (předem).** Před měřením vyučující zvolí vzdálenost hodu tak, aby
průměrný hráč skupiny zasáhl zhruba v polovině pokusů (podle několika zkušebních hodů
před měřením, ne podle naměřených dat). Otázka pro každou osobu zní: *Liší se moje
úspěšnost od 50 %?* Proto $H_0\colon \pi = 0{,}5$, $H_1\colon \pi \ne 0{,}5$
(`two-sided`), $\alpha = 0{,}05$. Oboustranná alternativa je na místě, protože předem
nevíme, kdo bude lepší a kdo horší než průměr. Hodnota $p_0$ a směr se zapíší před
měřením (`measurement.p0`, `measurement.alternative`). Skupina pak tvoří tolik testů,
kolik je osob; na rozdíl od mince se lidé ve skutečné úspěšnosti liší, některá
zamítnutí tedy mohou být správná.

**Měření na praxi.** Celá skupina (zpravidla 10–30 osob) v tělocvičně nebo na hřišti.

- Pomůcky: basketbalový míč a koš, tenisový míček a cíl (obruč nebo kruh o průměru
  asi 1 m na zemi), nebo terč na šipky a šipky (ocelové nebo softové); páska na čáru
  hodu, pásmo.
- Čára hodu ve vzdálenosti zvolené předem; všichni házejí ze stejného místa stejnou
  technikou (na koš obouruč nebo jednoruč podle dohody, na cíl spodním obloukem).
- Každá osoba provede 20 platných pokusů za sebou bez zkušebních hodů navíc; zásah je
  míč v koši, resp. první dopad míčku uvnitř cíle (dopad na čáru se počítá jako zásah,
  pokud se tak dohodne předem). Pokus s přešlapem čáry se opakuje.
- Šipky na terč: zásah je šipka, jejíž hrot je od středu terče nejvýše předem
  stanovený poloměr $R$ (vzdálenost rovná $R$ je zásah); šipka mimo terč, odražená
  nebo vypadlá je mine. U šipky blízko hranice rozhoduje vzdálenost hrotu od středu
  změřená pásmem nebo pravítkem s rozlišením 0,5 cm dříve, než se šipka vytáhne.
  Obvyklé nastavení při hře šipek je střed terče ve výšce 1,73 m a odhodová čára
  2,37 m od čela terče. Vyučující podle zkušebních hodů zvolí poloměr $R$
  a vzdálenost (lze ji zkrátit) tak, aby průměrný účastník zasáhl zhruba v polovině
  pokusů, protože nulová hypotéza předpokládá $p_0 = 0{,}5$; $R$ se zapíše před měřením
  a během měření se nemění. Hází se po
  sériích tří šipek, poslední sedmá série má dvě šipky (celkem 20 pokusů); šipky se
  z terče vytahují až na pokyn, když nikdo nehází.
- Druhá osoba počítá zásahy čárkami na papír; zapisuje se jen celkový počet zásahů.
- Hází se jen na volné ploše; kdo nehází, stojí mimo dráhu míče, u šipek za odhodovou
  čarou (nikdo před čarou ani v dráze hodu).
- K datům si poznamenejte vzdálenost, míč, cíl a způsob hodu, u šipek poloměr $R$.

**Náhradní měření na hodině (10 minut).** Každý student hodí 20krát mincí z výšky
alespoň 30 cm na lavici a zapíše počet líců $k$; spadlá mince se hodí znovu. Hypotéza
je $H_0\colon \pi = 0{,}5$ (mince je férová), oboustranně, $\alpha = 0{,}05$ (výchozí
nastavení `config.yaml`). Každý nahlásí jen číslo $k$, které se zapíše do stejné šablony
CSV. U mincí $H_0$ platí pro všechny, každé zamítnutí je tedy chybou I. druhu.

**Jednotky a očekávaný rozsah.** Počet úspěchů, celé číslo od 0 do 20 (bez jednotky).
U mince je téměř jisté, že $k$ leží mezi 4 a 16; hodnotu mimo tento rozsah před zápisem
ověřte (chyba v počítání nebo v zápisu).

**Zdroje chyb.** Chybné počítání zásahů, nejasné pravidlo pro zásah (míč na obroučce,
dopad na čáru, šipka ve vzdálenosti blízké $R$), únava a zahřátí během série (pokusy pak
nemají stejnou pravděpodobnost úspěchu), učení, nestejná vzdálenost nebo technika u
různých osob. U mince způsob hodu a zaokrouhlení „na hranu“. Binomický test předpokládá
nezávislé pokusy se stejnou pravděpodobností úspěchu; série zásahů „za sebou“ tento
předpoklad zpochybňuje.

**Alternativní způsoby měření.** Hody papírovou koulí do koše na papír ve třídě; hody
kroužky na cíl. Jiný počet pokusů (např. 30) se nastaví v
`measurement.trials` a zapíše k datům; jiná pravděpodobnost úspěchu z $H_0$ v
`measurement.p0`.

**Zápis:** `data/measurement_template.csv`, jeden řádek na osobu:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `successes` | počet úspěchů z 20 pokusů (zásahy, nebo líce) | — |

### Zápis do Pythonu

Zkopírujte šablonu do adresáře `data\own\` pod názvem `measurement.csv` a doplňte
počty:

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_template.csv data\own\measurement.csv
```

Fáze 1 čte soubor `data\own\measurement.csv`, a dokud neexistuje, syntetickou ukázku
s upozorněním. Nulovou hypotézu nastavuje sekce `measurement` v `config.yaml` (`p0`,
`alternative`, `alpha`, počet pokusů `trials`). Výsledek pipeline porovnejte s výpočtem
na cvičení. Adresář `data\own\` je v `.gitignore`.

Kontrola zpracování: bez vlastního souboru vypíše fáze 4 pro ukázku kritický obor
`k <= 5 nebo k >= 15`, nejmenší p-hodnotu 0,1153 a žádné zamítnutí.

## Data

Cvičení nepoužívá veřejná data. Scénář síly (sekce `power` v `config.yaml`) je ukázkový
a data simulací vznikají za běhu z generátoru se seedem 20261222.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_example.csv` | 16 syntetických osob, počet líců z 20 hodů mincí | `data/make_example.py`, seed 20261222, binomické rozdělení $\mathrm{Bi}(20; 0{,}5)$ |
| `data/own/` | vlastní měření | není v repozitáři |

Ukázka má 173 úspěchů ze 320 pokusů (podíl 0,5406), nejmenší počet 6 a největší 14.

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `seed` | seed generátoru `numpy.random.default_rng` pro všechny simulace |
| `paths` | vlastní a ukázkový soubor měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `measurement` | počet pokusů `trials`, $p_0$, směr alternativy a $\alpha$ binomického testu |
| `power` | scénář síly: $\delta$, $\sigma$, $n$, $\alpha$, alternativa, požadovaná síla, rozsahy a rozsah os křivek síly |
| `simulation` | skutečné střední hodnoty $\delta$ a počet replikací simulace síly t-testu ($\sigma$, $n$, $\alpha$ a alternativa ze sekce `power`) |
| `multiple_testing` | $\alpha$ (FWER, nebo FDR), metody korekcí; simulace: $m$, počet neplatných $H_0$, posun, počet replikací |
| `p_hacking` | $\alpha$, počet veličin a rozsah výběru (více výsledků), první test, krok a nejvyšší rozsah (průběžné nahlížení), počet replikací |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 8; povolená odchylka simulace v násobcích Monte Carlo chyby |
| `plotting` | rozlišení a velikost grafů, počet bodů křivek síly |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig
├── seed: int
├── paths: PathsConfig
├── measurement: MeasurementConfig
├── power: PowerConfig        (vlastnost effect_size: d = delta/sigma)
├── simulation: SimulationConfig
├── multiple_testing: MultipleTestingConfig
├── p_hacking: PHackingConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.power.alpha`), ne přes slovníkové klíče
(`cfg["power"]["alpha"]`): editor odhalí překlep v názvu atributu ihned, chybějící
klíč slovníku by se projevil až za běhu. Neznámý nebo chybějící klíč, hodnota nesprávného
typu a nepřípustná hodnota ukončí pipeline hláškou `[CHYBA KONFIGURACE] …` se jménem
klíče.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte svůj soubor `spst_lib\describe.py` ze cvičení 2 přes stub
   `spst_lib\describe.py` (cvičení volá `mean` a `var`).
2. Zkopírujte svůj soubor `spst_lib\tables.py` ze cvičení 5 přes stub
   `spst_lib\tables.py` (soubor ze cvičení 5 zná rozdělení F a tvoří ho stejné funkce;
   cvičení volá `critical_value`, `p_value` a `quantile`).
3. Zkopírujte svůj soubor `spst_lib\onesample.py` ze cvičení 4 přes stub
   `spst_lib\onesample.py` (cvičení volá `ttest_1samp`).
4. Spusťte `python -m pytest -v -k "Describe or Tables or Onesample"`: testy převzatých
   funkcí mají skončit `XPASS`.

Bez zkopírovaných modulů pipeline proběhne až do konce, ale fáze, které převzaté funkce
volají, se přeskočí; fáze 8 vypíše převzaté funkce jako „není hotová“.

### Blok 1: síla a rozsah výběru v `spst_lib/power.py`

**Úkol 1 – funkce `z_power`.** Síla z-testu podle sekce 5.2 přes kritický obor: hranice
`low`, `high` dá `tables.critical_value("norm", alpha, alternative)`, posun statistiky
je $d\sqrt{n_{\mathrm{ef}}}$ (`effective_nobs` je předvyplněná) a síla je součet
pravděpodobností obou chvostů, distribuční funkci dá `tables.distribution("norm")`
(metody `cdf` a `sf`). Nekonečná hranice dá pravděpodobnost 0, takže jeden vzorec platí
pro všechny tři směry alternativy.

**Úkol 2 – funkce `z_sample_size`.** Rozsah výběru podle sekce 5.3; kvantily
`tables.quantile("norm", q)`. U oboustranného testu zahrňte druhý chvost opakováním
podle docstringu.

Po doplnění bloku 1 vypíše fáze 2 sílu a rozsahy výběru a uloží křivky síly do
`graphs/power_curves.png`. Kontrola: pro $d = 0{,}4$, $n = 20$ a pravostranný test je
síla 0,5573.

### Blok 2: binomický test v `spst_lib/power.py`

**Úkol 3 – funkce `binomtest`.** p-hodnota podle sekce 5.5 z pravděpodobností
`binom_pmf(n, p)` (předvyplněná, pole $P(X = 0), \dots, P(X = n)$). Oboustranně sečtěte
pravděpodobnosti všech $i$, pro která
`P(X = i) <= P(X = k) * RELATIVE_TOLERANCE`; konstanta $1 + 10^{-7}$ pokryje
zaokrouhlení stejně pravděpodobných výsledků (jako ve `scipy`). Vraťte
`BinomTestResult(k, n, k / n, pvalue)` s p-hodnotou nejvýše 1. Fáze 4 vypíše kritický
obor, skutečnou hladinu a graf `graphs/successes.png`.

### Blok 3: mnohonásobné testování v `spst_lib/multiple.py`

**Úkol 4 – funkce `fwer`.** Vzorec ze sekce 5.6.

**Úkol 5 – funkce `bonferroni`, `holm`, `fdr_bh`.** Upravené p-hodnoty podle sekcí 5.7
a 5.8 ve stejném pořadí jako vstup. Pomůže `numpy.argsort` (pořadí seřazení),
`numpy.maximum.accumulate` a `numpy.minimum.accumulate` (průběžné maximum a minimum)
a zápis `adjusted[order] = …`, který hodnoty vrátí na původní místa. Předvyplněná funkce
`multipletests` vybere korekci podle jména metody (vzor *Strategy + Factory*: korekce
mají stejné rozhraní a vybírá je `config.yaml`) a zamítne $H_0$ tam, kde
$\tilde p_i \le \alpha$. Fáze 5 vypíše FWER a počty zamítnutí ve skupině, fáze 6
simulaci korekcí a graf `graphs/corrections.png`.

### Blok 4: simulace v `src/monte_carlo.py`

**Úkol 6 – metoda `PowerStudy.replicate`.** Jedna replikace simulace síly podle sekce
5.4 a docstringu: jeden výběr `rng.normal(delta, sigma, size=nobs)`, t-test
`ttest_1samp` proti nule a výsledek 1.0 (zamítnutí), nebo 0.0. Funkci testu dostane
studie hotovou (vaše `spst_lib.onesample.ttest_1samp`). Fáze 3 vypíše podíly zamítnutí
a uloží `graphs/power_simulation.png`.

**Úkol 7 – metoda `OptionalStoppingStudy.replicate`.** Průběžné nahlížení do dat podle
sekce 5.9 a docstringu: všech `n_max` měření vygenerujte najednou a testujte jejich
začátky. Fáze 7 vypíše podíl zamítnutí.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `power.nobs: 50` | síla jednoho výběru 0,8074, dvou skupin po 50 jen 0,5160; simulace t-testu při $\delta = 6$ cm dává 0,8085, přesně 0,7918 |
| `power.alternative: greater` | jednostranný test: síla 0,5573 místo 0,4322; pro sílu 0,8 stačí $n = 38{,}64$, tedy 39 měření (dvě skupiny po 78) |
| `power.sigma: 10.0` | menší rozptyl, $d = 0{,}6$: síla 0,7653, pro sílu 0,8 stačí 22 měření |
| `measurement.alternative: greater` | jednostranný binomický test: kritický obor `k >= 15`, skutečná hladina 0,02069 |
| `measurement.p0: 0.7` | ukázková data (férová mince) proti nepravdivé $H_0$: obor `k <= 9 nebo k >= 19`, $H_0$ se zamítá u 3 z 16 osob; Bonferroni a Holm zamítají u 1, Benjamini–Hochberg u 2 |
| `multiple_testing.m_false: 0` | všechny $H_0$ platí: FWER bez korekce 0,5430 (přesně 0,5599), FDR se rovná FWER; Bonferroni 0,04000 (přesně 0,04885) |
| `multiple_testing.effect: 2.0` | menší účinek: průměrná síla bez korekce 0,5240, s Bonferroniho korekcí 0,1780, s BH 0,2410 |
| `p_hacking.n_step: 1` | test po každém dalším měření (41 testů): podíl zamítnutí 0,2345 |
| `p_hacking.outcomes: 10` | 10 veličin: podíl 0,4055, přesně $1 - 0{,}95^{10} = 0{,}4013$ |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–4 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `binom_power`.** Přesná síla binomického testu: součet
pravděpodobností $P(X = k \mid \pi = p_1)$ přes kritický obor testu $H_0\colon \pi = p_0$.
Kontrola: pro $n = 20$, $p_0 = 0{,}5$, oboustranně a skutečnou úspěšnost
$p_1 = 0{,}75$ je síla 0,6172; pro $p_1 = 0{,}5$ vyjde skutečná hladina 0,04139.

**Úkol R2 – funkce `sidak`.** Šidákova korekce $\tilde p_i = 1 - (1 - p_i)^m$. Pro
nezávislé testy je hladina jednoho testu $1 - (1 - \alpha)^{1/m}$ přesně ta, při které
je FWER rovna $\alpha$. Kontrola: pro $m = 20$ je to 0,002561 (Bonferroni 0,0025).

**Úkol R3 – funkce `z_min_effect`.** Nejmenší standardizovaný účinek, který z-test při
daném rozsahu odhalí s požadovanou silou (obrácená úloha k sekci 5.3). Kontrola: jeden
výběr $n = 20$, oboustranně, $\alpha = 0{,}05$ a síla 0,8 dávají $d = 0{,}6265$, tedy při
$\sigma = 15$ cm rozdíl 9,397 cm.

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablona a ukázková data, náhrada vlastních dat ukázkou, chybné počty úspěchů |
| `TestCore` | kontroly vstupů a přepravky v `spst_lib/core.py` |
| `TestDescribe`, `TestTables`, `TestOnesample` | moduly ze cvičení 2, 5 a 4 (předpoklad) |
| `TestPower` | síla z-testu a rozsah výběru (úkoly 1 a 2) |
| `TestBinomtest` | binomický test (úkol 3) |
| `TestMultiple` | FWER a korekce (úkoly 4 a 5) |
| `TestGroup` | kritický obor a skutečná hladina binomického testu ve skupině |
| `TestSimulation` | simulace síly, korekcí a p-hackingu (úkoly 6 a 7) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 8): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: hodnoty z konfigurace, přeskočení přesně závislých fází při nedokončené funkci, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`).
`FAILED` znamená chybný výsledek. `ERROR` znamená, že se test nespustil, protože se
nenačetl modul (např. syntaktická chyba v souboru knihovny; `python cviceni_06.py` ji
vypíše jako `[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hodnotami
v `test_data/reference_cv06.npz`: kritické hodnoty, p-hodnoty a t-test pocházejí ze
`scipy.stats`, síla ze `statsmodels` (relativní tolerance $10^{-12}$); rozsah výběru je
kořen rovnice síla = požadovaná síla (tolerance $10^{-10}$). Simulace se posuzují
v násobcích Monte Carlo chyby. Spusťte také `python cviceni_06.py` a ověřte, že
nevypíše žádnou hlášku `[NENI HOTOVO]` ani `[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (4 platné číslice, kritické hodnoty na
3 desetinná místa):

| Fáze | Veličina | Hodnota |
|---|---|---|
| 2 | síla z-testu, jeden výběr $n = 20$, $d = 0{,}4$ | 0,4322 ($\beta = 0{,}5678$) |
| 2 | síla z-testu, dvě skupiny po 20 | 0,2441 |
| 2 | rozsah pro sílu 0,8: jeden výběr, dvě skupiny | 49,06 → 50; 98,11 → 99 v každé |
| 4 | kritický obor binomického testu, skutečná hladina | $k \le 5$ nebo $k \ge 15$; 0,04139 |
| 5 | FWER pro $m = 16$ při $\alpha = 0{,}05$ | 0,5599 |
| 5 | čekaný počet chybných zamítnutí, P(aspoň jedno) | 0,6622; 0,4915 |
| 7 | více výsledků: simulace, přesně | 0,2260; 0,2262 |
| 7 | průběžné nahlížení (9 testů) | 0,1820 |

Simulace síly t-testu (fáze 3, $n = 20$, $\sigma = 15$ cm, 2000 replikací pro každé
$\delta$, seed 20261222):

| $\delta$ [cm] | simulace | přesně (t-test) | z-aproximace |
|---|---|---|---|
| 0 | 0,04800 | 0,05000 | 0,05000 |
| 3 | 0,1440 | 0,1360 | 0,1455 |
| 6 | 0,3950 | 0,3970 | 0,4322 |
| 9 | 0,7090 | 0,7210 | 0,7653 |
| 12 | 0,9275 | 0,9239 | 0,9471 |

Všechny podíly leží do 4 Monte Carlo chyb od přesné hodnoty. z-aproximace sílu t-testu
nadhodnocuje (při $\delta = 6$ cm 0,4322 proti přesným 0,3970), protože nepočítá
s odhadem $\sigma$; pro větší $n$ se rozdíl zmenšuje. Plánovat rozsah výběru z-aproximací je proto mírně
optimistické a rozsah se v praxi o několik měření zvětší.

Na ukázkových datech (20 hodů mincí, $H_0$ platí u všech) se nezamítá u nikoho
(nejmenší p-hodnota 0,1153); při FWER 0,4915 se aspoň jedno chybné zamítnutí čekalo
zhruba v polovině takových skupin. Korekce nezamítají nic; nejmenší upravená p-hodnota
je u Bonferroniho a Holmovy korekce 1 a u metody BH 0,8422.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 6: Síla testu a mnohonásobné testování](../../examples/ex06_power_multiple_testing.md)
(síla a rozsah výběru z-testu, binomický test a jeho skutečná hladina, FWER, korekce
Bonferroni, Holm a Benjamini–Hochberg, p-hacking).

## Zdroje

- Pojmy testování hypotéz a síly testu (sekce 5.1) vycházejí z materiálů cvičení SPST
  2022/23; tabulka chyb a obrázky jsou nové.
- Konvence funkcí: dokumentace `scipy.stats.binomtest`,
  `scipy.stats.false_discovery_control`, `statsmodels.stats.power.NormalIndPower`
  a `statsmodels.stats.multitest.multipletests` (verze v `requirements.txt`).
- Metodika měření: materiály předmětu SPST.
