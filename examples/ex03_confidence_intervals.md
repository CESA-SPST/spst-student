# Sada 3: Intervaly spolehlivosti

> K řešení jsou potřeba statistické tabulky: distribuční funkce a kvantily normovaného
> normálního rozdělení, kvantily Studentova t-rozdělení a rozdělení χ².

Sada navazuje na cvičení 3. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily na 3 desetinná místa jako ve statistických tabulkách,
mezivýsledky nezaokrouhlujte. Spolehlivost intervalů je 95 %, pokud zadání neříká jinak.
U každého intervalu nejprve rozhodněte, zda je oboustranný, nebo jednostranný, teprve
potom počítejte.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| výběrový průměr | střední hodnota $\mu$, směrodatná odchylka $\sigma/\sqrt n$; pro velké $n$ přibližně normální rozdělení (centrální limitní věta) |
| směrodatná chyba průměru | $s/\sqrt n$ |
| součet čtverců odchylek | $\sum (x_i - \bar x)^2 = \sum x_i^2 - (\sum x_i)^2/n$; $s^2 = \sum (x_i - \bar x)^2/(n-1)$ |
| interval pro $\mu$ | $\bar x \pm t_{1-\alpha/2;\,n-1}\, s/\sqrt n$; jednostranně s kvantilem $t_{1-\alpha;\,n-1}$ |
| interval pro $\sigma^2$ | $\bigl(\sum (x_i - \bar x)^2/\chi^2_{1-\alpha/2;\,n-1};\ \sum (x_i - \bar x)^2/\chi^2_{\alpha/2;\,n-1}\bigr)$ |
| Waldův interval pro podíl | $\hat p \pm z_{1-\alpha/2} \sqrt{\hat p(1-\hat p)/n}$ |
| Wilsonův interval pro podíl | $\dfrac{\hat p + z^2/(2n)}{1 + z^2/n} \pm \dfrac{z}{1 + z^2/n}\sqrt{\dfrac{\hat p(1-\hat p)}{n} + \dfrac{z^2}{4n^2}}$, $z = z_{1-\alpha/2}$ |
| rozsah výběru pro polovinu šířky $E$ | $n \ge (z_{1-\alpha/2}\,\sigma/E)^2$ |

### Příklad 1: Doba čekání

Doba čekání pacienta na ošetření v ambulanci má exponenciální rozdělení se střední
hodnotou 4 min a směrodatnou odchylkou 4 min. Sledujeme průměrnou dobu čekání
36 náhodně vybraných pacientů.

1. Jakou střední hodnotu a směrodatnou odchylku má průměrná doba čekání?
2. Pomocí centrální limitní věty určete přibližně pravděpodobnost, že průměrná doba
   čekání 36 pacientů přesáhne 5 min.
3. Kolik pacientů je potřeba, aby směrodatná odchylka průměru byla 0,5 min? Jak se
   směrodatná odchylka průměru změní, když se počet pacientů zčtyřnásobí?

### Příklad 2: Hemoglobin

U 16 dárců krve byla změřena koncentrace hemoglobinu. Výběrový průměr je 142 g/l
a výběrová směrodatná odchylka 12 g/l. Předpokládejte normální rozdělení.

1. Spočítejte směrodatnou chybu průměru a 95% interval spolehlivosti pro střední
   hodnotu $\mu$.
2. Spočítejte 95% interval spolehlivosti pro směrodatnou odchylku $\sigma$.
3. Vysvětlete, proč interval pro $\sigma$ není symetrický kolem $s$.

### Příklad 3: Rozsah výběru

Plánuje se studie, která má odhadnout střední koncentraci hemoglobinu dárců krve
s polovinou šířky 95% intervalu spolehlivosti nejvýše 3 g/l. Z předchozí studie
(příklad 2) se předpokládá směrodatná odchylka 12 g/l, která se pro výpočet považuje za
známou.

1. Kolik dárců je potřeba?
2. Kolik dárců je potřeba pro poloviční šířku intervalu 1,5 g/l?

### Příklad 4: Odhad 30 sekund

Skupina naměřila při odhadu 30 s bez hodinek u deseti dobrovolníků tyto doby (v
sekundách):

28,3; 27,4; 24,9; 27,2; 26,1; 29,5; 27,6; 30,4; 30,9; 25,1

1. Spočítejte $\bar x$, $s$ a směrodatnou chybu průměru (pro součty můžete od hodnot
   odečíst konstantu 27).
2. Spočítejte 95% interval spolehlivosti pro střední hodnotu odhadu. Obsahuje skutečnou
   dobu 30 s? Co z toho plyne?
3. Spočítejte 95% interval spolehlivosti pro směrodatnou odchylku odhadu.

### Příklad 5: Ruční časomíra

Jeden běh změřilo současně devět časoměřičů ručními stopkami (v sekundách):

12,71; 12,70; 12,74; 12,84; 12,62; 12,68; 12,71; 12,86; 12,85

Elektronická časomíra naměřila 12,61 s. Otázka zní: *Měří časoměřiči v průměru delší
čas, než je skutečný?*

1. Rozhodněte, zda je vhodný oboustranný interval, nebo jednostranný interval
   s dolní mezí, a zdůvodněte to.
2. Spočítejte 95% interval spolehlivosti pro střední hodnotu ručně naměřeného času
   (pro součty můžete od hodnot odečíst 12,70 s a počítat v setinách sekundy).
3. Obsahuje interval čas elektronické časomíry? Jakou chybu ruční časomíry interval
   zachycuje a jakou ne?

### Příklad 6: Podíl

Z 120 náhodně vybraných pacientů po operaci se u 27 objevila komplikace.

1. Spočítejte Waldův 95% interval spolehlivosti pro pravděpodobnost komplikace.
2. Spočítejte Wilsonův 95% interval spolehlivosti.
3. Porovnejte oba intervaly: který je posunutý a kterým směrem?

### Příklad 7: Žádný výskyt

U 15 vyšetřených pacientů se nežádoucí reakce nevyskytla ani jednou.

1. Spočítejte Waldův 95% interval spolehlivosti pro pravděpodobnost nežádoucí reakce.
   Je výsledek rozumný?
2. Spočítejte Wilsonův 95% interval spolehlivosti.

### Příklad 8: Pokrytí

Každá z 20 skupin změřila vlastní nezávislý výběr deseti hodnot ze stejného normálního
rozdělení se střední hodnotou $\mu = 30$ s a spočítala 95% interval spolehlivosti pro
$\mu$. Obrázek ukazuje všech 20 intervalů a skutečnou hodnotu $\mu$.

![20 intervalů spolehlivosti pro střední hodnotu a skutečná hodnota](figures/ex03_intervals.png)

1. Kolik intervalů má v průměru neobsahovat $\mu$?
2. Jaká je pravděpodobnost, že všech 20 intervalů $\mu$ obsahuje? Jaká je
   pravděpodobnost, že ji aspoň dva intervaly neobsahují?
3. Kolik intervalů na obrázku $\mu$ neobsahuje? Je to v rozporu se spolehlivostí 95 %?
4. Rozhodněte, zda jsou výroky pravdivé:
    1. Interval skupiny 1 obsahuje $\mu$ s pravděpodobností 0,95.
    2. Kdyby každá skupina opakovala výběr mnohokrát, obsahovalo by $\mu$ přibližně
       95 % jejích intervalů.
    3. Interval spolehlivosti obsahuje přibližně 95 % naměřených hodnot.

### Příklad 9: Bootstrapový výběr

Výběr má pět hodnot: 3; 7; 4; 9; 5. Bootstrapový výběr vznikne pěti losy s vracením
z těchto hodnot (každá hodnota má při každém losu pravděpodobnost 1/5).

1. Jaká je pravděpodobnost, že se určitá hodnota (např. 9) v bootstrapovém výběru
   neobjeví ani jednou?
2. Kolik různých hodnot výběru obsahuje bootstrapový výběr v průměru?
3. Jakých nejmenších a největších hodnot může nabýt průměr bootstrapového výběru? Proč
   je proto percentilový interval z malého výběru často příliš úzký?

