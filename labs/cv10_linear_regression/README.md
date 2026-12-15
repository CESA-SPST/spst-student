# Cvičení 10: Lineární regrese

Cvičení navazuje na korelaci ze cvičení 9: místo síly vztahu dvou proměnných popisuje,
jak se v průměru mění jedna proměnná se změnou druhé. Prokládá se regresní přímka metodou
nejmenších čtverců, testují se její koeficienty a v zadaném bodě $x_0$ se počítá interval
spolehlivosti pro střední hodnotu a širší predikční interval pro jedno nové pozorování.
Rezidua slouží ke kontrole předpokladů modelu. Na datech Diabetes se ukazuje vícenásobná
regrese s kategorickým prediktorem, na datech Longley kolinearita a inflační faktor
rozptylu VIF, na měření kyvadla mocninný vztah a log–log přímka. Simulace ukazuje, jak
často intervaly obsahují skutečnou hodnotu. Data z měření jsou délka skoku do dálky podle
délky rozběhu, náhradní měření na hodině perioda kyvadla podle jeho délky. Do knihovny
`spst-lib` přibývá modul `regression`.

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

1. **Metoda nejmenších čtverců.** Spočítat regresní přímku $\hat y = b_0 + b_1 x$
   a vyložit směrnici jako průměrnou změnu $y$ při zvětšení $x$ o jednotku.
2. **Testy koeficientů a $R^2$.** Otestovat $H_0\colon \beta_1 = 0$ t-testem, vysvětlit
   souvislost koeficientu determinace $R^2$ s korelačním koeficientem $r$ ze cvičení 9
   a rozdíl mezi statistickou významností a silou vztahu.
3. **Interval spolehlivosti a predikční interval.** Rozlišit interval pro střední hodnotu
   $y$ v bodě $x_0$ od intervalu pro jedno nové pozorování a rozpoznat extrapolaci.
4. **Diagnostika reziduí.** Posoudit linearitu, normalitu a konstantní rozptyl z grafu
   reziduí a Q-Q grafu a doplnit je testy.
5. **Více prediktorů.** Vyložit koeficienty vícenásobné regrese a umělé (dummy)
   proměnné, porovnat vnořené modely F-testem a rozpoznat kolinearitu pomocí VIF.
6. **Mocninný vztah.** Převést vztah $y = a\,x^b$ logaritmováním na přímku, otestovat
   exponent a z měření kyvadla odhadnout tíhové zrychlení $g$.

## Struktura cvičení

```
cv10_linear_regression/
├── cviceni_10.py              vstupní skript = jízdní řád (fáze 1–9 a main)
├── config.yaml                veškeré nastavení (data, α, body x0, seed, prahy, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── analysis.py            postup jednoduché regrese, intervaly v bodech x0, pás
│   ├── diagnostics.py         rezidua, Shapirův–Wilkův a Breuschův–Paganův test
│   ├── multiple.py            vícenásobná regrese (statsmodels), F-test (úkol)
│   ├── collinearity.py        modely Longley (statsmodels), VIF (úkol)
│   ├── power_law.py           log–log model kyvadla, test směrnice (úkol)
│   ├── coverage.py            simulace pokrytí intervalů
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr a rozptyl (ze cvičení 2)
│   ├── tables.py              kvantil, kritické hodnoty, p-hodnota (ze cvičení 4 a 5)
│   └── regression.py          přímka, testy, intervaly v bodě x0 (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              data Diabetes a Longley, měření
│   └── plotting.py            pás intervalů, rezidua a Q-Q graf, log–log graf
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravka dat mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 9)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_runup_template.csv     skok a rozběh: šablona
│   ├── measurement_runup_example.csv      skok a rozběh: syntetická ukázka
│   ├── measurement_pendulum_template.csv  kyvadlo: šablona
│   ├── measurement_pendulum_example.csv   kyvadlo: syntetická ukázka
│   ├── make_example.py                    skript, který ukázky vyrobil
│   └── own/                               vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_10.py
└── test_data/
    └── reference_cv10.npz     referenční hodnoty pro testy a fázi 9
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py` | `mean`, `var` | zkopírovat ze cvičení 2 |
| `spst_lib/tables.py` | `critical_value`, `p_value`; předvyplněné `distribution`, `quantile` | vložit dvě funkce ze cvičení 5 (*Předpoklad*) |
| `spst_lib/regression.py` | `linregress`, `mean_interval`, `prediction_interval` | ano (bloky 1 a 2) |
| `src/multiple.py` | `partial_f_test`; předvyplněné modely `statsmodels` | ano (blok 3) |
| `src/collinearity.py` | `vif`; předvyplněné modely `statsmodels` | ano (blok 4) |
| `src/power_law.py` | `slope_test`; předvyplněný log–log model a odhad $g$ | ano (blok 5) |
| `src/extensions.py` | `working_hotelling`, `cooks_distance`, `breusch_pagan` | nepovinné (rozšiřující úkoly) |
| `src/analysis.py`, `src/diagnostics.py`, `src/coverage.py` | postup analýzy, diagnostika, simulace | ne |
| `spst_lib/core.py` | přepravky výsledků | ne |
| `dataio/`, `utils/`, `cviceni_10.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_10.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_10.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_10.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_10.py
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
a přidává jeden nový:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `describe.py` | cvičení 2 | `mean(x)`<br>`var(x, ddof=1)` |
| `tables.py` | cvičení 4 a 5 (předvyplněná část jako ve cvičení 5) | `critical_value(dist, alpha, alternative, df)`<br>`p_value(dist, statistic, alternative, df)`<br>`quantile(dist, q, df)` (předvyplněná) |
| `regression.py` | nový | `linregress(x, y, alternative)`<br>`mean_interval(fit, x0, confidence_level, alternative)`<br>`prediction_interval(fit, x0, confidence_level, alternative)` |

Moduly z předchozích cvičení jsou v šabloně jako stuby stejného tvaru; zkopírujte do nich
své funkce (*Pokyny k vypracování*, *Předpoklad*). Cvičení potřebuje rozdělení t (testy
koeficientů, intervaly) a F (F-test vnořených modelů), proto se funkce `p_value` kopíruje
ze cvičení 5; verze ze cvičení 4 rozdělení F nezná.

Funkce `linregress` má jméno, parametry a atributy výsledku jako
`scipy.stats.linregress` (`slope`, `intercept`, `rvalue`, `pvalue`, `stderr`,
`intercept_stderr`). Výsledek `LinregressResult` (přepravka v `spst_lib/core.py`) nese
navíc p-hodnotu testu úseku (`intercept_pvalue`), reziduální směrodatnou odchylku $s$
(`residual_sd`), $n$, $\bar x$ a $S_{xx}$ a má vlastnosti `df`, `rsquared`, `tvalue`
a metodu `predict(x0)`. Rozdíl proti `scipy`: `scipy.stats.linregress` počítá p-hodnotu
úseku jen oboustranně a nevrací $s$; intervaly v bodě $x_0$ `scipy` nemá. Ve `statsmodels`
je počítá `OLS(y, X).fit().get_prediction(x0).summary_frame(alpha)` (sloupce `mean_ci_*`
a `obs_ci_*`), jen oboustranně. Intervaly vrací přepravka `ConfidenceInterval` (`low`,
`high`); jednostranný interval má jednu mez nekonečnou.

Pipeline počítá jednoduchou regresi vždy knihovnou `spst_lib`; záložní výpočet přes
`scipy` není. Fáze 9 (*Kontrola knihovny*) spustí každou funkci knihovny na pevných
vstupech uložených v `test_data/reference_cv10.npz` a porovná výsledek s hotovou funkcí:
`mean` a `var` se `scipy.stats`, `linregress` se `scipy.stats.linregress` a s modelem
`OLS` ze `statsmodels`, oboustranné intervaly s `get_prediction` ze `statsmodels`;
jednostranné intervaly, jednostranné p-hodnoty úseku, `critical_value` a `p_value`
s uloženými čísly. Intervaly dostanou regresi z uložených čísel, takže chyba v `linregress`
se hlásí jen u ní. U každé funkce vypíše shodu, rozdíl nad tolerancí, nebo „není hotová“
s textem úkolu, který chybí. Ve `spst_lib` se ze `scipy.stats` používají jen distribuční
funkce a kvantily rozdělení (`cdf`, `sf`, `ppf`), nikoli hotová regrese.

Vícenásobnou regresi (fáze 5) a modely dat Longley (fáze 6) počítá předvyplněný kód
knihovnou `statsmodels`; úkolem je F-test a VIF, které z jejích výsledků vycházejí.
Odhad více koeficientů vyžaduje maticový počet (sekce 5.5), který přesahuje rozsah
cvičení; podstatné je umět výstup přečíst a vyložit.

## Teoretický základ

### 5.1 Model a metoda nejmenších čtverců

Pro $n$ dvojic $(x_i, y_i)$ se předpokládá model

$$Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i, \qquad \varepsilon_i \sim N(0;\ \sigma^2),$$

kde náhodné složky $\varepsilon_i$ jsou nezávislé, $\beta_0 + \beta_1 x$ je střední
hodnota $Y$ při dané hodnotě $x$, $\beta_1$ je směrnice (průměrná změna $Y$ při zvětšení
$x$ o jednotku) a $\sigma$ je směrodatná odchylka náhodné složky. Proměnná $x$
(vysvětlující, prediktor) se považuje za pevnou, změřenou bez chyby; náhodná je jen $Y$
(vysvětlovaná, odezva).

Metoda nejmenších čtverců volí $b_0$, $b_1$ tak, aby byl součet čtverců svislých
odchylek bodů od přímky nejmenší. S označením

$$
S_{xx} = \sum_{i=1}^{n} (x_i - \bar x)^2, \qquad
S_{yy} = \sum_{i=1}^{n} (y_i - \bar y)^2, \qquad
S_{xy} = \sum_{i=1}^{n} (x_i - \bar x)(y_i - \bar y)
$$

vychází

$$b_1 = \frac{S_{xy}}{S_{xx}}, \qquad b_0 = \bar y - b_1 \bar x.$$

Při ručním výpočtu ze součtů se použije $S_{xx} = \sum x_i^2 - \left(\sum x_i\right)^2/n$,
$S_{xy} = \sum x_i y_i - \sum x_i \sum y_i / n$ a obdobně $S_{yy}$. Přímka prochází
bodem $(\bar x, \bar y)$. Rezidua $e_i = y_i - \hat y_i$, kde $\hat y_i = b_0 + b_1 x_i$,
mají nulový součet a jejich součet čtverců je

$$\mathrm{SSE} = \sum_{i=1}^{n} e_i^2 = S_{yy} - b_1 S_{xy}, \qquad s = \sqrt{\frac{\mathrm{SSE}}{n-2}}.$$

Reziduální směrodatná odchylka $s$ odhaduje $\sigma$; dva stupně volnosti se spotřebují
na odhad $b_0$ a $b_1$. Regrese není symetrická: přímka $y$ na $x$ minimalizuje svislé
odchylky, přímka $x$ na $y$ vodorovné a obecně jde o jiné přímky. Korelační koeficient
ze cvičení 9 je symetrický.

**Předpoklady modelu:** (1) střední hodnota $Y$ závisí na $x$ lineárně, (2) pozorování
jsou nezávislá, (3) náhodné složky mají normální rozdělení a (4) stejný rozptyl
$\sigma^2$ pro všechna $x$ (homoskedasticita). Ověřují se z reziduí (sekce 5.4).

#### Odvození: metoda nejmenších čtverců

Předpoklady: $n \ge 3$ dvojic $(x_i, y_i)$, mezi hodnotami $x_i$ aspoň dvě různé, takže
$S_{xx} > 0$. Pro výpočet $b_0$ a $b_1$ se rozdělení náhodné složky nepředpokládá;
normální rozdělení potřebují až testy a intervaly (sekce 5.2 a 5.3). Bez důkazu se
přebírá, že za předpokladů (1), (2) a (4) je střední hodnota $\mathrm{SSE}$ rovna
$(n - 2)\,\sigma^2$ (krok 7).

**Krok 1.** Součet čtverců svislých odchylek bodů od přímky $b_0 + b_1 x$ je funkcí dvou
neznámých:

$$S(b_0, b_1) = \sum_{i=1}^{n} (y_i - b_0 - b_1 x_i)^2.$$

**Krok 2.** V minimu jsou obě parciální derivace nulové:

$$
\frac{\partial S}{\partial b_0} = -2 \sum_{i=1}^{n} (y_i - b_0 - b_1 x_i) = 0, \qquad
\frac{\partial S}{\partial b_1} = -2 \sum_{i=1}^{n} x_i (y_i - b_0 - b_1 x_i) = 0.
$$

**Krok 3.** Po vydělení $-2$ a roznásobení vzniknou normální rovnice, dvě lineární
rovnice pro $b_0$ a $b_1$:

$$
n\,b_0 + b_1 \sum x_i = \sum y_i, \qquad
b_0 \sum x_i + b_1 \sum x_i^2 = \sum x_i y_i.
$$

**Krok 4.** První rovnice vydělená $n$ dává $\bar y = b_0 + b_1 \bar x$: přímka prochází
bodem $(\bar x, \bar y)$ a

$$b_0 = \bar y - b_1 \bar x.$$

**Krok 5.** Po dosazení $b_0$ do druhé rovnice a úpravě pomocí $\sum x_i = n \bar x$
a $\sum y_i = n \bar y$ zůstane

$$b_1 \left(\sum x_i^2 - n \bar x^2\right) = \sum x_i y_i - n \bar x \bar y.$$

Závorka vlevo je $S_{xx}$ a pravá strana $S_{xy}$ (vzorce pro ruční výpočet výše), tedy
$b_1 = S_{xy}/S_{xx}$.

**Krok 6.** Nalezený bod je minimum. Druhé parciální derivace jsou
$\partial^2 S/\partial b_0^2 = 2n$, $\partial^2 S/\partial b_1^2 = 2 \sum x_i^2$
a $\partial^2 S/(\partial b_0\, \partial b_1) = 2 \sum x_i$, jejich determinant je

$$2n \cdot 2 \sum x_i^2 - \left(2 \sum x_i\right)^2 = 4n\, S_{xx} > 0,$$

takže $S$ je ryze konvexní kvadratická funkce s jediným minimem.

**Krok 7.** Rovnice z kroku 2 říkají, že rezidua $e_i = y_i - b_0 - b_1 x_i$ splňují
dvě lineární podmínky:

$$\sum_{i=1}^{n} e_i = 0, \qquad \sum_{i=1}^{n} x_i e_i = 0.$$

Volně se proto mění jen $n - 2$ reziduí, podobně jako se u výběrového rozptylu kvůli
jediné podmínce $\sum (x_i - \bar x) = 0$ volně mění jen $n - 1$ odchylek (viz cvičení 1,
výběrový rozptyl). Protože střední hodnota $\mathrm{SSE}$ je $(n - 2)\,\sigma^2$, je
$s^2 = \mathrm{SSE}/(n - 2)$ nestranný odhad $\sigma^2$; dva stupně volnosti se spotřebují
na odhad dvou parametrů $b_0$ a $b_1$.

Koeficienty $b_0$, $b_1$ a reziduální směrodatnou odchylku $s$ počítá úkol 1 (funkce
`linregress`); $n - 2$ stupňů volnosti používají testy koeficientů (sekce 5.2)
a intervaly (sekce 5.3).

### 5.2 Testy koeficientů a koeficient determinace

Směrodatné chyby odhadů jsou

$$
\mathrm{SE}(b_1) = \frac{s}{\sqrt{S_{xx}}}, \qquad
\mathrm{SE}(b_0) = s\sqrt{\frac{1}{n} + \frac{\bar x^2}{S_{xx}}}.
$$

Test $H_0\colon \beta_1 = 0$ (střední hodnota $Y$ na $x$ nezávisí) používá statistiku

$$t = \frac{b_1}{\mathrm{SE}(b_1)}, \qquad \mathrm{df} = n - 2,$$

která má při platné nulové hypotéze rozdělení $t(n-2)$. Kritický obor a p-hodnota se
určí jako u t-testů ve cvičení 4: oboustranně $\lvert t \rvert \ge t_{1-\alpha/2}(n-2)$,
pro alternativu $\beta_1 > 0$ (`greater`) $t \ge t_{1-\alpha}(n-2)$, pro $\beta_1 < 0$
(`less`) $t \le -t_{1-\alpha}(n-2)$. Obecně se hypotéza $H_0\colon \beta_1 = \beta_{1,0}$
testuje statistikou $t = (b_1 - \beta_{1,0})/\mathrm{SE}(b_1)$ (sekce 5.7) a interval
spolehlivosti pro $\beta_1$ je $b_1 \pm t_{1-\alpha/2}(n-2)\,\mathrm{SE}(b_1)$. Test
úseku $H_0\colon \beta_0 = 0$ používá $b_0/\mathrm{SE}(b_0)$; úsek je střední hodnota $Y$
při $x = 0$, a pokud nula leží daleko od naměřených $x$, jeho test nemá věcný smysl.

**Koeficient determinace** je podíl variability $y$ popsaný přímkou:

$$R^2 = 1 - \frac{\mathrm{SSE}}{S_{yy}}.$$

V jednoduché regresi platí $R^2 = r^2$, kde $r$ je Pearsonův korelační koeficient ze
cvičení 9, a statistika $t$ testu $\beta_1 = 0$ je táž jako u testu $\rho = 0$. Korelace
popisuje sílu a směr lineárního vztahu; regrese navíc dává jeho velikost v jednotkách
($b_1$) a předpověď $y$.

> **Statisticky významná směrnice neznamená přesnou předpověď.** V datech Diabetes
> (sekce *Lokální testování*) je p-hodnota testu směrnice řádově $10^{-42}$, přímka
> přitom popisuje jen asi třetinu variability progrese ($R^2$). Malá p-hodnota říká, že
> směrnice není nulová; jak dobře přímka předpovídá jednotlivé hodnoty, popisuje $s$
> a predikční interval (sekce 5.3).

### 5.3 Interval spolehlivosti a predikční interval

V bodě $x_0$ je odhad $\hat y_0 = b_0 + b_1 x_0$. Lze se ptát na dvě různé věci:

- **interval spolehlivosti pro střední hodnotu** $\beta_0 + \beta_1 x_0$ (průměr $Y$
  všech objektů s hodnotou $x_0$),
- **predikční interval** pro jedno nové pozorování $Y_0$ v bodě $x_0$.

Interval spolehlivosti pro střední hodnotu je

$$\hat y_0 \pm t_{1-\alpha/2}(n-2)\cdot s\sqrt{\frac{1}{n} + \frac{(x_0 - \bar x)^2}{S_{xx}}},$$

predikční interval

$$\hat y_0 \pm t_{1-\alpha/2}(n-2)\cdot s\sqrt{1 + \frac{1}{n} + \frac{(x_0 - \bar x)^2}{S_{xx}}}.$$

Jednička pod odmocninou predikčního intervalu odpovídá rozptylu $\sigma^2$ nového
pozorování kolem přímky. S rostoucím $n$ se interval pro střední hodnotu zužuje k nule,
predikční interval se blíží $\hat y_0 \pm z_{1-\alpha/2}\,\sigma$ a pod tuto šířku
neklesne. Oba intervaly jsou nejužší v bodě $x_0 = \bar x$ a směrem od něj se rozšiřují;
pro všechna $x$ tvoří v grafu pás ohraničený dvěma hyperbolami (`graphs/band_*.png`).
Jednostranný interval se spolehlivostí $1 - \alpha$ má jednu mez nekonečnou a v druhé
kvantil $t_{1-\alpha}(n-2)$: `greater` dává $(\hat y_0 - t_{1-\alpha}\,\mathrm{SE};\ \infty)$,
`less` dává $(-\infty;\ \hat y_0 + t_{1-\alpha}\,\mathrm{SE})$. Predikční interval
předpokládá normální rozdělení náhodné složky přímo, nejen přibližně jako testy
koeficientů pro velké $n$.

**Extrapolace.** Bod $x_0$ mimo rozsah naměřených $x$ vyžaduje předpoklad, že přímka
platí i tam, kde nic naměřeno nebylo. Vzorce intervalů tento předpoklad neověřují:
rozšíření pásu vyjadřuje jen nejistotu odhadu $b_0$ a $b_1$, ne chybu tvaru modelu.
Pipeline extrapolaci ve fázi 3 vyznačí a v grafu ji zobrazí šedě.

**Simulace pokrytí (fáze 8)** opakuje celé měření z modelu se známými $\beta_0$,
$\beta_1$ a $\sigma$ a počítá, jak často interval obsahuje cíl. Interval pro střední
hodnotu obsahuje $\beta_0 + \beta_1 x_0$ a predikční interval nové pozorování přibližně
v podílu odpovídajícím spolehlivosti; interval pro střední hodnotu obsahuje nové
pozorování výrazně méně často. Odchylka podílu od spolehlivosti se posuzuje v násobcích
Monte Carlo chyby $\sqrt{p(1-p)/N}$, kde $N$ je počet opakování.

### 5.4 Diagnostika reziduí

Předpoklady modelu se posuzují z reziduí, nejdřív graficky (`graphs/residuals_*.png`):

- **rezidua proti $\hat y$:** body mají tvořit vodorovný pás kolem nuly bez struktury.
  Oblouk znamená nelineární vztah, rozšiřující se „trychtýř“ rozptyl rostoucí s $\hat y$
  (heteroskedasticitu), několik vzdálených bodů odlehlá pozorování;
- **Q-Q graf reziduí:** body mají ležet přibližně na přímce; zakřivené konce znamenají
  těžké nebo lehké chvosty, prohnutí šikmost.

Pipeline graf doplňuje testy: Shapirův–Wilkův test normality reziduí a Breuschův–Paganův
test homoskedasticity (v Koenkerově variantě; statistika $\mathrm{LM} = n R^2$ pomocné
regrese $e_i^2$ na $x_i$ má při $H_0$ přibližně rozdělení $\chi^2(1)$). Vypisuje také
počet reziduí s $\lvert e_i \rvert > 2s$; při normálním rozdělení jich je přibližně 5 %.
Nezamítnutí $H_0$ předpoklad nedokazuje; při velkém $n$ naopak testy zamítnou i odchylku,
která výsledek prakticky neovlivní. Rozhoduje proto graf spolu s testem.

Nezávislost se z reziduí jednoduché regrese obvykle posoudit nedá; vyplývá z plánu
měření (sekce *Měření*). Při porušení předpokladů pomáhá transformace (logaritmus,
sekce 5.7), jiný tvar modelu nebo robustní směrodatné chyby; to přesahuje rozsah
cvičení.

### 5.5 Vícenásobná regrese a kategorický prediktor

Model s $k$ prediktory

$$Y_i = \beta_0 + \beta_1 x_{i1} + \dots + \beta_k x_{ik} + \varepsilon_i$$

se odhaduje stejnou metodou nejmenších čtverců; výpočet vyžaduje maticový počet
a v praxi se provádí softwarem (zde `statsmodels.formula.api.ols`). Koeficient $b_j$ je
průměrná změna $Y$ při zvětšení $x_j$ o jednotku **při stejných hodnotách ostatních
prediktorů**; proto se zpravidla liší od směrnice jednoduché regrese $Y$ na $x_j$.
Reziduální stupně volnosti jsou $n - k - 1$ a každý koeficient se testuje t-testem
$b_j/\mathrm{SE}(b_j)$ jako v sekci 5.2 (výpis `summary()`). Koeficient determinace
přidáním prediktoru nikdy neklesne, proto se modely s různým počtem prediktorů porovnávají
upraveným koeficientem

$$R^2_{\mathrm{adj}} = 1 - (1 - R^2)\,\frac{n - 1}{n - k - 1}$$

nebo F-testem.

**Kategorický prediktor** (pohlaví, druh, skupina) se do modelu nezadává jako číslo
kódu. Pro kategorii s $m$ úrovněmi se vytvoří $m - 1$ umělých (dummy) proměnných
s hodnotami 0 a 1; úroveň bez vlastní proměnné je referenční. V datech Diabetes má
pohlaví kódy 1 a 2 a zápis `C(sex)` ve vzorci modelu vytvoří proměnnou `C(sex)[T.2.0]`
rovnou 1 pro kód 2 a 0 pro kód 1. Její koeficient je rozdíl středních hodnot $Y$ mezi
kódem 2 a kódem 1 **při stejných hodnotách ostatních prediktorů**. Takový rozdíl se může
lišit od prostého rozdílu průměrů skupin, a to i znaménkem (fáze 5).

**F-test vnořených modelů.** Menší model (reziduální součet čtverců $\mathrm{SSE}_r$,
$\mathrm{df}_r$ stupňů volnosti) je vnořený do většího ($\mathrm{SSE}_f$, $\mathrm{df}_f$),
pokud vznikne vypuštěním $q = \mathrm{df}_r - \mathrm{df}_f$ prediktorů. Hypotéza
$H_0$: koeficienty všech přidaných prediktorů jsou nulové, se testuje statistikou

$$F = \frac{(\mathrm{SSE}_r - \mathrm{SSE}_f)/q}{\mathrm{SSE}_f/\mathrm{df}_f},$$

která má při $H_0$ rozdělení $F(q;\ \mathrm{df}_f)$. Test je pravostranný: velký pokles
SSE svědčí proti $H_0$. Při jediném přidaném prediktoru ($q = 1$) je $F = t^2$ jeho
t-testu ve větším modelu a oba testy dávají tutéž p-hodnotu. F-test je nutný pro
kategorii s více úrovněmi nebo pro skupinu prediktorů posuzovanou najednou.

### 5.6 Kolinearita a inflační faktor rozptylu

Prediktory, které spolu silně lineárně souvisejí, nesou téměř tutéž informaci; model pak
nedokáže oddělit jejich vliv. Odhady koeficientů mají velké směrodatné chyby, mohou mít
nečekané znaménko a výrazně se mění při přidání nebo odebrání prediktoru, přestože model
jako celek data popisuje dobře. Míru kolinearity $j$-tého prediktoru udává inflační faktor
rozptylu

$$\mathrm{VIF}_j = \frac{1}{1 - R_j^2},$$

kde $R_j^2$ je koeficient determinace pomocné regrese $x_j$ na všech ostatních
prediktorech. Směrodatná chyba $b_j$ je $\sqrt{\mathrm{VIF}_j}$krát větší, než by byla
při nekorelovaných prediktorech. Bez kolinearity je $\mathrm{VIF}_j = 1$; hranice 10
(odpovídá $R_j^2 = 0{,}9$) je konvence, někdy se používá přísnější 5. Párová korelační
matice kolinearitu nemusí odhalit, pokud prediktor závisí na kombinaci několika
ostatních. Kolinearita se řeší vypuštěním nebo sloučením prediktorů nebo plánem, ve
kterém se prediktory mění nezávisle; pro předpověď uvnitř rozsahu dat model použít lze.
Fáze 6 ukazuje kolinearitu na ekonomických datech Longley.

### 5.7 Mocninný vztah a log–log přímka

Vztah $y = a\,x^b$ s kladnými $x$, $y$ a $a$ se logaritmováním převede na přímku

$$\ln y = \ln a + b \ln x,$$

kterou lze proložit jako v sekci 5.1 na dvojicích $(\ln x_i, \ln y_i)$: směrnice je
exponent $b$, úsek $\ln a$. Logaritmický model předpokládá, že náhodná složka působí
na $y$ násobně (relativní chyba), a $R^2$ se týká logaritmů, ne původních hodnot. Zpětná
transformace $e^{\hat{\ln y}}$ odhaduje medián $y$, nikoli střední hodnotu.

**Matematické kyvadlo.** Pro malé výchylky je perioda kyvadla délky $L$ rovna
$T = 2\pi\sqrt{L/g}$, tj.

$$\ln T = \ln\frac{2\pi}{\sqrt g} + 0{,}5\,\ln L.$$

Teorie předpovídá směrnici 0,5. Hypotéza $H_0\colon \beta_1 = 0{,}5$ se testuje
statistikou $t = (b_1 - 0{,}5)/\mathrm{SE}(b_1)$ s $n - 2$ stupni volnosti; nezamítnutí
znamená, že data jsou s teorií v souladu, ne že ji dokazují. Tíhové zrychlení plyne
z úseku: $g = (2\pi)^2 e^{-2 b_0}$. Pokud se směrnice pevně zvolí 0,5, je odhad úseku
metodou nejmenších čtverců průměr hodnot $\ln T_i - 0{,}5 \ln L_i$; fáze 7 vypisuje $g$
z volné přímky i z přímky s pevnou směrnicí. Pro $g = 9{,}81$ m/s² je $2\pi/\sqrt g =
2{,}006$ s/m$^{1/2}$, tedy $T \approx 2\sqrt{L}$ s délkou v metrech a periodou
v sekundách.

Vzorec platí přesně jen pro malé výchylky; při výchylce 10° je skutečná perioda delší
přibližně o 0,2 %. Délka $L$ se měří od bodu závěsu do těžiště závaží. Přímka $T$
proti $L$ (bez logaritmů) má na stejných datech také vysoké $R^2$, rezidua ale tvoří
oblouk a předpovědi mimo naměřený rozsah jsou systematicky chybné (experiment
v *Pokynech k vypracování*).

### 5.8 Přehled

| Otázka | Nástroj | Předpoklady a jejich ověření |
|---|---|---|
| závisí $Y$ na $x$, o kolik se změní | přímka, t-test a interval pro $\beta_1$ | linearita, nezávislost, normalita, konstantní rozptyl (graf reziduí, Q-Q graf, testy) |
| jak silný je lineární vztah | $R^2 = r^2$ | jako výše; $R^2$ neříká nic o tvaru vztahu |
| průměr $Y$ v bodě $x_0$ | interval spolehlivosti pro střední hodnotu | jako výše; $x_0$ uvnitř naměřeného rozsahu |
| jedno nové pozorování v bodě $x_0$ | predikční interval | jako výše, normalita přímo; $x_0$ uvnitř rozsahu |
| vliv prediktoru při stejných ostatních | vícenásobná regrese, t-test koeficientu | jako výše; bez silné kolinearity (VIF) |
| přispívá skupina prediktorů nebo kategorie | F-test vnořených modelů | jako výše |
| mocninný vztah $y = a\,x^b$ | přímka v logaritmech, test exponentu | předpoklady pro logaritmy; násobná chyba |

Výsledek se uvádí s odhadem, intervalem spolehlivosti, p-hodnotou a grafem s přímkou
a rezidui. Nezamítnutí $H_0$ se formuluje „$H_0$ nezamítáme“, nikdy „$Y$ na $x$
nezávisí“. Regrese stejně jako korelace neprokazuje příčinnou souvislost, pokud hodnoty
$x$ nebyly řízené pokusem.

## Měření

Ke cvičení patří měření s řízenou vysvětlující proměnnou: délka skoku do dálky podle
délky rozběhu. Měří se na praktické výuce v týdnu před cvičením a naměřené hodnoty
přinesete zapsané v šabloně CSV. Pokud data nepřinesete, na začátku cvičení proběhne
náhradní měření: perioda kyvadla podle jeho délky. Skok do dálky ve třídě změřit nelze,
proto má náhradní měření jiné veličiny a vlastní šablonu. Měření kyvadla se ve fázi 7
použije i tehdy, když máte data skoku. Obecné zásady (souhlas měřené osoby, anonymizace,
kvalita a zápis dat) uvádí stránka webu předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Naměřená data se
nenahrávají do repozitáře ani jinam.

### Délka skoku podle délky rozběhu (praxe)

**Otázka a hypotézy (předem).** Otázka zní: *Prodlužuje delší rozběh skok do dálky,
a o kolik centimetrů na metr rozběhu?* Delší rozběh dovolí vyšší rychlost při odrazu,
očekává se proto kladná směrnice: $H_0\colon \beta_1 = 0$, $H_1\colon \beta_1 > 0$
(`greater`). Velikost účinku popisuje odhad $b_1$ v cm/m s intervalem spolehlivosti.
Směr se zapíše před měřením a nevolí se podle naměřených dat.

**Měření na praxi.** Jeden dobrovolník (skokan) na skupinu skáče z rozběhu dlouhého
0, 2, 4, 6 a 8 m, z každé délky třikrát; celkem 15 skoků. Délka rozběhu je řízená
proměnná: volí ji plán měření, ne skokan.

- Pomůcky: doskočiště s pískem, pásmo (alespoň 10 m), vyznačená odrazová čára, kužely
  nebo značky na startu rozběhu ve vzdálenostech 2, 4, 6 a 8 m od odrazové čáry, hrábě.
- **Pořadí skoků** se před měřením rozlosuje (15 lístků s délkami rozběhu, každá
  třikrát), aby únava ani zlepšování během měření nezávisely na délce rozběhu.
- **Skok:** skokan vybíhá od značky a odráží se jednonož z odrazové čáry; při rozběhu
  0 m se odráží jednonož z postoje u čáry. Měří se kolmo od odrazové čáry k nejbližší
  stopě v doskočišti s rozlišením 1 cm. Přešlap čáry je neplatný pokus, skok se
  opakuje; zapisují se jen platné skoky.
- Mezi skoky je odpočinek; před měřením se skokan rozcvičí. Skáče se jen na suchém,
  neklouzavém povrchu do zrytého písku.
- K datům si poznamenejte podmínky: povrch rozběhu, obuv, vítr a měřidlo.

**Náhradní měření na hodině (15 minut).** Perioda kyvadla (podsekce níže); skok
s rozběhem ve třídě změřit nelze.

**Jednotky a očekávaný rozsah.** Délka rozběhu v metrech (jen hodnoty 0, 2, 4, 6, 8),
skok v centimetrech (celá čísla). Skok pod 100 cm nebo nad 600 cm před zápisem ověřte.

**Zdroje chyb.** Odraz před čárou (měří se od čáry, ne od místa odrazu, skok se tak
zkrátí), odečet stopy, únava a rozcvičení během měření, vítr. Skoky jednoho skokana
popisují jen jeho; spojení skoků několika skokanů do jednoho souboru porušuje
nezávislost (skoky téhož skokana jsou si podobnější) a rozdíly mezi skokany zvětší
rozptyl. Skokana by bylo možné zařadit jako kategorický prediktor (sekce 5.5); pipeline
pracuje s jedním souborem dvojic. Vztah nemusí být lineární v celém rozsahu: od určité
délky rozběhu se skok už neprodlužuje.

**Alternativní způsoby měření.** Videozáznam doskočiště s měřítkem; odrazové pásmo
místo čáry (měří se od skutečného místa odrazu).

**Zápis:** `data/measurement_runup_template.csv`, jeden řádek na skok:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo skoku (žádné jméno) | — |
| `run_up_m` | délka rozběhu | m |
| `jump_cm` | délka platného skoku | cm |

Každý skok má vlastní řádek, tři skoky z téže délky rozběhu se nezprůměrují: regrese
pracuje s jednotlivými dvojicemi, reziduální rozptyl $s^2$ popisuje kolísání jednotlivých
skoků a predikční interval se týká jednoho skoku. Průměry by kolísání skoků zmenšily
a predikční interval by popisoval průměr tří skoků.

### Perioda kyvadla podle délky (náhradní měření na hodině)

**Otázka a hypotézy (předem).** *Je perioda kyvadla úměrná druhé odmocnině jeho délky,
jak předpovídá vztah $T = 2\pi\sqrt{L/g}$, a jaké tíhové zrychlení z měření vychází?*
Ve fázi 7 se testuje exponent: $H_0\colon \beta_1 = 0{,}5$, $H_1\colon \beta_1 \ne 0{,}5$
(`two-sided`); odchylka je možná oběma směry. Přímka $T$ proti $L$ ve fázích 2 až 4
(`data.measurement: pendulum`) testuje $H_1\colon \beta_1 > 0$ (`greater`).

**Náhradní měření na hodině (15 minut).** Skupina 3–4 studentů, 5–6 délek kyvadla.

- Pomůcky: pevná nit nebo provázek dlouhý alespoň 1,5 m, malé těžké závaží (matice,
  svazek klíčů), závěs (hák, okraj stolu s lepicí páskou), svinovací metr, stopky
  (telefon) s rozlišením 0,01 s.
- Délky rozložte přibližně rovnoměrně v rozsahu 0,3 až 1,5 m, například po 0,2 m.
  Délka se měří od bodu závěsu do těžiště závaží (středu tělesa) s rozlišením 0,5 cm.
- Závaží se vychýlí jen málo (do 10°, u délky 1 m asi 17 cm do strany) a pustí bez
  postrčení; kmitá v jedné rovině, ne po elipse.
- Měří se doba 10 celých kmitů (tam i zpět), stopky se spouštějí a zastavují při průchodu
  závaží nejnižší polohou. Perioda je $T = t_{10}/10$.

**Jednotky a očekávaný rozsah.** Délka v metrech (desetinná tečka v CSV), perioda
v sekundách na tři desetinná místa. Přibližně platí $T \approx 2\sqrt{L}$ (sekce 5.7);
periodu, která se od tohoto odhadu liší o více než 10 %, změřte znovu.

**Zdroje chyb.** Reakční doba při spuštění a zastavení stopek (řádově desetiny sekundy;
měření deseti kmitů ji na periodě zmenší desetkrát), chybně spočtené kmity (o jeden kmit
navíc nebo méně znamená chybu periody 10 %), délka měřená k okraji závaží místo
k těžišti, velká výchylka, pružný nebo kmitající závěs.

**Alternativní způsoby měření.** Videozáznam s počítáním snímků; aplikace telefonu
s akcelerometrem, pokud telefon slouží jako závaží.

**Zápis:** `data/measurement_pendulum_template.csv`, jeden řádek na délku:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření | — |
| `length_m` | délka kyvadla od závěsu k těžišti závaží | m |
| `period_s` | perioda $T = t_{10}/10$ | s |

Do souboru se zapisuje perioda, ne doba deseti kmitů: model pracuje s periodou a tvar
souboru je stejný jako u ukázkových dat.

### Zápis do Pythonu

Zkopírujte šablonu do adresáře `data\own\` pod názvem `measurement_runup.csv`
(kyvadlo: `measurement_pendulum.csv`) a doplňte hodnoty:

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_runup_template.csv data\own\measurement_runup.csv
Copy-Item data\measurement_pendulum_template.csv data\own\measurement_pendulum.csv
```

V `config.yaml` nastavte `data.source: board` a druh měření `data.measurement: runup`,
nebo `pendulum`; směr alternativy a body $x_0$ jsou v `regression.board.runup`, resp.
`regression.board.pendulum`. Fáze 7 použije soubor kyvadla vždy, nezávisle na
`data.source`. Dokud vlastní soubor neexistuje, použije se syntetická ukázka
s upozorněním. Výsledek pipeline porovnejte s výpočtem na cvičení. Adresář `data\own\`
je v `.gitignore`.

Kontrola zpracování: bez vlastních souborů vypíše fáze 2 s `data.source: board` pro
ukázku skoku přímku $\hat y = 173{,}8 + 12{,}08\,x$ a fáze 7 pro ukázku kyvadla směrnici
log–log přímky $b_1 = 0{,}5037$. Ukázková data jsou syntetická a jejich parametry
(úsek, směrnice, rozptyl) jsou zvolené; nepředpovídají výsledek vlastního měření.

## Data

**Diabetes** (`sklearn.datasets.load_diabetes(scaled=False)`, balík `scikit-learn`
1.9.1, data jsou jeho součástí): 442 pacientů s diabetem, u každého jedno měření věku
(`age`, roky), pohlaví (`sex`, kódy 1 a 2), indexu tělesné hmotnosti (`bmi`, kg/m²),
průměrného krevního tlaku (`bp`), šesti krevních testů (`s1` až `s6`) a ukazatele
progrese nemoci po roce (`target`). Cvičení používá hodnoty v původních jednotkách
(`scaled=False`). Popis dat neuvádí jednotky krevního tlaku a krevních testů, stupnici
ukazatele progrese ani to, které pohlaví má který kód; pohlaví se proto vykládá jen jako
dvě skupiny.

- **Citace** (v rozsahu, v jakém ji uvádí stránka zdroje dat): Efron, B., Hastie, T.,
  Johnstone, I., Tibshirani, R. (2004): Least Angle Regression. *Annals of Statistics*,
  s. 407–499. Zdroj dat podle popisu v balíku: stránka B. Boose na NCSU
  (`www4.stat.ncsu.edu/~boos/var.select/diabetes.html`).
- **Licence:** primární zdroj licenci neuvádí. Data se v tomto repozitáři nešíří,
  načítají se z nainstalovaného balíku `scikit-learn` a používají se s citací.

**Otázka a směr alternativy.** Výchozí otázka zní: *Souvisí progrese onemocnění po roce
s BMI na začátku sledování?* Otázka nepředjímá směr, proto $H_0\colon \beta_1 = 0$,
$H_1\colon \beta_1 \ne 0$ (`two-sided`). Body $x_0$ jsou BMI 25 kg/m² (hranice nadváhy)
a 45 kg/m², které leží mimo naměřený rozsah (extrapolace). Pacienti nejsou náhodným
výběrem z populace; závěr platí pro populaci, kterou tento soubor reprezentuje.
Vícenásobná regrese (fáze 5) přidává krevní tlak a pohlaví.

**Longley** (`statsmodels.datasets.longley`, balík `statsmodels` 0.15.0, data jsou jeho
součástí): 16 ročních hodnot (1947–1962) makroekonomických ukazatelů USA: celková
zaměstnanost (`TOTEMP`, vysvětlovaná proměnná), cenový deflátor HNP (`GNPDEFL`), hrubý
národní produkt (`GNP`), počet nezaměstnaných (`UNEMP`), velikost ozbrojených sil
(`ARMED`), počet obyvatel (`POP`) a rok (`YEAR`). Prediktory spolu silně souvisejí;
data slouží k ověřování přesnosti programů pro metodu nejmenších čtverců.

- **Citace:** Longley, J. W. (1967): An appraisal of least squares programs for the
  electronic computer from the point of view of the user. *Journal of the American
  Statistical Association*, 62(319), 819–841. doi:10.2307/2283673. Certifikované hodnoty
  regrese jsou v referenčních datech NIST Statistical Reference Datasets, *Longley*
  (<https://itl.nist.gov/div898/strd/lls/data/Longley.shtml>).
- **Licence:** podle balíku `statsmodels` jde o volné dílo (*public domain*).

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_runup_example.csv` | 15 syntetických skoků, délka rozběhu (m) a délka skoku (cm) | `data/make_example.py`, seed 20270119, rozběh 0, 2, 4, 6 a 8 m, na každé délce 3 skoky v losovaném pořadí, skok 170 cm + 13 cm/m · rozběh plus N(0; 14²), zaokrouhlení na 1 cm |
| `data/measurement_pendulum_example.csv` | 6 syntetických délek kyvadla 0,25 až 1,25 m po 0,2 m a perioda (s) | `data/make_example.py`, seed 20270119, perioda $2\pi\sqrt{L/9{,}81}$ plus N(0; 0,008²), zaokrouhlení na 0,001 s |
| `data/own/` | vlastní měření | není v repozitáři |

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `seed` | seed generátoru `numpy.random.default_rng` pro simulaci pokrytí |
| `paths` | vlastní a ukázkové soubory obou měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | zdroj dat jednoduché regrese (`source`: `public`, `board`), proměnné Diabetes (`x_variable`, `y_variable`) a druh měření (`measurement`: `runup`, `pendulum`) |
| `regression` | `alpha`, směr intervalů v bodech $x_0$ (`interval_alternative`) a pro veřejná data (`public`) i každé měření (`board`) směr alternativy testů a body $x_0$ |
| `multiple` | prediktory menšího modelu (`reduced`) a přidané prediktory většího modelu (`added`) |
| `collinearity` | prediktory modelu Longley, prediktor, jehož směrnici fáze 6 sleduje (`focus`), a hranice VIF |
| `power_law` | směrnice podle teorie (`slope0`), směr alternativy jejího testu a srovnávací hodnota $g$ |
| `coverage` | počet opakování simulace, hodnoty $x$ a počet opakování na každé z nich, skutečné $\beta_0$, $\beta_1$, $\sigma$ a bod $x_0$ |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 9; povolená odchylka simulace v násobcích Monte Carlo chyby |
| `plotting` | rozlišení a velikost grafů |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig     (vlastnost hypothesis: public, nebo board.runup / board.pendulum)
├── seed: int
├── paths: PathsConfig
├── data: DataConfig
├── regression: RegressionConfig
│   ├── public: RegressionHypothesis
│   └── board: BoardHypotheses
│       ├── runup: RegressionHypothesis
│       └── pendulum: RegressionHypothesis
├── multiple: MultipleConfig
├── collinearity: CollinearityConfig
├── power_law: PowerLawConfig
├── coverage: CoverageConfig
├── diagnostics: DiagnosticsConfig
└── plotting: PlottingConfig
```

K hodnotám se přistupuje přes atributy (`cfg.regression.alpha`), ne přes slovníkové
klíče (`cfg["regression"]["alpha"]`): editor odhalí překlep v názvu atributu ihned,
chybějící klíč slovníku by se projevil až za běhu. Neznámý nebo chybějící klíč, hodnota
nesprávného typu a nepřípustná hodnota ukončí pipeline hláškou `[CHYBA KONFIGURACE] …` se
jménem klíče.

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte svůj soubor `spst_lib\describe.py` ze cvičení 2 přes stub
   `spst_lib\describe.py` (cvičení volá `mean` a `var`).
2. **Soubor `spst_lib\tables.py` nepřepisujte.** Otevřete svůj `tables.py` ze cvičení 5,
   zkopírujte z něj jen celé funkce `critical_value` a `p_value` a nahraďte jimi stejně
   pojmenované stuby v `spst_lib\tables.py` tohoto cvičení. Ostatní funkce
   (`distribution`, `quantile`) jsou předvyplněné. Funkce ze cvičení 4 nestačí, protože
   neznají rozdělení F.
3. Spusťte `python -m pytest -v -k "Describe or Tables"`: testy převzatých funkcí mají
   skončit `XPASS`.

Bez zkopírovaných modulů pipeline proběhne až do konce, ale fáze, které převzaté funkce
volají, se přeskočí; fáze 9 vypíše převzaté funkce jako „není hotová“.

### Blok 1: regresní přímka v `spst_lib/regression.py`

**Úkol 1 – funkce `linregress`.** Součty $S_{xx}$, $S_{yy}$, $S_{xy}$, koeficienty $b_0$,
$b_1$, $r$, $s$ a směrodatné chyby podle sekcí 5.1 a 5.2. Průměry počítejte funkcí
`describe.mean`, $S_{xx}$ a $S_{yy}$ z `describe.var` ($S_{xx} = (n-1)\,s_x^2$),
p-hodnoty obou testů funkcí `tables.p_value` s rozdělením `"t"`. Vraťte
`LinregressResult` s poli v pořadí z docstringu.

Po doplnění úkolu 1 vypíše fáze 2 přímku, testy koeficientů a $R^2$, fáze 4 diagnostiku
reziduí a fáze 7 log–log přímku kyvadla a odhad $g$.

### Blok 2: intervaly v daném bodě

**Úkol 2 – funkce `mean_interval`.** Interval spolehlivosti pro střední hodnotu podle
sekce 5.3; kvantil funkcí `tables.quantile("t", q, fit.df)`, odhad $\hat y_0$ metodou
`fit.predict(x0)`. Jednostranné intervaly mají jednu mez `math.inf` nebo `-math.inf`.

**Úkol 3 – funkce `prediction_interval`.** Predikční interval podle sekce 5.3, se stejnou
konvencí jako `mean_interval`.

Po doplnění bloku 2 vypíše fáze 3 intervaly v bodech $x_0$ a uloží graf pásu
`graphs/band_<zdroj>.png`; fáze 8 spustí simulaci pokrytí.

### Blok 3: `src/multiple.py`

**Úkol 4 – funkce `partial_f_test`.** F-test vnořených modelů podle sekce 5.5 ze
součtů čtverců a stupňů volnosti, které dodá předvyplněný kód ze `statsmodels`;
p-hodnota funkcí `tables.p_value("f", F, "greater", (q, df_f))`. Fáze 5 vypíše oba modely,
tabulku koeficientů, výklad umělé proměnné a F-test.

### Blok 4: `src/collinearity.py`

**Úkol 5 – funkce `vif`.** Inflační faktor rozptylu podle sekce 5.6 z pomocných regresí
každého sloupce na ostatních sloupcích s absolutním členem (`numpy.linalg.lstsq`). Fáze 6
vypíše VIF všech prediktorů modelu Longley a označí hodnoty nad hranicí.

### Blok 5: `src/power_law.py`

**Úkol 6 – funkce `slope_test`.** t-test hypotézy $H_0\colon \beta_1 = \beta_{1,0}$
podle sekcí 5.2 a 5.7. Fáze 7 jím testuje, zda je exponent log–log přímky kyvadla 0,5.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.source: board` | ukázka skoku ($n = 15$, `greater`): $b_1 = 12{,}08$ cm/m, $\mathrm{SE} = 1{,}310$, $t = 9{,}224$, kritický obor $t \ge 1{,}771$, $R^2 = 0{,}8675$; v bodě 5 m interval pro střední hodnotu $(225{,}7;\ 242{,}7)$ a predikční interval $(202{,}1;\ 266{,}4)$; bod 12 m je extrapolace |
| `data.source: board`, `data.measurement: pendulum` | přímka $T$ proti $L$ pro ukázku kyvadla: $R^2 = 0{,}9857$, ale v bodě 2 m dává predikční interval $(2{,}907;\ 3{,}540)$ s, který neobsahuje teoretickou periodu 2,837 s; porovnejte s log–log přímkou ve fázi 7 |
| `data.x_variable: bp`, `regression.public.x0: [80.0, 140.0]` | krevní tlak místo BMI: $R^2 = 0{,}1949$ místo $0{,}3439$; predikční interval v bodě 80 má zápornou dolní mez $-20{,}34$, protože model nezná omezení hodnot $y$ |
| `regression.interval_alternative: greater` | jednostranné intervaly: v bodě 25 kg/m² dolní mez $132{,}9$ (pro střední hodnotu) a $34{,}88$ (predikční) |
| `multiple.added: [bp]` | jediný přidaný prediktor: $F = 37{,}85$, df = (1; 439), $F = t^2$ koeficientu `bp` ($t = 6{,}152$), stejná p-hodnota |
| `multiple.added: [sex]` | samotné pohlaví: $F = 0{,}05035$, $p = 0{,}8226$, $H_0$ nezamítáme |
| `collinearity.predictors: [GNP, UNEMP, ARMED]` | bez silně souvisejících prediktorů: VIF 3,141; 2,597; 2,059 a směrnice `GNP` $0{,}04079$ ($\mathrm{SE} = 0{,}002207$) blízká jednoduché regresi |
| `coverage.x0: 12.0` | bod mimo hodnoty $x$ simulace: pokrytí $0{,}9480$ a $0{,}9485$ zůstává blízko 0,95, protože simulovaná data jsou přesně lineární |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–5 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `working_hotelling`.** Simultánní pás spolehlivosti podle Workinga
a Hotellinga, který se zadanou spolehlivostí pokrývá celou přímku $\beta_0 + \beta_1 x$
najednou:

$$\hat y_0 \pm W s\sqrt{\frac{1}{n} + \frac{(x_0 - \bar x)^2}{S_{xx}}}, \qquad W = \sqrt{2 F_{1-\alpha}(2;\ n-2)}.$$

Kontrola: ukázka skoku, bod 5 m, spolehlivost 0,95: $(223{,}4;\ 245{,}1)$ místo bodového
intervalu $(225{,}7;\ 242{,}7)$.

**Úkol R2 – funkce `cooks_distance`.** Cookova vzdálenost

$$D_i = \frac{e_i^2}{2 s^2}\cdot\frac{h_i}{(1 - h_i)^2}, \qquad h_i = \frac{1}{n} + \frac{(x_i - \bar x)^2}{S_{xx}},$$

měří, jak se změní přímka po vynechání $i$-tého bodu; $h_i$ je páka bodu. Kontrola:
v ukázce skoku má největší vzdálenost skok 4 (rozběh 8 m, 300 cm), $D = 0{,}6618$.

**Úkol R3 – funkce `breusch_pagan`.** Breuschův–Paganův test ze sekce 5.4 vlastním
výpočtem: $\mathrm{LM} = n R^2$ pomocné regrese $e_i^2$ na $x_i$ funkcí `linregress`,
p-hodnota z rozdělení $\chi^2(1)$. Kontrola: pro data Diabetes stejné hodnoty jako ve
fázi 4.

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, přepnutí zdroje a měření, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablony a ukázková data obou měření, náhrada vlastních dat ukázkou, data Diabetes a Longley |
| `TestCore` | kontroly vstupů a přepravky v `spst_lib/core.py` |
| `TestDescribe`, `TestTables` | moduly ze cvičení 2, 4 a 5 (předpoklad) |
| `TestRegression` | přímka a testy koeficientů, intervaly v bodě $x_0$ (úkoly 1–3) |
| `TestAnalysis` | postup regrese, kritický obor, intervaly v bodech $x_0$, diagnostika reziduí |
| `TestMultiple` | F-test vnořených modelů (úkol 4), modely `statsmodels` |
| `TestCollinearity` | VIF (úkol 5), modely Longley |
| `TestPowerLaw` | test směrnice (úkol 6), odhad $g$ |
| `TestCoverage` | simulace pokrytí intervalů |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 9): tolerance, stavy shoda, rozdíl, chyba a „není hotová“ |
| `TestPipeline` | vstupní skript: oba zdroje a obě měření, hodnoty z konfigurace, přeskočení přesně závislých fází při nedokončené funkci, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`).
`FAILED` znamená chybný výsledek. `ERROR` znamená, že se test nespustil, protože se
nenačetl modul (např. syntaktická chyba v souboru knihovny; `python cviceni_10.py` ji
vypíše jako `[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hodnotami
v `test_data/reference_cv10.npz`, které pocházejí ze `scipy.stats.linregress`,
ze `statsmodels` (model `OLS`, `get_prediction`, `variance_inflation_factor`,
`compare_f_test`); jednostranná mez intervalu je mez oboustranného intervalu
`get_prediction` se spolehlivostí $1 - 2\alpha$. Relativní tolerance je $10^{-10}$.
Simulace se posuzuje v násobcích Monte Carlo chyby. Spusťte také `python cviceni_10.py`
a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani `[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (4 platné číslice, kritické hodnoty na 3 desetinná
místa). Jednoduchá regrese progrese (`target`) na BMI, data Diabetes ($n = 442$,
naměřené BMI 18,0 až 42,2 kg/m²):

| Veličina | Hodnota |
|---|---|
| přímka | $\hat y = -117{,}8 + 10{,}23\,x$ |
| směrnice | $b_1 = 10{,}23$, $\mathrm{SE} = 0{,}6738$, $t = 15{,}19$, df = 440, $p = 3{,}466 \cdot 10^{-42}$ |
| úsek | $b_0 = -117{,}8$, $\mathrm{SE} = 18{,}02$, $t = -6{,}536$, $p = 1{,}752 \cdot 10^{-10}$ |
| kritický obor | $\lvert t \rvert \ge 1{,}965$ |
| $R^2$, $r$, $s$ | $R^2 = 0{,}3439$, $r = 0{,}5865$, $s = 62{,}52$ |
| $x_0 = 25$ kg/m² | $\hat y_0 = 138{,}1$; interval pro střední hodnotu $(131{,}9;\ 144{,}2)$; predikční interval $(15{,}04;\ 261{,}1)$ |
| $x_0 = 45$ kg/m² (extrapolace) | $\hat y_0 = 342{,}7$; interval pro střední hodnotu $(317{,}4;\ 368{,}1)$; predikční interval $(217{,}3;\ 468{,}2)$ |
| rezidua | $\lvert e_i \rvert > 2s$: 12 z 442; Shapirův–Wilkův test $p = 0{,}005421$; Breuschův–Paganův test $\mathrm{LM} = 11{,}12$, $p = 0{,}0008534$ |

Směrnice je kladná a $H_0\colon \beta_1 = 0$ zamítáme; BMI však popisuje jen asi třetinu
variability progrese a predikční interval je široký. Normalitu i homoskedasticitu reziduí
testy zamítají; při $n = 442$ jsou testy koeficientů přibližně platné, predikční interval
je ale nutné brát jako aproximaci.

Vícenásobná regrese `target ~ bmi + bp + C(sex)`: $R^2$ vzroste z 0,3439 (upravené
0,3424) na 0,3998 (upravené 0,3957); F-test přidaných prediktorů `bp` a `sex`:
$F = 20{,}39$, df = (2; 438), $p = 3{,}421 \cdot 10^{-9}$.

| Koeficient | Odhad | SE | $t$ | $p$ |
|---|---|---|---|---|
| `Intercept` | −207,0 | 22,28 | −9,290 | $7{,}290 \cdot 10^{-19}$ |
| `C(sex)[T.2.0]` | −9,807 | 5,886 | −1,666 | 0,09641 |
| `bmi` | 8,510 | 0,7033 | 12,10 | $2{,}818 \cdot 10^{-29}$ |
| `bp` | 1,471 | 0,2306 | 6,381 | $4{,}478 \cdot 10^{-10}$ |

Průměrná progrese je 149,0 u kódu 1 a 155,7 u kódu 2 (rozdíl 6,645), při stejném BMI
a krevním tlaku je ale odhad rozdílu kódu 2 proti kódu 1 záporný ($-9{,}807$) a jeho
test $H_0$ nezamítá.

Kolinearita, data Longley ($n = 16$, `TOTEMP` na šesti prediktorech): nejsilnější párová
korelace je mezi `GNP` a `YEAR` ($r = 0{,}9953$). Směrnice `GNP` je v jednoduché regresi
$0{,}03475$ ($\mathrm{SE} = 0{,}001706$, $p = 8{,}363 \cdot 10^{-12}$), ve vícenásobné
regresi $-0{,}03582$ ($\mathrm{SE} = 0{,}03349$, $p = 0{,}3127$), přestože vícenásobný
model má $R^2 = 0{,}9955$. VIF: `GNPDEFL` 135,5; `GNP` 1789; `UNEMP` 33,62; `ARMED` 3,589;
`POP` 399,2; `YEAR` 759,0.

Kyvadlo, ukázková data ($n = 6$): $\ln T = 0{,}6983 + 0{,}5037 \ln L$,
$\mathrm{SE}(b_1) = 0{,}002067$, $R^2 > 0{,}9999$; test $H_0\colon \beta_1 = 0{,}5$:
$t = 1{,}768$, df = 4, $p = 0{,}1518$, $H_0$ nezamítáme. Odhad $g$ je 9,768 m/s²
z volné přímky a 9,798 m/s² z přímky se směrnicí 0,5.

Simulace pokrytí (model $y = 200 + 12x + N(0;\ 15^2)$, $x$ = 0, 2, 4, 6 a 8, každé
třikrát, $x_0 = 5$, 2000 opakování, seed 20270119): interval pro střední hodnotu obsahuje
$\beta_0 + \beta_1 x_0$ v podílu 0,9405 a predikční interval nové pozorování v podílu
0,9445 (Monte Carlo chyba 0,004873, odchylka od 0,95 tedy 1,9 a 1,1 násobku);
interval pro střední hodnotu obsahuje nové pozorování jen v podílu 0,4120.

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 10: Lineární regrese](../../examples/ex10_linear_regression.md) (regresní přímka
ze součtů, test směrnice, interval spolehlivosti a predikční interval, log–log přímka
kyvadla, výklad výstupu softwaru s umělou proměnnou, VIF, diagnostika reziduí,
extrapolace).

## Zdroje

- Efron, B., Hastie, T., Johnstone, I., Tibshirani, R. (2004): Least Angle Regression.
  *Annals of Statistics*, s. 407–499 (data Diabetes; citace podle stránky zdroje dat).
- Longley, J. W. (1967): An appraisal of least squares programs for the electronic
  computer from the point of view of the user. *Journal of the American Statistical
  Association*, 62(319), 819–841. doi:10.2307/2283673 (data Longley).
- NIST Statistical Reference Datasets: *Longley* (certifikované hodnoty regrese),
  <https://itl.nist.gov/div898/strd/lls/data/Longley.shtml>.
- Metodika měření: materiály předmětu SPST.
