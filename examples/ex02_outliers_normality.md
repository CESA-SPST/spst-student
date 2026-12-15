# Sada 2: Odlehlé hodnoty, normalita, transformace

> K řešení jsou potřeba statistické tabulky: distribuční funkce a kvantily normovaného
> normálního rozdělení a kritické hodnoty Grubbsova testu.

Sada navazuje na cvičení 2. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kritické hodnoty Grubbsova testu na 3 desetinná místa jako ve
statistických tabulkách, mezivýsledky nezaokrouhlujte; přesné hodnoty (kvartily, meze)
uveďte celé. Kvartily počítejte v konvenci `linear`. Grubbsův test je oboustranný na
hladině $\alpha = 0{,}05$, pokud zadání neříká jinak. Hypotézy a směr alternativy
stanovte před výpočtem.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| pravidlo $k \cdot s$ | odlehlá je hodnota mimo meze $\bar x \pm k\,s$ ($s$ s dělitelem $n - 1$) |
| pravidlo $1{,}5 \cdot \mathrm{IQR}$ | odlehlá je hodnota mimo meze $Q_1 - 1{,}5 \cdot \mathrm{IQR}$ a $Q_3 + 1{,}5 \cdot \mathrm{IQR}$ |
| podíl za mezemi u $N(\mu; \sigma^2)$ | $p = 2\,[1 - \Phi(c)]$ pro meze $\mu \pm c\,\sigma$; teoretické kvartily $\mu \pm z_{0{,}75}\,\sigma$ |
| počet označených hodnot z $n$ | binomické rozdělení: střední hodnota $n p$, směrodatná odchylka $\sqrt{n p (1 - p)}$ |
| Grubbsův test | $G = \max_i \lvert x_i - \bar x \rvert / s$; $H_0$ zamítáme, když $G \ge G_{\mathrm{krit}}(n)$; vždy $G \le (n - 1)/\sqrt n$ |
| reakční doba z dráhy pádu | $t = \sqrt{2d/g}$, $g = 9{,}81$ m/s² |
| Box-Coxova transformace | $y = (x^\lambda - 1)/\lambda$ pro $\lambda \ne 0$, $y = \ln x$ pro $\lambda = 0$ |
| geometrický průměr | $\bar x_G = \exp\bigl(\frac{1}{n} \sum \ln x_i\bigr)$ |
| useknutý průměr | průměr $n - 2m$ hodnot, které zbydou po vynechání $m$ nejmenších a $m$ největších hodnot |
| winsorizace | $m$ nejmenších hodnot se nahradí hodnotou $x_{(m+1)}$ a $m$ největších hodnotou $x_{(n-m)}$, rozsah $n$ se nemění; $\bar x_w$ a $s_w$ jsou průměr a výběrová směrodatná odchylka winsorizovaných hodnot |

$G_{\mathrm{krit}}(n)$ je kritická hodnota oboustranného Grubbsova testu pro rozsah
výběru $n$ na hladině $\alpha = 0{,}05$.

### Příklad 1: Kolik hodnot označí pravidla

Výběr obsahuje $n = 2\,000$ hodnot z normálního rozdělení $N(\mu; \sigma^2)$ a žádnou
chybu měření. Pravidla použijte s teoretickými hodnotami $\mu$, $\sigma$ a s teoretickými
kvartily, ne s výběrovými odhady.

1. Jaký podíl hodnot leží za mezemi $\mu \pm 2\sigma$ a za mezemi $\mu \pm 3\sigma$?
   Kolik hodnot z 2 000 pravidla v průměru označí a jaká je směrodatná odchylka tohoto
   počtu?
2. V jaké vzdálenosti od $\mu$ (v násobcích $\sigma$) leží meze pravidla
   $1{,}5 \cdot \mathrm{IQR}$? Kolik hodnot pravidlo v průměru označí a s jakou
   směrodatnou odchylkou?
3. V jednom takovém výběru označilo pravidlo $\mu \pm 2\sigma$ celkem 104 hodnot.
   Svědčí to o chybách měření?

### Příklad 2: Pravidlo k·s a pravidlo 1,5·IQR

Doba zpracování dvanácti vzorků laboratorním analyzátorem (v sekundách):

212; 198; 225; 241; 205; 219; 230; 208; 330; 215; 222; 201

1. Spočítejte průměr a výběrovou směrodatnou odchylku ze souhrnů hodnot
   $y_i = x_i - 220$.
2. Určete meze pravidel $\bar x \pm 2s$ a $\bar x \pm 3s$. Které hodnoty označí?
3. Určete kvartily, mezikvartilové rozpětí a meze pravidla $1{,}5 \cdot \mathrm{IQR}$.
   Které hodnoty označí?
4. Vysvětlete rozdíl mezi výsledky úloh 2 a 3. Spočítejte průměr a směrodatnou
   odchylku bez podezřelé hodnoty.
5. Ukažte, že ve výběru o rozsahu $n = 10$ nemůže pravidlo $\bar x \pm 3s$ označit
   žádnou hodnotu.

### Příklad 3: Grubbsův test

Hmotnost osmi tablet jedné šarže (v mg):

498; 502; 500; 497; 503; 501; 499; 512

1. Stanovte hypotézy a předpoklad Grubbsova testu.
2. Spočítejte průměr a směrodatnou odchylku ze souhrnů hodnot $y_i = x_i - 500$
   a statistiku $G$. Rozhodněte na hladině $\alpha = 0{,}05$.
3. Pokud test zamítne, vyřaďte nejvzdálenější hodnotu a test zopakujte na zbylých
   hodnotách.
4. Smí se hodnota z dat vyřadit jen na základě výsledku testu?

### Příklad 4: Maskování

Druhá šarže dala hmotnosti (v mg):

498; 502; 500; 513; 503; 501; 499; 512

1. Proveďte Grubbsův test na hladině $\alpha = 0{,}05$.
2. Dodatečně se zjistilo, že tableta s hmotností 513 mg byla vážena na nevynulovaných
   vahách. Hodnotu vyřaďte a test zopakujte.
3. Co z výsledků plyne pro opakované použití Grubbsova testu?

### Příklad 5: Padající pravítko

Při měření reakční doby padajícím pravítkem spadlo pravítko při třech pokusech o
dráhu 9 cm, 16 cm a 25 cm.

1. Převeďte dráhy na reakční doby.
2. Spočítejte průměr reakčních dob a reakční dobu odpovídající průměrné dráze. Který
   postup je správný?
3. O kolik se liší sousední dráhy a o kolik sousední reakční doby? Co z toho plyne
   pro převod dráhy na čas?
4. Jak dlouhé musí pravítko být, aby zachytilo reakční dobu 0,25 s?

### Příklad 6: Čtení Q-Q grafu

Obrázek ukazuje normální Q-Q grafy čtyř výběrů o rozsahu 40 hodnot s přímkou
$\bar x + s\,z$.

![Normální Q-Q grafy čtyř výběrů A až D](figures/ex02_qq.png)

1. Přiřaďte grafům A až D popisy: data zešikmená doprava; data s těžšími chvosty než
   normální rozdělení; jedna odlehlá hodnota; bez zřetelné odchylky od normality.
2. U kterých výběrů lze čekat, že Shapirův–Wilkův test na hladině $\alpha = 0{,}05$
   normalitu zamítne?

### Příklad 7: Formulace závěru testu normality

Posuďte, zda jsou tyto závěry správné, a opravte je.

1. „Shapirův–Wilkův test výběru o rozsahu 12 hodnot dal $p = 0{,}31$. Data jsou tedy
   normální.“
2. „U výběru o rozsahu 4 000 hodnot dal Shapirův–Wilkův test $p = 0{,}003$, přestože
   Q-Q graf je téměř přímka. Test je tedy chybný.“
3. „Kolmogorovův–Smirnovův test s průměrem a směrodatnou odchylkou spočítanými z téhož
   výběru dal $p = 0{,}64$. Tento test je přísnější než Lillieforsův, normalitu proto
   zamítnout nelze tím spíš.“
4. „Po logaritmování dat dal Shapirův–Wilkův test $p = 0{,}27$. Normalitu logaritmů
   nelze zamítnout.“

### Příklad 8: Logaritmická a Box-Coxova transformace

Koncentrace látky v šesti vzorcích (v mg/l):

2,1; 3,4; 1,8; 9,6; 2,7; 4,4

1. Spočítejte průměr a medián.
2. Spočítejte přirozené logaritmy hodnot, jejich průměr $\bar y$ a směrodatnou odchylku
   $s_y$. Převeďte $\bar y$ zpět na mg/l a výsledek porovnejte s průměrem a mediánem.
3. Převeďte zpět meze $\bar y - s_y$ a $\bar y + s_y$. Leží symetricky kolem zpětně
   převedeného průměru?
4. Transformujte hodnoty 1,8 a 9,6 mg/l Box-Coxovou transformací pro $\lambda = 1$,
   $\lambda = 0{,}5$ a $\lambda = 0$. Jak se mění jejich vzdálenost?
5. Uveďte dvě nevýhody nelineární transformace.

### Příklad 9: Winsorizace

Klidová tepová frekvence deseti dobrovolníků (v tepech za minutu):

65; 71; 58; 67; 75; 66; 61; 69; 96; 73

1. Spočítejte průměr a výběrovou směrodatnou odchylku ze souhrnů hodnot
   $y_i = x_i - 70$ a medián.
2. Spočítejte useknutý průměr s $m = 1$.
3. Winsorizujte výběr s $m = 1$. Spočítejte winsorizovaný průměr $\bar x_w$
   a směrodatnou odchylku $s_w$. Porovnejte míry polohy z úloh 1–3.
4. Odhaduje $s_w^2$ rozptyl populace? Co by to znamenalo pro postupy, které
   používají $s$?
5. Při kontrole záznamu se zjistilo, že hodnota 96 vznikla záměnou číslic při přepisu
   (naměřeno bylo 69). Je winsorizace v této situaci vhodný postup? Jak se s hodnotou
   naloží a jaký je potom průměr?

