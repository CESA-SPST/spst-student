# Cvičení 2: Odlehlé hodnoty, normalita, transformace

Cvičení navazuje na popisnou statistiku ze cvičení 1 (průměr, rozptyl, kvantily, IQR,
MAD). Zkoumá, které hodnoty výběru jsou podezřelé (pravidla x·σ a 1,5·IQR, Grubbsův
test), zda data mohou pocházet z normálního rozdělení (Q-Q graf, Shapirův–Wilkův,
Lillieforsův a Andersonův–Darlingův test) a jak zešikmená data upravit logaritmem
nebo Box-Coxovou transformací. Popisuje také, jak s nalezenou odlehlou hodnotou
zacházet podle jejího původu, včetně winsorizace. Simulací se ověřuje, kolik hodnot
pravidla označí u dat bez odlehlých hodnot a jak síla testu normality závisí na rozsahu
výběru. Data jsou
vlastní měření (časy sprintu na 30 m, reakční doba padajícím pravítkem) a veřejná data
Wisconsin Breast Cancer (plocha buněčných jader). Ve cvičení vzniká balík `spst_lib`:
funkce ze cvičení 1 se přenesou do modulu `describe` a přibývá modul `outliers`.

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

1. **Knihovna spst-lib jako balík.** Přenést funkce ze cvičení 1 do modulu
   `spst_lib/describe.py` a porozumět tomu, jak se knihovna přenáší mezi cvičeními.
2. **Pravidla pro odlehlé hodnoty.** Spočítat meze pravidel x·σ a 1,5·IQR a vysvětlit,
   proč pravidlo hodnotu jen označí, ale o jejím vyřazení nerozhoduje.
3. **Grubbsův test.** Spočítat Grubbsovu statistiku a kritickou hodnotu z kvantilu
   Studentova rozdělení a popsat předpoklad normality a maskování odlehlých hodnot.
4. **Zacházení s odlehlou hodnotou.** Rozhodnout podle původu hodnoty mezi opravou,
   vyřazením a robustním postupem, winsorizovat výběr a porovnat winsorizovaný průměr
   s průměrem, mediánem a useknutým průměrem.
5. **Posouzení normality.** Sestrojit Q-Q graf, použít testy normality s parametry
   odhadnutými z dat a správně formulovat závěr („normalitu nelze zamítnout“).
6. **Transformace.** Použít logaritmus a Box-Coxovu transformaci, najít parametr
   $\lambda$ maximalizací věrohodnosti a posoudit, co transformace mění na interpretaci.
7. **Simulace.** Ověřit, kolik hodnot pravidla označí u dat z normálního rozdělení,
   a jak podíl zamítnutí testu normality závisí na rozsahu výběru.

## Struktura cvičení

```
cv02_outliers_normality/
├── cviceni_02.py              vstupní skript = jízdní řád (fáze 1–9 a main)
├── config.yaml                veškeré nastavení (data, α, seed, prahy, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── reaction.py            reakční doba z dráhy pádu pravítka (úkol)
│   ├── grubbs.py              opakovaný Grubbsův test
│   ├── robust.py              winsorizace hlavního výběru a srovnání měr polohy
│   ├── normality.py           testy normality a slovní závěr
│   ├── transform.py           Box-Coxova transformace (úkoly)
│   ├── rules.py               podíl hodnot za mezemi u N(μ; σ²) (úkol)
│   ├── simulation.py          podíl zamítnutí testu normality (úkol)
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr, rozptyl, kvantil, IQR, MAD (ze cvičení 1)
│   └── outliers.py            pravidla, Grubbsův test, Q-Q graf, winsorizace (nový, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              data Breast Cancer a vlastní měření
│   └── plotting.py            histogramy, Q-Q graf, podíl zamítnutí
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravky výsledků mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 9)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_sprint_template.csv  sprint na 30 m: šablona
│   ├── measurement_sprint_example.csv   sprint na 30 m: syntetická ukázka
│   ├── measurement_ruler_template.csv   padající pravítko: šablona
│   ├── measurement_ruler_example.csv    padající pravítko: syntetická ukázka
│   ├── make_example.py                  skript, který ukázky vyrobil
│   └── own/                             vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_02.py
└── test_data/
    └── reference_cv02.npz     referenční hodnoty pro testy a fázi 9
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py` | `mean`, `var`, `quantile`, `iqr`, `mad` | přenést ze cvičení 1 (předpoklad) |
| `spst_lib/outliers.py` | `sigma_fences`, `iqr_fences`, `grubbs_critical`, `grubbs_test`, `qq_points`, `winsorize`; předvyplněná `outside` | ano (bloky 1–3 a 7) |
| `src/reaction.py` | `reaction_time`; předvyplněná `drop_for_time` | ano (blok 4) |
| `src/transform.py` | `boxcox`, `boxcox_llf`; předvyplněná `boxcox_lambda` | ano (blok 5) |
| `src/rules.py` | `normal_outside_probability` | ano (blok 6) |
| `src/simulation.py` | `simulate_pvalues`; předvyplněné `draw_sample`, `rejection_rate`, `mc_standard_error` | ano (blok 6) |
| `src/extensions.py` | `generalized_esd`, `jarque_bera`, `ks_statistic` | nepovinné (rozšiřující úkoly) |
| `src/grubbs.py`, `src/robust.py`, `src/normality.py`, `spst_lib/core.py` | opakovaný Grubbsův test, srovnání měr polohy po winsorizaci, testy normality, přepravky | ne |
| `dataio/`, `utils/`, `cviceni_02.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_02.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_02.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_02.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_02.py
```

Pipeline proběhne až do konce i s nedokončenými úkoly. Nedokončený úkol vypíše hlášku
`[NENI HOTOVO] Úkol: …`; fáze, která funkci volá, a fáze na ní závislé se přeskočí
(`[PRESKOCENO]`), nezávislé fáze pokračují. Výpočet, který potřebuje nedokončenou funkci,
tedy neproběhne, dokud ji nedoplníte. Chyba v implementaci (jiná výjimka než
`NotImplementedError`) se vypíše jako `[CHYBA IMPLEMENTACE] <typ>: <zpráva>`. Grafy se
ukládají do `graphs/`. Čísla ve výpisu pipeline jsou s desetinnou tečkou (formát
Pythonu), v grafech s desetinnou čárkou.

## Knihovna spst-lib

Tato sekce popisuje princip knihovny podrobně; další cvičení na ni odkazují. Stručné
shrnutí pro celý semestr je na stránce webu *Jak pracovat se šablonami a knihovnou
spst-lib* (přehled modulů všech cvičení, tvar funkcí a přepravek, testy).

**K čemu knihovna je.** V průběhu semestru si budujete vlastní knihovnu statistických
funkcí `spst-lib`. Každé cvičení přidá modul, ve kterém implementujete vzorce z teorie,
nikoli volání hotové funkce. Na konci semestru tak máte sadu funkcí, jejichž výpočtu
rozumíte, a můžete je použít v mini-studii i ke kontrole příkladů počítaných na papíře.

**Balík a jeho moduly.** Knihovna je balík Pythonu: adresář `spst_lib/` se souborem
`__init__.py` a s moduly (soubory `.py`). Python nepovoluje pomlčku v názvu balíku, proto
se adresář i import jmenují `spst_lib`:

```python
from spst_lib import describe, outliers

fences = outliers.iqr_fences(x, k=1.5)
print(describe.mean(x), fences.low, fences.high)
```

Funkce se volají s názvem modulu (`describe.var`, `outliers.grubbs_test`): modul
odpovídá cvičení, ve kterém vznikl. Soubor `spst_lib/__init__.py` označuje adresář za
balík a řádkem `from . import core, describe, outliers` zpřístupní moduly po
`import spst_lib`; jeho docstring vysvětluje obojí. Ve cvičení 2 obsahuje knihovna tři
moduly:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `core.py` | předvyplněný | přepravky `Fences`, `GrubbsResult`, `QQPoints`; kontroly vstupů |
| `describe.py` | cvičení 1 (`cviceni_01.py`) | `mean(x)`<br>`var(x, ddof=1)`<br>`quantile(x, q, method="linear")`<br>`iqr(x, method="linear")`<br>`mad(x)` |
| `outliers.py` | nový | `sigma_fences(x, k=3.0, ddof=1)`<br>`iqr_fences(x, k=1.5, method="linear")`<br>`grubbs_critical(n, alpha=0.05, alternative="two-sided")`<br>`grubbs_test(x, alpha=0.05, alternative="two-sided")`<br>`qq_points(x)`<br>`winsorize(x, m)` |

Funkce vracejí výsledek jako neměnnou dataclass z `spst_lib/core.py`: meze pravidla
`Fences(low, high)`, krok Grubbsova testu `GrubbsResult(statistic, critical, index)`
a body Q-Q grafu `QQPoints(theoretical, ordered)`. Modul `core.py` je předvyplněný, nic
se do něj nedoplňuje a mezi cvičeními se nekopíruje.

**Přenos modulů mezi cvičeními.** Cvičení obsahuje v `spst_lib/` svůj nový modul a jen
ty moduly předchozích cvičení, které skutečně volá. Převzaté moduly jsou v šabloně
nedokončené (stejné funkce se stejnými parametry, tělo vyvolá `NotImplementedError`)
a docstring uvádí, odkud řešení zkopírovat. Ve cvičení 1 byly funkce přímo ve skriptu
`cviceni_01.py`, proto se do `describe.py` kopírují těla funkcí (postup v *Pokynech
k vypracování*, *Předpoklad*). Od cvičení 3 se kopírují celé soubory: například
cvičení 4 volá `describe.py` z tohoto cvičení, takže tam stub přepíšete svým souborem
příkazem `Copy-Item ..\cv02_outliers_normality\spst_lib\describe.py spst_lib\describe.py`.
Nový modul cvičení a soubor `spst_lib/__init__.py` nepřepisujte. Místo kopírování lze
vést celou knihovnu v jednom vlastním repozitáři a moduly z něj přebírat; mění se jen
zdroj kopie.

**Hláška `Úkol:` a přeskočené fáze.** Pipeline počítá vždy funkcemi vaší knihovny;
záložní výpočet hotovými funkcemi není. Nedokončená funkce vyvolá `NotImplementedError`
s textem `Úkol: …`, který říká, co doplnit, ve kterém souboru a ve které sekci README.
Pipeline ho vypíše jednou jako `[NENI HOTOVO] Úkol: …`. Fáze, která funkci volá, se
přeskočí (`[PRESKOCENO]`), fáze, které ji nepotřebují, proběhnou. Například bez funkce
`describe.mean` se přeskočí fáze 2, 3, 4 a 7 (všechny počítají průměr), fáze 5, 6 a 8
proběhnou. Funkce knihovny mohou volat jedna druhou (`grubbs_test` volá
`grubbs_critical`, `describe.mean` a `describe.var`); chybí-li volaná funkce, hláška
jmenuje ji.

**Kontrola knihovny.** Poslední fáze (fáze 9, *Kontrola knihovny spst_lib*) spustí každou
funkci knihovny na pevných vstupech a porovná výsledek s hotovou funkcí `numpy` nebo
`scipy`, kde existuje (`mean`, `var`, `quantile`, `iqr`, `mad`, `qq_points`, `winsorize`), jinak
s čísly uloženými v `test_data/reference_cv02.npz` (meze pravidel, kritická hodnota
a statistika Grubbsova testu). U každé funkce vypíše shodu, rozdíl nad tolerancí
(`diagnostics.check_rtol` a `diagnostics.check_atol` v `config.yaml`), nebo „není hotová“
s textem úkolu, který chybí. `numpy` a `scipy` slouží jen ke kontrole; výsledky
ostatních fází z nich nepocházejí. Ve `spst_lib` se ze `scipy.stats` používají jen
kvantily rozdělení (`stats.t.ppf`, `stats.norm.ppf`), nikoli hotové testy.

**Výsledek testů.** Testy se spouštějí příkazem `python -m pytest -v` v adresáři cvičení.

| Výsledek testu | Význam |
|---|---|
| `passed` | test prošel (předvyplněný kód) |
| `xfailed` | úkol zatím není doplněný; očekávaný stav šablony |
| `XPASS` | úkol je doplněný a test prošel |
| `FAILED` | úkol je doplněný, ale výsledek nesouhlasí s referencí, nebo funkce skončila jinou chybou |
| `ERROR` | test se nespustil, protože se nenačetl modul (např. syntaktická chyba ve zkopírovaném souboru); ostatní testy proběhnou |

Testy pipeline, které potřebují vaše funkce, jsou do doplnění všech úkolů `xfailed`.
Po doplnění by žádný test neměl skončit `xfailed`, `FAILED` ani `ERROR`.

**Aktualizace šablon bez přepsání vlastní práce.** Pracujete-li v naklonovaném
repozitáři, nová cvičení a opravy šablon stáhnete příkazem `git pull`. Vlastní práci
před aktualizací uložte commitem, git pak změny sloučí:

```powershell
git add -A
git commit -m "Moje řešení cvičení 2"
git pull --no-rebase
```

Změnil-li vyučující stejné řádky jako vy, git ohlásí konflikt a sporná místa v souborech
označí; po jejich úpravě dokončete sloučení příkazy `git add -A` a `git commit`. Kdo
s gitem nepracuje, stáhne nové cvičení jako zip z rozcestníku a dříve stažené adresáře
ponechá beze změny.

## Teoretický základ

### 5.1 Pravidlo x·σ

Pravidlo označí hodnotu jako odlehlou, leží-li dále než $k$ směrodatných odchylek od
průměru:

$$x_i < \bar x - k\,s \quad \text{nebo} \quad x_i > \bar x + k\,s,$$

kde $s$ je výběrová směrodatná odchylka (dělitel $n - 1$, `ddof = 1`). Obvyklé volby jsou
$k = 2$ a $k = 3$. Pravidlo má dvě slabiny:

- průměr i směrodatná odchylka jsou samy citlivé na odlehlé hodnoty: hrubá chyba zvětší
  $s$, a tím rozšíří meze, které ji mají odhalit;
- u normálního rozdělení leží za mezemi $\mu \pm k\sigma$ podíl $2\,[1 - \Phi(k)]$ všech
  hodnot, kde $\Phi$ je distribuční funkce rozdělení N(0; 1). Pravidlo proto označí
  hodnoty i u dat, ve kterých žádná chyba není, a jejich počet roste s rozsahem výběru
  (fáze 7).

### 5.2 Pravidlo 1,5·IQR

Pravidlo vychází z kvartilů $Q_1$, $Q_3$ a mezikvartilového rozpětí
$\mathrm{IQR} = Q_3 - Q_1$:

$$x_i < Q_1 - k \cdot \mathrm{IQR} \quad \text{nebo} \quad x_i > Q_3 + k \cdot \mathrm{IQR},$$

obvykle s $k = 1{,}5$ (stejné meze má krabicový graf). Kvartily jedna odlehlá hodnota
téměř nezmění, pravidlo je proto robustnější než pravidlo x·σ. Výsledek závisí na
konvenci kvantilu (`outliers.quantile_method`: lineární, nebo Weibullova; cvičení 1).

Pro normální rozdělení jsou teoretické kvartily $\mu \pm z_{0{,}75}\,\sigma$, kde
$z_{0{,}75} = \Phi^{-1}(0{,}75)$, a meze pravidla leží ve vzdálenosti
$z_{0{,}75}(1 + 2k)\,\sigma$ od střední hodnoty. Za nimi je podíl

$$p = 2\,\bigl[1 - \Phi\bigl(z_{0{,}75}\,(1 + 2k)\bigr)\bigr]$$

všech hodnot. Očekávaný počet označených hodnot z $n$ je $n p$ a jeho směrodatná
odchylka $\sqrt{n p (1 - p)}$ (počet má binomické rozdělení). Stejný postup platí pro
pravidlo x·σ s $p = 2\,[1 - \Phi(k)]$.

> Pravidlo hodnotu jen označí. Zda jde o chybu měření, rozhoduje její původ (chyba
> zápisu, pozdě zastavené stopky, nechycené pravítko), ne pravidlo. Hodnota, která je
> skutečným výsledkem měření, se z dat neodstraňuje jen proto, že je velká (další postup
> popisuje sekce 5.7).

### 5.3 Grubbsův test

Grubbsův test ověřuje hypotézu $H_0$: výběr neobsahuje odlehlou hodnotu, proti $H_1$:
nejvzdálenější hodnota je odlehlá. Statistika je

$$G = \frac{\max_i \lvert x_i - \bar x \rvert}{s}$$

(oboustranně; pro podezřelé maximum $G = (x_{(n)} - \bar x)/s$, pro podezřelé minimum
$G = (\bar x - x_{(1)})/s$). Kritická hodnota se počítá z kvantilu Studentova rozdělení
s $n - 2$ stupni volnosti:

$$G_{\mathrm{krit}} = \frac{n - 1}{\sqrt{n}} \sqrt{\frac{t^2}{n - 2 + t^2}}, \qquad t = t_{1 - \alpha/(2n)}(n - 2),$$

pro jednostranný test s $t = t_{1 - \alpha/n}(n - 2)$. Hypotéza $H_0$ se zamítá, když
$G \ge G_{\mathrm{krit}}$. Statistika nemůže přesáhnout $(n - 1)/\sqrt{n}$, proto
u velmi malých výběrů test odlehlou hodnotu odhalí jen obtížně.

Předpoklady a slabá místa:

- **Normalita.** Test předpokládá, že výběr bez odlehlé hodnoty pochází z normálního
  rozdělení. U zešikmených dat označí jako odlehlé hodnoty z dlouhého chvostu, které
  chybou nejsou (data Breast Cancer ve fázi 4).
- **Opakování.** Po vyřazení hodnoty se test často opakuje na zbytku výběru. Hladina
  $\alpha$ pak platí pro každý krok zvlášť, ne pro celý postup.
- **Maskování.** Dvě blízké odlehlé hodnoty zvětší $s$ natolik, že test nezamítne ani
  jednu. Pro výběr 10,0; 10,2; 9,8; 10,1; 9,9; 10,0; 10,3; 9,7; 15,0; 15,0 vyjde
  $G = 1{,}891 < G_{\mathrm{krit}} = 2{,}290$ ($n = 10$, $\alpha = 0{,}05$) a test
  nezamítá, přestože obě hodnoty 15,0 jsou zjevně mimo. Zobecněný ESD test (rozšiřující
  úkol R1) obě odhalí.

### 5.4 Q-Q graf

Normální Q-Q graf vynáší seřazený výběr $x_{(1)} \le \dots \le x_{(n)}$ proti
teoretickým kvantilům $z_i = \Phi^{-1}(m_i)$ rozdělení N(0; 1). Polohy $m_i$ podle
Fillibena (stejně jako `scipy.stats.probplot`) jsou

$$m_n = 0{,}5^{1/n}, \qquad m_1 = 1 - m_n, \qquad m_i = \frac{i - 0{,}3175}{n + 0{,}365} \quad (i = 2, \dots, n - 1).$$

Pochází-li výběr z normálního rozdělení $N(\mu; \sigma^2)$, leží body přibližně na
přímce $x = \mu + \sigma z$ (graf vykresluje přímku $\bar x + s\,z$). Prohnutí do tvaru
U znamená zešikmení doprava, body pod přímkou vlevo a nad přímkou vpravo těžší chvosty,
jednotlivé body daleko od přímky na koncích odlehlé hodnoty. Q-Q graf ukazuje, *jak* se
data od normality liší; test normality jen to, zda odchylku lze přisoudit náhodě.

### 5.5 Testy normality a formulace závěru

Testy normality ověřují $H_0$: výběr pochází z normálního rozdělení (s neznámou
střední hodnotou a rozptylem), proti $H_1$: nepochází. Cvičení používá tři testy, které
odhad parametrů z dat zohledňují:

- **Shapirův–Wilkův test** (`scipy.stats.shapiro`): porovnává seřazený výběr
  s očekávanými pořadovými statistikami normálního rozdělení; má obecně vysokou sílu.
- **Lillieforsův test** (`statsmodels.stats.diagnostic.lilliefors`): Kolmogorovova–
  Smirnovova statistika $D = \max \lvert F_n(x) - \Phi((x - \bar x)/s) \rvert$
  s kritickými hodnotami pro parametry odhadnuté z výběru. p-hodnota se interpoluje
  z tabulky v rozsahu 0,001 až 0,99; mimo něj pipeline vypíše mez tabulky.
- **Andersonův–Darlingův test** (`scipy.stats.anderson(x, dist="norm",
  method="interpolate")`): vážená vzdálenost distribučních funkcí, citlivější na chvosty.
  p-hodnota se interpoluje z tabulky kritických hodnot v rozsahu 0,01 až 0,15.

Formulace závěru: při $p \le \alpha$ „normalitu zamítáme“, při $p > \alpha$ „normalitu
nelze zamítnout“. Nezamítnutí neznamená, že data normální jsou: u malého výběru má test
malou sílu a nezamítne ani zřetelnou odchylku (fáze 8). U velkého výběru naopak zamítne
i odchylku, která pro další postup nevadí. Závěr testu se proto vždy čte spolu
s Q-Q grafem.

### 5.6 Proč ne Kolmogorovův–Smirnovův test s odhadnutými parametry

Kolmogorovův–Smirnovův test (`scipy.stats.kstest`) porovnává výběr s **předem zadaným**
rozdělením. Dosadí-li se do něj průměr a směrodatná odchylka spočítané z téhož výběru,
rozdělení se k datům přizpůsobí a statistika $D$ vychází menší, než odpovídá tabulce.
Test pak zamítá normální data mnohem méně často, než udává hladina $\alpha$, a ztrácí
sílu. Správnou verzí s odhadnutými parametry je Lillieforsův test (sekce 5.5); simulace
ve fázi 8 s `simulation.test: ks_estimated` ukáže skutečnou hladinu nesprávného
použití. Test dobré shody $\chi^2$ s třídami histogramu se v tomto cvičení nepoužívá:
výsledek závisí na volbě tříd a test dobré shody patří do cvičení 8.

### 5.7 Co s nalezenou odlehlou hodnotou: winsorizace

O dalším postupu rozhoduje původ hodnoty, ne pravidlo ani test, které ji označily:

- **Chyba zápisu nebo měření** (záměna číslic, pozdě zastavené stopky, nechycené
  pravítko zapsané jako 30 cm) se opraví nebo vyřadí podle protokolu čištění dat ze
  cvičení 1: opraví se, je-li správná hodnota doložená (původní záznam), jinak se
  vyřadí. Oprava i vyřazení se zapíší do protokolu.
- **Skutečná hodnota** (pomalý běžec, velké jádro buňky) v datech zůstává. Aby výsledek
  neurčovalo jen několik krajních hodnot, použijí se robustní míry (medián, useknutý
  průměr, MAD), transformace (sekce 5.8), nebo winsorizace.
- **Původ hodnoty nelze zjistit:** postupuje se jako u skutečné hodnoty a výsledky se
  uvedou s hodnotou i bez ní.

**Winsorizace** s počtem $m$ nahradí $m$ nejmenších hodnot hodnotou $x_{(m+1)}$
a $m$ největších hodnotou $x_{(n-m)}$, kde $x_{(1)} \le \dots \le x_{(n)}$ je seřazený
výběr:

$$w_i = \min\bigl(\max(x_i,\ x_{(m+1)}),\ x_{(n-m)}\bigr), \qquad i = 1, \dots, n, \qquad 0 \le m,\ 2m < n.$$

Rozsah výběru zůstává $n$. Useknutí (useknutý průměr ze cvičení 1, rozšiřující úkol R1)
naopak $m$ hodnot z každé strany vynechá a průměruje zbylých $n - 2m$. Winsorizovaný
průměr a winsorizovaný rozptyl jsou průměr a výběrový rozptyl winsorizovaných hodnot:

$$\bar x_w = \frac{1}{n} \sum_{i=1}^{n} w_i, \qquad s_w^2 = \frac{1}{n - 1} \sum_{i=1}^{n} (w_i - \bar x_w)^2.$$

Počet $m$ se často zadává podílem $\gamma$ z každé strany, $m = \lfloor \gamma n \rfloor$,
stejně jako u useknutého průměru (`winsorize.proportion` v `config.yaml`). Funkce
`scipy.stats.mstats.winsorize(x, limits=γ)` počítá počet jako `int(γ * n)` v plovoucí
čárce: pro $\gamma = 0{,}29$ a $n = 100$ je součin 28,999… a nahradí se 28 hodnot
místo 29. S volbou `inclusive=(False, False)` se součin zaokrouhluje k nejbližšímu
celému číslu (pro $0{,}05 \cdot 30 = 1{,}5$ dá 2), což $\lfloor \gamma n \rfloor$ také
není. Funkce `outliers.winsorize` proto dostává přímo počet $m$.

Vlastnosti a omezení:

- Krajní hodnoty ovlivní průměr a směrodatnou odchylku méně. Platí $s_w \le s$: výběrový
  rozptyl lze zapsat jen pomocí rozdílů dvojic hodnot,
  $s^2 = \frac{1}{n(n-1)} \sum_{i<j} (x_i - x_j)^2$, a winsorizace žádný z rozdílů
  $\lvert x_i - x_j \rvert$ nezvětší.
- $s_w^2$ podhodnocuje rozptyl populace $\sigma^2$ i u dat bez odlehlých hodnot. Pro
  výběry rozsahu $n = 20$ z normálního rozdělení je střední hodnota $s_w^2$ přibližně
  $0{,}83\,\sigma^2$ při $m = 1$ a $0{,}67\,\sigma^2$ při $m = 2$ (simulace).
- Jednovýběrový t-test (cvičení 4) s $\bar x_w$ a $s_w$ místo $\bar x$ a $s$ nedrží
  hladinu: na týchž výběrech zamítá pravdivou $H_0\colon \mu = \mu_0$ na hladině
  $0{,}05$ v 7–8 % případů při $m = 1$ a v 11–12 % při $m = 2$. Upravený
  postup (Yuenův test s useknutým průměrem a winsorizovaným rozptylem, ve `scipy` pro dva
  výběry `scipy.stats.ttest_ind(x, y, trim=…)`) se v předmětu neprobírá.
- Winsorizace je zásah do dat. O ní i o počtu $m$ se rozhoduje předem, ne podle toho,
  kolik hodnot pravidlo označilo nebo jak vyjde test, a obojí se zapíše do protokolu.
  Výsledky se uvádějí spolu s výsledky původních dat (průměr, $s$, medián).
- Winsorizace neopraví chybu zápisu: chybná hodnota se jen nahradí hodnotou $x_{(n-m)}$,
  která správná být nemusí.

### 5.8 Transformace: logaritmus a Box-Cox

U dat zešikmených doprava (časy, plochy, koncentrace) se rozdělení často přiblíží
normálnímu po logaritmování. Box-Coxova transformace kladných dat zobecňuje logaritmus
parametrem $\lambda$:

$$y = \frac{x^\lambda - 1}{\lambda} \quad (\lambda \ne 0), \qquad y = \ln x \quad (\lambda = 0).$$

Hodnota $\lambda = 1$ data jen posune, $\lambda = 0{,}5$ odpovídá odmocnině
a $\lambda = 0$ logaritmu. Parametr se volí tak, aby transformovaná data měla největší
věrohodnost za předpokladu normálního rozdělení. Logaritmická věrohodnostní funkce je

$$\ell(\lambda) = -\frac{n}{2} \ln \hat\sigma^2(\lambda) + (\lambda - 1) \sum_{i=1}^{n} \ln x_i,$$

kde $\hat\sigma^2(\lambda)$ je rozptyl transformovaných dat s dělitelem $n$. Druhý člen
vyrovnává změnu měřítka, kterou transformace způsobí. Maximum hledá předvyplněná funkce
`boxcox_lambda` numericky (`scipy.optimize.minimize_scalar`) a pipeline výsledek porovná
s `scipy.stats.boxcox`. Numerické hledání najde $\lambda$ jen s konečnou přesností:
u malých výběrů je $\ell(\lambda)$ kolem maxima plochá a dvě metody se liší řádově
o $10^{-5}$, proto je práh `diagnostics.lambda_atol` $10^{-4}$.

Nevýhody nelineární transformace:

- výsledky (průměr, interval spolehlivosti) platí pro transformovanou veličinu; zpětná
  transformace průměru logaritmů není průměr původních dat, ale geometrický průměr;
- odhad $\lambda$ z týchž dat je další krok analýzy; hodnota jako $-0{,}21$ se těžko
  vykládá, proto se často volí blízká „kulatá“ hodnota (logaritmus, odmocnina);
- transformace neopraví hrubou chybu měření: chybnou hodnotu je třeba nejdřív opravit
  nebo vyřadit podle jejího původu (sekce 5.7).

### 5.9 Simulace: hladina a síla testu normality

Podíl zamítnutí testu z $N$ simulovaných výběrů odhaduje pravděpodobnost zamítnutí.
Pocházejí-li výběry z normálního rozdělení, je to skutečná hladina testu a má vyjít
blízko $\alpha$; pocházejí-li z jiného rozdělení, je to síla testu proti tomuto
rozdělení. Odhad podílu $r$ má Monte Carlo chybu $\sqrt{r(1 - r)/N}$. Simulace ve fázi 8
ukazuje, že síla testu normality roste s rozsahem výběru: proti rozdělení $t(5)$, které
je symetrické a od normálního se liší jen těžšími chvosty, zamítá Shapirův–Wilkův test
při $n = 10$ přibližně jeden výběr z deseti a při $n = 300$ více než devět z deseti.

## Měření

Ke cvičení patří měření časů sprintu na 30 m na praktické výuce v týdnu před cvičením;
naměřené hodnoty přinesete zapsané v šabloně CSV. Sprint ve třídě změřit nelze, proto
je náhradním měřením na hodině reakční doba padajícím pravítkem (jiná veličina, vlastní
šablona CSV). Pravítko se na hodině měří i tehdy, když data sprintu jsou: převod dráhy
na čas je samostatná fáze pipeline. Obecné zásady (souhlas měřené osoby, anonymizace,
kvalita a zápis dat) uvádí stránka webu předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Naměřená data se
nenahrávají do repozitáře ani jinam.

### Sprint na 30 m (ruční časomíra)

**Otázka a hypotézy (předem).** Otázky zní: „Obsahují ručně měřené časy hrubé chyby?“
a „Lze rozdělení časů považovat za normální?“. Před měřením se zapíše hladina
$\alpha = 0{,}05$ a směr Grubbsova testu: chyba ruční časomíry může čas prodloužit
(pozdě zastavené stopky) i zkrátit (pozdě spuštěné stopky), proto oboustranně
($H_0$: výběr nemá odlehlou hodnotu). Pro testy normality $H_0$: časy pocházejí
z normálního rozdělení.

**Měření na praxi.** Sprint na 30 m celé skupiny (zpravidla 15–30 osob) na dráze nebo
v tělocvičně.

- Pomůcky: pásmo (vyznačení 30 m), ruční stopky nebo stopky v mobilním telefonu, startovní
  a cílová čára.
- Start z vysokého postavení na povel; časoměřič stojí v cíli v úrovni cílové čáry,
  spouští stopky na povel nebo na mávnutí startéra a zastavuje je, když trup běžce
  protne cílovou čáru. Čas se zapisuje s rozlišením 0,01 s.
- Každá osoba přispívá jedním časem (pozorování musí být nezávislá); předem se určí, zda
  se zapisuje první platný pokus. Neplatný pokus (pád, předčasný start) se opakuje.
- K datům si poznamenejte povrch, obuv, vítr a to, kdo měřil (jeden časoměřič pro
  všechny, nebo více).

**Náhradní měření na hodině (10 minut).** Reakční doba padajícím pravítkem (podsekce
*Padající pravítko*); data sprintu nahradí jako hlavní výběr volbou
`data.board: ruler` v `config.yaml`.

**Jednotky a očekávaný rozsah.** Sekundy, dvě desetinná místa. Čas pod 3,5 s nebo nad
8 s před zápisem ověřte (chyba ve stopkách, záměna číslic).

**Zdroje chyb.** Reakce časoměřiče při spuštění a zastavení stopek, různí časoměřiči,
zapomenuté nebo dvakrát stisknuté stopky, chybný zápis (záměna číslic), nestejný povel
ke startu. Hrubé chyby se projeví jako odlehlé hodnoty. Časy bývají zešikmené doprava:
rychlejší běžci jsou si blízko, pomalejších je málo, ale mohou být výrazně pomalejší.

**Alternativní způsoby měření.** Video z mobilního telefonu v úrovni cílové čáry
(čas se odečte ze snímků, rozlišení podle snímkové frekvence), aplikace pro měření
sprintu, fotobuňky, jsou-li k dispozici. Měří-li více časoměřičů tentýž běh, lze
porovnat jejich časy (cvičení 3 a 11).

**Zápis:** `data/measurement_sprint_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `time_s` | čas sprintu na 30 m | s |

### Padající pravítko (reakční doba)

**Otázka a hypotézy (předem).** Otázka zní „Jaká je reakční doba dobrovolníka a je
některý pokus podezřelý?“. Před měřením se zapíše $\alpha = 0{,}05$ a oboustranný
Grubbsův test (předvídání puštění dobu zkrátí, nepozornost prodlouží).

**Měření na praxi.** Měří se na hodině; na praxi se toto měření nedělá.

**Náhradní měření na hodině (10 minut).** Jeden dobrovolník, 10 pokusů.

- Pomůcky: pravítko 30 cm (nebo 50 cm) s centimetrovou stupnicí.
- Měřič drží pravítko svisle za horní konec, nula je dole na úrovni palce a ukazováčku
  dobrovolníka; prsty dobrovolníka jsou rozevřené asi 2 cm a pravítka se nedotýkají.
- Měřič bez ohlášení pravítko pustí, dobrovolník ho co nejrychleji chytí. Odečte se
  dráha pádu $d$ u horní hrany palce s rozlišením 0,5 cm.
- Pokusy v nepravidelných intervalech; měřič nepouští pravítko v pravidelném rytmu.
- Nechycené pravítko se zapíše jako chybějící hodnota (prázdná buňka), ne jako 30 cm.

Pravítko padá volným pádem, za dobu $t$ urazí dráhu $d = g t^2/2$. Reakční doba je

$$t = \sqrt{\frac{2d}{g}}, \qquad g = 9{,}81\ \mathrm{m/s^2},\ d\ \text{v metrech}.$$

Převod je nelineární (odmocnina): rozdělení časů má jiný tvar než rozdělení drah a doba
z průměrné dráhy není průměrná doba. Převádí se proto každý pokus zvlášť.

**Jednotky a očekávaný rozsah.** Dráha v centimetrech s rozlišením 0,5 cm, od 0 do
délky pravítka; reakční doby bývají kolem 0,2 s. Dráhu pod 5 cm před zápisem ověřte
(předvídání puštění).

**Zdroje chyb.** Předvídání okamžiku puštění (nepravidelné intervaly), odečet stupnice,
únava a učení během pokusů, nechycené pokusy, poloha prstů na začátku.

**Alternativní způsoby měření.** Reakční test na počítači nebo v mobilní aplikaci
(reakce na změnu barvy obrazovky); výsledek je v milisekundách a zahrnuje zpoždění
zařízení.

**Zápis:** `data/measurement_ruler_template.csv`:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo dobrovolníka (žádné jméno) | — |
| `trial` | pořadí pokusu | — |
| `drop_cm` | dráha pádu pravítka; prázdná buňka = nechyceno | cm |

### Zápis do Pythonu

Zkopírujte šablony do adresáře `data\own\` pod názvy `measurement_sprint.csv`
a `measurement_ruler.csv` a doplňte hodnoty (jeden řádek na měření):

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_sprint_template.csv data\own\measurement_sprint.csv
Copy-Item data\measurement_ruler_template.csv data\own\measurement_ruler.csv
```

V `config.yaml` nastavte `data.source: board` a `data.board: sprint` (časy sprintu jsou
hlavním výběrem fází 3–6), nebo `data.board: ruler` (hlavním výběrem jsou reakční doby
z fáze 2). Pravítko zpracuje fáze 2 vždy. Dokud soubor v `data\own\` neexistuje,
pipeline použije syntetickou ukázku a vypíše upozornění. Adresář `data\own\` je
v `.gitignore`.

Kontrola zpracování: bez vlastních souborů vypíše pipeline s `data.source: board` pro
ukázku sprintu v prvním kroku Grubbsova testu $G = 2{,}794$ a $G_{\mathrm{krit}} =
2{,}708$ a pro ukázku pravítka průměrnou reakční dobu 0,2043 s.

## Data

**Wisconsin Breast Cancer (Diagnostic)** (`sklearn.datasets.load_breast_cancer`, balík
`scikit-learn` 1.9.1, data jsou jeho součástí): 569 vzorků tkáně z punkce prsní léze
tenkou jehlou, u každého 30 charakteristik buněčných jader spočítaných z digitalizovaného
snímku (střední hodnota `mean …`, směrodatná chyba `… error` a nejhorší hodnota
`worst …` deseti veličin) a diagnóza (zhoubný, nebo nezhoubný nález). Cvičení používá
sloupec `mean area`, průměrnou plochu jader na snímku. Popis dat jednotky neuvádí; plocha
je v jednotkách snímku, proto je výpis bez jednotky. Sloupec je výrazně zešikmený
doprava, a proto vhodný pro pravidla, testy normality i transformace.

- **Citace** (podle popisu dat v balíku): Street, W. N., Wolberg, W. H., Mangasarian,
  O. L. (1993): Nuclear feature extraction for breast tumor diagnosis. *IS&T/SPIE 1993
  International Symposium on Electronic Imaging: Science and Technology*, sv. 1905,
  s. 861–870.
- **Licence:** CC BY 4.0 (UCI Machine Learning Repository, DOI 10.24432/C5DW2B). Data se
  v tomto repozitáři nešíří, načítají se z nainstalovaného balíku `scikit-learn`.

Data obsahují dvě skupiny pacientů (zhoubné a nezhoubné nálezy) s různou typickou
plochou jader. Zešikmení celého souboru je zčásti důsledkem této směsi; diskutujte, co by
se změnilo, kdyby se pravidla a testy počítaly pro každou skupinu zvlášť.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_sprint_example.csv` | 20 syntetických časů sprintu (s) | `data/make_example.py`, seed 20261210, 4 s + lognormální složka, jedna záměrná chyba zápisu |
| `data/measurement_ruler_example.csv` | 10 syntetických pokusů pravítka (cm), jeden nechycený | `data/make_example.py`, seed 20261210, reakční doby z N(0,19; 0,02²) s, dráha zaokrouhlená na 0,5 cm |
| `data/own/` | vlastní měření | není v repozitáři |

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `seed` | seed generátoru `numpy.random.default_rng` pro fáze 7 a 8 |
| `paths` | vlastní a ukázkové soubory obou měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | `source: public` (Breast Cancer, sloupec `variable`), nebo `board` (měření `board`: `sprint`, nebo `ruler`) |
| `ruler` | tíhové zrychlení $g$ pro převod dráhy pádu na čas |
| `outliers` | násobky $k$ pravidla x·σ, `ddof`, násobek pravidla IQR, konvence kvantilu |
| `grubbs` | $\alpha$, směr alternativy a největší počet opakování Grubbsova testu |
| `winsorize` | podíl $\gamma$ pro winsorizaci hlavního výběru ve fázi 4 ($m = \lfloor \gamma n \rfloor$ hodnot z každé strany) |
| `normality` | $\alpha$ testů normality |
| `rules_simulation` | rozsah, střední hodnota a směrodatná odchylka normálních dat ve fázi 7 |
| `simulation` | test normality, rozdělení, rozsahy výběru, počet replikací $N$ a $\alpha$ ve fázi 8 |
| `diagnostics` | tolerance kontroly knihovny ve fázi 9; největší rozdíl $\lambda$ proti `scipy`; povolená odchylka simulace v násobcích Monte Carlo chyby |
| `plotting` | rozlišení a velikost grafů |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig
├── seed: int
├── paths: PathsConfig
├── data: DataConfig
├── ruler: RulerConfig
├── outliers: OutliersConfig
├── grubbs: GrubbsConfig
├── winsorize: WinsorizeConfig
├── normality: NormalityConfig
├── rules_simulation: RulesSimulationConfig
├── simulation: SimulationConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.grubbs.alpha`), ne přes slovníkové klíče
(`cfg["grubbs"]["alpha"]`): editor odhalí překlep v názvu atributu ihned, chybějící klíč
slovníku by se projevil až za běhu. Neznámý nebo chybějící klíč, hodnota nesprávného
typu a nepřípustná hodnota ukončí pipeline hláškou `[CHYBA KONFIGURACE] …` se jménem
klíče.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

Funkce ze cvičení 1 přeneste do modulu `spst_lib\describe.py`. V šabloně má modul pět
funkcí se stejnými názvy a parametry jako ve cvičení 1; kontrola vstupů je v nich hotová
a místo výpočtu je blok, který vyvolá `NotImplementedError`.

1. Otevřete svůj soubor `cviceni_01.py` ze cvičení 1 a `spst_lib\describe.py`.
2. Pro každou funkci `mean`, `var`, `quantile`, `iqr` a `mad` zkopírujte výpočet ze
   své funkce v `cviceni_01.py` na místo řádku `raise NotImplementedError(...)`
   v `describe.py`. Kontrolu vstupů ani docstring nekopírujte, jsou hotové. Proměnná se
   vstupem se v `describe.py` jmenuje `sample`.
3. Volá-li vaše funkce jinou funkci ze cvičení 1 (např. `iqr` volá `quantile`), volání
   ponechte: obě funkce jsou ve stejném modulu.
4. Spusťte `python -m pytest -v -k Describe`: všech pět funkcí má skončit `XPASS`.
   Spusťte `python cviceni_02.py`: fáze 9 má u `describe.*` hlásit shodu.

Bez přenesených funkcí pipeline proběhne až do konce, ale fáze, které počítají průměr,
rozptyl nebo kvantily (2, 3, 4 a 7), se přeskočí a fáze 9 vypíše funkce `describe.*`
jako „není hotová“.

### Blok 1: `spst_lib/outliers.py`, pravidla

**Úkol 1 – funkce `sigma_fences`.** Meze $\bar x \pm k s$ podle sekce 5.1; průměr
funkcí `describe.mean`, rozptyl funkcí `describe.var` s parametrem `ddof`. Vraťte
`Fences(low, high)`.

**Úkol 2 – funkce `iqr_fences`.** Meze $Q_1 - k \cdot \mathrm{IQR}$ a
$Q_3 + k \cdot \mathrm{IQR}$ podle sekce 5.2; kvartily funkcí `describe.quantile` se
zvolenou konvencí `method`.

Po doplnění bloku 1 vypíše fáze 3 meze obou pravidel a počet hodnot za nimi a uloží
histogram s mezemi do `graphs/outliers.png`.

### Blok 2: `spst_lib/outliers.py`, Grubbsův test

**Úkol 3 – funkce `grubbs_critical`.** Kritická hodnota podle sekce 5.3; kvantil
Studentova rozdělení je `stats.t.ppf(q, n - 2)`. Kontrola: pro $n = 10$
a $\alpha = 0{,}05$ oboustranně vyjde 2,290.

**Úkol 4 – funkce `grubbs_test`.** Statistika $G$ podle sekce 5.3 pro zvolený směr
`alternative`; `index` je poloha podezřelé hodnoty ve výběru (`np.argmax`), `critical`
z funkce `grubbs_critical`. Vraťte `GrubbsResult(statistic, critical, index)`.

Fáze 4 opakuje test předvyplněnou funkcí `src.iterative_grubbs`, dokud zamítá.

### Blok 3: `spst_lib/outliers.py`, Q-Q graf

**Úkol 5 – funkce `qq_points`.** Polohy $m_i$ podle sekce 5.4 a kvantily
`stats.norm.ppf(m)`; vraťte `QQPoints(theoretical, ordered)` se seřazeným výběrem.
Fáze 5 uloží Q-Q graf do `graphs/qq_plot.png` a vypíše tři testy normality.

### Blok 4: `src/reaction.py`

**Úkol 6 – funkce `reaction_time`.** Převod $t = \sqrt{2d/g}$ podle podsekce *Padající
pravítko*; dráhu v centimetrech převeďte na metry. Fáze 2 vypíše reakční doby, průměrnou
dobu a dobu z průměrné dráhy.

### Blok 5: `src/transform.py`

**Úkol 7 – funkce `boxcox`.** Transformace podle sekce 5.8 včetně případu
$\lambda = 0$.

**Úkol 8 – funkce `boxcox_llf`.** Logaritmická věrohodnost $\ell(\lambda)$ podle
sekce 5.8; transformovaná data spočítejte funkcí `boxcox`, rozptyl s dělitelem $n$.

Fáze 6 najde $\lambda$, porovná ho se `scipy.stats.boxcox` a vypíše šikmost a testy
normality před transformací, po logaritmu a po Box-Coxově transformaci.

### Blok 6: `src/rules.py` a `src/simulation.py`

**Úkol 9 – funkce `normal_outside_probability`.** Podíl hodnot za mezemi pravidla
u normálního rozdělení podle sekcí 5.1 a 5.2; distribuční funkce
`stats.norm.cdf` (nebo doplněk `stats.norm.sf`), kvantil `stats.norm.ppf`. Fáze 7
porovná počet hodnot za mezemi s očekáváním $np \pm \sqrt{np(1-p)}$.

**Úkol 10 – funkce `simulate_pvalues`.** Pro každou z `repetitions` replikací
vygenerujte výběr funkcí `draw_sample` (generátor `rng` dostáváte hotový) a uložte jeho
p-hodnotu `test(x)`. Fáze 8 vypíše podíl zamítnutí pro každý rozsah výběru a uloží graf
do `graphs/rejection_<test>_<rozdělení>.png`.

### Blok 7: `spst_lib/outliers.py`, winsorizace

**Úkol 11 – funkce `winsorize`.** Winsorizace podle sekce 5.7: hodnoty menší než
$x_{(m+1)}$ nahraďte hodnotou $x_{(m+1)}$ a hodnoty větší než $x_{(n-m)}$ hodnotou
$x_{(n-m)}$. Pořadí hodnot ve výběru zachovejte a vstupní pole neměňte. Při indexování
od nuly je $x_{(m+1)}$ v seřazeném poli na indexu `m`. Kontrola: výběr 3, 9, 1, 5, 5,
2, 7 s $m = 2$ dá 3, 5, 3, 5, 5, 3, 5.

Fáze 4 po Grubbsově testu určí $m = \lfloor \gamma n \rfloor$ z podílu
`winsorize.proportion`, vypíše meze náhrady a vedle sebe průměr, $s$ a medián původních
dat, useknutý průměr a winsorizovaný průměr a $s_w$ (předvyplněný `src/robust.py`).

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.source: board` | sprint: pravidlo 2·s i 1,5·IQR označí jen hodnotu 6,63 s, Grubbsův test ji v prvním kroku vyřadí; testy normality zamítají, po Box-Coxově transformaci ($\lambda = -5{,}888$) ne: transformace „skryla“ chybu zápisu |
| `data.source: board` (fáze 4, winsorizace) | sprint, $m = 1$: chybný čas 6,63 s se nahradí hodnotou 5,900 s; winsorizovaný průměr 5,106 s leží mezi průměrem 5,142 s a mediánem 4,950 s a $s_w = 0{,}4417$ s je menší než $s = 0{,}5328$ s. Chybu zápisu winsorizace neopraví, ta se opraví podle protokolu (sekce 5.7) |
| `data.source: board`, `data.board: ruler` | reakční doby: pravidlo 1,5·IQR označí nejkratší dobu 0,1778 s, Grubbsův test nezamítá ($G = 1{,}967 < 2{,}215$) |
| `data.variable: mean radius` | méně zešikmená veličina: Grubbsův test vyřadí jen jednu hodnotu, šikmost klesne z 0,9399 na 0,006239 po Box-Coxově transformaci |
| `grubbs.alternative: less` | podezřelé je minimum 143,5; test nezamítá ($G = 1{,}453$): u dat zešikmených doprava jsou podezřelé jen velké hodnoty |
| `outliers.quantile_method: weibull` | jiné kvartily a meze IQR; na 10 000 hodnotách fáze 7 se počet za mezemi změní ze 75 na 74 |
| `simulation.distribution: normal` | podíl zamítnutí blízko $\alpha$ pro všechna $n$: skutečná hladina Shapirova–Wilkova testu |
| `simulation.distribution: normal`, `simulation.test: ks_estimated` | podíl zamítnutí 0 pro všechna $n$ místo 0,05: K-S test s odhadnutými parametry nedrží hladinu (sekce 5.6) |
| `simulation.test: lilliefors` | proti $t(5)$ má Lillieforsův test menší sílu než Shapirův–Wilkův (při $n = 300$ podíl 0,6780 místo 0,9280) |
| `simulation.distribution: lognormal` | zešikmené rozdělení: při $n = 100$ zamítá test téměř vždy (0,9990) |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–7 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `generalized_esd`.** Zobecněný ESD test (Rosner) řeší maskování
opakovaného Grubbsova testu. Zvolí se horní odhad počtu odlehlých hodnot $r$; v kroku
$i = 1, \dots, r$ se spočítá $R_i = \max \lvert x_j - \bar x \rvert / s$ na zbytku výběru
a nejvzdálenější hodnota se vyřadí vždy, i když nezamítá. Kritická hodnota je

$$\lambda_i = \frac{(n - i)\, t}{\sqrt{(n - i - 1 + t^2)(n - i + 1)}}, \qquad t = t_{1 - p}(n - i - 1), \quad p = \frac{\alpha}{2(n - i + 1)}.$$

Počet odlehlých hodnot je největší $i$, pro které $R_i > \lambda_i$ (předvyplněná funkce
`esd_count`). Kontrola: pro výběr s maskováním ze sekce 5.3 a $r = 3$ vyjde
$R_2 = 2{,}650 > \lambda_2 = 2{,}215$, test tedy najde obě hodnoty 15,0.

**Úkol R2 – funkce `jarque_bera`.** Jarqueův–Beraův test normality ze šikmosti
$S = m_3/m_2^{3/2}$ a špičatosti $K = m_4/m_2^2$, kde $m_k$ jsou centrální momenty
s dělitelem $n$:

$$JB = \frac{n}{6}\left(S^2 + \frac{(K - 3)^2}{4}\right), \qquad p = P\bigl(\chi^2(2) \ge JB\bigr).$$

Rozdělení $\chi^2(2)$ je asymptotické; u malých výběrů je p-hodnota jen přibližná.
Kontrola: výsledek se shoduje se `scipy.stats.jarque_bera`; pro `mean area` vyjde
$JB = 564{,}4$.

**Úkol R3 – funkce `ks_statistic`.** Kolmogorovova–Smirnovova statistika proti
normálnímu rozdělení s odhadnutými parametry:
$D = \max_i \max\bigl(i/n - \Phi(z_{(i)}),\ \Phi(z_{(i)}) - (i - 1)/n\bigr)$, kde
$z_{(i)}$ jsou seřazené hodnoty $(x_i - \bar x)/s$. Kontrola: statistika se shoduje se
statistikou Lillieforsova testu; pro `mean area` vyjde $D = 0{,}1560$. Rozdíl mezi
testy není ve statistice, ale v rozdělení, ze kterého se počítá p-hodnota (sekce 5.6).

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablony a ukázková data obou měření, chybějící pokus pravítka, náhrada vlastních dat ukázkou, data Breast Cancer |
| `TestCore` | kontroly vstupů v `spst_lib/core.py` |
| `TestDescribe` | funkce přenesené ze cvičení 1 (předpoklad) |
| `TestOutliers` | meze pravidel, kritická hodnota a statistika Grubbsova testu, body Q-Q grafu, winsorizace (úkoly 1–5 a 11) |
| `TestReaction` | převod dráhy pádu na reakční dobu (úkol 6) |
| `TestGrubbsProcedure` | opakovaný Grubbsův test: maskování, data Breast Cancer, limit kroků |
| `TestRobust` | počet $m$ z podílu, srovnání měr polohy po winsorizaci (předvyplněný `src/robust.py` volá úkol 11) |
| `TestNormality` | slovní závěr testu normality, meze tabulek p-hodnot |
| `TestTransform` | Box-Coxova transformace, věrohodnost a $\lambda$ proti `scipy` (úkoly 7 a 8) |
| `TestRules` | podíl hodnot za mezemi pravidla u normálního rozdělení (úkol 9) |
| `TestSimulation` | hladina Shapirova–Wilkova testu, K-S test s odhadnutými parametry, generátor zvenku (úkol 10) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 9): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: všechny zdroje dat, nastavení z konfigurace, přeskočení přesně závislých fází při nedokončené funkci, stav generátoru, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`). `FAILED` znamená chybný
výsledek. `ERROR` znamená, že se test nespustil, protože se nenačetl modul (např.
syntaktická chyba ve zkopírovaném souboru; `python cviceni_02.py` ji vypíše jako
`[CHYBA IMPORTU]` s číslem řádku). Funkce `describe.*` a `qq_points` se porovnávají
s `numpy` a `scipy` (relativní tolerance $10^{-12}$), meze pravidel, Grubbsův test
a winsorizace s hodnotami v `test_data/reference_cv02.npz`. Kritické hodnoty Grubbsova
testu jsou tam spočítané jinou cestou než vzorcem ze sekce 5.3 (kořen rovnice pro
pravděpodobnost překročení, tolerance $10^{-10}$). Simulace se posuzuje v násobcích
Monte Carlo chyby. Spusťte také `python cviceni_02.py` a ověřte, že nevypíše žádnou
hlášku `[NENI HOTOVO]` ani `[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (4 platné číslice, kritické hodnoty na
3 desetinná místa), data Breast Cancer, sloupec `mean area`:

| Veličina | Výsledek |
|---|---|
| $n$, $\bar x$, $s$ | 569; 654,9; 351,9 |
| medián, IQR, MAD | 551,1; 362,4; 153,3 |
| meze $\bar x \pm 2s$, počet za mezemi | (−48,94; 1359), 23 hodnot |
| meze $\bar x \pm 3s$, počet za mezemi | (−400,9; 1711), 8 hodnot |
| meze 1,5·IQR, počet za mezemi | (−123,3; 1326), 25 hodnot |
| Grubbsův test, krok 1 | $G = 5{,}246 \ge G_{\mathrm{krit}} = 3{,}897$, hodnota 2501 se vyřadí |
| Grubbsův test, konec | kroky 1–4 vyřadí 2501, 2499, 2250, 2010; krok 5: $G = 3{,}816 < 3{,}895$ |
| winsorizace ($\gamma = 0{,}05$): $m$, meze náhrady $x_{(29)}$ a $x_{(541)}$ | 28; 273,9; 1311 |
| useknutý průměr ($n - 2m = 513$ hodnot), winsorizovaný průměr, $s_w$ | 624,5; 641,1; 301,0 |
| Shapirův–Wilkův test, p | $3{,}196 \cdot 10^{-22}$ (Lilliefors $p \le 0{,}001$, Anderson–Darling $p \le 0{,}01$) |
| šikmost: původní, $\ln x$, Box-Cox | 1,641; 0,2842; 0,005076 |
| Box-Cox $\lambda$ | −0,2111 |
| Shapirův–Wilkův test po $\ln x$, po Box-Coxově transformaci | $p = 1{,}092 \cdot 10^{-4}$; $p = 0{,}009341$ |
| fáze 7: počet za mezemi 2s, 3s, 1,5·IQR | 442; 33; 75 |
| fáze 7: očekávání $np \pm \sqrt{np(1-p)}$ | 455,0 ± 20,84; 27,00 ± 5,189; 69,77 ± 8,323 |
| fáze 8: podíl zamítnutí, $t(5)$, $n = 10$, 30, 100, 300 | 0,1000; 0,2510; 0,5450; 0,9280 |

Plocha jader je výrazně zešikmená doprava (šikmost 1,641) a všechny tři testy normalitu
zamítají. Pravidla i Grubbsův test označí desítky velkých hodnot; nejde o chyby měření,
ale o chvost zešikmeného rozdělení, na které Grubbsův test není určen (předpoklad
normality). Winsorizovaný průměr 641,1 a useknutý průměr 624,5 leží mezi průměrem 654,9
a mediánem 551,1. Logaritmus šikmost výrazně zmenší a Box-Coxova transformace ji téměř odstraní,
testy však normalitu zamítají i potom: při $n = 569$ odhalí i malou odchylku od
normálního rozdělení (sekce 5.5). Ve fázi 7 jsou počty 442, 33 a 75 v souladu s teoretickým
očekáváním 455 ± 21, 27 ± 5 a 70 ± 8 (odchylka od očekávání je u všech menší než dvě
směrodatné odchylky počtu). Původní verze cvičení s generátorem `np.random.seed(1)` a směrodatnou
odchylkou s dělitelem $n$ našla 468 a 81 hodnot; s generátorem `default_rng` a týmž
seedem se čísla liší, ale i čísla původní verze leží do dvou směrodatných odchylek od
očekávání.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 2: Odlehlé hodnoty, normalita, transformace](../../examples/ex02_outliers_normality.md)
(pravidla pro odlehlé hodnoty, Grubbsův test, převod reakční doby, čtení Q-Q grafu,
formulace závěru testu normality, transformace, winsorizace).

## Zdroje

- Street, W. N., Wolberg, W. H., Mangasarian, O. L. (1993): Nuclear feature extraction
  for breast tumor diagnosis. *IS&T/SPIE 1993 International Symposium on Electronic
  Imaging: Science and Technology*, sv. 1905, s. 861–870 (data Wisconsin Breast Cancer;
  citace podle popisu dat v balíku `scikit-learn`).
- Breast Cancer Wisconsin (Diagnostic). UCI Machine Learning Repository,
  DOI 10.24432/C5DW2B, licence CC BY 4.0 (stránka zdroje přečtena 8. 12. 2026).
- Pravidla pro odlehlé hodnoty na 10 000 hodnotách z N(50; 5²), Grubbsův test, testy
  normality a Box-Coxova transformace vycházejí z materiálů cvičení SPST 2022/23;
  převzaté výpočty jsou opravené (Lillieforsův test místo K-S testu s odhadnutými
  parametry, formulace závěru testu normality, Grubbsův test s kritickou hodnotou).
- Metodika měření: materiály předmětu SPST.
