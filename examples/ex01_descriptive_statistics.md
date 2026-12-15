# Sada 1: Data a popisná statistika

Sada navazuje na cvičení 1. Pracuje se s papírem a kalkulačkou; statistické tabulky
potřeba nejsou. Výsledky zaokrouhlujte na 4 platné číslice, mezivýsledky
nezaokrouhlujte; kvantil, který vyjde přesně, uveďte celý. Kvartily počítejte v konvenci
`linear`, pokud zadání neříká jinak.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| průměr | $\bar x = \frac{1}{n} \sum x_i$ |
| výběrový rozptyl | $s^2 = \frac{1}{n-1} \sum (x_i - \bar x)^2$, směrodatná odchylka $s = \sqrt{s^2}$ |
| rozptyl ze souhrnů | $\sum (x_i - \bar x)^2 = \sum x_i^2 - (\sum x_i)^2/n$; s konstantou $c$ a $y_i = x_i - c$ je $\bar x = c + \bar y$ a $\sum (x_i - \bar x)^2 = \sum (y_i - \bar y)^2$ |
| tabulka četností | $\bar x = \frac{1}{n} \sum n_j x_j$, $\sum (x_i - \bar x)^2 = \sum n_j x_j^2 - (\sum n_j x_j)^2/n$, $n = \sum n_j$ |
| poloha kvantilu řádu $q$ | `linear`: $h = (n-1)q + 1$; `weibull`: $h = (n+1)q$, omezená na $[1;\ n]$ |
| kvantil | $Q = x_{(k)} + (h - k)(x_{(k+1)} - x_{(k)})$, $k = \lfloor h \rfloor$, $x_{(1)} \le \dots \le x_{(n)}$ |
| robustní míry | $\mathrm{IQR} = Q_3 - Q_1$; $\mathrm{MAD} = \operatorname{med} \lvert x_i - \operatorname{med} x \rvert$; $1{,}4826 \cdot \mathrm{MAD}$ odhaduje $\sigma$ normálního rozdělení |
| odlehlá hodnota | mimo meze $Q_1 - 1{,}5 \cdot \mathrm{IQR}$ a $Q_3 + 1{,}5 \cdot \mathrm{IQR}$ |
| empirická distribuční funkce | $\hat F(x)$ = podíl hodnot výběru, které jsou nejvýše $x$ |

### Příklad 1: Typy proměnných a škály

Záznam pacienta v ambulanci obsahuje tyto údaje:

| Údaj | Příklad hodnoty |
|---|---|
| věk v dokončených letech | 47 |
| krevní skupina | A, B, AB, 0 |
| intenzita bolesti na stupnici 0–10 | 6 |
| tělesná teplota | 37,2 °C |
| počet návštěv lékaře za poslední rok | 3 |
| kuřák | ano, ne |
| hmotnost | 82,5 kg |

1. U každého údaje určete typ proměnné (kategoriální, diskrétní, spojitá) a měřicí
   škálu (nominální, ordinální, intervalová, poměrová).
2. Které míry polohy (modus, medián, průměr) mají u jednotlivých údajů smysl?
3. Má smysl tvrzení „teplota 40 °C je dvakrát vyšší než teplota 20 °C“? A tvrzení
   „pacient s hmotností 100 kg je dvakrát těžší než pacient s hmotností 50 kg“?

### Příklad 2: Systolický tlak

Systolický tlak devíti pacientů (v mmHg):

118; 122; 125; 127; 130; 131; 134; 138; 171

1. Spočítejte průměr a medián.
2. Spočítejte výběrovou směrodatnou odchylku ze souhrnů hodnot $y_i = x_i - 130$.
3. Určete dolní a horní kvartil v konvenci `linear` i `weibull` a mezikvartilové
   rozpětí v obou konvencích.
4. Je některá hodnota odlehlá podle pravidla $1{,}5 \cdot \mathrm{IQR}$? Rozhodněte
   v obou konvencích.
5. Spočítejte průměr a směrodatnou odchylku bez hodnoty 171 mmHg a porovnejte.

### Příklad 3: Délka chodidla ze souhrnů

Skupina naměřila délku chodidla dvanácti osob (v cm, s rozlišením 0,5 cm):

25,0; 23,5; 27,0; 26,5; 24,5; 29,5; 25,0; 28,0; 26,5; 24,0; 27,5; 25,5

1. Spočítejte průměr a výběrovou směrodatnou odchylku ze souhrnů hodnot
   $y_i = x_i - 25$.
2. Určete medián a kvartily v konvenci `linear` i `weibull`.
3. Jakou hodnotu má empirická distribuční funkce $\hat F(25)$? Co vyjadřuje?

### Příklad 4: Počet sourozenců z tabulky četností

Na otázku po počtu sourozenců odpovědělo 20 z 22 studentů, dva odpověď odmítli:

| Počet sourozenců | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Počet studentů | 4 | 9 | 5 | 1 | 1 |

1. Jakého typu je proměnná? Jak se zachází s odmítnutými odpověďmi?
2. Určete modus a medián.
3. Spočítejte průměr a výběrovou směrodatnou odchylku z tabulky četností.
4. Jaký podíl studentů, kteří odpověděli, má alespoň dva sourozence?

### Příklad 5: Chyba zápisu a robustní míry

Při zápisu délky chodidla osmi osob (v cm) se u páté osoby vynechala desetinná čárka:

24,5; 25,0; 25,5; 26,5; 260; 27,0; 27,5; 28,5

Původní papírový záznam ukazuje u páté osoby hodnotu 26 cm.

1. Spočítejte průměr, medián, výběrovou směrodatnou odchylku, IQR a MAD z hodnot
   s chybou zápisu.
2. Totéž spočítejte po opravě.
3. Které míry chyba zápisu změnila výrazně a proč? Podle jakého pravidla čištění by se
   hodnota 260 cm odhalila i bez papírového záznamu?

### Příklad 6: Protokol čištění

Skupina zapsala měření z hodiny do tabulky (prázdná buňka znamená chybějící hodnotu):

| `measurement_id` | `foot_length_cm` | `dominant_hand` | `siblings` |
|---|---|---|---|
| 1 | 25,5 | P | 1 |
| 2 | | P | 2 |
| 3 | 2,6 | L | 0 |
| 4 | 27,0 | P | |
| 5 | 24,5 | P | 1,5 |
| 6 | 26,5 | X | 3 |
| 7 | 28,5 | P | 1 |
| 8 | 41,0 | P | 0 |
| 9 | 25,0 | L | 2 |
| 10 | 26,5 | P | 25 |
| 11 | 24,0 | P | 1 |
| 12 | 27,5 | P | 1 |

Pravidla stanovená před měřením: délka chodidla v rozsahu 10–40 cm, dominantní ruka
`L` nebo `P`, počet sourozenců celé číslo 0–20; hodnota, která pravidlo nesplňuje, je
nemožná. Papírový záznam měření se nedochoval.

1. Sestavte protokol čištění: u každé proměnné počet záznamů, chybějících, nemožných
   a ponechaných hodnot a seznam vynechaných hodnot.
2. Proč se nevynechávají celé řádky s jakoukoli problematickou hodnotou?
3. Spočítejte průměr délky chodidla po čištění.
4. Hodnota 2,6 cm je nejspíš 26 cm s posunutou desetinnou čárkou. Smí se opravit?

### Příklad 7: Výstup programu

Pro délku ploutve (v mm) tučňáků druhu Adelie z ostrova Torgersen z dat Palmer Penguins
vypsala knihovna `pandas` metodou `describe()` tento souhrn; data obsahují 52 tučňáků
druhu Adelie z tohoto ostrova:

```text
count     51.000000
mean     191.196078
std        6.232238
min      176.000000
25%      187.000000
50%      191.000000
75%      195.000000
max      210.000000
```

1. Proč je `count` menší než počet tučňáků? Jakou má výpis hodnotu pro medián?
2. Dělí se ve sloupci `std` součet čtverců odchylek $n$, nebo $n - 1$? Spočítejte
   z výpisu výběrový rozptyl.
3. Spočítejte IQR a meze pravidla $1{,}5 \cdot \mathrm{IQR}$. Lze jen z výpisu rozhodnout,
   zda data obsahují odlehlé hodnoty?
4. Co naznačuje srovnání průměru a mediánu o tvaru rozdělení?

### Příklad 8: Krabicové grafy hmotnosti samic tučňáků

Obrázek ukazuje krabicové grafy hmotnosti samic tří druhů tučňáků z dat Palmer Penguins
(Adelie 73, Chinstrap 34 a Gentoo 58 samic s měřením). Vousy sahají k nejvzdálenější
hodnotě uvnitř mezí $1{,}5 \cdot \mathrm{IQR}$ od kvartilů. Průměrná hmotnost všech
165 samic je 3862 g.

![Krabicové grafy hmotnosti samic tří druhů tučňáků](figures/ex01_body_mass.png)

1. Který druh má největší medián hmotnosti? Odhadněte ho z obrázku.
2. Který druh má nejmenší mezikvartilové rozpětí? Odhadněte rozpětí z obrázku, případně
   změřte šířku krabic.
3. Co znamená bod za vousem u druhu Chinstrap? Smí se z dat vynechat?
4. Popisuje průměr 3862 g typickou samici?

