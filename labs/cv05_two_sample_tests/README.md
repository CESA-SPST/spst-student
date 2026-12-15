# Cvičení 5: Dva výběry, parametrické testy

Cvičení navazuje na jednovýběrové testy ze cvičení 4 a porovnává dva výběry. Rozlišuje
nezávislé (nepárové) a párové uspořádání dat. Pro dva nezávislé výběry se počítá
Studentův t-test se shodnými rozptyly, Welchův t-test bez tohoto předpokladu, F-test
shody rozptylů a permutační test; pro párová data párový t-test. Výsledek testu se
doplňuje intervalem spolehlivosti pro rozdíl a Cohenovým d. Simulace ukazuje, kdy
Studentův test nedrží hladinu. Data jsou veřejná data Palmer Penguins (hmotnost samců
a samic) a vlastní párové měření (skok z místa se švihem paží a bez něj). Do knihovny
`spst-lib` přibývá modul `twosample` a modul `tables` umí nově rozdělení F.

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

1. **Párové a nepárové uspořádání.** Podle způsobu sběru dat rozhodnout, zda jde o dva
   nezávislé výběry, nebo o párová pozorování, a zvolit podle toho test.
2. **Studentův a Welchův t-test.** Implementovat oba dvouvýběrové t-testy včetně
   Welchových–Satterthwaiteových stupňů volnosti a doplnit výsledek intervalem
   spolehlivosti pro rozdíl středních hodnot.
3. **Shoda rozptylů.** Spočítat F-test s kritickými hodnotami rozdělení F, porovnat ho
   s Leveneovým testem a vysvětlit, proč se volba mezi Studentovým a Welchovým testem
   nemá řídit předběžným testem rozptylů.
4. **Párový t-test.** Spočítat párový t-test jako jednovýběrový t-test rozdílů a ukázat,
   o kolik méně citlivá je chybná analýza párových dat jako dvou nezávislých výběrů.
5. **Míra účinku a permutační test.** Doplnit test Cohenovým d a ověřit závěr
   permutačním testem, který nepředpokládá normalitu.
6. **Skutečná hladina testu.** Simulací ověřit, kdy Studentův test při nestejných
   rozptylech zamítá platnou $H_0$ častěji než s pravděpodobností $\alpha$.

## Struktura cvičení

```
cv05_two_sample_tests/
├── cviceni_05.py              vstupní skript = jízdní řád (fáze 1–8 a main)
├── config.yaml                veškeré nastavení (data, α, seed, prahy, …)
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── analysis.py            postup testů: statistika, obor, interval, účinek, předpoklady
│   ├── level_simulation.py    skutečná hladina Studentova a Welchova testu (úkol)
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr a rozptyl (ze cvičení 2)
│   ├── intervals.py           interval spolehlivosti pro střední hodnotu (ze cvičení 3)
│   ├── tables.py              kritické hodnoty a p-hodnota (ze cvičení 4, nově rozdělení F)
│   ├── onesample.py           jednovýběrový t-test (ze cvičení 4)
│   └── twosample.py           dvouvýběrové a párové testy (nový modul, úkoly)
├── dataio/                    data, konfigurace, grafy (předvyplněné)
│   ├── __init__.py
│   ├── config_manager.py      dataclassy, load_config, validate_config
│   ├── loader.py              data Palmer Penguins a párová měření
│   └── plotting.py            grafy skupin, párů, kritického oboru a permutací
├── utils/                     orchestrace pipeline (předvyplněné)
│   ├── __init__.py
│   ├── containers.py          přepravky výsledků mezi fázemi
│   ├── library_check.py       kontrola funkcí spst_lib (fáze 8)
│   └── reporting.py           bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── measurement_jump_template.csv    skok se švihem a bez něj: šablona
│   ├── measurement_jump_example.csv     skok se švihem a bez něj: syntetická ukázka
│   ├── measurement_pulse_template.csv   tep vsedě a po dřepech: šablona
│   ├── measurement_pulse_example.csv    tep vsedě a po dřepech: syntetická ukázka
│   ├── make_example.py                  skript, který ukázky vyrobil
│   └── own/                             vlastní měření (není v repozitáři)
├── graphs/                    grafy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_05.py
└── test_data/
    └── reference_cv05.npz     referenční hodnoty pro testy a fázi 8
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py` | `mean`, `var` | zkopírovat ze cvičení 2 |
| `spst_lib/intervals.py` | `mean_ci` | zkopírovat ze cvičení 3 |
| `spst_lib/onesample.py` | `ttest_1samp` | zkopírovat ze cvičení 4 |
| `spst_lib/tables.py` | `critical_value`, `p_value`; předvyplněné `distribution`, `quantile`, `critical_table`, `format_critical_table` (nově s rozdělením F) | vložit dvě funkce ze cvičení 4 (*Předpoklad*) |
| `spst_lib/twosample.py` | `ttest_ind`, `ttest_rel`, `f_test`, `cohen_d`, `permutation_test`; předvyplněná `require_f_distribution` | ano (bloky 1–3) |
| `src/level_simulation.py` | `simulate_pvalues` | ano (blok 4) |
| `src/extensions.py` | `hedges_g`, `var_ratio_ci`, `paired_permutation_test` | nepovinné (rozšiřující úkoly) |
| `src/analysis.py`, `spst_lib/core.py` | postup testů, přepravky výsledků | ne |
| `dataio/`, `utils/`, `cviceni_05.py`, testy | načtení dat, konfigurace, grafy, hlášky, kontrola knihovny | ne |

Soubory `__init__.py` neupravujte. Neupravujte ani balíky `dataio/` a `utils/`, vstupní
skript `cviceni_05.py` a testy.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_05.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_05.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_05.py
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
šablonami a knihovnou spst-lib*. Toto cvičení volá čtyři moduly z předchozích cvičení
a přidává jeden nový:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `describe.py` | cvičení 2 | `mean(x)`<br>`var(x, ddof=1)` |
| `intervals.py` | cvičení 3 | `mean_ci(x, confidence_level, alternative)` |
| `onesample.py` | cvičení 4 | `ttest_1samp(x, popmean, alternative)` |
| `tables.py` | cvičení 4, předvyplněná část rozšířená o rozdělení F | `critical_value(dist, alpha, alternative, df)`<br>`p_value(dist, statistic, alternative, df)` |
| `twosample.py` | nový | `ttest_ind(x, y, equal_var, alternative)`<br>`ttest_rel(x, y, alternative)`<br>`f_test(x, y, alternative)`<br>`cohen_d(x, y, paired)`<br>`permutation_test(x, y, rng, n_resamples, alternative)` |

Moduly z předchozích cvičení jsou v šabloně jako stuby stejného tvaru; zkopírujte do nich
své funkce (*Pokyny k vypracování*, *Předpoklad*). Modul `tables.py` má ve cvičení 5
jinou předvyplněnou část: rozdělení `"f"` (Fisherovo–Snedecorovo rozdělení F) má dva
parametry, proto se jeho stupně volnosti zadávají jako dvojice `df = (df1, df2)`.
Vaše funkce `critical_value` a `p_value` ze cvičení 4 předávají `df` beze změny funkcím
`quantile` a `distribution`, a proto s rozdělením F fungují bez úprav, pokud leží
v souboru `tables.py` tohoto cvičení.

Funkce `twosample` mají jména a parametry jako `scipy.stats` (`ttest_ind`, `ttest_rel`,
`permutation_test`). t-testy vracejí `HypothesisResult` (`statistic`, `df`, `pvalue`),
F-test `FTestResult` (`statistic`, `df1`, `df2`, `pvalue`; vlastnost `df` je dvojice)
a permutační test `PermutationResult` (`statistic`, `pvalue`, `null_distribution`);
všechny přepravky jsou v `spst_lib/core.py`.

Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scipy` není. Fáze 8
(*Kontrola knihovny*) spustí každou funkci knihovny na pevných vstupech uložených
v `test_data/reference_cv05.npz` a porovná výsledek s hotovou funkcí `scipy.stats`, kde
ji `scipy` má (`mean`, `var`, `mean_ci`, `ttest_1samp`, `ttest_ind`, `ttest_rel`,
`cohen_d` přepočtem z t-statistiky, `permutation_test` se stejným seedem), jinak
s uloženými čísly (`critical_value`, `p_value`, `f_test`). U každé funkce vypíše shodu,
rozdíl nad tolerancí, nebo „není hotová“ s textem úkolu, který chybí. Ve `spst_lib` se
ze `scipy.stats` používají jen distribuční funkce a kvantily rozdělení (`cdf`, `sf`,
`ppf`), nikoli hotové testy.

## Teoretický základ

### 5.1 Párové a nepárové uspořádání

Dvouvýběrový test porovnává dva výběry. Rozhodující je, jak data vznikla:

- **Nepárové uspořádání (nezávislé výběry):** skupiny jsou na sobě zcela nezávislé,
  každá jednotka patří jen do jedné skupiny. Příklady: střední hodnota systolického tlaku
  u kuřáků a nekuřáků; u skupiny, která bere placebo, a skupiny, která bere
  β-blokátory; hmotnost samců a samic tučňáka v tomto cvičení.
- **Párové uspořádání (závislá pozorování):** mezi hodnotami obou skupin existuje vazba
  daná plánem sběru dat, např. tentýž člověk před operací a po ní. Příklady: systolický
  tlak kuřáků před ukončením kouření a po něm; hladina oxytocinu v krvi matek a jejich
  dětí; skok téže osoby se švihem paží a bez něj v tomto cvičení. Párový test pracuje
  s rozdíly v párech, ne s původními hodnotami.

Vazba vyplývá z plánu sběru dat, ne z čísel. Párová data analyzovaná jako dva nezávislé
výběry porušují předpoklad nezávislosti a test ztrácí citlivost, protože rozdíly mezi
jednotkami (jeden skáče daleko, jiný blízko) zůstanou v rozptylu (fáze 6).

Dvouvýběrové testy tohoto cvičení a jejich neparametrické protějšky:

| Otázka | Parametrický test | Test bez předpokladu normality |
|---|---|---|
| rozdíl středních hodnot dvou nezávislých výběrů, shodné rozptyly | Studentův t-test (sekce 5.2) | Mannův–Whitneyův test (cvičení 7) |
| rozdíl středních hodnot dvou nezávislých výběrů, rozptyly se mohou lišit | Welchův t-test (sekce 5.3) | |
| střední hodnota rozdílů párových pozorování | párový t-test (sekce 5.4) | Wilcoxonův test (cvičení 7) |
| shoda rozptylů dvou nezávislých výběrů | F-test (sekce 5.5) | Leveneův test (sekce 5.5; na nenormalitu méně citlivý) |
| shoda rozdělení dvou nezávislých výběrů | | permutační test (sekce 5.7) |

Hypotézy a směr alternativy se stanoví před výpočtem stejně jako ve cvičení 4. Rozdíl se
v celém cvičení počítá jako první výběr minus druhý ($x - y$); alternativa `greater`
znamená $\mu_1 > \mu_2$.

### 5.2 Studentův t-test (shodné rozptyly)

Dva nezávislé výběry $x_1, \dots, x_{n_1}$ a $y_1, \dots, y_{n_2}$ s průměry $\bar x$,
$\bar y$ a výběrovými rozptyly $s_1^2$, $s_2^2$ (dělitel $n - 1$). Hypotéza
$H_0\colon \mu_1 = \mu_2$. Při shodných rozptylech se společný rozptyl odhadne sdruženým
rozptylem

$$s_p^2 = \frac{(n_1 - 1)\, s_1^2 + (n_2 - 1)\, s_2^2}{n_1 + n_2 - 2},$$

$$t = \frac{\bar x - \bar y}{s_p \sqrt{1/n_1 + 1/n_2}}, \qquad \mathrm{df} = n_1 + n_2 - 2.$$

**Předpoklady:** nezávislá pozorování v každém výběru i mezi výběry, normální rozdělení
v obou skupinách, shodné rozptyly $\sigma_1^2 = \sigma_2^2$. Normalitu lze posoudit
graficky a Shapirovým–Wilkovým testem v každé skupině zvlášť (pipeline vypisuje jeho
p-hodnoty); nezamítnutí normality normalitu nedokazuje. Pro větší $n_1$, $n_2$ je test
přibližně platný i bez normality (centrální limitní věta). Na porušení shody rozptylů je
Studentův test citlivý, pokud se rozsahy výběrů liší (sekce 5.8).

#### Odvození: Studentův t-test

Předpoklady: výběry $X_1, \dots, X_{n_1}$ z $N(\mu_1;\ \sigma_1^2)$
a $Y_1, \dots, Y_{n_2}$ z $N(\mu_2;\ \sigma_2^2)$ jsou nezávislé navzájem i uvnitř
sebe; pro Studentův test navíc $\sigma_1^2 = \sigma_2^2 = \sigma^2$. $S_1^2$, $S_2^2$
a $S_p^2$ jsou výběrové a sdružený rozptyl jako náhodné veličiny (hodnoty $s_1^2$,
$s_2^2$, $s_p^2$). Bez důkazu se přebírá:

- vlastnosti z odvození intervalu s rozdělením $t$ (cvičení 3, sekce 5.3):
  $\bar X \sim N(\mu_1;\ \sigma_1^2/n_1)$, veličina $(n_1 - 1)S_1^2/\sigma_1^2$ má
  rozdělení $\chi^2(n_1 - 1)$ a je nezávislá na $\bar X$ (totéž pro druhý výběr),
  a definice rozdělení $t$;
- rozdíl (stejně jako součet) nezávislých normálních veličin má normální rozdělení;
- rozptyl součtu i rozdílu nezávislých veličin je součet jejich rozptylů;
- rozdělení $\chi^2(k)$ má střední hodnotu $k$ a rozptyl $2k$;
- součet nezávislých veličin s rozděleními $\chi^2$ má rozdělení $\chi^2$ se součtem
  stupňů volnosti.

**Krok 1.** Rozdíl průměrů je normální (rozdíl nezávislých normálních veličin) a jeho
rozptyl je součet rozptylů, protože výběry jsou nezávislé; znaménko minus se v rozptylu
neprojeví, $\mathrm{D}(-\bar Y) = \mathrm{D}(\bar Y)$:

$$\mathrm{E}(\bar X - \bar Y) = \mu_1 - \mu_2, \qquad \mathrm{D}(\bar X - \bar Y) = \frac{\sigma_1^2}{n_1} + \frac{\sigma_2^2}{n_2}.$$

**Krok 2.** Při shodných rozptylech je $\mathrm{D}(\bar X - \bar Y) =
\sigma^2 (1/n_1 + 1/n_2)$ a standardizovaný rozdíl má normované normální rozdělení:

$$Z = \frac{(\bar X - \bar Y) - (\mu_1 - \mu_2)}{\sigma \sqrt{1/n_1 + 1/n_2}} \sim N(0;\ 1).$$

**Krok 3.** Oba výběrové rozptyly odhadují totéž $\sigma^2$. Sdružený rozptyl je jejich
průměr vážený stupni volnosti $n_1 - 1$ a $n_2 - 1$ (větší výběr má větší váhu)
a stupně volnosti se sčítají:

$$\frac{(n_1 + n_2 - 2)\, S_p^2}{\sigma^2} = \frac{(n_1 - 1)\, S_1^2}{\sigma^2} + \frac{(n_2 - 1)\, S_2^2}{\sigma^2} \sim \chi^2(n_1 + n_2 - 2).$$

Každý výběr odhaduje svůj průměr a přichází o jeden stupeň volnosti (cvičení 1,
sekce 5.3); $S_p^2$ je nestranný odhad $\sigma^2$.

**Krok 4.** Veličiny $Z$ a $S_p^2$ jsou nezávislé (průměry jsou nezávislé na výběrových
rozptylech). Podle definice rozdělení $t$ se $\sigma$ zkrátí:

$$T = \frac{Z}{\sqrt{\dfrac{(n_1 + n_2 - 2)\, S_p^2/\sigma^2}{n_1 + n_2 - 2}}} = \frac{(\bar X - \bar Y) - (\mu_1 - \mu_2)}{S_p \sqrt{1/n_1 + 1/n_2}} \sim t(n_1 + n_2 - 2).$$

Při platné nulové hypotéze $\mu_1 - \mu_2 = 0$ je to statistika $t$ ze začátku sekce;
inverzí jako ve cvičení 3 vznikne interval pro $\mu_1 - \mu_2$ v sekci 5.3. Test počítá
funkce `twosample.ttest_ind` s `equal_var=True` (úkol 1). Párový t-test se zvlášť
neodvozuje: je to jednovýběrový t-test rozdílů $d_i$ (sekce 5.4), jehož statistika má
rozdělení $t(n - 1)$ ze stejného důvodu jako v odvození ve cvičení 3, sekce 5.3.

### 5.3 Welchův t-test a interval spolehlivosti pro rozdíl

Welchův test předpoklad shodných rozptylů nemá. Každý rozptyl se odhaduje zvlášť:

$$
t = \frac{\bar x - \bar y}{\sqrt{s_1^2/n_1 + s_2^2/n_2}}, \qquad
\mathrm{df} = \frac{\left(s_1^2/n_1 + s_2^2/n_2\right)^2}
{\dfrac{(s_1^2/n_1)^2}{n_1 - 1} + \dfrac{(s_2^2/n_2)^2}{n_2 - 1}}.
$$

Statistika má při $H_0$ přibližně rozdělení $t(\mathrm{df})$ s Welchovými–Satterthwaiteovými
stupni volnosti, které nejsou celé číslo a leží mezi $\min(n_1, n_2) - 1$ a
$n_1 + n_2 - 2$. Kvantil a p-hodnota se počítají pro neceločíselné df (ve statistických
tabulkách se df zaokrouhlí dolů, což je opatrnější volba). Jde o aproximaci; jak dobrou,
ukazuje simulace v sekci 5.8. **Předpoklady:** nezávislost a normalita v obou
skupinách (pro větší $n$ přibližně), rozptyly se mohou lišit.

**Interval spolehlivosti pro $\mu_1 - \mu_2$** se spolehlivostí $1 - \alpha$:

$$(\bar x - \bar y) \pm q_{1-\alpha/2}(\mathrm{df}) \cdot \mathrm{SE},$$

kde $\mathrm{SE} = s_p \sqrt{1/n_1 + 1/n_2}$ (Student), nebo
$\mathrm{SE} = \sqrt{s_1^2/n_1 + s_2^2/n_2}$ (Welch); jednostranně s kvantilem
$q_{1-\alpha}$ jako ve cvičení 4. Interval obsahuje 0 právě tehdy, když test na hladině
$\alpha$ se stejným směrem $H_0$ nezamítá. Pipeline interval počítá z výsledku testu
(`src/analysis.py`, funkce `mean_diff_ci`).

#### Odvození: Welchův t-test

Předpoklady jako v odvození Studentova testu (sekce 5.2), bez shody rozptylů.

**Krok 1.** V kroku 1 sekce 5.2 se každý rozptyl nahradí vlastním odhadem, protože
společné $\sigma^2$ neexistuje:

$$\mathrm{SE}^2 = \frac{S_1^2}{n_1} + \frac{S_2^2}{n_2}, \qquad T_W = \frac{(\bar X - \bar Y) - (\mu_1 - \mu_2)}{\mathrm{SE}}.$$

**Krok 2.** Člen $S_j^2/n_j$ je násobek veličiny s rozdělením $\chi^2(n_j - 1)$
s koeficientem $\sigma_j^2/[n_j (n_j - 1)]$, který se pro oba výběry obecně liší:

$$\frac{S_j^2}{n_j} = \frac{\sigma_j^2}{n_j (n_j - 1)} \cdot \frac{(n_j - 1)\, S_j^2}{\sigma_j^2}, \qquad j = 1, 2.$$

Součet $\mathrm{SE}^2$ proto není násobkem jediné veličiny s rozdělením $\chi^2$
a $T_W$ nemá přesně rozdělení $t$ (Behrensův–Fisherův problém).

**Krok 3.** Satterthwaiteova aproximace nahradí $\mathrm{SE}^2$ veličinou
$c\,\chi^2(\nu)/\nu$ (tvar odhadu rozptylu s $\nu$ stupni volnosti) se stejnou
střední hodnotou a stejným rozptylem. Z rozptylu $2k$ rozdělení $\chi^2(k)$ plyne
$\mathrm{D}(S_j^2) = 2\sigma_j^4/(n_j - 1)$ a s označením $a_j = \sigma_j^2/n_j$:

$$\mathrm{E}(\mathrm{SE}^2) = a_1 + a_2 = c, \qquad \mathrm{D}(\mathrm{SE}^2) = \frac{2 a_1^2}{n_1 - 1} + \frac{2 a_2^2}{n_2 - 1} = \frac{2 c^2}{\nu}.$$

**Krok 4.** Ze dvou rovnic kroku 3 vyjdou stupně volnosti; neznámé $\sigma_j^2$ se
nahradí odhady $s_j^2$ a vznikne vzorec ze začátku sekce:

$$\nu = \frac{(a_1 + a_2)^2}{\dfrac{a_1^2}{n_1 - 1} + \dfrac{a_2^2}{n_2 - 1}}, \qquad a_j = \frac{\sigma_j^2}{n_j} \approx \frac{s_j^2}{n_j}.$$

Výsledek je aproximace ve dvou krocích (náhrada rozdělením $\chi^2$ a dosazení odhadů),
proto má $T_W$ jen přibližně rozdělení $t(\mathrm{df})$; jak dobře aproximace drží
hladinu, ukazuje simulace v sekci 5.8. Intuice: když jeden člen $s_j^2/n_j$ převládá,
nejistotu $\mathrm{SE}$ určuje hlavně jeden výběr a df se blíží jeho $n_j - 1$.
K dolní mezi $\min(n_1, n_2) - 1$ se df blíží, když převládá člen menšího výběru, ale
nenabývají ji. Největší hodnota $n_1 + n_2 - 2$ nastane,
když jsou členy úměrné stupňům volnosti, $a_1/(n_1 - 1) = a_2/(n_2 - 1)$; pak má Welchův
test stejné df jako Studentův. Test počítá funkce `twosample.ttest_ind`
s `equal_var=False` (úkol 1).

### 5.4 Párový t-test

Pro $n$ párů $(x_i, y_i)$ se spočítají rozdíly $d_i = x_i - y_i$ s průměrem $\bar d$
a směrodatnou odchylkou $s_d$. Hypotéza $H_0\colon \mu_d = 0$:

$$t = \frac{\bar d}{s_d / \sqrt{n}}, \qquad \mathrm{df} = n - 1.$$

Párový t-test je tedy jednovýběrový t-test rozdílů proti nule ze cvičení 4; funkce
`ttest_rel` volá `onesample.ttest_1samp`. **Předpoklady:** páry jsou navzájem nezávislé
a rozdíly $d_i$ mají normální rozdělení (původní hodnoty normální být nemusí). Normalita
se posuzuje na rozdílech.

Párový test odstraní z rozptylu rozdíly mezi jednotkami. Pokud jsou hodnoty v páru
kladně korelované (kdo skáče daleko bez švihu, skáče daleko i se švihem), je $s_d$ mnohem
menší než směrodatná odchylka původních hodnot a test je citlivější než nepárový.

### 5.5 F-test a Leveneův test shody rozptylů

Hypotéza $H_0\colon \sigma_1^2 = \sigma_2^2$ pro dva nezávislé výběry:

$$F = \frac{s_1^2}{s_2^2}, \qquad \mathrm{df}_1 = n_1 - 1, \quad \mathrm{df}_2 = n_2 - 1.$$

Při platné $H_0$ a normálních datech má $F$ rozdělení $F(\mathrm{df}_1, \mathrm{df}_2)$.
To není symetrické, proto se oboustranný kritický obor
$F \le F_{\alpha/2}(\mathrm{df}_1, \mathrm{df}_2)$ nebo
$F \ge F_{1-\alpha/2}(\mathrm{df}_1, \mathrm{df}_2)$ skládá ze dvou různých kvantilů
a oboustranná p-hodnota je dvojnásobek menšího chvostu (cvičení 4, sekce 5.4).
Statistické tabulky uvádějí zpravidla jen horní kvantily; dolní se získá ze vztahu

$$F_{\alpha/2}(\mathrm{df}_1, \mathrm{df}_2) = \frac{1}{F_{1-\alpha/2}(\mathrm{df}_2, \mathrm{df}_1)},$$

například $F_{0{,}025}(9, 11) = 1/F_{0{,}975}(11, 9) = 1/3{,}912 = 0{,}256$. Ruční
výpočet často dává do čitatele větší z obou rozptylů a porovnává $F$ jen s horním
kvantilem $F_{1-\alpha/2}$; pro oboustranný test vede k témuž rozhodnutí.

**Předpoklady:** nezávislost a normalita obou výběrů. F-test je na porušení normality
velmi citlivý (podobně jako χ² test rozptylu ve cvičení 4): u zešikmených dat nebo dat
s odlehlými hodnotami zamítá platnou $H_0$ častěji, než odpovídá hladině.
**Leveneův test** porovnává průměrné absolutní odchylky hodnot od mediánu skupiny
(varianta Brownova–Forsytheova, výchozí ve `scipy.stats.levene`) a je na nenormalitu
méně citlivý. Pipeline ho počítá funkcí `scipy.stats.levene` jen pro srovnání; úkolem
není.

> **Předběžný test rozptylů nerozhoduje o volbě t-testu.** Postup „nejdřív F-test,
> podle výsledku Studentův, nebo Welchův test“ mění skutečnou hladinu celého postupu
> a F-test má u malých výběrů malou sílu (rozdílné rozptyly často nezamítne). Welchův
> test drží hladinu při shodných i rozdílných rozptylech (sekce 5.8), proto je výchozí
> volbou pro dva nezávislé výběry; Studentův test je oprávněný, když shodu rozptylů
> zaručuje plán studie nebo předchozí znalost, ne test na týchž datech.

### 5.6 Cohenovo d

Míra účinku popisuje velikost rozdílu nezávisle na rozsahu výběru:

- nezávislé výběry: $d = (\bar x - \bar y)/s_p$, rozdíl průměrů v jednotkách sdružené
  směrodatné odchylky;
- párová data: $d_z = \bar d / s_d$, průměr rozdílů v jednotkách jejich směrodatné
  odchylky.

Orientačně 0,2 malý, 0,5 střední, 0,8 velký účinek podle Cohena. Hodnoty $d$ a $d_z$
nejsou srovnatelné: $d_z$ závisí i na korelaci hodnot v páru a u silně korelovaných párů
je mnohem větší než $d$ týchž dat. Ve zprávě proto uveďte, která míra je použitá.

### 5.7 Permutační test

Platí-li $H_0$, že oba výběry pocházejí z téhož rozdělení, je přiřazení hodnot do skupin
náhodné: libovolné rozdělení spojených $n_1 + n_2$ hodnot na skupiny o $n_1$ a $n_2$
prvcích je stejně pravděpodobné. Permutační test proto:

1. spočítá pozorovanou statistiku $T = \bar x - \bar y$;
2. $N$krát náhodně zamíchá spojené hodnoty, prvních $n_1$ prohlásí za $x$, zbytek za $y$,
   a spočítá statistiku $T^*$; hodnoty $T^*$ tvoří rozdělení statistiky při $H_0$;
3. p-hodnotu odhadne podílem permutací se statistikou aspoň tak extrémní jako pozorovaná,
   k jejichž počtu se přičte 1 za pozorované rozdělení do skupin: pro `greater`
   $p = (\#\{T^* \ge T\} + 1)/(N + 1)$, pro `less` obdobně s $T^* \le T$, oboustranná
   p-hodnota je dvojnásobek menší z jednostranných (nejvýš 1).

Přičtení jedničky zaručuje $p > 0$: nejmenší možná jednostranná p-hodnota je $1/(N+1)$,
oboustranná $2/(N+1)$. Pro $N = 9999$ je to 0,0001, resp. 0,0002. p-hodnota z náhodných
permutací je odhad s Monte Carlo chybou; s rostoucím $N$ se blíží p-hodnotě ze všech
možných rozdělení do skupin. Test nepředpokládá normalitu, předpokládá však
zaměnitelnost hodnot při $H_0$; pokud se skupiny liší rozptylem, test může zamítnout i kvůli
rozdílu rozptylů, nejen středních hodnot.

### 5.8 Skutečná hladina Studentova a Welchova testu

Simulace ve fázi 7 vygeneruje $N$ dvojic nezávislých výběrů z normálních rozdělení se
shodnou střední hodnotou (tedy při platné $H_0$) a s rozptyly $\sigma_1^2$, $\sigma_2^2$
z `config.yaml`. Na každé dvojici spočítá Studentův i Welchův test a odhadne skutečnou
hladinu podílem replikací s $p \le \alpha$. Odchylka od $\alpha$ se posuzuje v násobcích
Monte Carlo chyby $\sqrt{\alpha(1-\alpha)/N}$ (cvičení 4). Pro $\alpha = 0{,}05$ a
$N = 2000$ je přibližně 0,0049.

Studentův test se sdruženým rozptylem dává při nestejných rozptylech větší váhu většímu
výběru. Má-li menší výběr větší rozptyl, je sdružený rozptyl podhodnocený a test zamítá
platnou $H_0$ častěji než s pravděpodobností $\alpha$; má-li větší výběr větší rozptyl,
test je konzervativní. Při stejných rozsazích výběrů se obě chyby téměř vyruší. Welchův
test drží hladinu ve všech těchto případech (experimenty v *Pokynech k vypracování*).

### 5.9 Volba testu

| Uspořádání a otázka | Test | Předpoklady a jejich ověření |
|---|---|---|
| dva nezávislé výběry, rozdíl středních hodnot | Welchův t-test (výchozí volba) | nezávislost (plán sběru dat), normalita v obou skupinách (graf, Shapirův–Wilkův test; pro větší $n$ přibližně) |
| dva nezávislé výběry, shodné rozptyly zaručené plánem | Studentův t-test | jako Welchův test a navíc shoda rozptylů |
| párová data, střední hodnota rozdílů | párový t-test | nezávislost párů, normalita rozdílů |
| shoda rozptylů dvou nezávislých výběrů | F-test, při pochybnosti o normalitě Leveneův test | normalita (F-test), nezávislost |
| dva nezávislé výběry bez předpokladu normality | permutační test (neparametrické testy v cvičení 7) | zaměnitelnost při $H_0$ |

Výsledek každého testu se uvádí s odhadem (rozdíl průměrů), intervalem spolehlivosti
a mírou účinku. Nezamítnutí $H_0$ se formuluje „$H_0$ nezamítáme“, nikdy „střední
hodnoty jsou shodné“.

## Měření

Ke cvičení patří párové měření: skok z místa se švihem paží a bez něj, který skáčou
tytéž osoby. Měří se na praktické výuce v týdnu před cvičením a naměřené hodnoty
přinesete zapsané v šabloně CSV. Pokud data nepřinesete, na začátku cvičení proběhne
náhradní měření: tentýž skok ve třídě, nebo dobrovolně tep vsedě a po 20 dřepech.
Obecné zásady (souhlas měřené osoby, anonymizace, kvalita a zápis dat) uvádí stránka
webu předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí. Do souboru se zapisuje jen pořadové číslo
měření, žádná jména ani jiné údaje, podle kterých lze osobu určit. Naměřená data se
nenahrávají do repozitáře ani jinam.

### Skok z místa se švihem paží a bez něj (párový t-test)

**Otázka a hypotézy (předem).** Otázka zní: *Prodlouží švih paží skok z místa?* Pro
každou osobu se spočítá rozdíl $d$ (skok se švihem minus skok bez švihu). Sleduje se jen
prodloužení, proto $H_0\colon \mu_d = 0$, $H_1\colon \mu_d > 0$ (`greater`). Otázka
„Liší se délka skoku se švihem a bez něj?“ by vedla k oboustranné alternativě. Směr se
zapíše před měřením a nevolí se podle naměřených dat.

**Měření na praxi.** Skok z místa celé skupiny (zpravidla 10–30 osob) v tělocvičně nebo
na venkovním doskočišti; každá osoba skáče v obou variantách.

- Pomůcky: pásmo nebo svinovací metr (alespoň 3 m), vyznačená čára odrazu.
- **Bez švihu:** ruce v bok po celou dobu skoku. **Se švihem:** volný švih paží před
  odrazem a během něj.
- Odraz snožmo od čáry, dopad na obě nohy; měří se kolmo od čáry odrazu k zadní hraně
  nejbližší paty, s rozlišením 1 cm. Skok s pádem dozadu, s dotykem rukou za patami nebo
  (bez švihu) s uvolněním rukou z boků se opakuje.
- Každá osoba skočí dva platné pokusy v každé variantě a zapisuje se lepší pokus každé
  varianty. Pořadí variant se střídá: osoby s lichým pořadovým číslem začínají skokem bez
  švihu, osoby se sudým číslem skokem se švihem. Učení ani únava tak nezvýhodní jednu
  variantu.
- K datům si poznamenejte podmínky: povrch, obuv, rozcvičení a měřidlo.

**Náhradní měření na hodině (10 minut).** Tentýž skok ve třídě: čára odrazu z lepicí
pásky, svinovací metr, 8 dobrovolníků, každý jeden platný skok v každé variantě se
střídáním pořadí podle pořadového čísla, stejná šablona CSV. Skáče se jen na suchém,
neklouzavém povrchu s volným prostorem pro dopad.

**Jednotky a očekávaný rozsah.** Centimetry, celá čísla. Hodnotu pod 100 cm nebo nad
300 cm před zápisem ověřte (záměna cm a m, měření od špičky místo od paty, chyba
v zápisu). Záporný rozdíl (osoba skočila bez švihu dál) je možný a neopravuje se.

**Zdroje chyb.** Odečet místa dopadu (pata, ne špička), měření šikmo k čáře, přešlap
čáry, nedodržení polohy rukou, únava a učení během série, nestejné rozcvičení. Záměna
sloupců při zápisu obrátí znaménko rozdílu.

**Alternativní způsoby měření.** Místo dopadu lze ihned označit křídou nebo páskou
a vzdálenost změřit až po skoku. Pásmo položené podél doskočiště kolmo k čáře odrazu
umožní odečet bez přikládání metru ke každému skoku.

**Zápis:** `data/measurement_jump_template.csv`, jeden řádek na osobu:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `jump_no_swing_cm` | délka skoku bez švihu paží (ruce v bok) | cm |
| `jump_swing_cm` | délka skoku se švihem paží | cm |

### Tep vsedě a po 20 dřepech (náhradní měření, dobrovolně)

Tep je zdravotní údaj, proto se měří jen u dobrovolníků, kteří souhlasí a nemají
zdravotní omezení zátěže; dřepy nikdo nedělá z povinnosti. Data zůstávají anonymní.

**Otázka a hypotézy (předem).** *Zvýší 20 dřepů tep?* Rozdíl $d$ je tep po
dřepech minus tep vsedě, $H_0\colon \mu_d = 0$, $H_1\colon \mu_d > 0$ (`greater`).

**Náhradní měření na hodině (10 minut).** 8 dobrovolníků, stopky v telefonu.

- Tep vsedě: po 2 minutách klidného sezení spočítejte údery na zápěstí (vřetenní tepna)
  nebo na krku po dobu 15 s a vynásobte čtyřmi.
- Ihned potom 20 dřepů v klidném tempu a hned po posledním dřepu stejný počet úderů za
  15 s, opět krát čtyři.
- Počítá-li tep jiná osoba, je to pro všechny stejné; způsob zapište k datům.

**Jednotky a očekávaný rozsah.** Tepy za minutu, násobky 4 (počet za 15 s krát čtyři).
Hodnotu pod 40 nebo nad 200 tepů/min před zápisem ověřte.

**Zdroje chyb.** Přepočet z 15 s (chyba jednoho úderu je 4 tepy/min), prodleva mezi
koncem dřepů a počítáním (tep rychle klesá), nestejné tempo dřepů, rozrušení
a předchozí pohyb před měřením vsedě.

**Alternativní způsoby měření.** Počítání 30 s a násobení dvěma zmenší chybu přepočtu,
tep po zátěži však mezitím klesá; oxymetr nebo hodinky s měřením tepu, způsob se zapíše
k datům.

**Zápis:** `data/measurement_pulse_template.csv`, jeden řádek na osobu:

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo měření (žádné jméno) | — |
| `pulse_rest_bpm` | tep vsedě | tepy/min |
| `pulse_after_bpm` | tep hned po 20 dřepech | tepy/min |

### Zápis do Pythonu

Zkopírujte šablonu do adresáře `data\own\` pod názvem `measurement_jump.csv` (tep:
`measurement_pulse.csv`) a doplňte hodnoty:

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\measurement_jump_template.csv data\own\measurement_jump.csv
Copy-Item data\measurement_pulse_template.csv data\own\measurement_pulse.csv
```

Párové měření nemá veřejnou alternativu, proto ho fáze 6 čte vždy: ze souboru
v `data\own\`, a dokud neexistuje, ze syntetické ukázky s upozorněním. Druh měření volí
`data.measurement` (`jump`, nebo `pulse`), směr alternativy `paired_test.jump`, resp.
`paired_test.pulse`. Výsledek pipeline porovnejte s výpočtem na cvičení. Adresář
`data\own\` je v `.gitignore`.

Kontrola zpracování: bez vlastních souborů vypíše fáze 6 pro ukázku skoku
$t = 5{,}896$ a $p = 0{,}0003009$ a s `data.measurement: pulse` pro ukázku tepu
$t = 11{,}46$ a $p = 4{,}337 \cdot 10^{-6}$.

## Data

**Palmer Penguins** (`palmerpenguins.load_penguins()`, balík `palmerpenguins` 0.1.6, data
jsou jeho součástí): 344 tučňáků tří druhů (Adelie, Chinstrap, Gentoo) ze tří ostrovů
souostroví Palmer v Antarktidě, roky 2007–2009. Pro každého tučňáka délka a hloubka zobáku
(mm), délka ploutve (mm), hmotnost (g) a pohlaví. Cvičení porovnává samce ($x$) a samice
($y$) jednoho druhu; tučňáci bez určeného pohlaví nebo bez hodnoty proměnné se vynechají a
pipeline jejich počet vypíše.

- **Citace:** Horst, A. M., Hill, A. P., Gorman, K. B. (2020): palmerpenguins: Palmer
  Archipelago (Antarctica) penguin data. R package version 0.1.0.
  doi:10.5281/zenodo.3960218. Data: Gorman, K. B., Williams, T. D., Fraser, W. R.
  (2014): Ecological sexual dimorphism and environmental variability within a community
  of Antarctic penguins (genus *Pygoscelis*). *PLoS ONE* 9(3): e90081,
  https://doi.org/10.1371/journal.pone.0090081.
- **Licence:** data jsou k dispozici pod licencí CC0 v souladu s pravidly Palmer Station
  LTER; balík `palmerpenguins` má licenci MIT.

**Otázka a směr alternativy.** Výchozí otázka zní: *Liší se střední hmotnost samců
a samic tučňáka druhu Chinstrap?* Otázka nepředjímá směr rozdílu, proto
$H_0\colon \mu_1 = \mu_2$, $H_1\colon \mu_1 \ne \mu_2$ (`two-sided`), kde $\mu_1$ je
střední hmotnost samců a $\mu_2$ samic. Stejně oboustranně se ptá F-test: *Liší se
rozptyl hmotnosti samců a samic?*

**Nezávislost výběrů (k diskusi).** Samci a samice jsou různí jedinci, výběry se proto
považují za nezávislé. Diskutujte, zda by nezávislost porušilo, kdyby samec a samice
v datech tvořili hnízdní páry, a jaký test by se pak hodil.

| Soubor | Obsah | Původ |
|---|---|---|
| `data/measurement_jump_example.csv` | 8 syntetických osob, skok bez švihu a se švihem (cm) | `data/make_example.py`, seed 20261215, bez švihu N(190; 20²), se švihem tentýž skok plus N(14; 8²), zaokrouhlení na 1 cm |
| `data/measurement_pulse_example.csv` | 8 syntetických osob, tep vsedě a po dřepech (tepy/min) | `data/make_example.py`, seed 20261215, vsedě N(76; 10²), po dřepech tep vsedě plus N(28; 10²), zaokrouhlení na násobek 4 |
| `data/own/` | vlastní měření | není v repozitáři |

## Konfigurace projektu

Veškeré nastavení je v `config.yaml`; chcete-li vyzkoušet jinou variantu, měňte
konfiguraci, ne kód. Relativní cesty se počítají od adresáře, ve kterém `config.yaml`
leží.

| Klíč | Význam |
|---|---|
| `seed` | seed generátoru `numpy.random.default_rng` pro permutační test a simulaci |
| `paths` | vlastní a ukázkové soubory obou měření, adresář grafů, soubor `.npz` pro kontrolu knihovny |
| `data` | data Palmer Penguins (`species`: `Adelie`, `Chinstrap`, `Gentoo`, `all`; `variable`: sloupec) a druh párového měření (`measurement`: `jump`, `pulse`) |
| `variance_test` | `alpha` a směr alternativy F-testu |
| `mean_test` | `alpha` a směr alternativy Studentova a Welchova testu |
| `permutation_test` | `alpha`, směr alternativy a počet permutací `n_resamples` |
| `paired_test` | `alpha` a pro každé měření směr alternativy párového testu |
| `tables` | směr alternativy, hladiny a dvojice stupňů volnosti vlastní tabulky rozdělení F |
| `simulation` | $n_1$, $n_2$, $\sigma_1$, $\sigma_2$, počet replikací $N$, alternativa, $\alpha$ |
| `diagnostics` | relativní (`check_rtol`) a absolutní (`check_atol`) tolerance kontroly knihovny ve fázi 8; povolená odchylka simulace v násobcích Monte Carlo chyby |
| `plotting` | rozlišení a velikost grafů |

Konfiguraci načte `dataio/config_manager.py` do stromu typovaných dataclass:

```
ExperimentConfig     (vlastnost paired_hypothesis: paired_test.jump, nebo .pulse)
├── seed: int
├── paths: PathsConfig
├── data: DataConfig
├── variance_test: HypothesisConfig
├── mean_test: HypothesisConfig
├── permutation_test: PermutationConfig
├── paired_test: PairedTestConfig
│   ├── jump: PairedHypothesis
│   └── pulse: PairedHypothesis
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
   `spst_lib\intervals.py` (cvičení volá `mean_ci` s parametrem `alternative`).
3. Zkopírujte svůj soubor `spst_lib\onesample.py` ze cvičení 4 přes stub
   `spst_lib\onesample.py` (cvičení volá `ttest_1samp`).
4. **Soubor `spst_lib\tables.py` nepřepisujte.** Otevřete svůj `tables.py` ze cvičení 4,
   zkopírujte z něj jen celé funkce `critical_value` a `p_value` a nahraďte jimi stejně
   pojmenované stuby v `spst_lib\tables.py` tohoto cvičení. Ostatní funkce souboru
   (`distribution`, `quantile`, `critical_table`, `format_critical_table`) zůstanou ve
   verzi cvičení 5, která zná rozdělení F.
5. Spusťte `python -m pytest -v -k "Describe or Intervals or Onesample or Tables"`: testy
   převzatých funkcí mají skončit `XPASS`.

Pokud omylem přepíšete celý `tables.py` souborem ze cvičení 4, pipeline vypíše
`[NENI HOTOVO] Úkol: Soubor spst_lib/tables.py pochází ze cvičení 4 a nezná rozdělení
F …` a přeskočí jen fáze s rozdělením F (fáze 2 a 3); t-testy pracují dál. Soubor pak
obnovte ze šablony cvičení 5 a postupujte podle bodu 4.

Bez zkopírovaných modulů pipeline proběhne až do konce, ale fáze, které převzaté funkce
volají, se přeskočí; fáze 8 vypíše převzaté funkce jako „není hotová“.

### Blok 1: t-testy v `spst_lib/twosample.py`

**Úkol 1 – funkce `ttest_ind`.** Studentův (`equal_var=True`) a Welchův
(`equal_var=False`) t-test podle sekcí 5.2 a 5.3; průměry a rozptyly funkcemi
`describe.mean` a `describe.var`, p-hodnota funkcí `tables.p_value` s rozdělením `"t"`
(i pro neceločíselné df). Vraťte `HypothesisResult(statistic, df, pvalue)`.

**Úkol 2 – funkce `ttest_rel`.** Párový t-test podle sekce 5.4 jako
`onesample.ttest_1samp` rozdílů `x - y` proti nule.

Po doplnění bloku 1 vypíše fáze 4 oba t-testy s kritickým oborem a intervalem pro
$\mu_1 - \mu_2$ a fáze 6 párový test. Místo řádku míry účinku vypíše fáze 4 hlášku
úkolu 4 (`cohen_d`) a fáze 6 na ni odkáže; míra účinku se vypíše po doplnění bloku 2.

### Blok 2: F-test a míra účinku

**Úkol 3 – funkce `f_test`.** Statistika a stupně volnosti podle sekce 5.5, p-hodnota
funkcí `tables.p_value` s rozdělením `"f"` a `df = (df1, df2)`. Vraťte
`FTestResult(statistic, df1, df2, pvalue)`. Fáze 2 vytiskne vlastní tabulku kritických
hodnot rozdělení F; porovnejte ji se statistickými tabulkami a ověřte vztah
$F_{\alpha/2}(\mathrm{df}_1, \mathrm{df}_2) = 1/F_{1-\alpha/2}(\mathrm{df}_2, \mathrm{df}_1)$
na řádcích `9, 11` a `11, 9`.

**Úkol 4 – funkce `cohen_d`.** Cohenovo d pro nezávislé výběry a $d_z$ pro párová data
(`paired=True`) podle sekce 5.6.

### Blok 3: permutační test

**Úkol 5 – funkce `permutation_test`.** Postup podle sekce 5.7 a docstringu funkce.
V každé replikaci zamíchejte spojené pole voláním `rng.permutation(...)` (generátor `rng`
dostáváte hotový); se stejným seedem pak výsledek přesně odpovídá funkci
`scipy.stats.permutation_test` a fáze 8 ho porovná. Fáze 5 vypíše p-hodnotu a uloží
histogram statistik permutací do `graphs/permutation.png`.

### Blok 4: `src/level_simulation.py`

**Úkol 6 – funkce `simulate_pvalues`.** Pro každou z `repetitions` replikací vygenerujte
dvojici výběrů funkcí `draw_samples` a na téže dvojici spočítejte p-hodnotu Studentova
i Welchova testu; funkci `ttest_ind` předá vstupní skript (vaše
`spst_lib.twosample.ttest_ind`). Fáze 7 vypíše podíl zamítnutí obou testů.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Experimenty

Každý řádek je samostatná změna výchozího `config.yaml`.

| Změna v `config.yaml` | Co sledovat |
|---|---|
| `data.variable: bill_length_mm` | F-test zamítá shodu rozptylů ($F = 0{,}2533$, $p = 0{,}0001593$), Leveneův test ne ($p = 0{,}06150$); Shapirův–Wilkův test u samic $p = 0{,}001695$: F-test je citlivý na nenormalitu. Welchovy df = 48,71 místo 66, závěr t-testů stejný |
| `data.species: Gentoo`, `data.variable: flipper_length_mm` | rozsahy 61 a 58, $F = 2{,}118$ ($p = 0{,}004889$); Studentův $t = 9{,}851$, Welchův $t = 9{,}942$, df = 106,7 |
| `data.species: all` | všechny druhy dohromady: 168 samců a 165 samic, Cohenovo $d = 0{,}9362$ místo 1,263; smíšení druhů zvětší rozptyl ve skupinách a d zmenší |
| `data.measurement: pulse` | párový test tepu: $\bar d = 30{,}00$ tepů/min, $t = 11{,}46$, $d_z = 4{,}050$ |
| `paired_test.jump.alternative: two-sided` | p-hodnota je dvojnásobná ($p = 0{,}0006018$), interval (10,63; 24,87) cm; chybná nepárová analýza $p = 0{,}1869$ |
| `permutation_test.n_resamples: 99` | $p = 0{,}02000$, nejmenší možná oboustranná p-hodnota $2/(N+1)$; s malým $N$ nelze malou p-hodnotu rozlišit |
| `simulation.sigma1: 3.0`, `simulation.sigma2: 1.0` | větší výběr má větší rozptyl: Studentův test zamítá jen v 0,0155 replikací (konzervativní), Welchův v 0,0465 |
| `simulation.n2: 20` | stejné rozsahy: Studentův test 0,0525, Welchův 0,0465; oba v toleranci |
| `simulation.sigma2: 1.0` | shodné rozptyly: Studentův test 0,0435, Welchův 0,0440; Welchův test nic neztrácí na hladině |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1–4 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `hedges_g`.** Cohenovo d nadhodnocuje u malých výběrů velikost
účinku. Hedgesovo g ho násobí korekcí

$$g = J \cdot d, \qquad J = 1 - \frac{3}{4(n_1 + n_2) - 9}.$$

Kontrola: pro $n_1 = n_2 = 8$ je $J = 0{,}9455$.

**Úkol R2 – funkce `var_ratio_ci`.** Interval spolehlivosti pro poměr rozptylů
$\sigma_1^2/\sigma_2^2$ inverzí F-testu:

$$
\left(\frac{s_1^2/s_2^2}{F_{1-\alpha/2}(\mathrm{df}_1, \mathrm{df}_2)};\
\frac{s_1^2/s_2^2}{F_{\alpha/2}(\mathrm{df}_1, \mathrm{df}_2)}\right).
$$

Interval obsahuje 1 právě tehdy, když oboustranný F-test $H_0$ nezamítá. Kontrola: pro
hmotnost tučňáka druhu Chinstrap je 95% interval (0,8045; 3,225).

**Úkol R3 – funkce `paired_permutation_test`.** Permutační test párových dat: při $H_0$
je u každého páru stejně pravděpodobný rozdíl $d_i$ i $-d_i$. V každé replikaci
vylosujte znaménka `rng.choice([-1.0, 1.0], size=n)`, vynásobte jimi rozdíly a spočítejte
průměr; p-hodnotu počítejte jako v úkolu 5. Při $n = 8$ párů existuje jen $2^8 = 256$
kombinací znamének; pro ukázku skoku mají všechny rozdíly kladné znaménko, proto je
přesná jednostranná p-hodnota $1/256 = 0{,}003906$.

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestConfig` | načtení `config.yaml`, odmítnutí neplatných hodnot a neplatného YAML se jménem klíče nebo souboru |
| `TestData` | šablony a ukázková data obou měření, náhrada vlastních dat ukázkou, data Palmer Penguins |
| `TestCore` | kontroly vstupů a přepravky v `spst_lib/core.py` |
| `TestDescribe`, `TestIntervals`, `TestOnesample` | moduly ze cvičení 2, 3 a 4 (předpoklad) |
| `TestTables` | kritické hodnoty a p-hodnoty včetně rozdělení F, tabulka kritických hodnot (předpoklad) |
| `TestTwosample` | t-testy, F-test, Cohenovo d a permutační test (úkoly 1–5) |
| `TestSimulation` | podíl zamítnutí Studentova a Welchova testu při platné $H_0$ (úkol 6) |
| `TestExtensions` | rozšiřující úkoly R1–R3 (nepovinné) |
| `TestLibraryCheck` | kontrola knihovny (fáze 8): tolerance, stavy shoda, rozdíl, chyba a „není hotová“, soubor `tables.py` ze cvičení 4 |
| `TestPipeline` | vstupní skript: obě měření, hodnoty z konfigurace, přeskočení přesně závislých fází při nedokončené funkci, chybná data, chybná konfigurace |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`).
`FAILED` znamená chybný výsledek. `ERROR` znamená, že se test nespustil, protože se
nenačetl modul (např. syntaktická chyba v souboru knihovny; `python cviceni_05.py` ji
vypíše jako `[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hodnotami
v `test_data/reference_cv05.npz`: t-testy, intervaly, kritické hodnoty a p-hodnoty
pocházejí ze `scipy.stats` (relativní tolerance $10^{-12}$), permutační test ze
`scipy.stats.permutation_test` se stejným seedem; F-test, pro který `scipy` hotovou
funkci nemá, je spočítaný nezávisle numerickou integrací hustoty rozdělení F
(tolerance $10^{-10}$). Simulace se posuzuje v násobcích Monte Carlo chyby. Spusťte také
`python cviceni_05.py` a ověřte, že nevypíše žádnou hlášku `[NENI HOTOVO]` ani
`[CHYBA …]`.

Očekávané výsledky výchozí konfigurace, hmotnost samců a samic tučňáka druhu
Chinstrap (4 platné číslice, kritické hodnoty na 3 desetinná místa):

| Veličina | samci ($x$) | samice ($y$) |
|---|---|---|
| $n$ | 34 | 34 |
| průměr | 3939 g | 3527 g |
| směrodatná odchylka | 362,1 g | 285,3 g |
| Shapirův–Wilkův test, p | 0,8910 | 0,3055 |

| Test | statistika, df | p-hodnota | kritický obor | 95% interval pro $\mu_1 - \mu_2$ |
|---|---|---|---|---|
| F-test | $F = 1{,}611$, df = (33, 33) | 0,1762 | $F \le 0{,}499$ nebo $F \ge 2{,}002$ | |
| Studentův t-test | $t = 5{,}208$, df = 66 | $2{,}044 \cdot 10^{-6}$ | $\lvert t \rvert \ge 1{,}997$ | (253,9; 569,6) g |
| Welchův t-test | $t = 5{,}208$, df = 62,58 | $2{,}264 \cdot 10^{-6}$ | $\lvert t \rvert \ge 1{,}999$ | (253,7; 569,8) g |

Rozdíl průměrů je 411,8 g, Cohenovo $d = 1{,}263$ (velký účinek). F-test shodu rozptylů
nezamítá a Leveneův test také ne ($p = 0{,}1790$). Oba t-testy zamítají $H_0$
($p < 0{,}001$); při stejných rozsazích výběrů mají shodnou statistiku a liší se jen
stupni volnosti. Permutační test s 9999 permutacemi dává $p = 0{,}0002$, nejmenší možnou
oboustrannou hodnotu.

Párový test na ukázce skoku ($n = 8$ párů): $\bar d = 17{,}75$ cm, $s_d = 8{,}515$ cm,
$t = 5{,}896$, df = 7, $p = 0{,}0003009$, kritický obor $t \ge 1{,}895$,
95% interval (12,05; ∞) cm, $d_z = 2{,}085$; Shapirův–Wilkův test rozdílů
$p = 0{,}08441$. Chybná analýza týchž dat jako dvou nezávislých výběrů dává
$t = 1{,}388$, df = 14, $p = 0{,}09343$ a $H_0$ nezamítá.

Simulace (2000 dvojic výběrů, $n_1 = 20$, $\sigma_1 = 1$, $n_2 = 10$, $\sigma_2 = 3$,
seed 20261215): Studentův test zamítá platnou $H_0$ v 0,1435 replikací (19 Monte Carlo
chyb od $\alpha = 0{,}05$), Welchův v 0,0505 (0,10 násobku Monte Carlo chyby).

## Příklady k procvičení

K cvičení patří sada příkladů na papír a kalkulačku
[Sada 5: Dva výběry](../../examples/ex05_two_sample_tests.md) (volba párového
a nepárového testu, Studentův a Welchův test ze souhrnných statistik, F-test, párový
t-test, Cohenovo d, permutační test na malých datech).

## Zdroje

- Horst, A. M., Hill, A. P., Gorman, K. B. (2020): palmerpenguins: Palmer Archipelago
  (Antarctica) penguin data. R package version 0.1.0. doi:10.5281/zenodo.3960218.
- Gorman, K. B., Williams, T. D., Fraser, W. R. (2014): Ecological sexual dimorphism and
  environmental variability within a community of Antarctic penguins (genus
  *Pygoscelis*). *PLoS ONE* 9(3): e90081, https://doi.org/10.1371/journal.pone.0090081.
- Typologie testů (sekce 5.1, párové a nepárové uspořádání s příklady) vychází
  z materiálů cvičení SPST 2021/22; test shody rozptylů dvou nezávislých výběrů je zde
  uveden správně jako F-test (případně Leveneův test).
- Metodika měření: materiály předmětu SPST.
