# Sada 9: Korelace

> K řešení jsou potřeba statistické tabulky: kvantily Studentova t-rozdělení
> a normovaného normálního rozdělení.

Sada navazuje na cvičení 9. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily a kritické hodnoty na 3 desetinná místa jako ve
statistických tabulkách, mezivýsledky nezaokrouhlujte. Hladina významnosti je
$\alpha = 0{,}05$, pokud zadání neříká jinak. U každého testu nejprve stanovte hypotézy
a směr alternativy a teprve potom počítejte.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| Pearsonův koeficient ze součtů | $r = \frac{S_{xy}}{\sqrt{S_{xx} S_{yy}}}$, kde $S_{xy} = n\sum x_i y_i - \sum x_i \sum y_i$, $S_{xx} = n\sum x_i^2 - \left(\sum x_i\right)^2$, $S_{yy} = n\sum y_i^2 - \left(\sum y_i\right)^2$ |
| test $H_0\colon \rho = 0$ | $t = \frac{r\sqrt{n-2}}{\sqrt{1-r^2}}$, $n - 2$ stupňů volnosti |
| kritická hodnota $r$ | $r_{\mathrm{krit}} = t_{\mathrm{krit}}/\sqrt{n - 2 + t_{\mathrm{krit}}^2}$ |
| Spearmanův koeficient | Pearsonův koeficient pořadí (shody dostanou průměrné pořadí); bez shod $r_S = 1 - \frac{6\sum d_i^2}{n(n^2-1)}$ |
| interval přes Fisherovu z | $z = \operatorname{artanh} r$, $\mathrm{SE} = 1/\sqrt{n-3}$, meze $\tanh\left(z \pm z_{1-\alpha/2}\,\mathrm{SE}\right)$ |
| parciální korelace | $r_{xy\cdot z} = \frac{r_{xy} - r_{xz}\, r_{yz}}{\sqrt{\left(1 - r_{xz}^2\right)\left(1 - r_{yz}^2\right)}}$, test se $n - 3$ stupni volnosti |
| regrese k průměru | očekávaná hodnota druhého měření $\mu + \rho\,(x_1 - \mu)$ |

### Příklad 1: Bodové grafy a tvrzení o korelaci

![Čtyři bodové grafy A až D](figures/ex09_scatter.png)

1. Přiřaďte grafům A–D výběrové korelační koeficienty 0,95; 0,3; −0,6 a 0.
2. Rozhodněte, zda jsou tvrzení pravdivá, a odpověď zdůvodněte.
    1. Korelační koeficient 0 znamená, že proměnné jsou nezávislé.
    2. Když se výška převede z centimetrů na metry, korelace výšky s hmotností se změní.
    3. Koeficient $r = -0{,}6$ vyjadřuje silnější lineární vztah než $r = 0{,}3$.
    4. V obcích s větším počtem hnízdících čápů se rodí více dětí, tedy počet čápů
       ovlivňuje porodnost.
    5. Když je korelace dvou veličin kladná v každé ze dvou skupin, je kladná i ve
       spojených datech.

### Příklad 2: Příprava a výsledek testu (součty)

U 12 studentů byl zaznamenán počet hodin přípravy $x$ a počet bodů z testu $y$
(0–50 bodů). Kalkulačka vypsala součty $\sum x_i = 91$, $\sum y_i = 362$,
$\sum x_i^2 = 829$, $\sum y_i^2 = 11\,424$, $\sum x_i y_i = 2913$. Otázka zní:
„Souvisí počet bodů s délkou přípravy?“

1. Spočítejte Pearsonův korelační koeficient.
2. Stanovte hypotézy a otestujte je (kritický obor pro $t$ i pro $r$, p-hodnota
   z tabulek odhadem).
3. Jaký podíl rozptylu bodů je lineárně spojen s délkou přípravy?

### Příklad 3: Spánek a chyby v testu pozornosti

Sedm osob uvedlo délku spánku před testem pozornosti (v hodinách) a test zaznamenal počet
chyb:

| Osoba | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| spánek (h) | 5 | 6,5 | 7 | 8 | 5,5 | 9 | 6 |
| počet chyb | 14 | 9 | 11 | 6 | 12 | 7 | 10 |

Otázka zní: „Dělají osoby, které spaly déle, méně chyb?“

1. Spočítejte Pearsonův koeficient a otestujte vhodnou jednostrannou hypotézu (kritický
   obor, p-hodnota z tabulek odhadem).
2. Spočítejte Spearmanův koeficient a porovnejte ho s Pearsonovým.

### Příklad 4: Shoda dvou porotců (pořadová data se shodami)

Dva porotci hodnotili osm sestav body 1–10:

| Sestava | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| porotce A | 7 | 9 | 6 | 9 | 5 | 8 | 4 | 6 |
| porotce B | 8 | 9 | 5 | 7 | 6 | 9 | 4 | 5 |

1. Proč je pro tato data vhodný Spearmanův koeficient?
2. Spočítejte pořadí (shody průměrným pořadím) a Spearmanův koeficient jako Pearsonův
   koeficient pořadí.
3. Spočítejte koeficient také vzorcem $1 - 6\sum d_i^2/(n(n^2-1))$ a vysvětlete rozdíl.
4. Otestujte, zda hodnocení porotců kladně souvisejí.

### Příklad 5: Interval spolehlivosti přes Fisherovu z

Ve studii se 40 dospělými vyšel korelační koeficient tělesné hmotnosti a systolického
tlaku $r = 0{,}42$.

1. Otestujte oboustranně $H_0\colon \rho = 0$.
2. Spočítejte 95% interval spolehlivosti pro $\rho$ přes Fisherovu transformaci z.
   Proč interval není souměrný kolem $r$?
3. Jiná studie se 400 osobami uvádí $r = 0{,}12$ a $p < 0{,}05$. Posuďte tvrzení:
   „Druhá studie prokázala silnou souvislost, protože je statisticky významná.“

### Příklad 6: Vlivný bod

![Bodový graf osmi bodů příkladu 6](figures/ex09_influence.png)

| $x$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 20 |
|---|---|---|---|---|---|---|---|---|
| $y$ | 5 | 3 | 6 | 4 | 5 | 4 | 6 | 15 |

Součty všech osmi bodů: $\sum x_i = 55$, $\sum y_i = 48$, $\sum x_i^2 = 603$,
$\sum y_i^2 = 388$, $\sum x_i y_i = 469$.

1. Spočítejte $r$ a otestujte oboustranně $H_0\colon \rho = 0$.
2. Spočítejte $r$ a test bez bodu $(20;\ 15)$; součty bez něj získáte odečtením.
3. Jak výsledek uvést? Smí se bod vyřadit?

### Příklad 7: Třetí proměnná a parciální korelace

U 60 dětí ve věku 6–12 let byla změřena délka chodidla $x$, počet slov v testu slovní
zásoby $y$ a věk $z$. Korelační koeficienty jsou $r_{xy} = 0{,}64$, $r_{xz} = 0{,}8$
a $r_{yz} = 0{,}78$.

1. Otestujte oboustranně, zda délka chodidla a slovní zásoba korelují.
2. Spočítejte parciální korelaci délky chodidla a slovní zásoby při pevném věku
   a otestujte ji.
3. Vysvětlete výsledek.

### Příklad 8: Regrese k průměru

Výsledky testu mají ve skupině uchazečů střední hodnotu $\mu = 100$ bodů a směrodatnou
odchylku 15 bodů v obou termínech; korelace výsledků téže osoby ve dvou termínech je
$\rho = 0{,}8$.

1. Uchazeč získal v prvním termínu 130 bodů. Jaký výsledek se dá ve druhém termínu
   očekávat? Jaký by to byl při $\rho = 1$ a při $\rho = 0$?
2. Skupina uchazečů vybraných podle nejhoršího prvního výsledku měla průměr 74 bodů
   a absolvovala doučování. Jaký průměr druhého termínu se dá očekávat i bez účinku
   doučování?
3. Skupina měla ve druhém termínu průměr 82 bodů. Vyučující tvrdí, že doučování zlepšilo
   výsledek o 8 bodů. Posuďte tvrzení a navrhněte lepší postup.

