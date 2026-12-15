# Sada 4: Jednovýběrové testy

> K řešení jsou potřeba statistické tabulky: kvantily Studentova t-rozdělení
> a rozdělení χ².

Sada navazuje na cvičení 4. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily a kritické hodnoty na 3 desetinná místa jako ve
statistických tabulkách, mezivýsledky nezaokrouhlujte. Hladina významnosti je
$\alpha = 0{,}05$, pokud zadání neříká jinak. U každého testu nejprve stanovte hypotézy
a směr alternativy, teprve potom počítejte.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| součet čtverců odchylek | $\sum (x_i - \bar x)^2 = \sum x_i^2 - (\sum x_i)^2/n$; $s^2 = \sum (x_i - \bar x)^2/(n-1)$ |
| t-test, $H_0\colon \mu = \mu_0$ | $t = (\bar x - \mu_0)/(s/\sqrt n)$, $n - 1$ stupňů volnosti |
| χ² test, $H_0\colon \sigma^2 = \sigma_0^2$ | $\chi^2 = (n-1)s^2/\sigma_0^2$, $n - 1$ stupňů volnosti |
| míra účinku | $d = (\bar x - \mu_0)/s$; pro rozptyl $s^2/\sigma_0^2$ |
| rozhodnutí | $H_0$ zamítáme, když statistika leží v kritickém oboru, hodnota z $H_0$ neleží v intervalu spolehlivosti se stejným směrem, nebo $p \le \alpha$ |

### Příklad 1: Skok vysoký

Aspirantka na světový rekord ve skoku vysokém udává, že při 10 pokusech na tréninku
skákala následující výšky (v metrech):

2,0; 1,8; 2,1; 2,4; 1,9; 2,1; 2,0; 1,8; 2,3; 2,2

Tyto hodnoty pocházejí z normálního rozdělení $N(\mu, \sigma^2)$. Tabulky říkají, že její
dosavadní výsledky mají střední hodnotu $\mu_0 = 1{,}95$ m. Ověřte, zda se forma
atletky před dalšími závody změnila.

1. Stanovte nulovou a alternativní hypotézu a zdůvodněte směr alternativy.
2. Rozhodněte třemi cestami: kritickým oborem, intervalem spolehlivosti a p-hodnotou
   (z tabulek stačí určit, mezi kterými hodnotami p-hodnota leží).
3. Uveďte míru účinku $d$ a slovní závěr.

### Příklad 2: Volba směru alternativy

V původní verzi úlohy z příkladu 1 se kromě oboustranné alternativy testovala také
levostranná alternativa $H_1\colon \mu < \mu_0$.

1. Jaké otázce levostranná alternativa odpovídá? Odpovídá zadání příkladu 1?
2. Ze statistiky $t$ z příkladu 1 určete p-hodnotu levostranného testu (z tabulek
   odhadem).
3. Kolega navrhuje: „Průměr vyšel nad hodnotou $\mu_0$, použijme tedy pravostrannou
   alternativu, její p-hodnota je poloviční.“ Proč je tento postup chybný? Jakou
   skutečnou pravděpodobnost chyby I. druhu má pravidlo „stranu alternativy zvolit
   podle průměru a testovat na hladině $\alpha$“?

### Příklad 3: Střelba na terč

Při střeleckém tréninku se vyhodnocuje, jak konstantní výkon atlet předvádí pomocí
kritéria rozptylu střel na terči. Trenér ze zkušenosti ví, že by rozptyl vzdáleností od
středu terče neměl přesáhnout 380 mm². Výběrový rozptyl střelce na 15 ranách činil
680 mm². Za předpokladu, že bylo všech 15 střel z normálního rozdělení, rozhodněte, zda
je nutné upravit tréninkovou strategii.

1. Stanovte hypotézy a zdůvodněte směr alternativy.
2. Rozhodněte třemi cestami (kritický obor, interval spolehlivosti pro $\sigma^2$,
   p-hodnota z tabulek odhadem).
3. Rozhodněte také s oboustrannou alternativou a obě rozhodnutí porovnejte.

### Příklad 4: Skok z místa

Skupina naměřila délku skoku z místa u osmi dobrovolníků (v centimetrech):

205; 198; 221; 189; 214; 230; 207; 219

Před měřením vyučující zapsal na tabuli otázku: „Skáče skupina v průměru dál než
200 cm?“ Předpokládejte normální rozdělení délek skoku.

1. Stanovte hypotézy a proveďte t-test třemi cestami.
2. Načrtněte hustotu rozdělení statistiky při platné $H_0$, vyznačte kritický obor
   a polohu pozorované statistiky.

### Příklad 5: Hod na terč

Jeden dobrovolník hodil desetkrát papírovou koulí na terč ze vzdálenosti 3 m. Vzdálenosti
dopadu od středu terče (v centimetrech):

12; 31; 8; 25; 40; 18; 27; 5; 22; 35

Před měřením byl zapsán požadavek na rozptyl $\sigma_0^2 = 100$ cm² a otázka: „Je hráč
méně přesný, než požaduje zadání?“

1. Stanovte hypotézy a rozhodněte χ² testem rozptylu (kritický obor a p-hodnota
   z tabulek odhadem).
2. Posuďte předpoklad normality u vzdáleností od středu terče.

### Příklad 6: Výstup programu

Program vypsal pro data Diabetes (BMI pacientů) tento výsledek jednovýběrového t-testu:

```text
H0: mu = 25 kg/m², H1: mu > 25 kg/m² (alternative = greater), alfa = 0.05
n = 442, průměr = 26.38 kg/m², s = 4.418 kg/m²
t = 6.547, df = 441, p = 8.189e-11
95% IS pro mu: (26.03; inf) kg/m²
```

1. Formulujte závěr testu včetně odhadu, intervalu spolehlivosti, míry účinku $d$
   a předpokladů testu.
2. Proč má interval spolehlivosti horní mez nekonečno?
3. Spočítejte statistiku $t$ z vypsaných hodnot $n$, $\bar x$ a $s$. Proč se mírně liší
   od vypsané hodnoty?
4. Vyplývá z výsledku, že většina pacientů má nadváhu?

### Příklad 7: Výroky o p-hodnotě

Rozhodněte, zda jsou výroky pravdivé, a nepravdivé opravte.

1. p-hodnota 0,03 znamená, že $H_0$ platí s pravděpodobností 0,03.
2. Platí-li $H_0$ a má-li statistika spojité rozdělení, je p-hodnota rovnoměrně
   rozdělená na intervalu $(0;\ 1)$.
3. Když test na hladině 0,05 nezamítne $H_0\colon \mu = \mu_0$, je prokázáno, že
   $\mu = \mu_0$.
4. Při $p = 0{,}03$ test zamítá $H_0$ na hladině 0,05, ale ne na hladině 0,01.
5. Pokud oboustranný 95% interval spolehlivosti pro $\mu$ obsahuje $\mu_0$, oboustranný
   t-test na hladině 0,05 hypotézu $H_0\colon \mu = \mu_0$ nezamítne.

### Příklad 8: Simulace p-hodnot

Student simuloval 10 000 výběrů rozsahu 10 při platné $H_0$ a u každého provedl
oboustranný t-test na hladině 0,05. Obrázek ukazuje histogramy p-hodnot pro výběry
z normálního rozdělení (vlevo) a z exponenciálního rozdělení (vpravo).

![Histogramy simulovaných p-hodnot](figures/ex04_pvalues.png)

1. Kolik zamítnutí $H_0$ očekáváte, drží-li test hladinu? Jaká je směrodatná odchylka
   počtu zamítnutí?
2. U normálních dat napočítal 479 zamítnutí. Je výsledek v souladu s tím, že test drží
   hladinu?
3. U exponenciálních dat napočítal 986 zamítnutí. Co z toho plyne pro použití t-testu?

### Příklad 9: Volba testu

Ke každé situaci přiřaďte vhodný test.

1. Liší se průměrná hmotnost balení od hodnoty uvedené výrobcem?
2. Mají dvě nezávislé skupiny pacientů stejný rozptyl krevního tlaku?
3. Změnil se krevní tlak týchž pacientů po léčbě?
4. Je rozptyl měření přístroje větší, než udává výrobce?
5. Liší se průměrná reakční doba dvou nezávislých skupin?

### Příklad 10: Levostranný test rozptylu

Výběr rozsahu $n = 54$ z normálního rozdělení má součet hodnot $\sum x_i = 479$
a součet čtverců hodnot $\sum x_i^2 = 5034{,}5$. Testujte $H_0\colon \sigma^2 = 16$
proti levostranné alternativě $H_1\colon \sigma^2 < 16$.

1. Spočítejte výběrový rozptyl $s^2$.
2. Rozhodněte kritickým oborem a intervalem spolehlivosti pro $\sigma^2$ se stejným
   směrem jako alternativa. U p-hodnoty stačí z tabulek určit, zda je menší než $\alpha$.
   Neuvádějí-li tabulky kvantil pro potřebný počet stupňů volnosti, interpolujte lineárně
   mezi nejbližšími uvedenými.
3. Rozhodovací pravidlo „$H_0$ zamítáme, když statistika leží v kritickém oboru
   a zároveň je p-hodnota menší než $\alpha$“ obsahuje nadbytečnou podmínku. Vysvětlete
   proč a zapište pravidlo správně, včetně hranice.

