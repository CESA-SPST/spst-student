# Sada 6: Síla testu a mnohonásobné testování

> K řešení jsou potřeba statistické tabulky: distribuční funkce a kvantily normovaného
> normálního rozdělení. Pravděpodobnosti binomického rozdělení se počítají kalkulačkou.

Sada navazuje na cvičení 6. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily a kritické hodnoty na 3 desetinná místa jako ve
statistických tabulkách, mezivýsledky nezaokrouhlujte. Hladina významnosti je
$\alpha = 0{,}05$, pokud zadání neříká jinak. Hypotézy a směr alternativy stanovte
dříve, než začnete počítat.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| síla oboustranného z-testu, $d = \delta/\sigma$ | $1 - \beta = 1 - \Phi(z_{1-\alpha/2} - d\sqrt n) + \Phi(-z_{1-\alpha/2} - d\sqrt n)$ |
| síla pravostranného z-testu | $1 - \beta = 1 - \Phi(z_{1-\alpha} - d\sqrt n)$ |
| rozsah výběru pro sílu $1 - \beta$ | $n = \left((z_{1-\alpha/2} + z_{1-\beta})/d\right)^2$, zaokrouhlit nahoru; dva výběry po $n$: $n = 2\left((z_{1-\alpha/2} + z_{1-\beta})/d\right)^2$ |
| Monte Carlo chyba podílu $\hat p$ z $N$ replikací | $\sqrt{\hat p(1 - \hat p)/N}$ |
| binomické rozdělení $\mathrm{Bi}(n; \pi)$ | $P(X = k) = \binom{n}{k}\pi^k(1-\pi)^{n-k}$ |
| FWER $m$ nezávislých testů, všechny $H_0$ platí | $1 - (1 - \alpha)^m$ |
| Bonferroni | $\tilde p_i = \min(1,\ m\,p_i)$ |
| Holm, $p_{(1)} \le \dots \le p_{(m)}$ | porovnání $p_{(j)}$ s $\alpha/(m - j + 1)$ od nejmenší p-hodnoty do prvního nezamítnutí |
| Benjamini–Hochberg | největší $j$ s $p_{(j)} \le j\alpha/m$; zamítá se $j$ nejmenších p-hodnot |

### Příklad 1: Chyby testu a síla

Rozhodněte, zda je výrok pravdivý, a nepravdivý výrok opravte.

1. Chyba I. druhu nastane, když test nezamítne nepravdivou nulovou hypotézu.
2. Pravděpodobnost chyby I. druhu volíme předem; je to hladina významnosti $\alpha$.
3. Síla testu je pravděpodobnost, že test zamítne $H_0$, když $H_0$ platí.
4. Studie s 8 osobami nezamítla $H_0$ ($p = 0{,}31$). Tím je prokázáno, že lék nemá
   žádný účinek.
5. Při stejném rozsahu výběru a stejném účinku zvětší přísnější hladina
   $\alpha = 0{,}01$ sílu testu.
6. Síla závisí na skutečné velikosti účinku, proto se rozsah výběru plánuje pro
   nejmenší účinek, který má praktický význam.

### Příklad 2: Síla z-testu

Doba reakce na podnět má směrodatnou odchylku $\sigma = 10$ ms. Nový způsob tréninku má
dobu reakce zkrátit; za prakticky významné se považuje zkrácení o $\delta = 5$ ms.
Plánuje se změřit $n = 25$ osob a testovat $H_0\colon \mu = \mu_0$ z-testem.

1. Spočítejte standardizovaný účinek $d$ a sílu oboustranného testu na hladině
   $\alpha = 0{,}05$. Jaká je pravděpodobnost chyby II. druhu?
2. Spočítejte sílu jednostranného testu ve směru zkrácení doby reakce. Proč je větší?

### Příklad 3: Rozsah výběru

Obrázek ukazuje sílu oboustranného z-testu na hladině 0,05 v závislosti na rozsahu
výběru pro tři standardizované účinky.

![Síla oboustranného z-testu v závislosti na rozsahu výběru](figures/ex06_power_curve.png)

1. Odečtěte z obrázku přibližný rozsah výběru pro sílu 0,8 při $d = 0{,}3$; $0{,}5$
   a $0{,}8$.
2. Spočítejte přesně rozsah pro $d = 0{,}5$ a sílu 0,8 a pro sílu 0,9.
3. Jak závisí potřebný rozsah na účinku $d$? Kolikrát více měření je třeba, když se
   účinek zmenší na polovinu?
4. Porovnávají se dvě skupiny po $n$ osobách ($\delta = 3$ ms, $\sigma = 10$ ms). Kolik
   osob je potřeba v každé skupině pro sílu 0,9?

### Příklad 4: Síla t-testu simulací

Situace z příkladu 2 se ověřila simulací: 2000krát se vygeneroval výběr 25 hodnot
z normálního rozdělení se střední hodnotou o 5 ms menší než $\mu_0$ a se směrodatnou
odchylkou 10 ms a na každém výběru se provedl oboustranný jednovýběrový t-test na hladině
0,05. Test zamítl $H_0$ v 1320 případech. Přesná síla t-testu (z necentrálního
t-rozdělení) je 0,6697.

1. Odhadněte sílu t-testu a Monte Carlo chybu odhadu.
2. Je výsledek simulace v souladu s přesnou silou? A se sílou z-testu z příkladu 2?
3. Proč má t-test menší sílu než z-test?

### Příklad 5: Binomický test a skutečná hladina

Student hodil 15krát mincí a padlo 12 líců. Je mince férová? Rozhodněte oboustranným
binomickým testem na hladině 0,05.

1. Stanovte hypotézy a spočítejte p-hodnotu.
2. Určete kritický obor testu a jeho skutečnou hladinu.
3. Hodí-li každý z 20 studentů 15krát férovou mincí, kolik zamítnutí $H_0$ se čeká
   a jaká je pravděpodobnost, že $H_0$ bude zamítnuta aspoň u jednoho studenta?

### Příklad 6: Bonferroni, Holm a Benjamini–Hochberg

Studie testovala účinek tréninku na šest různých veličin a dostala p-hodnoty
0,001; 0,008; 0,012; 0,030; 0,041 a 0,20.

1. Jaká je pravděpodobnost aspoň jednoho chybného zamítnutí, kdyby všech šest nulových
   hypotéz platilo a testy byly nezávislé a bez korekce?
2. Které hypotézy zamítne Bonferroniho korekce, Holmova metoda a metoda
   Benjaminiho–Hochberga (FWER, resp. FDR 0,05)?
3. Spočítejte upravené p-hodnoty Holmovy metody.

### Příklad 7: Kolik objevů je falešných?

Laboratoř testuje 1000 genů, každý na hladině 0,05 bez korekce. Skutečný účinek má
100 genů a pro ně má test sílu 0,8.

1. Kolik zamítnutí se čeká celkem a kolik z nich je chybných?
2. Jaký je čekaný podíl chybných objevů mezi všemi zamítnutími?
3. Kterou korekci zvolíte, má-li být podíl chybných objevů nejvýše 0,05, a proč ne
   Bonferroniho?

### Příklad 8: p-hacking

Výzkumník změřil čtyři nezávislé veličiny (čas, tep, únava, nálada). Účinek nemá žádná
z nich. Publikoval jen veličinu, u které vyšlo $p = 0{,}03$, a napsal, že je výsledek
významný na hladině 0,05.

1. Jaká je pravděpodobnost, že aspoň jeden ze čtyř testů vyjde významný?
2. Jaká je upravená p-hodnota publikovaného výsledku podle Bonferroniho korekce a jaký je
   závěr?
3. Výzkumník měl původně změřit 20 osob. Po 20 měřeních test nevyšel, proto měřil dál
   a testoval po každých pěti dalších osobách, dokud nevyšlo $p \le 0{,}05$. Je hlášená
   hladina 0,05 správná? Jak se p-hackingu bránit?

