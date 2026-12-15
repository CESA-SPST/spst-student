# Cvičení 12: Mini-studie

Cvičení nepřináší novou látku. Skupina provede celou malou studii: položí otázku,
zapíše hypotézy a pravidlo volby testu dřív, než změří data, spočítá potřebný rozsah
výběru ze síly testu (cvičení 6), změří data na vlastní téma, ověří předpoklady, provede
zvolený test s odhadem, intervalem spolehlivosti a mírou účinku (cvičení 3–5 a 7)
a napíše krátkou zprávu v Markdownu. Pipeline zpracuje dvě podmínky jedné spojité
veličiny, buď u týchž osob (párový design), nebo ve dvou nezávislých skupinách. Data jsou
vlastní měření skupiny; dvě náhradní témata (reakční doba padajícím pravítkem a odhad
30 s bez hodinek) mají syntetické ukázky. Do knihovny `spst-lib` nic nepřibývá:
cvičení volá moduly `describe`, `intervals`, `onesample`, `tables`, `twosample`, `power`
a `nonparametric` z předchozích cvičení.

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

1. **Plán studie předem.** Zapsat otázku, hypotézy, směr alternativy, hladinu
   a pravidlo volby testu před měřením a odlišit plán od rozhodnutí podle výsledku.
2. **Rozsah výběru ze síly.** Spočítat potřebný rozsah pro plánovaný účinek
   a požadovanou sílu a posoudit sílu při skutečně naměřeném rozsahu.
3. **Volba testu.** Rozhodnout mezi párovým a nepárovým uspořádáním a mezi
   parametrickým a pořadovým testem podle pravidla stanoveného předem.
4. **Úplný výsledek testu.** Uvést statistiku, p-hodnotu, odhad, interval spolehlivosti
   a míru účinku a ověřit závěr citlivostní analýzou druhým testem.
5. **Zpráva.** Napsat krátkou zprávu studie s formulací závěru, která odpovídá
   výsledku testu, a s omezeními studie.

## Struktura cvičení

```
cv12_mini_study/
├── cviceni_12.py              vstupní skript = jízdní řád; nastavení jsou konstanty
├── README.md
├── requirements.txt
├── pytest.ini
├── src/                       látka cvičení
│   ├── __init__.py
│   ├── plan.py                potřebný rozsah a síla (úkoly)
│   ├── choice.py              pravidlo volby testu (úkol)
│   ├── analysis.py            popis dat, normalita, provedení testů
│   └── extensions.py          rozšiřující úkoly (nepovinné)
├── spst_lib/                  knihovna spst-lib (funkce z cvičení 2–7)
│   ├── __init__.py
│   ├── core.py                přepravky výsledků a kontroly vstupů
│   ├── describe.py            průměr, rozptyl, kvantil (ze cvičení 2)
│   ├── intervals.py           interval pro střední hodnotu (ze cvičení 3)
│   ├── onesample.py           jednovýběrový t-test (ze cvičení 4)
│   ├── tables.py              kritické hodnoty a p-hodnoty (ze cvičení 5)
│   ├── twosample.py           dvouvýběrové a párové t-testy, Cohenovo d (ze cvičení 5)
│   ├── power.py               síla a rozsah z-testu (ze cvičení 6)
│   └── nonparametric.py       pořadové testy (ze cvičení 7)
├── dataio/                    nastavení, data, grafy, zpráva, hlášky (předvyplněné)
│   ├── __init__.py
│   ├── settings.py            kontrola konstant vstupního skriptu
│   ├── loader.py              načtení a kontrola souboru studie
│   ├── plotting.py            graf dat studie
│   ├── report.py              kostra zprávy v Markdownu
│   └── messages.py            bannery a hlášky [NENI HOTOVO], [CHYBA …]
├── data/
│   ├── study_template.csv              šablona souboru studie
│   ├── study_paired_example.csv        náhradní téma A: syntetická ukázka
│   ├── study_independent_example.csv   náhradní téma B: syntetická ukázka
│   ├── make_example.py                 skript, který ukázky vyrobil
│   └── own/                            data skupiny (není v repozitáři)
├── graphs/                    graf a kostra zprávy z běhů pipeline
│   └── .gitkeep
├── test_cviceni_12.py
└── test_data/
    └── reference_cv12.npz     referenční hodnoty pro testy
```

| Soubor | Obsah | Úkol |
|---|---|---|
| `spst_lib/describe.py`, `intervals.py`, `onesample.py`, `tables.py`, `twosample.py`, `power.py`, `nonparametric.py` | funkce z cvičení 2–7 (*Knihovna spst-lib*) | zkopírovat z předchozích cvičení |
| `src/plan.py` | `required_sample_size`, `planned_power` | ano (blok 1) |
| `src/choice.py` | `choose_test`; předvyplněné `rank_test` a `counterpart` | ano (blok 2) |
| `src/extensions.py` | `simulated_power`, `bootstrap_median_ci` | nepovinné (rozšiřující úkoly) |
| `cviceni_12.py` | konstanty nastavení na začátku souboru | upravit pro vlastní studii (blok 3) |
| `spst_lib/core.py`, `src/analysis.py`, `dataio/`, `data/make_example.py`, testy | přepravky, provedení testů, načtení dat, grafy, zpráva, hlášky, ukázková data | ne |

Soubory `__init__.py` neupravujte. Ve vstupním skriptu `cviceni_12.py` měňte jen
konstanty v bloku *Nastavení*; balíky `dataio/` a testy neupravujte.

## Instalace a spuštění

Windows (PowerShell), v adresáři cvičení:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_12.py
```

Pokud PowerShell aktivaci zakáže, povolte skripty pro aktuálního uživatele příkazem
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, nebo spouštějte interpret přímo:
`.venv\Scripts\python cviceni_12.py`.

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cviceni_12.py
```

Pipeline proběhne až do konce i s nedokončenými úkoly. Nedokončený úkol vypíše hlášku
`[NENI HOTOVO] Úkol: …`; fáze, která funkci volá, a fáze na ní závislé se přeskočí
(`[PRESKOCENO]`), nezávislé fáze pokračují. Výpočet, který potřebuje nedokončenou funkci,
tedy neproběhne, dokud ji nedoplníte. Chyba v implementaci (jiná výjimka než
`NotImplementedError`) se vypíše jako `[CHYBA IMPLEMENTACE] <typ>: <zpráva>`, chybné
nastavení jako `[CHYBA NASTAVENI]` se jménem konstanty. Graf a kostra zprávy se ukládají
do `graphs/`. Čísla ve výpisu pipeline jsou s desetinnou tečkou (formát Pythonu),
v grafu a ve zprávě s desetinnou čárkou. Pipeline nepoužívá náhodná čísla.

## Knihovna spst-lib

Princip knihovny `spst-lib` je popsán ve cvičení 2 a na stránce webu *Jak pracovat se
šablonami a knihovnou spst-lib*. Mini-studie používá funkce z předchozích cvičení
a žádný nový modul nepřidává:

| Modul | Odkud | Funkce, které cvičení volá |
|---|---|---|
| `describe.py` | cvičení 2 | `mean(x)`<br>`var(x, ddof)`<br>`quantile(x, q, method)` |
| `intervals.py` | cvičení 3 | `mean_ci(x, confidence_level, alternative)` |
| `onesample.py` | cvičení 4 | `ttest_1samp(x, popmean, alternative)` |
| `tables.py` | cvičení 5 | `critical_value(dist, alpha, alternative, df)`<br>`p_value(dist, statistic, alternative, df)` |
| `twosample.py` | cvičení 5 | `ttest_ind(x, y, equal_var, alternative)`<br>`ttest_rel(x, y, alternative)`<br>`cohen_d(x, y, paired)` |
| `power.py` | cvičení 6 | `z_power(effect_size, nobs1, alpha, ratio, alternative)`<br>`z_sample_size(effect_size, power, alpha, ratio, alternative)` |
| `nonparametric.py` | cvičení 7 | `rankdata(x)`<br>`wilcoxon(x, y, alternative, method)`<br>`mannwhitneyu(x, y, alternative, method)` |

Moduly nesou jen tyto funkce a předvyplněné pomocné funkce svých cvičení; studentské
funkce jsou v šabloně jako stuby stejného tvaru (*Pokyny k vypracování*,
*Předpoklad*). Pipeline počítá vždy knihovnou `spst_lib`; záložní výpočet přes `scipy`
není. Ze `scipy.stats` se v pipeline používá jen Shapirův–Wilkův test (knihovna ho
nemá) a uvnitř knihovny kvantily a distribuční funkce rozdělení.

Fáze *Kontrola knihovny* v tomto cvičení není: všechny funkce už byly zkontrolovány ve
svých cvičeních. Zkopírované funkce ověřují testy (*Lokální testování*): porovnají je
s hotovými funkcemi `scipy.stats` a `statsmodels` a s hodnotami uloženými
v `test_data/reference_cv12.npz`.

## Teoretický základ

### 5.1 Postup mini-studie

Studie má šest kroků, které odpovídají fázím pipeline:

1. **Otázka.** Jedna veličina, dvě podmínky, otázka formulovaná tak, aby na ni šlo
   odpovědět testem (např. „Liší se reakční doba dominantní a nedominantní ruky?“).
2. **Hypotézy a pravidla předem.** $H_0$, $H_1$ se směrem alternativy, hladina
   $\alpha$, uspořádání (párové, nebo nezávislé skupiny), pravidlo volby testu (sekce
   5.3) a plánovaný účinek se zapíšou do plánu studie dřív, než se změří první hodnota.
3. **Plán a síla.** Z plánovaného účinku a požadované síly vyjde potřebný rozsah
   (sekce 5.2); podle něj se plánuje měření.
4. **Měření.** Podle metodiky zapsané v plánu, beze změn během série. Odchylka od plánu
   (méně osob, vyřazená hodnota) se zapíše a ve zprávě uvede.
5. **Analýza.** Popis dat, ověření předpokladů, test zvolený pravidlem, odhad, interval
   spolehlivosti, míra účinku a citlivostní analýza.
6. **Zpráva.** Krátká zpráva v Markdownu (sekce 5.5).

Proč předem: když se hypotéza, směr alternativy nebo test zvolí až podle dat, hlášená
p-hodnota neodpovídá skutečné pravděpodobnosti chyby I. druhu (p-hacking, cvičení 6).
Co v plánu není, je ve zprávě explorační pozorování, ne výsledek testu.

### 5.2 Plán: rozsah výběru a síla

Pipeline plánuje rozsah z-aproximací ze cvičení 6. Párový test je jednovýběrový test
rozdílů, plánovaný účinek je $d_z = \mu_d / \sigma_d$ (průměrný rozdíl v jednotkách
směrodatné odchylky rozdílů) a potřebný počet párů je přibližně

$$n = \left(\frac{z_{1-\alpha/2} + z_{1-\beta}}{d_z}\right)^2.$$

Dvě nezávislé skupiny stejné velikosti mají efektivní rozsah $n_{\mathrm{ef}} = n/2$,
a proto potřebují v každé skupině přibližně dvojnásobek:

$$n = 2\left(\frac{z_{1-\alpha/2} + z_{1-\beta}}{d}\right)^2.$$

Jednostranný test má místo $z_{1-\alpha/2}$ kvantil $z_{1-\alpha}$. Funkce
`z_sample_size` u oboustranného testu započítá i druhý chvost a vrací reálné číslo;
potřebný rozsah je nejbližší vyšší celé číslo. Plánovaný účinek ve vstupním skriptu je
$d = 0{,}8$ a požadovaná síla 0,8: párový design potřebuje 13 párů, dvě nezávislé
skupiny 25 osob v každé.

> Plánovaný účinek je nejmenší účinek, který by měl pro otázku praktický význam, nebo
> odhad z předchozí studie či pilotního měření. Nesmí se odvodit z dat, která se teprve
> analyzují. Hodnota 0,8 je ve vstupním skriptu ukázková (orientačně velký účinek,
> cvičení 5).

z-aproximace rozsah mírně podhodnocuje, protože t-test s odhadnutým rozptylem má
při stejném $n$ menší sílu: pro $d_z = 0{,}8$ a sílu 0,8 vyjde přesným výpočtem
síly t-testu (necentrální t-rozdělení) 14,30, tedy 15 párů místo 13. Rozšiřující úkol
R1 odhadne sílu skutečného testu simulací.

Když se naměří méně jednotek, než plán požadoval, fáze 3 vypíše sílu testu pro
**plánovaný** účinek při skutečném rozsahu (funkce `z_power`). Nejde o „pozorovanou
sílu“ spočítanou z naměřeného účinku: ta je jen jiným zápisem p-hodnoty a o studii nic
nového neřekne. Nízká síla pro plánovaný účinek znamená, že nezamítnutí $H_0$ je slabý
doklad, že účinek je malý.

### 5.3 Volba testu

Nejdřív se určí **uspořádání**. Párový design má obě podmínky u týchž osob (nebo
objektů): v souboru má každé `measurement_id` hodnotu v obou podmínkách a test pracuje
s rozdíly $d_i = x_i - y_i$. Nezávislé skupiny mají každou osobu jen v jedné podmínce.
Uspořádání určuje plán měření, ne data.

Potom pravidlo z plánu studie, které pipeline provede (funkce `choose_test`; výchozí
konstanta `TEST_RULE = "auto"`):

| Uspořádání | Předpoklad normality splněn | Předpoklad normality nesplněn |
|---|---|---|
| párové (rozdíly) | párový t-test (cvičení 5) | Wilcoxonův párový test (cvičení 7) |
| dvě nezávislé skupiny | Welchův t-test (cvičení 5) | Mannův–Whitneyův test (cvičení 7) |

Předpoklad normality se počítá jako splněný, když Shapirův–Wilkův test (cvičení 2)
nezamítá normalitu, tedy $p > \alpha$ (u párového designu pro rozdíly, u nezávislých
skupin v každé skupině), nebo když má skupina aspoň 30 hodnot: t-test se pak opírá
o centrální limitní větu. Když test normality nelze provést (méně než 3 hodnoty nebo
všechny hodnoty stejné), počítá se předpoklad jako nesplněný. U nezávislých skupin se
volí Welchův test, protože nepředpokládá shodu rozptylů (cvičení 5).

> Pravidlo je konvence stanovená předem, ne objektivní test vhodnosti. Shapirův–Wilkův
> test má u malých výběrů malou sílu: $p > \alpha$ neznamená, že data jsou normální,
> jen že odchylku nelze prokázat. Proto se pravidlo zapisuje do plánu a nemění se podle
> výsledku. Je-li veličina pořadová (stupnice hodnocení), zapíše se do plánu rovnou
> pořadový test a ve vstupním skriptu se nastaví `TEST_RULE = "rank"`: hlavním testem
> je pak pořadový test zvoleného uspořádání bez ohledu na test normality (funkce
> `rank_test`), citlivostní analýzou t-test.

**Citlivostní analýza.** Pipeline vždy spočítá i druhý test téhož uspořádání (k t-testu
pořadový a naopak). O závěru rozhoduje hlavní test z pravidla; pokud se závěry liší,
uvedou se ve zprávě oba výsledky a vysvětlí se, proč se liší (např. jedna odlehlá
hodnota zvětší rozptyl a sníží t-statistiku, pořadový test na ni reaguje jen pořadím).
Přepnout hlavní test podle toho, který zamítá, nelze.

Pipeline zpracuje jen dvě podmínky jedné spojité veličiny. Jiné otázky vyžadují testy
z dřívějších cvičení: podíl nebo tabulku četností (cvičení 3 a 8), více než dvě skupiny
(cvičení 7), vztah dvou veličin (cvičení 9 a 10) nebo shodu metod (cvičení 11). Přehled
volby testu procvičuje sada příkladů 12.

### 5.4 Výsledek testu: odhad, interval a míra účinku

| Test | Statistika | Odhad | Interval spolehlivosti | Míra účinku |
|---|---|---|---|---|
| párový t-test | $t = \bar d/(s_d/\sqrt n)$, $n - 1$ stupňů volnosti | průměr rozdílů $\bar d$ | $\bar d \pm t_{1-\alpha/2}(n-1)\, s_d/\sqrt n$ (`mean_ci`) | $d_z = \bar d/s_d$ |
| Welchův t-test | $t = (\bar x - \bar y)/SE$, Welchovy stupně volnosti | rozdíl průměrů | $(\bar x - \bar y) \pm t_{1-\alpha/2}(\nu)\, SE$ | Cohenovo $d$ se sdruženou směrodatnou odchylkou |
| Wilcoxonův párový test | $T$ ze součtů pořadí $T^+$, $T^-$ | medián rozdílů | pipeline neuvádí (R2) | $d_z$, orientačně |
| Mannův–Whitneyův test | $U_1$ prvního výběru | rozdíl mediánů | pipeline neuvádí (R2) | $U_1/(n_1 n_2)$ |

$SE = \sqrt{s_1^2/n_1 + s_2^2/n_2}$ a stupně volnosti $\nu$ Welchova testu jsou ve
cvičení 5; jednostranný interval má jednu mez nekonečnou (cvičení 3). Wilcoxonův test
vynechá nulové rozdíly (pipeline vypíše, kolik nenulových rozdílů zbylo); statistika je
pro oboustrannou alternativu $\min(T^+, T^-)$, pro jednostrannou $T^+$ (cvičení 7).
Přesné rozdělení pořadové statistiky se použije, když hodnoty nemají shody a je jich
nejvýše 50, jinak normální aproximace s korekcí na spojitost; výpis uvádí, které.

$U_1/(n_1 n_2)$ je podíl dvojic $(x_i, y_j)$, ve kterých je hodnota první podmínky
větší (shoda se počítá jako 1/2): 0,5 znamená žádný posun, 1 úplné oddělení skupin.
Cohenovo $d$ u pořadového testu je jen orientační, protože průměr i směrodatná odchylka
jsou citlivé na odlehlé hodnoty, kvůli kterým se pořadový test volí. Směr všech
rozdílů je podmínka 1 minus podmínka 2 (pořadí v konstantě `CONDITIONS`).

### 5.5 Zpráva studie

Fáze 6 uloží kostru zprávy `graphs/study_report.md` s čísly z výpočtu. Části, které
vyžadují úsudek skupiny, jsou označené `_(doplňte)_`: popis měření, závěr a omezení.
Soubor se přepíše při každém běhu; hotovou zprávu zkopírujte mimo adresář `graphs\`.

Zpráva má oddíly *Otázka a hypotézy*, *Plán a síla*, *Měření*, *Popis dat*, *Volba
testu*, *Výsledek*, *Závěr* a *Omezení a zdroje chyb*. Pro závěr platí:

- výsledek testu se uvádí s odhadem, intervalem spolehlivosti a mírou účinku, ne jen
  p-hodnotou; p-hodnotu menší než 0,001 lze v textu uvést jako $p < 0{,}001$;
- nezamítnutí se formuluje jako „$H_0$ nezamítáme“ a doplní se, jaké účinky interval
  spolehlivosti ještě připouští a jakou sílu měl test pro plánovaný účinek; nikdy
  „podmínky se neliší“ ani „$H_0$ platí“;
- statisticky významný rozdíl nemusí být prakticky významný: rozhoduje velikost odhadu
  vzhledem k přesnosti měření a k účelu otázky;
- závěr platí pro měřenou skupinu a podmínky měření; malý, nenáhodný výběr spolužáků
  nelze zobecnit na populaci;
- omezení: rozsah proti plánu, odchylky od metodiky, zdroje chyb měření, předpoklady
  testu a citlivostní analýza, pokud dala jiný závěr.

Zpráva neobsahuje jména ani jiné údaje, podle kterých lze měřené osoby určit.

## Měření

Mini-studie nemá předepsané měření: téma i měření volí skupina a měří na hodině nebo
v týdnu před cvičením. Skupina, která vlastní téma nemá, změří jedno ze dvou náhradních
témat na hodině, nebo použije vlastní měření z předchozího cvičení (*Měření
z předchozího cvičení*). Obecné zásady (souhlas měřené osoby, anonymizace, kvalita a zápis dat)
uvádí stránka webu předmětu *Praktická měření v průběhu semestru*.

Měří se jen osoby, které s měřením souhlasí; odmítnutí se nezdůvodňuje ani nezapisuje.
Do souboru se zapisuje jen pořadové číslo měření, žádná jména ani jiné údaje, podle
kterých lze osobu určit (ani kombinace údajů, jako je pohlaví a věk v malé skupině).
Téma nesmí vyžadovat údaje o zdraví ani jiné citlivé údaje. Naměřená data se nenahrávají
do repozitáře ani jinam.

### Vlastní téma skupiny

Téma musí splnit tyto podmínky:

- jedna spojitá (nebo jemně odstupňovaná) veličina měřená ve dvou podmínkách;
- měření je bezpečné, nevyžaduje citlivé údaje a jedno měření trvá nejvýše několik
  minut, aby se potřebný rozsah stihl změřit na hodině;
- párový design, pokud lze obě podmínky změřit u téže osoby (pořadí podmínek se střídá,
  aby se nepromítl nácvik nebo únava), jinak dvě nezávislé skupiny s přidělením osob do
  skupin náhodně (hod mincí, los).

Plán studie zapíše skupina do šablony níže (*Šablona plánu studie*) a ukáže ho
vyučujícímu před měřením. Plán má tytéž oddíly jako metodika každého měření ve cvičeních
2–11:

**Otázka a hypotézy (předem).** Otázka, $H_0$, $H_1$ se směrem alternativy, hladina,
uspořádání, pravidlo volby testu (sekce 5.3) a plánovaný účinek s odůvodněním.

**Měření.** Kdo a kolik se měří (potřebný rozsah z fáze 1), pomůcky, postup krok za
krokem, počet pokusů a pravidlo, která hodnota se zapisuje (jedna hodnota na osobu
a podmínku), pořadí podmínek, podmínky k zapsání a bezpečnost.

**Jednotky a očekávaný rozsah.** Jednotka a rozlišení zápisu, rozsah pro kontrolu
zápisu.

**Zdroje chyb.** Chyby měřidla a měřiče, nácvik a únava, ovlivnění měřených osob
navzájem, předpoklady testu, které mohou selhat.

### Náhradní téma A: reakční doba padajícím pravítkem (párový design)

**Otázka a hypotézy (předem).** Otázka zní: *Liší se reakční doba dominantní
a nedominantní ruky?* Reakční doba se měří dráhou, kterou pravítko urazí, než ho měřená
osoba chytí. $H_0$: střední rozdíl dráhy dominantní − nedominantní ruka je nulový,
$H_1$: je různý od nuly; $\alpha = 0{,}05$; pravidlo volby testu podle sekce 5.3;
plánovaný účinek $d_z = 0{,}8$ (ukázková hodnota vstupního skriptu, stanovená bez
pilotního měření).

**Měření na hodině (15 minut).** Dvojice studentů, pravítko dlouhé 30 cm nebo více
s centimetrovou stupnicí, 10–13 měřených osob (potřebný rozsah z fáze 1 je 13 párů).

1. Měřená osoba sedí, předloktí měřené ruky leží na hraně stolu, palec a ukazovák jsou
   od sebe přibližně 2 cm.
2. Měřič drží pravítko svisle za horní konec tak, aby nula byla mezi prsty měřené osoby,
   a bez upozornění ho pustí; měřená osoba ho co nejrychleji chytí.
3. Zapíše se údaj na stupnici v horní hraně palce s rozlišením 0,5 cm. Každá ruka má
   3 pokusy po jednom zkušebním; zapisuje se medián tří pokusů (jedna hodnota na osobu
   a ruku).
4. Pořadí rukou se střídá: osoby s lichým `measurement_id` začínají dominantní rukou,
   osoby se sudým nedominantní.

**Jednotky a očekávaný rozsah.** Dráha pádu v centimetrech s rozlišením 0,5 cm,
obvykle 10–30 cm. Dráze $s$ odpovídá reakční doba $t = \sqrt{2s/g}$ ($g = 9{,}81$ m/s²):
10 cm odpovídá 0,1428 s, 30 cm 0,2473 s. Hodnotu mimo 5–40 cm před zápisem ověřte;
nechycené pravítko se opakuje.

**Zdroje chyb.** Předvídání okamžiku puštění (měřič mění dobu čekání), pohyb ruky
dolů za pravítkem, nácvik během série (proto střídání pořadí rukou), rozdílná poloha
prstů, odečet stupnice. Párový test předpokládá nezávislé osoby: každá osoba přispívá
jedním párem.

**Alternativní způsoby měření.** Reakční test v telefonu nebo na počítači (rozlišení
milisekund, ale vliv zpoždění zařízení), nebo dráha převedená na čas vzorcem výše.
Zvolený způsob zapište do plánu.

Ve vstupním skriptu odpovídá tématu výchozí nastavení: `DESIGN = "paired"`,
`CONDITIONS = ("dominant", "nondominant")`, `VALUE_UNIT = "cm"`.

### Náhradní téma B: odhad 30 s bez hodinek (dvě nezávislé skupiny)

**Otázka a hypotézy (předem).** Otázka zní: *Odhadnou osoby, které v duchu počítají,
třicet sekund jinak než osoby, které nepočítají?* $H_0$: rozdělení odhadů je v obou
skupinách stejné (u t-testu: stejné střední hodnoty), $H_1$: liší se; $\alpha = 0{,}05$;
pravidlo volby testu podle sekce 5.3; plánovaný účinek $d = 0{,}8$ (ukázková hodnota).

**Měření na hodině (15 minut).** Stopky v telefonu, 16 a více osob (potřebný rozsah
z fáze 1 je 25 osob v každé skupině; na hodině se změří, kolik osob je k dispozici,
a nižší síla se uvede ve zprávě).

1. Osoby se rozdělí do skupin hodem mincí: `counting` počítá v duchu „jedna, dva, …“,
   `silent` nepočítá a odhaduje dobu bez počítání.
2. Měřená osoba odloží hodinky a telefon a sedí zády k ostatním. Měřič řekne „teď“
   a spustí stopky; měřená osoba řekne „teď“, až podle ní uplyne 30 s.
3. Zapíše se změřený čas s rozlišením 0,1 s; každá osoba má jeden pokus bez nácviku
   a výsledek se jí sdělí až po skončení měření celé skupiny.

**Jednotky a očekávaný rozsah.** Čas v sekundách s rozlišením 0,1 s, obvykle
15–50 s. Hodnotu mimo 5–90 s před zápisem ověřte.

**Zdroje chyb.** Reakční doba měřiče při spuštění a zastavení stopek, zvuky a pohyb
okolí (tikání, počítání ostatních nahlas), zkušenost s odhadem času (hudba, sport),
osoba, která počítat neměla, ale počítala. Mannův–Whitneyův i Welchův test předpokládají
nezávislé osoby: každá osoba přispívá jednou hodnotou.

**Alternativní způsoby měření.** Odhad jiné doby (10 s, 60 s), nebo párový design: každá
osoba odhaduje dvakrát, jednou s počítáním a jednou bez (pořadí se střídá).

Ve vstupním skriptu nastavte `DESIGN = "independent"`,
`CONDITIONS = ("counting", "silent")`, `VALUE_LABEL = "odhad 30 s"`
a `VALUE_UNIT = "s"`.

### Měření z předchozího cvičení

Místo náhradního tématu může skupina použít vlastní měření, které naměřila v některém
z předchozích cvičení (na praxi nebo na hodině). Data se mezi cvičeními jinak
nepřenášejí; mini-studie je výjimka. Platí tyto podmínky:

- data jsou anonymní jako v původním cvičení (jen pořadové číslo měření) a splňují
  podmínky vlastního tématu: jedna spojitá veličina ve dvou podmínkách, u týchž osob,
  nebo ve dvou nezávislých skupinách; měření s údaji o zdraví nebo s tělesnými mírami
  se nepoužijí;
- otázka je nová, ne tatáž, kterou testovalo původní cvičení; otázka, hypotézy, směr
  alternativy, pravidlo volby testu a plánovaný účinek se zapíšou do plánu studie dřív,
  než skupina data pro mini-studii analyzuje;
- data se přepíšou do šablony `study_template.csv` (*Zápis do Pythonu*) a plán
  v oddílu *Měření* uvede, ze kterého cvičení a měření pocházejí.

Rozsah dat je daný, potřebný rozsah z fáze 1 proto slouží jen k posouzení síly. Skupina
data už jednou zpracovala, proto ve zprávě v oddílu *Omezení a zdroje chyb* uvede, že
otázka vznikla až po jejich prvním zpracování.

### Šablona plánu studie

Zkopírujte šablonu do vlastního souboru (např. `plan.md` mimo adresář `graphs\`)
a vyplňte ji před měřením:

```markdown
# Plán mini-studie

Skupina (bez jmen):
Datum zápisu plánu:

## Otázka a hypotézy
Otázka:
Veličina, jednotka a rozlišení:
Podmínka 1 a podmínka 2 (hodnoty sloupce condition):
H0:
H1 (směr alternativy):
Hladina alfa:

## Uspořádání a pravidlo volby testu
Uspořádání (párové / dvě nezávislé skupiny) a proč:
Pravidlo volby testu: podle README, sekce 5.3 (TEST_RULE = "auto") / pořadový test
předem (TEST_RULE = "rank") a proč:

## Plán a síla
Plánovaný účinek d a jeho odůvodnění:
Požadovaná síla:
Potřebný rozsah (fáze 1):
Kolik jednotek se reálně změří:

## Měření
Původ dat (nové měření / měření z cvičení N):
Pomůcky:
Postup:
Počet pokusů a zapisovaná hodnota:
Pořadí podmínek nebo přidělení do skupin:
Očekávaný rozsah hodnot:
Souhlas a anonymizace:

## Zdroje chyb
```

### Zápis do Pythonu

Zkopírujte šablonu do adresáře `data\own\` pod názvem `study.csv` a doplňte jeden řádek
na hodnotu (desetinná tečka):

```powershell
New-Item -ItemType Directory -Force data\own
Copy-Item data\study_template.csv data\own\study.csv
```

| Sloupec | Obsah | Jednotka |
|---|---|---|
| `measurement_id` | pořadové číslo osoby nebo objektu (žádné jméno); u párového designu stejné číslo v obou podmínkách | — |
| `condition` | název podmínky přesně podle konstanty `CONDITIONS` | — |
| `value` | naměřená hodnota | podle konstanty `VALUE_UNIT` |

Potom na začátku `cviceni_12.py` nastavte `DATA_SOURCE = "own"` a konstanty podle
plánu: `DESIGN`, `CONDITIONS`, `QUESTION`, `VALUE_LABEL`, `VALUE_UNIT`, `ALTERNATIVE`,
`ALPHA`, `TEST_RULE`, `PLANNED_EFFECT` a `TARGET_POWER`. Dokud soubor
`data\own\study.csv` neexistuje nebo nemá žádný datový řádek (jen hlavičku šablony),
pipeline ve fázi 2 vypíše upozornění a pokračuje na syntetické ukázce náhradního tématu
pro zvolený design (`DESIGN = "paired"` téma A, `"independent"` téma B) s podmínkami,
veličinou a jednotkou tohoto tématu. Plán ve fázi 1 se počítá z konstant skupiny;
výsledky fází 3 až 6 a kostra zprávy jsou z ukázky, ne z dat skupiny, a pipeline to
připomene ve fázi 5, ve fázi 6 i na začátku kostry zprávy. Soubor s daty, který
nastavení neodpovídá (chybná hodnota, podmínka nebo pár), se ukázkou nenahrazuje:
pipeline vypíše `[CHYBA DAT]`. Adresář `data\own\` je v `.gitignore`.

Kontrola zpracování: s výchozím nastavením (`DATA_SOURCE = "example"`) vypíše pipeline
pro ukázku tématu A potřebný rozsah 13 párů, párový t-test $t = -3{,}360$,
$p = 0{,}008383$ a průměr rozdílů −1,350 cm.

## Data

Cvičení nepoužívá veřejná data. Syntetické ukázky v `data\` vyrobil skript
`data/make_example.py` (seed 20261213); parametry jsou zvolené jen pro ukázku
a nepředpovídají výsledek měření skupiny:

- `study_paired_example.csv` (téma A): 10 osob, každá oběma rukama, dráha pádu v cm
  (rozlišení 0,5 cm); osobní úroveň z $N(17; 4^2)$, u nedominantní ruky posun +1 cm,
  chyba jednoho měření z $N(0; 1{,}2^2)$;
- `study_independent_example.csv` (téma B): dvě skupiny po 8 osobách, odhad v s
  (rozlišení 0,1 s); skupina `counting` z $N(30; 1{,}5^2)$, skupina `silent`
  24 s plus hodnota z exponenciálního rozdělení se střední hodnotou 6 s (rozdělení
  zešikmené doprava).

## Pokyny k vypracování

### Předpoklad: knihovna spst-lib

1. Zkopírujte své funkce z předchozích cvičení do stubů stejného jména (nahraďte jen
   tělo funkce):
    - `spst_lib\describe.py`: `mean`, `var`, `quantile` (cvičení 2);
    - `spst_lib\intervals.py`: `mean_ci` (cvičení 3);
    - `spst_lib\onesample.py`: `ttest_1samp` (cvičení 4);
    - `spst_lib\tables.py`: `critical_value`, `p_value` (cvičení 5);
    - `spst_lib\twosample.py`: `ttest_ind`, `ttest_rel`, `cohen_d` (cvičení 5);
    - `spst_lib\power.py`: `z_power`, `z_sample_size` (cvičení 6);
    - `spst_lib\nonparametric.py`: `rankdata`, `wilcoxon`, `mannwhitneyu` (cvičení 7).

    Funkce stačí zkopírovat z kteréhokoli cvičení, které je obsahuje (např. `mean`
    a `var` z cvičení 2 nebo z pozdějšího). Celý soubor modulu lze zkopírovat ze
    cvičení uvedeného v závorce; pozdější cvičení nesou jen část funkcí (např.
    `describe.py` ve cvičeních 3–10 nemá `quantile`). Soubor `spst_lib\core.py` tohoto
    cvičení obsahuje přepravky výsledků pro celé soubory ze cvičení 2–7.
2. Spusťte `python -m pytest -v -k "Describe or Intervals or Onesample or Tables or
   Twosample or Power or Nonparametric"`: testy převzatých funkcí mají skončit `XPASS`.

Bez zkopírovaných funkcí pipeline proběhne až do konce, ale fáze, které je volají, se
přeskočí: bez modulu `power` chybí potřebný rozsah a síla, bez modulu `describe` popis
dat a test. Síla při skutečném rozsahu (fáze 3) na popisu dat nezávisí a spočítá se
i bez modulu `describe`.

### Blok 1: `src/plan.py`

**Úkol 1 – funkce `required_sample_size`.** Potřebný rozsah podle sekce 5.2:

1. Poměr rozsahů `ratio` je 0 pro párový design a 1 pro dvě stejně velké skupiny.
2. Knihovně předejte účinek se znaménkem podle alternativy: pro `less` záporný, jinak
   kladný.
3. Výsledek `lib.power.z_sample_size(…)` zaokrouhlete nahoru (`math.ceil`) a vraťte
   jako `int`.

Kontrola: pro párový design, $d = 0{,}8$, sílu 0,8, $\alpha = 0{,}05$ a oboustrannou
alternativu vyjde 13 párů, pro dvě skupiny 25 osob v každé; pro párový design
a alternativu `less` 10 párů. Fáze 1 pak vypíše potřebný rozsah.

**Úkol 2 – funkce `planned_power`.** Síla pro plánovaný účinek při skutečném rozsahu
(`lib.power.z_power`): párový design s poměrem 0, nezávislé skupiny s poměrem
$n_2/n_1$. Kontrola: pro $d = 0{,}8$ a 10 párů vyjde 0,7156, pro dvě skupiny po
8 osobách 0,3596. Fáze 3 pak vypíše sílu pod popisem dat.

### Blok 2: `src/choice.py`

**Úkol 3 – funkce `choose_test`.** Pravidlo ze sekce 5.3: předpoklad normality je pro
skupinu (nebo rozdíly) splněn, když $p > \alpha$, nebo $n \ge 30$ (konstanta
`LARGE_SAMPLE`); p-hodnota `nan` předpoklad nesplňuje. Vraťte klíč `"paired-t"`,
`"wilcoxon"`, `"welch"`, nebo `"mann-whitney"`. Kontrola: párový design s $p = 0{,}7377$
a $n = 10$ dává `"paired-t"`, nezávislé skupiny s p-hodnotami 0,8597 a 0,00001587 a 8
osobami v každé skupině `"mann-whitney"`, tytéž p-hodnoty při 31 osobách ve druhé
skupině `"welch"`. Fáze 4 pak vypíše hlavní test a test citlivostní analýzy a fáze 5 je
provede.

Assert-hinty `# assert  Ověřte, že …` u každé funkce odkomentujte a doplňte jako skutečný
příkaz `assert`.

### Blok 3: vlastní studie

1. Vyplňte plán studie (*Měření*, *Šablona plánu studie*) a nastavte konstanty ve
   vstupním skriptu. Spusťte `python cviceni_12.py` ještě před měřením: fáze 1 vypíše
   potřebný rozsah (s `DATA_SOURCE = "own"` a bez dat proběhnou ostatní fáze na
   syntetické ukázce s upozorněním; jejich výsledky do zprávy nepatří).
2. Změřte data podle plánu a zapište je do `data\own\study.csv`.
3. Spusťte pipeline a zkontrolujte fázi 2 (zdroj `vlastní data (study.csv)` bez
   upozornění na ukázku, počet hodnot, graf `graphs/study.png`).
4. Doplňte kostru zprávy `graphs/study_report.md` (sekce 5.5) a zkopírujte ji mimo
   adresář `graphs\`.

### Experimenty

Každý řádek je samostatná změna konstant ve výchozím `cviceni_12.py`.

| Změna konstant | Co sledovat |
|---|---|
| `ALTERNATIVE = "less"` | potřebný rozsah klesne na 10 párů; jednostranný test $p = 0{,}004192$ (polovina oboustranné), interval $(-\infty;\ -0{,}6136)$ cm |
| `ALTERNATIVE = "greater"` | směr proti datům: $p = 0{,}9958$, $H_0$ nezamítáme, i když oboustranný test zamítá; směr alternativy patří do plánu |
| `PLANNED_EFFECT = 0.5` | potřebný rozsah 32 párů; síla pro $d = 0{,}5$ při 10 párech jen 0,3526 |
| `TARGET_POWER = 0.9` | potřebný rozsah 17 párů |
| `TEST_RULE = "rank"` | hlavním testem je Wilcoxonův párový test ($T = 1{,}5$, $p = 0{,}01463$), citlivostní analýzou párový t-test; funkce `choose_test` se nevolá |
| `ALPHA = 0.01` | potřebný rozsah 19 párů; párový t-test ($p = 0{,}008383$) zamítá i na hladině 0,01 |
| téma B: `DESIGN = "independent"`, `CONDITIONS = ("counting", "silent")`, `VALUE_UNIT = "s"` | normalitu skupiny `silent` test zamítá ($p = 0{,}00001587$, jedna hodnota 50,4 s), hlavní test je Mannův–Whitneyův: $U = 55$, $p = 0{,}01804$; Welchův t-test $p = 0{,}5349$ zamítnutí nepotvrdí |

### Rozšiřující úkoly

Nepovinné úkoly pro ty, kdo mají bloky 1 a 2 hotové. Funkce jsou v `src/extensions.py`;
pipeline je nevolá, ověřují je testy třídy `TestExtensions`:

```powershell
python -m pytest -v -k Extensions
```

Nedoplněný rozšiřující úkol skončí v testech jako `xfailed` a výsledek ostatních testů
neovlivní; chybně doplněný skončí `FAILED`.

**Úkol R1 – funkce `simulated_power`.** Síla skutečného testu simulací (cvičení 6
a 7): v každém z $R$ opakování se vygenerují normální data s plánovaným účinkem
(párový design: rozdíly z $N(d; 1)$, nezávislé skupiny: $N(d; 1)$ a $N(0; 1)$), spočítá
se p-hodnota zadané funkce testu a síla je podíl opakování s $p \le \alpha$. Kontrola:
pro p-hodnotu párového t-testu (`scipy.stats.ttest_rel`), $d = 0{,}8$, 13 párů,
$R = 2000$ a generátor `numpy.random.default_rng(0)` vyjde 0,7730; přesná síla t-testu je
0,7543 a rozdíl je 1,9násobek Monte Carlo chyby $\sqrt{p(1-p)/R} = 0{,}009626$.
Z-aproximace (`z_power`) dává při 13 párech sílu 0,8224 a sílu t-testu nadhodnocuje.

**Úkol R2 – funkce `bootstrap_median_ci`.** Percentilový bootstrapový interval
(cvičení 3) pro odhad pořadového testu, který pipeline uvádí bez intervalu: medián
rozdílů (párový design), nebo rozdíl mediánů (nezávislé skupiny, výběry s vracením
z každé skupiny zvlášť). Kontrola: s generátorem `numpy.random.default_rng(0)`
a 9999 výběry vyjde pro ukázku tématu A 95% interval $(-2{,}5;\ -0{,}5)$ cm, pro
ukázku tématu B $(2{,}3975;\ 7)$ s. Bootstrapové mediány dat s rozlišením
0,5 cm nebo 0,1 s nabývají jen několika hodnot; mez je jedna z nich, nebo leží mezi
dvěma sousedními (lineární interpolace kvantilu).

## Lokální testování

```powershell
python -m pytest -v
```

| Třída testů | Co testuje |
|---|---|
| `TestSettings` | konstanty nastavení: výchozí hodnoty, odmítnutí neplatných hodnot se jménem konstanty |
| `TestData` | šablona, obě syntetické ukázky a jejich skript, načtení vlastních dat, ukázka s upozorněním místo chybějícího nebo prázdného souboru skupiny, chybné soubory (hodnoty, podmínky, páry, opakovaná čísla) |
| `TestCore` | kontroly vstupů v `spst_lib/core.py` |
| `TestDescribe`, `TestIntervals`, `TestOnesample`, `TestTables`, `TestTwosample`, `TestPower`, `TestNonparametric` | zkopírované funkce knihovny (předpoklad) proti `scipy.stats`, `statsmodels` a uloženým hodnotám |
| `TestPlan` | potřebný rozsah a síla (úkoly 1 a 2) proti `statsmodels` |
| `TestChoice` | pravidlo volby testu (úkol 3) včetně hraničních případů |
| `TestAnalysis` | popis dat a testy na obou ukázkách proti `scipy.stats`, jednostranné intervaly |
| `TestReport` | formát čísel a kostra zprávy (i s upozorněním na ukázku) |
| `TestExtensions` | rozšiřující úkoly R1 a R2 (nepovinné) |
| `TestPipeline` | vstupní skript: oba designy, chybějící vlastní data (ukázka s upozorněním), chybné podmínky, přeskočení přesně závislých fází při nedokončené funkci |

Testy nedokončených úkolů a testy pipeline, které potřebují doplněné funkce, jsou
označené `xfail`; po doplnění úkolů test projde (`XPASS`). `FAILED` znamená chybný
výsledek. `ERROR` znamená, že se test nespustil, protože se nenačetl modul (např.
syntaktická chyba ve zkopírovaném souboru knihovny; `python cviceni_12.py` ji vypíše jako
`[CHYBA IMPORTU]` s číslem řádku). Testy porovnávají výsledky s hotovými funkcemi
`scipy.stats` a `statsmodels` a s hodnotami v `test_data/reference_cv12.npz` (relativní
tolerance $10^{-10}$). Spusťte také `python cviceni_12.py` a ověřte, že nevypíše žádnou
hlášku `[NENI HOTOVO]` ani `[CHYBA …]`.

Očekávané výsledky výchozí konfigurace (4 platné číslice; ukázka tématu A, seed
20261213):

| Fáze | Veličina | Výsledek |
|---|---|---|
| 1 | potřebný rozsah, $d = 0{,}8$, síla 0,8 | 13 párů |
| 3 | dominantní / nedominantní ruka, $n = 10$ | průměr 18,50 / 19,85 cm, směrodatná odchylka 4,978 / 5,672 cm; rozdíly: průměr −1,350 cm, směrodatná odchylka 1,270 cm, medián −1,000 cm |
| 3 | síla pro $d = 0{,}8$ při 10 párech | 0,7156 |
| 4 | Shapirův–Wilkův test rozdílů | $p = 0{,}7377$, hlavní test párový t-test |
| 5 | párový t-test | $t = -3{,}360$, 9 stupňů volnosti, $p = 0{,}008383$; 95% interval $(-2{,}259;\ -0{,}4412)$ cm; $d_z = -1{,}063$ |
| 5 | Wilcoxonův párový test (citlivostní) | 9 nenulových rozdílů z 10, normální aproximace (shody); $T = 1{,}5$, $p = 0{,}01463$; medián rozdílů −1,000 cm |

Interpretace. Na syntetické ukázce chytá nedominantní ruka pravítko v průměru
o 1,350 cm později (95% interval 0,4412 až 2,259 cm), párový t-test $H_0$ zamítá
($p = 0{,}008383$) a Wilcoxonův test závěr potvrzuje. Účinek $d_z = -1{,}063$ je velký,
ale 10 párů je méně, než plán požadoval (13), a síla pro plánovaný účinek byla jen
0,7156. Dráze 18,50 cm odpovídá reakční doba 0,1942 s, dráze 19,85 cm 0,2012 s (sekce
*Měření*, téma A); zda je takový rozdíl prakticky významný, posoudí zpráva. Čísla patří syntetickým datům a nic
neříkají o výsledku měření skupiny.

## Příklady k procvičení

K cvičení patří sada příkladů
[Sada 12: Souhrnná volba testu](../../examples/ex12_mini_study.md) ve dvou variantách:
*Varianta A – na papíře* (volba testu, hypotéz a předpokladů ve scénářích a ruční
výpočet s kalkulačkou a tabulkami) a *Varianta B – v Pythonu* (analýza zadaných dat
knihovnou `spst_lib`).

## Zdroje

- Konvence funkcí: dokumentace `scipy.stats.shapiro`, `scipy.stats.ttest_rel`,
  `scipy.stats.ttest_ind`, `scipy.stats.wilcoxon`, `scipy.stats.mannwhitneyu`,
  `scipy.stats.bootstrap` a `statsmodels.stats.power` (verze v `requirements.txt`).
- Metodika náhradních témat: materiály předmětu SPST.
