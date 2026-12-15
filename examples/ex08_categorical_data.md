# Sada 8: Kategoriální data

> K řešení jsou potřeba statistické tabulky: kvantily rozdělení χ² a normovaného normálního
> rozdělení.

Sada navazuje na cvičení 8. Pracuje se s papírem a kalkulačkou. Výsledky zaokrouhlujte
na 4 platné číslice, kvantily na 3 desetinná místa jako ve statistických tabulkách,
mezivýsledky nezaokrouhlujte. Hladina významnosti je $\alpha = 0{,}05$ a spolehlivost
intervalů 95 %, pokud zadání neříká jinak. U každého testu nejprve formulujte hypotézy
a ověřte předpoklady, teprve potom počítejte.

## Přehled vztahů

| Veličina | Vztah |
|---|---|
| očekávaná četnost (dobrá shoda) | $E_i = n p_i$ |
| očekávaná četnost (nezávislost) | $e_{ij} = n_{i\cdot}\, n_{\cdot j}/n$ |
| statistika $\chi^2$ | $\sum (O - E)^2/E$ přes všechny kategorie nebo buňky; zamítá se pro $\chi^2 \ge \chi^2_{1-\alpha;\,df}$ |
| stupně volnosti | dobrá shoda $df = k - 1 - m$ ($m$ odhadnutých parametrů), nezávislost $df = (r-1)(c-1)$ |
| předpoklad $\chi^2$ testů | všechny očekávané četnosti aspoň 5 |
| pravděpodobnost tabulky 2 × 2 | $P = \binom{a+b}{a}\binom{c+d}{c} \big/ \binom{n}{a+c}$ |
| Fisherův test | p-hodnota = součet $P$ všech tabulek se stejnými součty, pro které $P \le P_{\mathrm{pozorovaná}}$ |
| McNemarův test | $\chi^2 = (\lvert b - c\rvert - 1)^2/(b + c)$, $df = 1$ |
| Cramérovo $V$ | $\sqrt{\chi^2/(n\,(\min(r, c) - 1))}$ |
| poměr rizik | $RR = \dfrac{a/(a+b)}{c/(c+d)}$, $SE(\ln RR) = \sqrt{1/a - 1/(a+b) + 1/c - 1/(c+d)}$ |
| poměr šancí | $OR = ad/(bc)$, $SE(\ln OR) = \sqrt{1/a + 1/b + 1/c + 1/d}$ |
| interval pro $RR$, $OR$ | $\exp\bigl(\ln \theta \pm z_{1-\alpha/2}\, SE\bigr)$ |
| Mantelův–Haenszelův odhad | $OR_{MH} = \sum_k (a_k d_k/n_k) \big/ \sum_k (b_k c_k/n_k)$ |

### Příklad 1: Příjmy na pohotovost

Pohotovost zaznamenala během jednoho měsíce 150 neplánovaných příjmů v pracovních
dnech: v pondělí 38, v úterý 26, ve středu 31, ve čtvrtek 22 a v pátek 33.

1. Formulujte hypotézy testu, že jsou příjmy rovnoměrně rozložené do pracovních dnů.
2. Spočítejte očekávané četnosti, statistiku $\chi^2$ a počet stupňů volnosti.
3. Rozhodněte na hladině 0,05 pomocí kritické hodnoty.

### Příklad 2: Štěpný poměr 9 : 3 : 3 : 1

Podle Mendelových zákonů mají potomci křížení dvou heterozygotů fenotypy A, B, C, D
v poměru 9 : 3 : 3 : 1. V pokusu bylo 180 potomků: 104 s fenotypem A, 38 s B, 29 s C
a 9 s D.

1. Spočítejte očekávané četnosti a ověřte předpoklad testu.
2. Spočítejte příspěvky jednotlivých fenotypů ke statistice $\chi^2$ a celou statistiku.
3. Rozhodněte, zda data odpovídají poměru 9 : 3 : 3 : 1.

### Příklad 3: Počet volání za hodinu a slučování kategorií

Dispečink zaznamenal počet tísňových volání ve 100 náhodně vybraných hodinách:

| počet volání | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| počet hodin | 30 | 38 | 20 | 9 | 3 |

Víc než 4 volání za hodinu nenastalo. Otestujte, zda počet volání odpovídá Poissonovu
rozdělení.

1. Odhadněte parametr $\lambda$ Poissonova rozdělení průměrem.
2. Spočítejte očekávané četnosti pro 0, 1, 2, 3 a nejméně 4 volání. Je splněn předpoklad
   testu? Pokud ne, sloučte kategorie.
3. Spočítejte statistiku $\chi^2$, počet stupňů volnosti a rozhodněte.

### Příklad 4: Způsob dopravy do školy

Ve dvou ročnících střední školy (60 žáků v každém) se zjišťoval obvyklý způsob dopravy
do školy:

| ročník | pěšky | MHD | auto |
|---|---|---|---|
| první | 18 | 32 | 10 |
| čtvrtý | 12 | 22 | 26 |

1. Formulujte hypotézy a spočítejte očekávané četnosti.
2. Spočítejte statistiku $\chi^2$, stupně volnosti a rozhodněte.
3. Spočítejte Cramérovo $V$. Která buňka přispívá ke statistice nejvíce?

### Příklad 5: Dominantní ruka a oko

Skupina naměřila na cvičení dominantní ruku a dominantní oko 19 studentů:

| ruka | oko pravé | oko levé |
|---|---|---|
| pravá | 12 | 4 |
| levá | 0 | 3 |

1. Spočítejte očekávané četnosti. Lze použít χ² test nezávislosti?
2. Vypište všechny tabulky se stejnými řádkovými a sloupcovými součty a spočítejte jejich
   pravděpodobnosti.
3. Spočítejte p-hodnotu oboustranného Fisherova testu a rozhodněte.

### Příklad 6: Názor na očkování před kampaní a po ní

Osmdesáti osobám se položila otázka „Necháte se očkovat?“ před informační kampaní a znovu
po ní:

| před kampaní | po kampani ano | po kampani ne |
|---|---|---|
| ano | 40 | 5 |
| ne | 16 | 19 |

1. Spočítejte podíl odpovědí „ano“ před kampaní a po ní.
2. Zvolte vhodný test a rozhodněte, zda se podíl odpovědí „ano“ změnil.
3. Proč nelze použít χ² test nezávislosti tabulky 2 × 2 s řádky „před / po“ a sloupci
   „ano / ne“?

### Příklad 7: Očkování a chřipka

V kohortě 400 zaměstnanců se sledovalo, kdo během sezóny onemocněl chřipkou:

| skupina | chřipka ano | chřipka ne |
|---|---|---|
| očkovaní | 12 | 188 |
| neočkovaní | 30 | 170 |

1. Spočítejte poměr rizik a jeho 95% interval spolehlivosti.
2. Spočítejte poměr šancí a jeho 95% interval spolehlivosti.
3. Interpretujte oba poměry. Který z nich by šlo odhadnout, kdyby šlo o studii případů
   a kontrol (výzkumník by zvolil 42 nemocných a 358 zdravých)?

### Příklad 8: Dvě nemocnice

Dvě nemocnice porovnávají přežití pacientů po operaci. Pacienti jsou rozdělení podle
stavu před operací:

| stav | nemocnice A: přežilo / operováno | nemocnice B: přežilo / operováno |
|---|---|---|
| lehký | 48 / 50 | 270 / 300 |
| těžký | 105 / 150 | 30 / 50 |

1. Spočítejte podíl přeživších v obou nemocnicích zvlášť pro lehký a těžký stav
   a v souhrnné tabulce (obě vrstvy sečtené). Co pozorujete?
2. Spočítejte poměr šancí přežití (A proti B) v obou vrstvách a v souhrnné tabulce.
3. Spočítejte Mantelův–Haenszelův společný poměr šancí a vysvětlete rozdíl proti
   souhrnné tabulce.

