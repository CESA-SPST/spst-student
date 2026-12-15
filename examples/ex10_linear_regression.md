# Sada 10: Lineární regrese

> K řešení jsou potřeba statistické tabulky: kvantily Studentova t-rozdělení
> a rozdělení F.

Sada navazuje na cvičení 10. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily a kritické hodnoty na 3 desetinná místa jako ve
statistických tabulkách, mezivýsledky nezaokrouhlujte. Hladina významnosti je
$\alpha = 0{,}05$, pokud zadání neříká jinak. U každého testu nejprve stanovte hypotézy
a směr alternativy a teprve potom počítejte.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| součty | $S_{xx} = \sum x_i^2 - \left(\sum x_i\right)^2/n$, $S_{xy} = \sum x_i y_i - \sum x_i \sum y_i/n$, $S_{yy} = \sum y_i^2 - \left(\sum y_i\right)^2/n$ |
| přímka | $b_1 = S_{xy}/S_{xx}$, $b_0 = \bar y - b_1 \bar x$, $\hat y = b_0 + b_1 x$ |
| reziduální rozptyl | $\mathrm{SSE} = S_{yy} - b_1 S_{xy}$, $s = \sqrt{\mathrm{SSE}/(n-2)}$ |
| směrodatné chyby | $\mathrm{SE}(b_1) = s/\sqrt{S_{xx}}$, $\mathrm{SE}(b_0) = s\sqrt{1/n + \bar x^2/S_{xx}}$ |
| test $H_0\colon \beta_1 = \beta_{1,0}$ | $t = (b_1 - \beta_{1,0})/\mathrm{SE}(b_1)$, $n - 2$ stupňů volnosti |
| koeficient determinace | $R^2 = 1 - \mathrm{SSE}/S_{yy}$; v jednoduché regresi $R^2 = r^2$ |
| interval pro střední hodnotu v bodě $x_0$ | $\hat y_0 \pm t_{1-\alpha/2}(n-2)\, s\sqrt{1/n + (x_0 - \bar x)^2/S_{xx}}$ |
| predikční interval v bodě $x_0$ | $\hat y_0 \pm t_{1-\alpha/2}(n-2)\, s\sqrt{1 + 1/n + (x_0 - \bar x)^2/S_{xx}}$ |
| F-test vnořených modelů | $F = \frac{(\mathrm{SSE}_r - \mathrm{SSE}_f)/q}{\mathrm{SSE}_f/\mathrm{df}_f}$, rozdělení $F(q;\ \mathrm{df}_f)$ |
| inflační faktor rozptylu | $\mathrm{VIF}_j = 1/(1 - R_j^2)$ |

### Příklad 1: Dávka a odezva (součty)

Osm vzorků bylo ošetřeno dávkou 1 až 8 mg látky ($x$, každá dávka jednou) a změřila se
odezva $y$. Kalkulačka vypsala součty $\sum x_i = 36$, $\sum y_i = 72$,
$\sum x_i^2 = 204$, $\sum y_i^2 = 816{,}4$, $\sum x_i y_i = 408$. Otázka zní: „Roste
odezva s dávkou?“

1. Spočítejte regresní přímku.
2. Spočítejte reziduální směrodatnou odchylku $s$ a směrodatnou chybu směrnice.
3. Stanovte hypotézy a otestujte je (kritický obor, p-hodnota z tabulek odhadem).
4. Spočítejte 95% interval spolehlivosti pro směrnici.
5. Spočítejte koeficient determinace $R^2$ a korelační koeficient $r$.

### Příklad 2: Kyvadlo v logaritmech

Perioda kyvadla $T$ byla změřena pro čtyři délky $L$:

| $L$ (m) | 0,2 | 0,4 | 0,6 | 0,8 |
|---|---|---|---|---|
| $T$ (s) | 0,897 | 1,287 | 1,550 | 1,794 |

Pro malé výchylky platí $T = 2\pi\sqrt{L/g}$, kde $g$ je tíhové zrychlení.

1. Ukažte, že vztah $T = a\,L^b$ přejde logaritmováním v přímku, a spočítejte $b$ a $\ln a$
   z dvojic $(\ln L, \ln T)$.
2. Je odhad exponentu $b$ v souladu s teorií? Spočítejte z úseku tíhové zrychlení $g$.
3. Přímka proložená přímo body $(L, T)$ je $\hat T = 0{,}6435 + 1{,}477\,L$
   s $R^2 = 0{,}9866$. Jakou periodu předpovídá pro délku 2,5 m? Porovnejte ji s teorií
   a vysvětlete rozdíl, přestože je $R^2$ vysoké.

### Příklad 3: Tepová frekvence při zátěži (intervaly)

Na bicyklovém ergometru byla u jedné osoby změřena tepová frekvence $y$ (tepy/min) při
12 úrovních zátěže $x$ od 60 do 240 W. Software vypsal $\bar x = 150$ W,
$S_{xx} = 42\,000$ W², přímku $\hat y = 62 + 0{,}42\,x$ a reziduální směrodatnou odchylku
$s = 5{,}8$ tepu/min.

1. Odhadněte střední tepovou frekvenci při zátěži 150 W a spočítejte pro ni 95%
   interval spolehlivosti.
2. Spočítejte 95% predikční interval pro jedno další měření při zátěži 150 W. Vysvětlete,
   čím se liší od intervalu z bodu 1.
3. Spočítejte oba intervaly pro zátěž 240 W. Proč jsou širší než při 150 W?
4. Jakou tepovou frekvenci předpovídá přímka pro zátěž 350 W? Lze jí věřit?

### Příklad 4: Kalibrace tlakoměru

Digitální tlakoměr byl porovnán s referenčním manometrem při sedmi hodnotách tlaku
($x$ referenční tlak, $y$ údaj tlakoměru):

| $x$ (mm Hg) | 60 | 80 | 100 | 120 | 140 | 160 | 180 |
|---|---|---|---|---|---|---|---|
| $y$ (mm Hg) | 60 | 82 | 104 | 124 | 146 | 164 | 186 |

Správně kalibrovaný přístroj má střední údaj na přímce $y = x$ (úsek 0, směrnice 1).

1. Spočítejte regresní přímku $y$ na $x$.
2. Otestujte hypotézu $H_0\colon \beta_1 = 1$ proti oboustranné alternativě (p-hodnota
   z tabulek odhadem).
3. Spočítejte 95% interval spolehlivosti pro $\beta_1$ a porovnejte ho s výsledkem testu.
4. Otestujte hypotézu $H_0\colon \beta_0 = 0$. Co z výsledků plyne pro údaje tlakoměru?

### Příklad 5: Výstup softwaru s kategorickým prediktorem

U 45 dospělých (15 nekuřáků, 15 bývalých kuřáků a 15 kuřáků) byl změřen systolický krevní
tlak $y$ (mm Hg) a zaznamenán věk (roky). Software vypsal model
`tlak ~ věk + kouření` s referenční skupinou nekuřáků:

| Koeficient | Odhad | SE |
|---|---|---|
| `Intercept` | 87,18 | 4,734 |
| `kouření[T.bývalý]` | 3,345 | 2,857 |
| `kouření[T.kuřák]` | 9,135 | 2,901 |
| `věk` | 0,6785 | 0,08834 |

Reziduální součet čtverců modelu je 2508,0, modelu jen s věkem 3127,1. Průměrný tlak ve
skupinách je 120,1 (nekuřáci), 122,7 (bývalí kuřáci) a 125,3 mm Hg (kuřáci), průměrný věk
48,5; 47,5 a 42,7 roku.

1. Zapište vyrovnanou hodnotu tlaku pro každou skupinu a vyložte koeficienty kouření.
2. Otestujte, zda se střední tlak kuřáků liší od nekuřáků stejného věku.
3. Odhadněte střední tlak nekuřáka a kuřáka ve věku 50 let.
4. Otestujte F-testem, zda kouření (obě umělé proměnné najednou) zlepšuje model s věkem.
5. Proč se koeficient `kouření[T.kuřák]` liší od rozdílu průměrného tlaku kuřáků
   a nekuřáků?
6. Proč se kouření nezadává do modelu jako jedna číselná proměnná s kódy 0, 1 a 2?

### Příklad 6: Kolinearita

Délka skoku z místa se modeluje vícenásobnou regresí na délce stehna, délce bérce
a hmotnosti (30 osob). Pomocné regrese každého prediktoru na ostatních dvou daly
koeficienty determinace 0,91 (stehno), 0,89 (bérec) a 0,35 (hmotnost).

1. Spočítejte VIF všech tří prediktorů. Které prediktory jsou kolineární podle
   obvyklé hranice 10?
2. Kolikrát je směrodatná chyba koeficientu délky stehna větší, než by byla
   u nekorelovaných prediktorů?
3. Korelační koeficient délky stehna a délky bérce je 0,94. Jaký VIF by měly oba
   prediktory v modelu bez hmotnosti?
4. V jednoduché regresi skoku na délce stehna je směrnice statisticky významná,
   ve vícenásobné regresi ne. Znamená to, že délka stehna se skokem nesouvisí? Co lze
   udělat?

### Příklad 7: Diagnostika reziduí

Obrázek ukazuje rezidua $e$ proti vyrovnaným hodnotám $\hat y$ čtyř jednoduchých
lineárních regresí A–D, každá ze 40 bodů.

![Grafy reziduí A až D](figures/ex10_residuals.png)

1. U každého grafu rozhodněte, zda je porušen některý předpoklad lineárního modelu,
   a který.
2. Navrhněte pro každý porušený případ další postup.

### Příklad 8: Tvrzení o regresi

Rozhodněte, zda jsou tvrzení pravdivá, a odpověď zdůvodněte.

1. Je-li korelační koeficient $r = 0{,}6$, regresní přímka popisuje 60 % variability $y$.
2. Směrnice regrese $y$ na $x$ a směrnice regrese $x$ na $y$ jsou navzájem převrácené
   hodnoty.
3. Když se $y$ převede z centimetrů na metry, směrnice se zmenší 100krát a $R^2$ se
   nezmění.
4. Predikční interval je v každém bodě $x_0$ širší než interval spolehlivosti pro
   střední hodnotu ve stejném bodě.
5. S rostoucím počtem měření se predikční interval zužuje až k nulové šířce.
6. Rezidua přímky s úsekem mají vždy nulový součet.
7. Statisticky významná směrnice prokazuje, že $x$ ovlivňuje $y$.

