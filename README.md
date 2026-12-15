# SPST – šablony cvičení

Repozitář obsahuje šablony cvičení a zadání příkladů k procvičení předmětu SPST
(Statistická analýza dat). Zadání cvičení, příklady a popis knihovny `spst-lib` jsou také
na webu předmětu: <https://cesa-spst.github.io/spst-student/>.

## Cvičení

- [`labs/cv01_descriptive_statistics/`](labs/cv01_descriptive_statistics/README.md): Cvičení 1: Data a popisná statistika
- [`labs/cv02_outliers_normality/`](labs/cv02_outliers_normality/README.md): Cvičení 2: Odlehlé hodnoty, normalita, transformace
- [`labs/cv03_confidence_intervals/`](labs/cv03_confidence_intervals/README.md): Cvičení 3: Výběrová rozdělení a intervaly spolehlivosti
- [`labs/cv04_one_sample_tests/`](labs/cv04_one_sample_tests/README.md): Cvičení 4: Testování hypotéz, jednovýběrové testy
- [`labs/cv05_two_sample_tests/`](labs/cv05_two_sample_tests/README.md): Cvičení 5: Dva výběry, parametrické testy
- [`labs/cv06_power_multiple_testing/`](labs/cv06_power_multiple_testing/README.md): Cvičení 6: Síla testu a mnohonásobné testování
- [`labs/cv07_anova_nonparametric/`](labs/cv07_anova_nonparametric/README.md): Cvičení 7: ANOVA a neparametrické testy
- [`labs/cv08_categorical_data/`](labs/cv08_categorical_data/README.md): Cvičení 8: Kategoriální data
- [`labs/cv09_correlation/`](labs/cv09_correlation/README.md): Cvičení 9: Korelace
- [`labs/cv10_linear_regression/`](labs/cv10_linear_regression/README.md): Cvičení 10: Lineární regrese
- [`labs/cv11_diagnostic_agreement/`](labs/cv11_diagnostic_agreement/README.md): Cvičení 11: Diagnostické testy a shoda metod
- [`labs/cv12_mini_study/`](labs/cv12_mini_study/README.md): Cvičení 12: Mini-studie

## Příklady k procvičení

- [`examples/ex01_descriptive_statistics.md`](examples/ex01_descriptive_statistics.md): Sada 1: Data a popisná statistika
- [`examples/ex02_outliers_normality.md`](examples/ex02_outliers_normality.md): Sada 2: Odlehlé hodnoty, normalita, transformace
- [`examples/ex03_confidence_intervals.md`](examples/ex03_confidence_intervals.md): Sada 3: Intervaly spolehlivosti
- [`examples/ex04_one_sample_tests.md`](examples/ex04_one_sample_tests.md): Sada 4: Jednovýběrové testy
- [`examples/ex05_two_sample_tests.md`](examples/ex05_two_sample_tests.md): Sada 5: Dva výběry
- [`examples/ex06_power_multiple_testing.md`](examples/ex06_power_multiple_testing.md): Sada 6: Síla testu a mnohonásobné testování
- [`examples/ex07_anova_nonparametric.md`](examples/ex07_anova_nonparametric.md): Sada 7: ANOVA a neparametrické testy
- [`examples/ex08_categorical_data.md`](examples/ex08_categorical_data.md): Sada 8: Kategoriální data
- [`examples/ex09_correlation.md`](examples/ex09_correlation.md): Sada 9: Korelace
- [`examples/ex10_linear_regression.md`](examples/ex10_linear_regression.md): Sada 10: Lineární regrese
- [`examples/ex11_diagnostic_agreement.md`](examples/ex11_diagnostic_agreement.md): Sada 11: Diagnostické testy a shoda metod
- [`examples/ex12_mini_study.md`](examples/ex12_mini_study.md): Sada 12: Souhrnná volba testu

## Použití (Windows, PowerShell)

Všechna cvičení najednou stáhnete příkazem (je potřeba nainstalovaný git):

```powershell
git clone --single-branch https://github.com/CESA-SPST/spst-student.git
```

Šablonu jednoho cvičení lze stáhnout z webu jako zip. Každé cvičení se spouští ze svého
adresáře a má vlastní `requirements.txt`; postup uvádí `README.md` cvičení, například:

```powershell
cd spst-student\labs\cvNN_<název>
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python cviceni_NN.py
python -m pytest -v
```

Nová cvičení a opravy šablon se stáhnou příkazem `git pull`. Vlastní změny před
aktualizací uložte commitem; postup popisuje stránka *Jak pracovat se šablonami
a knihovnou spst-lib* na webu předmětu.

Kód se neodevzdává; testy ve cvičeních slouží k vlastní kontrole. Obsah repozitáře vzniká
automaticky z podkladů vyučujících a mění se jen publikací.
