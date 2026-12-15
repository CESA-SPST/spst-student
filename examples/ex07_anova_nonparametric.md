# Sada 7: ANOVA a neparametrické testy

> K řešení jsou potřeba statistické tabulky: kvantily rozdělení F, rozdělení χ²,
> normovaného normálního rozdělení a studentizovaného rozpětí a kritické hodnoty
> Wilcoxonova testu a Mannova–Whitneyova testu.

Sada navazuje na cvičení 7. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily a kritické hodnoty na 3 desetinná místa jako ve
statistických tabulkách, mezivýsledky nezaokrouhlujte. Hladina významnosti je
$\alpha = 0{,}05$ a alternativa oboustranná, pokud zadání neříká jinak. Hypotézy
a směr alternativy stanovte dříve, než začnete počítat, a u každého testu uveďte jeho
předpoklady.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| součty čtverců | $SS_A = \sum_j n_j(\bar x_j - \bar x)^2$, $SS_E = \sum_j (n_j - 1)s_j^2$, $SS_T = SS_A + SS_E$ |
| tabulka ANOVA | $MS_A = SS_A/(k - 1)$, $MS_E = SS_E/(N - k)$, $F = MS_A/MS_E$; zamítá se pro $F \ge F_{1-\alpha;\,k-1,\,N-k}$ |
| míra účinku | $\eta^2 = SS_A/SS_T$ |
| Tukeyho metoda (stejná $n$ ve skupinách) | dvojice se liší, když $\lvert \bar x_i - \bar x_j \rvert \ge q_{1-\alpha;\,k,\,N-k}\sqrt{MS_E/n}$ |
| pořadí se shodami | shodné hodnoty dostanou průměr pořadí; korekční součet $\sum (t^3 - t)$ přes skupiny shod |
| znaménkový test | $k$ kladných z $n$ nenulových rozdílů má při $H_0$ rozdělení $\mathrm{Bi}(n;\ 0{,}5)$ |
| Wilcoxonův test | $T^+$, $T^-$ = součty pořadí $\lvert d_i \rvert$ kladných a záporných rozdílů, $T = \min(T^+, T^-)$; zamítá se pro $T \le T_{\alpha;\,n}$ |
| normální aproximace Wilcoxonova testu | $E(T^+) = n(n+1)/4$, $D(T^+) = n(n+1)(2n+1)/24$, $z = (\lvert T^+ - E(T^+) \rvert - 0{,}5)/\sqrt{D(T^+)}$ |
| Mannův–Whitneyův test | $U_1 = R_1 - n_1(n_1+1)/2$, $U_2 = n_1 n_2 - U_1$, $U = \min(U_1, U_2)$; zamítá se pro $U \le U_{\alpha;\,n_1,\,n_2}$ |
| Kruskalův–Wallisův test | $H = \dfrac{12}{N(N+1)}\sum_j \dfrac{R_j^2}{n_j} - 3(N+1)$, $C = 1 - \dfrac{\sum (t^3 - t)}{N^3 - N}$, statistika $H/C$ má přibližně rozdělení $\chi^2(k - 1)$ |

### Příklad 1: Pořadí se shodami

Sedm osob řešilo stejný hlavolam; doby řešení v minutách jsou 14, 11, 14, 17, 11, 14
a 20.

1. Přidělte hodnotám pořadí (shodám průměrné pořadí) ve stejném pořadí, v jakém jsou
   zapsané, a ověřte součet pořadí.
2. Spočítejte korekční součet $\sum (t^3 - t)$.
3. Které pořadí by dostala doba 14 minut, kdyby se shody řešily náhodným pořadím místo
   průměru? Proč se pro pořadové testy používá průměrné pořadí?

### Příklad 2: Krevní tlak bez předpokladu normality

Vraťte se k datům příkladu 4 ze sady 5: systolický tlak osmi pacientů před léčbou a po
ní (v mmHg) dal u pacientů 1 až 8 rozdíly před − po

$$d_i:\quad 7,\ 2,\ 9,\ {-1},\ 12,\ 5,\ 8,\ 3.$$

Předpoklad normálního rozdělení rozdílů nechcete ověřovat.

1. Proveďte znaménkový test s přesnou p-hodnotou.
2. Proveďte Wilcoxonův test: spočítejte $T^+$ a $T^-$, rozhodněte pomocí kritické
   hodnoty a spočítejte přesnou p-hodnotu.
3. Spočítejte p-hodnotu Wilcoxonova testu normální aproximací s korekcí na spojitost.
4. Porovnejte závěry obou testů se závěrem párového t-testu z příkladu 4 sady 5. Čím se
   liší předpoklady a proč vycházejí p-hodnoty různě?

### Příklad 3: Doba hojení (Mannův–Whitneyův test)

Doba hojení odřeniny (dny) u pěti pacientů léčených novou mastí a šesti pacientů
léčených standardní mastí:

| mast | doba hojení (dny) |
|---|---|
| nová | 8, 11, 9, 14, 7 |
| standardní | 13, 16, 12, 18, 15, 10 |

1. Stanovte hypotézy a předpoklady Mannova–Whitneyova testu.
2. Přidělte společná pořadí, spočítejte $R_1$, $U_1$, $U_2$ a rozhodněte pomocí kritické
   hodnoty.
3. Program spočítal přesnou p-hodnotu 0,05195. Je to v souladu s vaším rozhodnutím?
   Formulujte závěr.

### Příklad 4: ANOVA ze souhrnných statistik

Tři metody výuky se porovnávaly na třech skupinách po pěti studentech. Body
v závěrečném testu:

| metoda | $n_j$ | $\bar x_j$ | $s_j^2$ |
|---|---|---|---|
| A | 5 | 12 | 5,5 |
| B | 5 | 15 | 6,25 |
| C | 5 | 17 | 7,5 |

1. Sestavte tabulku ANOVA a rozhodněte o shodě středních hodnot.
2. Spočítejte $\eta^2$ a vysvětlete, co vyjadřuje.
3. Tukeyho metodou rozhodněte, které dvojice metod se liší.

### Příklad 5: ANOVA ze surových dat

Počet správně vyřešených úloh v testu u studentů tří skupin, které se připravovaly
různým způsobem (čtyři studenti v každé skupině):

| skupina | hodnoty |
|---|---|
| samostudium | 6, 8, 7, 9 |
| konzultace | 10, 12, 11, 15 |
| online kurz | 8, 9, 7, 8 |

1. Spočítejte průměry a součty čtverců odchylek uvnitř skupin.
2. Sestavte tabulku ANOVA, rozhodněte a spočítejte $\eta^2$.
3. Posuďte předpoklady analýzy rozptylu.

### Příklad 6: Kruskalův–Wallisův test

Na datech příkladu 5 proveďte Kruskalův–Wallisův test.

1. Přidělte všem 12 hodnotám společná pořadí a spočítejte součty pořadí ve skupinách.
2. Spočítejte $H$, korekci na shody a statistiku $H/C$; rozhodněte.
3. Porovnejte závěr s analýzou rozptylu.

### Příklad 7: Neúplná tabulka ANOVA

Studie porovnávala čtyři diety, každou u šesti osob; sledoval se úbytek hmotnosti.
Z výstupu programu zbylo jen $SS_A = 42{,}6$ a $SS_T = 120{,}6$.

1. Doplňte celou tabulku ANOVA (SS, df, MS, F).
2. Rozhodněte o shodě středních hodnot a spočítejte $\eta^2$.
3. Může se stát, že F-test zamítne $H_0$ a Tukeyho metoda neodliší žádnou dvojici?

### Příklad 8: Volba testu

Ke každé situaci zvolte test a uveďte jeho předpoklady.

1. Spokojenost s výukou na stupnici 1 až 5 u studentů tří oborů (různí studenti).
2. Reakční doba týchž 12 osob ve třech situacích (ráno, odpoledne, večer).
3. Hmotnost novorozenců ve čtyřech porodnicích, v každé přes 100 dětí, rozdělení
   přibližně normální, výběrové směrodatné odchylky 410, 430, 455 a 980 g.
4. Rozdíl doby běhu na 1 km před tréninkem a po něm u 10 osob; rozdíly jsou silně
   zešikmené a jeden je odlehlý.
5. Počet bodů ve dvou nezávislých skupinách po 40 studentech, rozdělení přibližně
   normální se stejným rozptylem.

