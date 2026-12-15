# Sada 5: Dva výběry

> K řešení jsou potřeba statistické tabulky: kvantily Studentova t-rozdělení
> a rozdělení F.

Sada navazuje na cvičení 5. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily a kritické hodnoty na 3 desetinná místa jako ve
statistických tabulkách, mezivýsledky nezaokrouhlujte. Hladina významnosti je
$\alpha = 0{,}05$, pokud zadání neříká jinak. U každého testu nejprve rozhodněte, zda jde
o nezávislé výběry, nebo párová data, stanovte hypotézy a směr alternativy a teprve
potom počítejte.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| Studentův t-test, $H_0\colon \mu_1 = \mu_2$ | $s_p^2 = \frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}$, $t = \frac{\bar x - \bar y}{s_p\sqrt{1/n_1 + 1/n_2}}$, $n_1 + n_2 - 2$ stupňů volnosti |
| Welchův t-test | $t = \frac{\bar x - \bar y}{\sqrt{s_1^2/n_1 + s_2^2/n_2}}$, $\mathrm{df} = \frac{(s_1^2/n_1 + s_2^2/n_2)^2}{(s_1^2/n_1)^2/(n_1-1) + (s_2^2/n_2)^2/(n_2-1)}$ |
| párový t-test, $H_0\colon \mu_d = 0$ | $d_i = x_i - y_i$, $t = \bar d/(s_d/\sqrt n)$, $n - 1$ stupňů volnosti |
| F-test, $H_0\colon \sigma_1^2 = \sigma_2^2$ | $F = s_1^2/s_2^2$, $(n_1 - 1, n_2 - 1)$ stupňů volnosti; $F_{\alpha/2;\,k_1,\,k_2} = 1/F_{1-\alpha/2;\,k_2,\,k_1}$ |
| interval pro $\mu_1 - \mu_2$ | $(\bar x - \bar y) \pm t_{1-\alpha/2;\,\mathrm{df}} \cdot \mathrm{SE}$ se směrodatnou chybou jmenovatele statistiky $t$ |
| míra účinku | $d = (\bar x - \bar y)/s_p$; párově $d_z = \bar d/s_d$ |

Neuvádějí-li tabulky kvantil pro neceločíselné Welchovy stupně volnosti, použijte nejbližší
menší celé číslo.

### Příklad 1: Párový, nebo nepárový test?

U každé situace rozhodněte, zda jde o párová data, nebo o dva nezávislé výběry, a uveďte
vhodný parametrický test.

1. Střední hodnota systolického tlaku u kuřáků a nekuřáků.
2. Střední hodnota systolického tlaku u kuřáků před ukončením kouření a po něm.
3. Hladina oxytocinu v krvi u matek a u jejich dětí.
4. Délka skoku z místa se švihem paží a bez něj u týchž osob.
5. Reakční doba 12 hráčů počítačových her a 10 osob, které počítačové hry nehrají.
6. V podkladech je uvedeno: „Test o shodnosti rozptylů dvou nezávislých výběrů –
   t-test.“ Opravte tvrzení.

### Příklad 2: Reakční doby (souhrnné statistiky)

Reakční doba na zvukový podnět (v milisekundách) byla změřena u 12 osob, které nehrají
počítačové hry ($\bar x = 268$ ms, $s_1 = 28$ ms), a u 10 hráčů počítačových her
($\bar y = 243$ ms, $s_2 = 35$ ms). Otázka zní: „Liší se střední reakční doba obou
skupin?“ Předpokládejte normální rozdělení v obou skupinách.

1. Stanovte hypotézy a proveďte Studentův t-test (kritický obor, interval spolehlivosti
   pro $\mu_1 - \mu_2$, p-hodnota z tabulek odhadem).
2. Proveďte Welchův t-test a porovnejte ho se Studentovým.
3. Spočítejte Cohenovo $d$ a formulujte závěr.

### Příklad 3: F-test na datech příkladu 2

1. Testujte F-testem, zda se rozptyly reakčních dob obou skupin liší (oboustranně).
   Do čitatele dejte větší z rozptylů.
2. Jaký poměr směrodatných odchylek by musely výběry mít, aby F-test s těmito rozsahy
   shodu rozptylů zamítl?
3. Kolega navrhuje: „F-test shodu rozptylů nezamítl, proto je správný Studentův test.“
   Posuďte tento postup.

### Příklad 4: Krevní tlak před léčbou a po ní

U osmi pacientů byl změřen systolický tlak (v mmHg) před léčbou a po ní:

| Pacient | před léčbou | po léčbě |
|---|---|---|
| 1 | 152 | 145 |
| 2 | 138 | 136 |
| 3 | 145 | 136 |
| 4 | 160 | 161 |
| 5 | 149 | 137 |
| 6 | 141 | 136 |
| 7 | 156 | 148 |
| 8 | 147 | 144 |

Otázka zní: „Změnil se po léčbě systolický tlak?“ Předpokládejte normální rozdělení
rozdílů.

1. Spočítejte rozdíly $d_i$ = před $-$ po a stanovte hypotézy.
2. Proveďte párový t-test (kritický obor, interval spolehlivosti pro $\mu_d$, p-hodnota
   z tabulek odhadem) a uveďte míru účinku $d_z$.

### Příklad 5: Chybná nepárová analýza

Kolega zpracoval data příkladu 4 jako dva nezávislé výběry: $\bar x = 148{,}5$ mmHg,
$s_1 \doteq 7{,}387$ mmHg (před léčbou), $\bar y = 142{,}875$ mmHg, $s_2 \doteq 8{,}758$ mmHg
(po léčbě), obě skupiny po 8 hodnotách.

1. Proveďte jeho Studentův t-test a porovnejte výsledek s párovým testem.
2. Vysvětlete, proč se výsledky liší, ačkoli je rozdíl průměrů v obou analýzách stejný.

### Příklad 6: Výstup programu

Program cvičení 5 vypsal pro hmotnost samců a samic tučňáka druhu Chinstrap
(Palmer Penguins):

```text
F = s1²/s2² = 1.611, df = (33, 33), p = 0.1762
Leveneův test (scipy, medián): p = 0.1790
H0: mu1 = mu2, H1: mu1 ≠ mu2 (alternative = two-sided), alfa = 0.05
samci: n = 34, průměr = 3939 g, s = 362.1 g, Shapirův-Wilkův test p = 0.8910
samice: n = 34, průměr = 3527 g, s = 285.3 g, Shapirův-Wilkův test p = 0.3055
Studentův t-test: t = 5.208, df = 66, p = 2.044e-06
  95% IS pro mu1 - mu2: (253.9; 569.6) g
Welchův t-test: t = 5.208, df = 62.58, p = 2.264e-06
  95% IS pro mu1 - mu2: (253.7; 569.8) g
míra účinku: Cohenovo d = 1.263
```

1. Formulujte závěr včetně odhadu, intervalu spolehlivosti, míry účinku a předpokladů.
2. Proč mají oba t-testy stejnou statistiku $t$, ale různé stupně volnosti?
3. Ověřte Cohenovo $d$ z vypsaných hodnot.
4. Rozhodněte, zda je pravdivý výrok „Samci váží v průměru přesně o 411,8 g více než
   samice.“

### Příklad 7: Permutační test na malých datech

Dvě skupiny po třech studentech se učily slovíčka dvěma metodami. Počet zapamatovaných
slovíček ze 20: metoda A 14, 17, 20; metoda B 9, 11, 15. Otázka zní: „Je metoda A
účinnější?“

1. Stanovte hypotézy a spočítejte statistiku $T = \bar x_A - \bar x_B$.
2. Kolika způsoby lze šest hodnot rozdělit na dvě skupiny po třech? Pro kolik z nich je
   statistika aspoň tak velká jako pozorovaná? Určete přesnou p-hodnotu permutačního
   testu.
3. Jaká je nejmenší možná jednostranná a oboustranná p-hodnota při tomto rozsahu? Co to
   znamená pro test na hladině 0,05?
4. Porovnejte výsledek s jednostranným Studentovým t-testem ($t \doteq 2{,}157$).

### Příklad 8: Simulace hladiny Studentova a Welchova testu

Simulace vygenerovala ve čtyřech situacích A–D vždy 10 000 dvojic nezávislých výběrů
z normálních rozdělení se stejnou střední hodnotou ($H_0\colon \mu_1 = \mu_2$ platí)
a na každé dvojici provedla oboustranný Studentův i Welchův test na hladině 0,05.
Obrázek ukazuje podíl zamítnutí.

![Podíl zamítnutí platné H0 Studentovým a Welchovým testem](figures/ex05_levels.png)

1. Jaký podíl zamítnutí očekáváte u testu, který drží hladinu? Jaká je Monte Carlo chyba
   podílu?
2. Ve kterých situacích Studentův test hladinu nedrží? Vysvětlete rozdíl mezi
   situacemi C a D.
3. Který test doporučíte pro dva nezávislé výběry s neznámými rozptyly?

