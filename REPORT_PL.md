# BYBLOS Research Lab — raport badawczy i przekazanie projektu

**Data:** 13 grudnia 2026 r.  
**Adresat:** Astra / Codex, kontynuacja prac w lokalnym repozytorium  
**Zakres:** tabliczki brązowe c i d z Byblos; dodatkowo wstępna obserwacja szpatułki e  
**Status:** badanie eksploracyjne, brak zweryfikowanego rozszyfrowania

## 0. Streszczenie wykonawcze

Celem projektu jest odkrycie systemu pisma, języka oraz możliwie wiarygodnego odczytu inskrypcji z Byblos, przede wszystkim tabliczki d. W rozmowie wykonano sześć iteracji badań (wczesne skrypty mają odrębną numerację rund). Projekt przeszedł od statystyki znaków przez analizę formuł, porównanie konkurencyjnych kluczy, eksperymenty leksykalne i paleograficzne do HMM, algorytmów genetycznych oraz prototypu grafowego. Raport syntetyzuje rozmowę, kod i zachowane logi; logi mają pierwszeństwo przed zaokrąglonymi wypowiedziami w rozmowie. Podczas przekazania ponownie sprawdzono liczebności, entropię, indeks koincydencji, powtórzenia wewnątrz wierszy i pozycje E19 bezpośrednio na lokalnej transkrypcji. Pozostałe wartości pochodzą z wcześniejszych logów lub, w pierwszej rundzie, z rozmowy i zachowanego kodu. Nie powtórzono wszystkich długich obliczeń ani nie dokonano nowej weryfikacji fotografii i publikacji.

Najważniejsze wyniki:

- W lokalnym zapisie c i d jest 676 niemaskowanych pozycji i 77 typów znaków łącznie. Długi tekst d wykazuje silną powtarzalność n-gramów, również po zachowaniu liczebności wszystkich bigramów.
- E7/G17 to interesująca para alternacji kontekstowych, ale kontrola zachowująca bigramy nie wykazuje istotności (p = 0,1768). Nie dowiedziono fleksji.
- Czterostanowy HMM zmniejsza błąd predykcji na drugiej tabliczce względem unigramu o około 2,6% (c→d) i 1,3% (d→c). To umiarkowany, powtarzalny kierunkowo efekt w zachowanym eksperymencie, nie rozpoznanie gramatyki.
- Z uproszczonych kluczy spółgłoskowych na d najlepiej zazwyczaj wypada klucz wyprowadzony z proponowanej sylabifikacji Briana Collessa. Nie jest to dowód jego poprawności; model testuje dopasowanie do małych próbek zachodniosemickich, a klucz powstał w podobnym założeniu językowym.
- Genetyczna optymalizacja klas fonetycznych daje niewielką poprawę między tabliczkami; niezależnie optymalizowane mapowania nie zbiegają się do jednego klucza. Dopasowania słownikowe są ponad niektórymi prostymi kontrolami losowymi, lecz znacznie słabsze od autentycznych tekstów porównawczych.
- Hipotezy Baalat/Gebal, daty „w siódmym roku”, imienia Ḥuru-Baʿilu, modlitwy i dokumentu polityczno-prawnego pozostają niepotwierdzone. Nie można przedstawić ich jako tłumaczenia.
- Dalsze zwiększanie liczby losowych prób na tych samych 676 znakach nie rozwiąże głównego problemu. Priorytet: audyt korpusu, nowe inskrypcje, testy na znanych pismach i model dopuszczający sylaby, logogramy oraz niepewność znaku i segmentacji.

## 1. Dane, konwencje i pochodzenie

Pierwotna transkrypcja została ręcznie przepisana z projektu Abjads, który wykorzystuje oznaczenia Dunanda. Identyfikatory typu A10, E7, G17 nie oznaczają wartości fonetycznych. Zapis źródłowy przechowuje `original/byblos_analysis.py` (`raw_c`, `raw_d`), a jego kopia robocza znajduje się w `src/`. Z pliku utworzono dodatkowo TSV z identyfikatorami tabliczki, strony (roboczy podział), wiersza, pozycji, znaku surowego, zamaskowanego i flagą wykluczenia. TSV to eksport, nie niezależna transkrypcja.

| Parametr | c | d |
|---|---:|---:|
| Wiersze | 15 | 41 |
| Pozycje w lokalnym zapisie | 228 | 466 |
| Pozycje niemaskowane | 217 | 459 |
| Wykluczone pozycje | 11 | 7 |
| Typy niemaskowanych znaków | 52 | 67 |
| Entropia empiryczna, bity/znak | 5,160485 | 5,511482 |
| Indeks koincydencji | 0,031618 | 0,025887 |

Łączna liczba typów: 77; liczba wspólnych typów: 42. Liczby odnoszą się do lokalnego zapisu, a nie do kanonicznego katalogu znaków. W publikacjach występują inne liczby, np. około 457 lub 461 znaków d, zależnie od konwencji. Nie należy traktować 77 typów jako dowodu, że pismo ma 77 grafemów. Identyfikatory takie jak A520 i A5555 oraz oznaczenia `?n` wymagają porównania z oryginalnym katalogiem.

**Przetwarzanie.** Funkcja `mask()` zastępuje dwa sporne znaki w pierwszym wierszu d oraz końcową serię siedmiu E19 w c znakami niepewnymi. Pozostałe pozycje z `?` również stanowią bariery. Nie sklejano fragmentów po obu stronach niepewnej pozycji. Analiza podstawowa liczy n-gramy w wierszach; analiza ciągła łączy wiersze z zachowaniem roboczych granic stron (c: po 13; d: po 22). Należy sprawdzić podział stron oraz kierunek odczytu na wydaniu źródłowym; skrypty przyjmują kierunek lokalnej transkrypcji jako podstawowy.

**Materiał porównawczy.** `byblos_language_test.py` zawiera ręcznie zebrane fragmenty fenickie (KAI 4 i KAI 14: 807 znormalizowanych pozycji) oraz ugaryckie (KTU 1.3, 1.4 i 1.6: 1301). W rundzie 4 dodano KAI 24 (283 pozycje). Normalizacja redukuje alfabet do 22 klas, scala część odrębnych ugaryckich fonemów i mapuje część zapisu samogłoskowego na apostrof. To uproszczony model porównawczy, nie fonologicznie pełny korpus. Nie pobrano kompletnych korpusów akadyjskich, egipskich, huryckich ani hebrajskich. W rundach 4–6 porównania kluczy często ograniczono do wspólnego podzbioru 63 znaków (w d 448 pozycji unigramowych, 430 bigramowych, 415 trigramowych). Nie mieszać tych mianowników z pełnymi 459 pozycjami.

## 2. Iteracja 1 — statystyka, powtórzenia i pierwsze kotwice

**Kod:** `byblos_analysis.py`, `byblos_extra.py`.

Zliczono częstości znaków, entropię Shannona i indeks koincydencji. Najczęstsze identyfikatory d: E7 (32), E8 (26), G3 (20), E6 (19), D2 i G8 (po 16), D3, F5 i B5 (po 15), G6 i G17 (po 14), E5 (13). Nie wyciągać wniosku, że E7 oznacza konkretną częstą głoskę; rozkład zależy od systemu pisma i gatunku.

**Monte Carlo, null unigramowy.** Wygenerowano 5000 tekstów zachowujących rozkład znaków, długości wierszy oraz bariery. Statystyka to liczba par identycznych n-gramów `Σ f(g)(f(g)-1)/2`, nie liczba unikalnych słów.

| n | Pary powtórzeń d w wierszach (sprawdzone przy pakowaniu) | Średnia losowa raportowana wcześniej |
|---|---:|---:|
| 2 | 217 | 58,056 |
| 3 | 60 | 1,245 |
| 4 | 20 | 0,033 |
| 5 | 4 | 0,0004 |
| 6 | 2 | — |

Dla n = 2–5 w rozmowie raportowano brak przekroczeń w 5000 próbach, empiryczne p ≈ 0,0002. Średnie i p z pierwszej rundy nie mają zachowanego osobnego logu; kod jest dostępny do powtórzenia. Null niszczy wszystkie zależności lokalne. Wynik pokazuje uporządkowanie, nie język czy znaczenie.

**Najważniejsze sekwencje (po połączeniu wierszy w obrębie strony):**

| ID | Ciąg | Położenie |
|---|---|---|
| α | E23 E7 A21 G13 G1 A10 E7 E23 B8 E18 | d 21–22, 27 |
| β | A17 E5 G6 E8 G3 F5 E5 E6 | d 11, 13–14 |
| γ | G4 E8 B3 D4 A4 G8 | d 3, 23–24 |
| δ | E6 B5 E8 E7 | d 24, 25, 28, 29 |
| ε | A14 A18 B8 D3 D4 G6 | c 8, d 16 |

Wspólne unikalne ciągi c/d: 16 trójek, 5 czwórek, 2 piątki, 1 szóstka. Pierwotna kontrola losowa zachowywała unigramy. Są to kandydaci na powtarzalne jednostki, nie zidentyfikowane wyrazy. Sekwencja α może przekraczać granicę wyrazu; nie ma pewnych separatorów.

**Hipotezy fonetyczne z pieczęci cylindrycznej.** W rozmowie rozpatrywano pieczęć przypisywaną pismu Byblos z przedstawieniem rodziny Echnatona, w której Mäder proponował m.in. wartości me i pa na podstawie imion córek. H1 → pa oraz później E6 → en to robocze identyfikacje graficzne, nie potwierdzone mapowania. Przynależność pieczęci do tego pisma jest kwestionowana w Vita i Zamora (2018). Nie traktować jej jako pewnej bilingwy. Odczyty H1 → ku (Colless) i E6 → la (Colless) są konkurencyjne.

## 3. Iteracja 2 — kontrola zachowująca bigramy i alternacje

**Kod/log:** `byblos_round3.py`, `byblos_round3_results.txt`.

Losowano 10 000 ścieżek Eulera w grafie skierowanym znaków; dla każdego segmentu zachowano jego pierwszy znak i dokładny multizbiór krawędzi (bigramów). Sprawdzono programowo zgodność bigramów dla pierwszej symulacji. Losowanie kolejności krawędzi nie jest jednostajnym rozkładem po wszystkich możliwych ciągach; dlatego p jest warunkowe wobec tej procedury.

| n | Pary powtórzeń d | Średnia null | Maksimum null | p MC | Wspólne unikalne n-gramy c/d | p dla wspólności |
|---|---:|---:|---:|---:|---:|---:|
| 3 | 73 | 37,5127 | 58 | 0,000100 | 16 | 0,000200 |
| 4 | 28 | 5,2651 | 19 | 0,000100 | 5 | 0,000200 |
| 5 | 13 | 0,5904 | 7 | 0,000100 | 2 | 0,034597 |
| 6 | 9 | 0,0772 | 4 | 0,000100 | 1 | 0,034597 |
| 7 | 6 | 0,0107 | 3 | 0,000100 | 0 | 1 |
| 8 | 4 | 0,0011 | 2 | 0,000100 | 0 | 1 |

Wniosek: d wykazuje regularności wyższego rzędu ponad ten konkretny model bigramowy. Wspólne sekwencje między dokumentami są interesujące, ale p dla dłuższych ciągów jest słabsze i bez korekty wielokrotnych testów.

**Wzorzec G13–X–A10–Y:** c: G13 B11 A10 G17 (3) oraz G13 B11 A10 E7 (2); d: G13 G1 A10 G17 (1) oraz G13 G1 A10 E7 (3). G1 występuje w d 12 razy, w c zero; B11 występuje również w d poza tym rdzeniem. Zmiany X/Y mogą być odmiennymi znakami, alografami, fonetyką lub sąsiedztwem słów. Nie wolno scalać znaków bez kontroli.

## 4. Iteracja 3 — modele językowe, kotwice Baalat/Gebal i wyżarzanie

**Kod/logi:** `byblos_language_test.py`, `byblos_anchor_validation.py`, `byblos_constrained.py` i odpowiadające pliki `*_results.txt`, `*_keys.json`.

Model: logarytmiczne prawdopodobieństwa unigramów, bigramów i trigramów z pseudolicznikiem 0,5, wagi 0,15/0,35/0,50. Wyższy (mniej ujemny) wynik oznacza lepsze dopasowanie. To średnia ważona różnych n-gramów, nie posterior poprawnego tłumaczenia. Podstawowy klucz Cartwrighta grupuje znaki w klasy spółgłoskowe. Symulowane wyżarzanie w pierwszym teście permutowało całe klasy (12 restartów × 2500 kroków × 2 języki × 2 kierunki = 120 000 kroków). Testy kontrolne: po 5000 permutacji klas dla kluczy i kontroli pozytywnej (50 000 łącznie w tym skrypcie).

**Kotwice:** G13=b, B11/G1=ʿ, A10=l, G17=t → bʿlt (Baalat); E23=g, B8=b, E10=l → gbl (Gebal/Byblos). Odczyt Cartwrighta był inny: E23 B8 E10 proponowano jako egipską nazwę miasta typu KPN. Kotwice zostały narzucone dla eksperymentu, nie odczytane niezależnie.

| Model | Cartwright c / d | Kotwice c / d | p Cartwright c / d | p kotwic c / d |
|---|---|---|---|---|
| Fenicki | −4,6253 / −4,6601 | −4,4319 / −4,5881 | 0,0176 / 0,0192 | 0,0002 / 0,0020 |
| Ugarycki | −4,6784 / −4,7014 | −4,5455 / −4,6571 | 0,03179 / 0,02819 | 0,0008 / 0,0106 |

Kontrola po usunięciu 6 wystąpień kotwic w c oraz 3 w d, bez KAI 4 dla fenickiego modelu, z losowaniem przypisań dla tych samych znaków:

| Model | Zmiana score c | p c | Zmiana score d | p d |
|---|---:|---:|---:|---:|
| Fenicki | +0,02456 | 0,0158 | +0,03278 | 0,07359 |
| Ugarycki | +0,06081 | 0,09498 | +0,03600 | 0,08598 |

Tylko fenicki wynik c osiąga nominalne p < 0,05; bez korekty wielokrotnych prób. W modelu z ośmioma ustalonymi znakami zamieniano przypisania pojedynczych pozostałych znaków z zachowaniem liczby znaków w klasie (10 × 4000 × 4 = 160 000 prób; część pominięta dla identycznych wartości).

| Model | Zgodność najlepszych niezależnych kluczy na wspólnych znakach (wg wcześniejszej analizy) | Przy ustalonych kotwicach, wspólne wolne znaki |
|---|---:|---:|
| Fenicki | 0/42 | 3/35 |
| Ugarycki | 4/42 | 2/35 |

W logu kotwic także zgodność po wszystkich 77 typach: 0 fenicki, 8 ugarycki. W logu optymalizacji ograniczonej: 5/69 wolnych w obu językach. Wyniki nie potwierdzają zbieżności klucza. Po dodatkowej analizie paleograficznej hipoteza A10=l została osłabiona przez konkurencyjną wartość n. Dalszy system ma traktować nazwy własne jako miękkie hipotezy, nie sztywne fakty.

## 5. Iteracja 4 — klucz Collessa, hipoteza daty i alternatywne znaczenia

**Kod/logi:** `byblos_round4.py`, `byblos_round4_compare.py`, `byblos_round4_holdout.py` i logi.

Ręcznie dopasowano linie proponowanych odczytów sylabicznych Collessa do lokalnych identyfikatorów; zachowano tylko linie o zgodnych liczbach pozycji, wyłączono c11 (16 vs 15). Uzyskano 142 pary z c i 270 z d. Zgodność mapowania odtworzonego na c z odczytem Collessa d wyniosła 204/204 porównywalnych pozycji; w kierunku odwrotnym 132/133. To sprawdzenie konsekwencji **tego samego autora**, nie niezależna walidacja jego wartości fonetycznych.

| Klucz | Fenicki c: p | Fenicki d: p | Ugarycki c: p | Ugarycki d: p |
|---|---:|---:|---:|---:|
| Cartwright | 0,0218 | 0,0204 | 0,0382 | 0,0466 |
| Baalat | 0,0002 | 0,0030 | 0,0008 | 0,0160 |
| Colless | 0,0002 | 0,0002 | 0,0004 | 0,0002 |
| Data | 0,0352 | 0,0030 | 0,0868 | 0,0576 |

Porównanie na 63 wspólnych typach, 5000 permutacji na kombinację. Dla d score Collessa −4,4597 (fenicki), −4,4219 (ugarycki), wyższe od Cartwrighta (−4,6567, −4,7178). Nie można na tej podstawie wybrać rodziny językowej: modele mają różne rozkłady, rozmiary i normalizację, a punkt odniesienia nie jest kalibrowany między językami.

**Data:** koniec c zawiera D3 E14 E8 G17 ?9 ?10 oraz 7× E19. Wzorując się na propozycji Dhorme'a, testowano b-š-n-t (formuła „w roku”). W alternatywnym kluczu zmieniono trzy wartości, G17=t było już przypisane. Wynik d, poza pierwotną formułą: Δ = +0,0677, p = 0,0062 w fenickim; Δ = −0,0022, p = 0,1068 w ugaryckim. Na dodatkowej próbce KAI24: p = 0,3831; bez KAI4: p = 0,0045; po połączeniu KAI24 z fenickim bez KAI4: p = 0,0193. Efekt nie jest stabilny względem korpusu. Nie znamy znaczenia dwóch znaków przed liczbą ani rodzaju liczebnika. E19 ma również pojedyncze wystąpienia c7 i d31.

**Imię władcy:** G7 A9 D3 E11 F3 (d1), G7 A4 D3 E11 F3 (d10), G7 A3 D3 E11 F3 (d19). Colless interpretuje jako Ḥuru-Baʿilu. Zmiana drugiego znaku może być wariantem lub odmienną formą, lecz test alografów nie daje jednoznacznego wsparcia. Proponowane treści polityczne, prawo, przymierze, daniny i sankcje są hipotezami z wcześniejszych odczytów, nie nowym tłumaczeniem projektu.

**Kandydat na alternację:** E6 B5 E8 + E7 (4) lub G3 (2); Colless: la-ki-ti-ma / la-ki-ti-ya. Nie dowiedziono, że to wspólny rdzeń lub że odnosi się do prawa.

## 6. Iteracja 5 — paleografia, słownik, alografy i coda

**Kod/log:** `byblos_round5.py`, `byblos_round5_results.txt`, README rundy 5.

Ręczne mapowania inspirowane porównaniami Hoch i Morenza (Vita i Zamora 2018, fig. 23a, 26a–b, 29) zestawiono z Cartwrightem i Colless'em. Zgodne w obu mapowaniach: A10=n, A12=ʿ, A16=r, D3=b. Konflikty: D5=d/ḥ, E3=ʿ/q. Inne propozycje: G17=t, B5=k, E6=l, D4=t. Nie dokonano niezależnego pomiaru kształtu znaków; poprawność crosswalku trzeba odtworzyć z figur. Acrofonia zakłada nazwę obiektu w danym języku (np. wąż *naḥaš*, dom *baytu*, oko *ʿaynu*), lecz sama zgodność kształtu nie dowodzi fonetyki. Nie wprowadzać domyślnie E19=g do modelu, gdyż możliwa jest funkcja liczbowa.

**Słownik i segmentacja DP.** Dwa małe słowniki (fenicki 96 form, ugarycki 143). Algorytm szuka optymalnego podziału, dopuszczając nieznane odcinki; nie jest to dowód segmentacji. Test kierunku odczytu: porównanie z zapisem odwróconym.

| Klucz | Pokrycie ugaryckie c: normalnie / od tyłu | Pokrycie ugaryckie d: normalnie / od tyłu |
|---|---:|---:|
| Cartwright | 11,48 / 14,35% | 14,96 / 13,17% |
| Baalat | 11,96 / 12,92% | 12,72 / 10,71% |
| Colless | 17,22 / 25,36% | 21,43 / 18,97% |
| Colless+Hoch | 18,18 / 25,36% | 21,88 / 19,20% |
| Colless+Morenz | 17,22 / 25,36% | 20,54 / 18,53% |
| Autentyczny tekst ugarycki | 40,50 / 21,71% (kontrola) | — |

Najlepszy wariant dla d (Colless+Hoch) działa na c lepiej po odwróceniu kierunku, co podważa interpretację. W oddzielnych testach n-gramowych zmiany paleograficzne nie uzyskały p < 0,05 w kontroli losującej jedynie zmienione przypisania. Przykład d, fenicki, Colless+Hoch: Δ = +0,01852, p = 0,1509.

**Test alografów:** po wyłączeniu pierwotnej formuły i jej sąsiedztwa oceniano predykcję na innych stronach. Dodatnia różnica oznacza poprawę po połączeniu. B11/G1: −0,521 bit/event w przód, −0,2414 w tył; brak wsparcia dla scalenia. A3/A4/A9: +0,0095 w przód, −0,4345 w tył; niejednoznaczne. Małe liczebności.

**Coda:** zainspirowano się niezależną hipotezą strukturalną projektu GoodClaudeHunting (nierecenzowaną), postulującą podział po d30. Sprawdzono pokrycie znaków powtarzającymi się sekwencjami wewnątrz wierszy; 10 000 przestawień wierszy dla każdego progu.

| Minimalna długość powtórzenia | d1–30 | d31–41 | p |
|---|---:|---:|---:|
| 3 | 138/347 = 39,77% | 8/112 = 7,14% | 0,0001 |
| 4 | 87/347 = 25,07% | 4/112 = 3,57% | 0,0043 |
| 5 | 24/347 = 6,92% | 0/112 = 0% | 0,26677 |

Dane wspierają różnice w skupieniu powtórzeń dla tego podziału; null zakłada wymienialność wierszy, może nie uwzględniać różnicy stron, długości i tematyki. Nie wynika z nich liturgiczny charakter ani liczba części. Należy porównać wszystkie możliwe punkty zmiany, skorygować selekcję i uwzględnić obie strony. Nie jest to nowa, niewidziana inskrypcja.

**Szpatułka e:** roboczy odpis fragmentu z fig. 13: `A17 B3 ? E4 ? ? A17 ?` / `? E3 E18 ?` / `E19 × 5`. Nie był użyty w testach ilościowych, wymaga ponownego odczytu fotografii. Seria pięciu znaków może być liczbą; nie dowodzi datowania.

## 7. Iteracja 6 — test dziesięciu metod

**Kod/logi:** `byblos_round6.py`, `byblos_round6_extra.py`, `byblos_round6_results.txt`, `byblos_round6_extra_results.txt`. Rozdział syntetyzuje ostatnie eksperymenty wraz z analizami jakościowymi. Nie wszystkie metody są porównywalne jednym wskaźnikiem.

### 7.1. Metoda Kober: alternacje końcówkowe

Dla każdej dwuznakowej podstawy zebrano różne znaki następujące po niej. Pięć par alternacji występuje na obu tabliczkach:

| Para | Podstawy na c | Podstawy na d |
|---|---|---|
| E7 / G17 | B11 A10; E14 E8 | E8 G3; G1 A10 |
| E5 / E8 | D3 B11 | E5 G6 |
| E23 / F5 | E22 E7 | A10 E7 |
| E1 / E7 | B8 E10 | B5 A12 |
| B9 / E8 | D3 E14 | E6 B5 |

Statystyka: maksymalna liczba niezależnych podstaw wspierających tę samą parę na słabszej z dwóch tabliczek. Obserwacja 2, średnia null 1,176; 1000 ścieżek Eulera; p = 0,176823. Wynik nieistotny. Opracowanie pełnej siatki Kober–Ventris wymaga więcej tekstów i wiarygodnej segmentacji. Nie narzucono fonetyki.

### 7.2. Bayes: wspólny vs osobne rozkłady znaków

Porównanie zintegrowanej wiarygodności modeli wielomianowych z symetrycznym priorem Dirichleta. log10 BF dodatni wspiera wspólny rozkład, ujemny dwa osobne.

| α na typ znaku | log10 BF wspólny/osobny |
|---:|---:|
| 0,1 | +1,6489 |
| 0,5 | −5,2506 |
| 1 | −2,3814 |
| 2 | +2,9561 |

Silna zależność od prioru. Model częstotliwości nie odpowiada wprost na pytanie o wspólny język. To nie jest pełna bayesowska deszyfracja; ta pozostaje do wykonania.

### 7.3. HMM: struktura ukryta

Modele 2/3/4 stany, 3 inicjalizacje każdy, 20 iteracji EM (łącznie 18 treningów). Wygładzanie stanów i emisji, wybór inicjalizacji na podstawie wiarygodności treningowej. Słownik 77 typów z obu dokumentów jest znany z góry; uwzględnić to przy projektowaniu ścisłego holdoutu.

| Model | c→d, bity/znak | d→c, bity/znak |
|---|---:|---:|
| Unigram | 6,323601 | 5,951764 |
| Bigram | 6,584115 | 6,179959 |
| HMM 2 | 6,323246 | 5,970056 |
| HMM 3 | 6,194903 | 5,996897 |
| HMM 4 | 6,160965 | 5,872486 |

HMM4 poprawia predykcję względem unigramu o 0,16264 i 0,07928 bita/znak; potrzebne przedziały niepewności, większy sweep wygładzania i walidacja na nowych obiektach. Nie wyprowadzono granic słów. Top 5 znaków emisji modelu uczonego na d: stan 1 E7/G17/B5/E8/E5; 2 F5/A4/D3/G13/D9; 3 D2/E8/E6/G3/G6; 4 G8/G1/G3/D4/C2. Numery stanów są arbitralne i nie odpowiadają nazwanym kategoriom gramatycznym.

### 7.4. Paleografia: ponowna ocena na wydzielonych próbkach językowych

Użyto dotychczasowych ręcznych mapowań Hoch/Morenz, a nie świeżego pomiaru obrazu. Ocena na ostatnim fragmencie PH/UG z wcześniejszego materiału. Wyższy score = lepiej.

| Klucz | Fenicki d | Ugarycki d |
|---|---:|---:|
| Cartwright | −4,5767 | −4,6942 |
| Colless | −4,4457 | −4,4081 |
| Colless+Hoch | −4,4378 | −4,4203 |
| Colless+Morenz | −4,4449 | −4,4181 |
| Cartwright+Hoch | −4,5697 | −4,6580 |
| Cartwright+Morenz | −4,5609 | −4,6688 |
| Baalat | −4,5190 | −4,6368 |

Brak konsekwentnej poprawy po narzuceniu wartości paleograficznych. Zgodność hipotez A10=n, A12=ʿ, A16=r, D3=b nie jest niezależnym dowodem fonetycznym.

### 7.5. Algorytm genetyczny

Populacja 40, 65 pokoleń, elita 8, 3 seedy na kierunek, 6 przebiegów, 15 600 ocen populacji (plus ocena końcowa). Krzyżowanie porządkowe i mutacja zamiany. Optymalizacja **permutacji klas Cartwrighta**, nie dowolnej mapy 77 znaków na sylaby.

| Kierunek | Bazowy train | Nowy train | Bazowy test | Nowy test |
|---|---:|---:|---:|---:|
| c→d | −4,59649 | −4,21267 | −4,63013 | −4,51810 |
| d→c | −4,63013 | −4,27887 | −4,59649 | −4,49956 |

Transfer dodatni, znacznie większa poprawa treningowa. Brak uzasadnienia, by utożsamiać optimum statystyczne z tłumaczeniem. Skrypt nie eksportuje kluczy GA i HMM jako trwałych artefaktów; następna wersja powinna zapisywać pełne parametry, stan RNG, wyniki wszystkich restartów.

### 7.6. Słownik / przybliżona analiza wyrazów pokrewnych

Wyrazy o długości ≥3 z próbek fenickich (81 form) i ugaryckich (124), po usunięciu wspólnych form z obu słowników. Maksymalizacja pokrycia przez niepokrywające się dopasowania podciągów (DP). Nie jest to analiza historycznych odpowiedniości fonetycznych w ścisłym sensie ani morfologiczna segmentacja.

| Klucz | Pokrycie UG c | Pokrycie UG d |
|---|---:|---:|
| Cartwright | 2,87% | 2,68% |
| Colless | 8,61% | 10,27% |
| Colless+Hoch | 8,61% | 8,93% |
| Colless+Morenz | 8,61% | 9,38% |
| Cartwright+Hoch | 1,44% | 2,68% |
| Cartwright+Morenz | 0% | 2,01% |
| Baalat | 9,09% | 4,91% |

Autentyczna próbka UG (ostatni fragment): 26,16%; autentyczna PH: 32,43%. Kontrola 500 permutacji dla wcześniej wybranego Colless+Hoch na d: UG 8,93%, p=0,001996; PH 3,35%, p=0,027944. Wartości p eksploracyjne, po wcześniejszej selekcji modeli, nie skorygowane. Podciągi UG w tym wariancie: rbʿ (3), l'm (3), brk (2), bʿl (1), ybn (1), ydšn (1), bty (1), ḥmš (1). PH: tḥt (2), bnm (2), ykn (1). Znaczenia potencjalne: cztery, błogosławić, pan, budować, mój dom, pięć; zależą od morfologii i kontekstu. Nie uzyskano spójnego zdania ani granic tych słów.

### 7.7. GNN: predykcja krawędzi grafu znaków

Prototyp PyTorch: one-hot + znormalizowane wiersze macierzy wejściowej i wyjściowej sąsiadów; warstwa 32, ReLU, predykcja softmax; 70% par z tabliczki treningowej buduje graf, pozostałe służą do uczenia predykcji, test na drugiej tabliczce. Pięć seedów na kierunek, 80 epok AdamW. Średnie bity na przewidywany znak docelowy:

| Model | c→d | d→c |
|---|---:|---:|
| Unigram (ten sam podzbiór grafu) | 6,28587 | 5,93544 |
| Bigram | 6,49956 | 6,16841 |
| Prototyp grafowy | 7,43733 | 6,99562 |

Wynik negatywny dla tej architektury. Nie porównywać bezpośrednio wartości z tabelą HMM (inny podział danych i mianownik). Na małym korpusie priorytet mają prostsze modele.

### 7.8. Kontekst archeologiczny (jakościowo)

Wcześniejsza kwerenda wskazywała, że tabliczki c/d i szpatułka b pochodzą ze wspólnego kontekstu wiązanego ze środkową epoką brązu. Wymaga sprawdzenia oryginalnego raportu wykopaliskowego. Hipotezy: tekst liturgiczny (powtórzenia), prawny lub królewski (potencjalne formuły), gospodarczy (liczebniki). Żaden gatunek nie został rozstrzygnięty. Pojedyncze E19 w d i siedmiokrotne w c osłabiają prostą hipotezę liczbowego rejestru dla d, ale nie wykluczają liczebników zapisanych słownie. Brak ilościowego klasyfikatora gatunku.

### 7.9. Brute force ograniczony do 6 klas

Wszystkie 720 permutacji klas h, r, w, t, ḥ, m; reszta klucza nieruszona. Wybór wyłącznie na podstawie treningu. Dla c→d wynik testowy −4,6410 (baza −4,6301), percentyl 45,42%; dla d→c −4,7007 (baza −4,5965), percentyl 2,78%. Ograniczony brute force przetrenowuje. Nie dowodzi nieskuteczności wszystkich metod dokładnych (np. SAT/SMT, beam search na ograniczonym modelu).

### 7.10. Bezpośrednie tłumaczenie LLM (jakościowo)

Wiersz d28: `B10 H1 D4 E6 B5 E8 E7 B10 H1 D4 A13 G3`. W propozycji Collessa: `za ku ta la ki ti ma za ku ta zu ya`. Robocza segmentacja `zakuta / lakitima / zakuta / zuya` pozwala spekulować o semickim rdzeniu związanym z czystością lub zwolnieniem z obowiązku; brak gramatycznie spójnego i niezależnie sprawdzalnego tłumaczenia. LLM służy wyłącznie generowaniu testowalnych hipotez i krytyce. Nie oceniano ilościowo jakości tłumaczenia.

## 8. Podsumowanie stanu hipotez

| Hipoteza | Stan | Następny test rozstrzygający |
|---|---|---|
| Tekst ma strukturę wyższego rzędu niż unigram/bigram | Wsparta konkretnymi kontrolami statystycznymi | Alternatywne nulle, analiza całego korpusu |
| E7/G17 to końcówki fleksyjne | Słaba, niepotwierdzona | Nowe podstawy, segmentacja, kontrola maksimum |
| B11=G1 (alografy) | Nie wsparta po wyłączeniu formuły | Kształt, skryba, nowe wystąpienia |
| A3/A4/A9 to warianty | Niejednoznaczna | Klasyfikacja obrazu i predykcja |
| Pismo sylabiczne/logosylabiczne | Wiarygodna hipoteza robocza, nie dowiedziona | Model syllabary vs abjad vs logosyllabary na kontrolach |
| Zachodniosemicki język | Trop, nie dowiedziony | Kalibrowane porównanie wielu rodzin i języków |
| Colless najlepszym kluczem | Najczęściej najlepszy dla d w testowanych konfiguracjach | Niezależne inskrypcje, pełny syllabary model |
| Baalat/Gebal | Osłabiona; kotwice wymuszone | Niezależna fonetyka i gramatyka |
| Data bšnt + 7 | Niejednolita zależnie od korpusu | Inskrypcja e i inne formuły liczbowe |
| H1=pa, E6=en | Słabe; pieczęć sporna | Zweryfikowany crosswalk i niezależne imiona |
| Ḥuru-Baʿilu | Propozycja Collessa, nie odczyt własny | Potwierdzona fonetyka i tytulatura |
| Coda d31–41 | Wsparta jako różnica powtórzeń dla podanego podziału | Analiza changepoint z korektą selekcji |
| Modlitwa / dokument prawny | Nierozstrzygnięte | Modele gatunkowe i nowy odczyt formuł |
| Pełne tłumaczenie | Nieosiągnięte | Stabilny klucz, niezależne przewidywania |

## 9. Audyt ryzyka i ograniczenia

1. Dane: ręczny odpis jednego internetowego źródła, bez niezależnej kontroli skanów. Weryfikacji wymagają inwentarz znaków, homografie, alografy, oznaczenia uszkodzeń, orientacja, podział stron. Nie mamy pełnych 15 inskrypcji wspominanych w badaniach Mädera. Nie należy ekstrapolować 77 typów na cały korpus.
2. c i d są holdoutami wyłącznie w ramach poszczególnych treningów. Obie wcześniej oglądano i wielokrotnie używano do selekcji metod, dlatego nie stanowią ślepego zbioru walidacyjnego. Ostatnie fragmenty PH/UG też były wcześniej używane w innych rundach.
3. Małe korpusy, wymuszone redukcje 30→22 klas w przypadku UG i uproszczona normalizacja zmieniają rozkłady. Nieporównywalne wyniki między językami bez kalibracji. Przyszłe modele powinny zachować oryginalne grafemy/fonemy i przechowywać warianty normalizacji.
4. Zbyt prosty model klucza: pełne pismo może kodować sylaby, logogramy, liczby, determinatywy, homofony i warianty. N-gram spółgłoskowy nie odzyskuje samogłosek ani morfologii. Optymalizacja klas nie przeszukuje całej przestrzeni kluczy.
5. Statystyka: p dotyczy konkretnego modelu zerowego, nie prawdopodobieństwa poprawnego odczytu. Wartości po selekcji hipotez wymagają korekt i replikacji. Euler-shuffle jest niejednostajny; tasowanie wierszy zakłada wymienialność. Rozmiar efektu, kontrola wyboru maksimum i kalibracja powinny towarzyszyć wynikom.
6. Klucze Cartwrighta/Collessa i paleograficzne crosswalki są lokalnymi rekonstrukcjami. Zgodność Collessa z własnymi odczytami jest niemal tautologiczna, nie walidacja zewnętrzna. Ręczne przypisania mogą być błędne. Nie oznaczać ich jako potwierdzone.
7. Klasyfikacje gatunku i znaczenia słów są interpretacjami, nie obserwacjami. Wymagana replikacja na wcześniej niebadanych tekstach i konsultacja epigraficzna. Nie ma gwarancji, że obecnie istniejące dane pozwalają na jednoznaczną deszyfrację.
8. Reprodukowalność: zachowano oryginalne skrypty/logi, zrobiono przenośne kopie z poprawionymi ścieżkami JSON. Pierwsze skrypty nie zapisywały logów automatycznie, nie wszystkie poprzednie testy ponowiono. Brakuje zamrożonych wersji pakietów, testów jednostkowych, pełnej historii danych, parametrów niektórych modeli. Nie przedstawiać wszystkich wypowiedzi rozmowy jako zweryfikowanych faktów archeologicznych.

## 10. Dalsza strategia badawcza — instrukcja naukowa dla Astry

### Etap A. Audyt i dane (priorytet najwyższy)

Pozyskaj oryginalne tablice Dunanda, Vita i Zamora (2018), katalog Mnamon oraz dane GEAS/Mäder. Sprawdź każdy znak c/d, wprowadź pełny korpus, oddziel niepewne identyfikacje od uszkodzonych miejsc. Zapisuj źródło, stronę, figurę, współrzędne obrazu, transkrybenta, wariant i pewność. Nie uzupełniaj luk przez zgadywanie. Rozdziel korpus przed eksperymentami na training/development/test według całych zabytków; jeśli wszystkie zostały wcześniej wykorzystane, raportuj brak ślepego holdoutu. Ustal licencje przed dołączaniem źródeł. Zbuduj parser i testy zgodności z historycznymi wynikami. Zapisuj wersje środowiska, seed i hash danych.

### Etap B. Benchmark na znanych pismach

Zbuduj kontrolę pozytywną: zakoduj fragmenty tekstów znanych języków w sposób symulujący nieznany abjad, sylabariusz CV/VC, pismo mieszane, homofony, brak separatorów, uszkodzenia i wielkość naszego korpusu. Przetestuj także autentyczny zanonimizowany zapis linearny B lub ugarycki. Wymagaj odzyskania wartości znaków, granic słów i rodziny językowej w realistycznie małej próbce. Kontrole negatywne: losowy tekst, niepowiązane języki, modele zachowujące długości i bigramy, teksty formułowe bez wspólnej semantyki. Skalibruj oczekiwany błąd i fałszywe odkrycia. Nie zakładaj, że sukces na dużym korpusie przenosi się na Byblos.

### Etap C. Struktura bez fonetyki

Zastosuj metodę Kober do wszystkich długości rdzeni z kontrolą wielokrotnej selekcji, graf alternacji i klasteryzację kontekstową. Porównaj HMM z wygładzanymi n-gramami, HSMM (jawne długości segmentów), unigramowym modelem subword, MDL i bayesowską segmentacją. Zapisuj posterior granic, nie tylko jedną segmentację. Analizuj nieznaną granicę cody za pomocą changepoint oraz permutacji warunkowych. Zweryfikuj hipotezy alografów zarówno graficznie, jak i kontekstowo; nie scalaj znaków automatycznie.

### Etap D. Paleografia i kotwice

Utwórz macierz hipotez `znak × wartość` z uzasadnieniem źródłowym; porównaj egipskie hieroglify, protosemickie znaki i możliwe konwencje zapisu sylab. Reprezentuj wartości jako rozkłady a priori, nie twarde podstawienia, chyba że istnieje niezależny dowód. Analizuj liczby (E19), potencjalne imiona władców, nazwy miejsc i bóstw, chronologię, formuły darów i przymierzy. Zweryfikuj status pieczęci cylindrycznej i identyczność poszczególnych grafemów. Testuj kotwice z usunięciem trafień oraz sąsiedztwa, na innych artefaktach. Stosuj modele bez kotwic jako punkt odniesienia.

### Etap E. Wielojęzyczna deszyfracja

Pozyskaj rzeczywiste, licencjonowane korpusy fenickie, ugaryckie, wczesnohebrajskie, akadyjskie, egipskie, huryckie; dodaj kontrolne języki niespokrewnione. Ustal, czy używać transliteracji spółgłoskowej, syllabic, czy obu. Rozwijaj podejścia historycznej fonologii/cognate matching (Luo i współautorzy), nie jedynie dopasowanie podciągów. Porównaj warianty abjad, CV/VC/CVC, system mieszany z determinatywami, liczebnikami i logogramami. Modeluj łączną wiarygodność klucza K, segmentacji B, języka L i tekstu D z priorami paleograficznymi oraz karą złożoności; np. `log p(D | K,B,L) + log p(K | paleografia) + log p(B,L)`, jawnie określając model generatywny i nie mnożąc dwukrotnie tej samej informacji. Użyj MCMC/wyżarzania, beam search, optymalizacji ewolucyjnej lub dokładnych ograniczeń w podproblemach. Zachowuj kilka konkurencyjnych kluczy i niepewność per znak. Kryterium: kalibrowane wyniki na nowych artefaktach, nie score treningowy.

### Etap F. Weryfikacja semantyczna

Odtwórz możliwe pełne zdania tylko przy konsekwentnym kluczu. Wyjaśnij morfologię, składnię, sens historyczny i użycie znaków; policz wszystkie nierozwiązane pozycje i wyjątki. Zapisz przewidywania dla nieużytych inskrypcji przed ich odsłonięciem. Jeśli model nie przewiduje nowych danych lepiej od kontroli, obniż rangę hipotezy. Nie przedstawiaj generowanego przez LLM tłumaczenia jako odkrycia.

### Architektura zespołu agentów

Role: archeolog (kontekst, datowanie, typologia), lingwista (historyczna fonologia/morfologia), kryptograf (model zerowy i optymalizacja), programista (reprodukowalność, pipeline), recenzent (próbuje obalić wyniki). Role mogą być realizowane przez jednego agenta w oddzielnych krokach, nie wymagają faktycznych równoległych agentów. Pętla: hipoteza → przewidywanie → eksperyment → kontrola → decyzja → log → następna hipoteza. Nie zatrzymuj się po samym zaproponowaniu eksperymentu, ale przestrzegaj limitów narzędzi, czasu i zasobów. Brak możliwości rozstrzygnięcia raportuj jako wynik.

## 11. Źródła i literatura do weryfikacji

Poniższy wykaz zawiera adresy zachowane w rozmowie i kodzie. Nie są ponownie zweryfikowane podczas przygotowania handoffu. Artykuły recenzowane, opracowania historyczne i niepeer-reviewowane projekty należy traktować oddzielnie. Przy pozyskiwaniu pełnych danych sprawdź wersję i licencję.

**Bezpośrednio Byblos:**

- Abjads, transkrypcja wg Dunanda: https://www.abjads.org/html/data/text-version-dunand.txt — źródło ręcznego odpisu, nie edycja krytyczna.
- Vita, J.-P. i Zamora, J. Á. (2018), *The Byblos Script*: https://www.garshin.ru/linguistics/scripts/alphabet/proto-abc/proto-byblos/_pdf/byblos-script%20%28vita%2C%20zamora%2C%20smea%202018-1%29.pdf — figury, katalog, kontekst, przegląd prób odczytu.
- Mnamon: https://mnamon.sns.it/index.php?id=3&lang=en&page=Scrittura — katalog i kontekst pisma.
- Mäder (2022), *Detecting word boundaries in the Byblos syllabary*: https://bop.unibe.ch/baf/article/view/7186 — segmentacja i korpus.
- GEAS: https://center-for-decipherment.ch/tool/#script=byblos — potencjalne dane i narzędzia.
- Brian Colless, proponowane odczyty (blog, nie konsensus): https://cryptcracker.blogspot.com/2021/01/byblos-syllabic-texts.html
- Dhorme, 1946 (historyczna propozycja): https://www.persee.fr/doc/syria_0039-7946_1946_num_25_1_4447?pageId=T1_3
- *On the Byblos Script*: https://www.academia.edu/7961366/On_the_Byblos_Script — link zachowany w README, sprawdzić metadane.
- GoodClaudeHunting, hipoteza refrenów i cody (nierecenzowana): https://www.goodclaudehunting.com/discoveries/byblos-syllabary-refrain-framed-liturgical-structure
- Do odnalezienia w wydaniach pierwotnych: Dunand (1945), prace Hoch (1990), Morenza (2011), Zauzicha (2015), Mendenhalla (1985), Schmutz i Mädera o pieczęci z imionami córek Echnatona. Poprzednie rozmowy cytowały te prace, ale pełnych tekstów i bibliografii nie zachowano w pakiecie. Nie przypisuj im szczegółowych twierdzeń bez sprawdzenia.

**Materiał porównawczy:**

- KAI 4 (Jehimilk), KAI 14 (Eszmunazar), KTU 1.3, 1.4, 1.6 — odpisy robocze w `byblos_language_test.py`; dokładne edycje każdej linii wymagają audytu.
- KAI 24 (Kilamuwa): https://deaps.osu.edu/text_objects/11464 — dodatkowa próbka, ręczna normalizacja w `byblos_round4_holdout.py`.

**Metody:**

- John Chadwick, *The Decipherment of Linear B*: https://www.cambridge.org/core/books/decipherment-of-linear-b/355010F0D2E60DAF395D7986C7A224B5/listing — metoda Kober–Ventris, test Blegena.
- *Neural Decipherment via Minimum-Cost Flow* (2019): https://aclanthology.org/P19-1303/ — model wyrazów pokrewnych.
- *Deciphering Undersegmented Ancient Scripts Using Phonetic Prior*: https://research.google/pubs/deciphering-undersegmented-ancient-scripts-using-phonetic-prior/ ; wersja ACL: https://aclanthology.org/2021.tacl-1.5/ — jednoczesne modelowanie segmentacji i fonetyki.
- *On automatic decipherment of lost ancient scripts* (2025): https://pmc.ncbi.nlm.nih.gov/articles/PMC12162589/ — podejścia kombinatoryczne.

Historyczne analogie: Champollion korzystał z bilingwalnego/trójpisemnego materiału i imion własnych; Grotefend z przewidywalnych formuł genealogicznych; Kober z alternacji bez wcześniejszego założenia języka, Ventris z siatki fonetycznej i toponimów, Blegen z niezależnej walidacji. Strategia Byblos powinna łączyć te idee z metodami probabilistycznymi, ale nie zakładać, że korpus Byblos zawiera tyle informacji co tamte pisma.

## 12. Struktura przekazania

- `REPORT.md`: ten raport.
- `AGENTS.md`: instrukcje dla Codexa, kryteria akceptacji i roadmapa.
- `README.md`: środowisko i kolejność uruchamiania.
- `original/`: zachowane skrypty, logi, klucze JSON i README rund, bez zmian.
- `src/`: kopie skryptów z poprawionymi trzema ścieżkami JSON na względne; wcześniejsze pliki kluczy jako stan wejściowy. Uruchamiać z katalogu `src`.
- `data/`: raw/masked TXT obu tabliczek oraz TSV z 694 pozycjami (676 niemaskowanych). Robocze granice stron, nie niezależne źródło.
- `legacy_archives/`: oryginalne pakiety iteracji 3–6.
- `requirements.txt`: NumPy, SciPy, PyTorch; wersje niezablokowane.
- `MANIFEST.sha256`: sumy kontrolne plików pakietu (z wyłączeniem samego manifestu).

**Cel końcowy:** uzyskać możliwie wiarygodne rozszyfrowanie, a jeśli dostępne dane nie pozwalają na jednoznaczne odczytanie, udokumentować najlepiej wspierane częściowe wyniki oraz to, jakie dodatkowe świadectwo mogłoby rozstrzygnąć konkurencyjne hipotezy. Aktualnie nie ma potwierdzonego odczytu żadnego pełnego zdania.

---

## 13. Faza II — Realizacja pełnego programu badawczego (Etapy A–F, Eksperymenty `exp00`–`exp06`)

Poniższa sekcja dokumentuje rzeczywistą realizację całego planu badawczego z sekcji 10 (Etapy A–F), wykonaną w pełni reprodukowalnie w katalogach `experiments/exp00_corpus_audit/` – `experiments/exp06_tablet_d_deep_structure/` oraz modułach `src/ocbi_corpus.py` i `src/comparanda.py`. Katalogi `original/` oraz `legacy_archives/` pozostały nienaruszone (zweryfikowano 54/54 sumy kontrolne w `MANIFEST.sha256`).

### 13.1. Etap A (`exp00_corpus_audit`): Audyt danych i pozyskanie pełnego korpusu Byblos (GEAS/OCBI)

1. **Reprodukcja bazowych metryk `c`/`d` (100% zgodności):** `c`: 15 wierszy, 217 tokenów niemaskowanych (`H = 5.160485`, `IC = 0.031618`); `d`: 41 wierszy, 459 tokenów niemaskowanych (`H = 5.511482`, `IC = 0.025887`); 77 typów znaków, 42 wspólne; pary powtórzeń wewnątrzwierszowych `d`: `(217, 60, 20, 4, 2)`.
2. **Pozyskanie pełnego korpusu OCBI (GEAS / Michael Mäder, `elamicon.js`):** zapisano w `data/external/` wraz z manifestem SHA-256 i przetworzono do `data/processed/ocbi_full_corpus.json` oraz `ocbi_tokens.tsv`. Korpus obejmuje **43 rekordy**: 14 kanonicznych zabytków Dunanda (1945/1978, `a–n`), 4 dodatkowe potwierdzone inskrypcje `BYBL` (`o–s`) oraz 14 niepewnych `BYBL?` (`t–d'`), dając **1 108 czytelnych tokenów fonograficznych w kanonie Dunanda `a–n` (93 grupy `syl9`)** oraz **1 196 tokenów we wszystkich potwierdzonych zabytkach `BYBL`**.
3. **Odkrycia epigraficzne i korekty danych:**
   - **Separator wyrazów (`syl9_001`):** `syl9_001` (`U+E402`, `U+E404`, `U+E498`) nie występuje w `c`/`d` (`0×`), lecz pojawia się **4× na szpatułce `b` (dokładnie w wierszach 1, 2, 3, 6)**, **13× na szpatułce `i`**, `1×` w `j`, `1×` w `k` (wiersz 4 poz. 5), `2×` w `m`, `1×` w `q` — dokładnie zgodnie z Vita & Zamora (2018). Zapewnia to **22 realne epigraficzne granice słów** (23–25 segmentów).
   - **Audyt `A5555` (`d10:8`):** w OCBI pozycja jest oznaczona jako uszkodzona (`DAMAGED`), co potwierdza, że kod `A5555` z `abjads.org` był artefaktem transkrypcji.
   - **Audyt `c15` (`b-šnt 7`):** Dunand podaje `D3 E14 E8 G17 ?9 ?10 E19×7`, podczas gdy OCBI czyta `x x x x x E14 E8 x a a E19×7` — ani `D3`, ani `G17` nie są czytelne w edycji Mädera, co osłabia używanie `c15` jako „twardej” kotwicy.
   - **Zamrożony ślepy podział po zabytkach (`data/processed/splits.json`):** `c + d` (eksplorowane wcześniej) → **12 nigdy wcześniej nieużywanych kanonicznych artefaktów Dunanda (`a, b, e, f, g, h, i, j, k, l, m, n`)** jako ślepy zbiór testowy. Inwentarz `syl9` z `c + d` pokrywa **84,6% (401/474)** czytelnych tokenów w zbiorze testowym.

### 13.2. Etap B (`exp01_typology_benchmark`): Odcisk typologiczny pisma i kalibracja benchmarku

Pozyskano pełne, nieskompresowane korpusy porównawcze w `data/external/comparanda/`:
- **Copenhagen Ugaritic Corpus (CUC):** 30 818 słów ugaryckich (nieskompresowany 30-znakowy alfabet!), 681 słów huryckich, 130 słów akadyjskich;
- **DEAPS Fenicki (KAI 10, 13, 26):** 3 515 spółgłosek fenickich;
- **Haelewyck Reconstructed Syllabic Phoenician:** sylabiczny zapis CV/C(V) fenickiego (`reconstructed-syllabic-phoenician.txt`);
- **Linear B (mykeński grecki):** 2 364 słowa / 8 370 sylabogramów CV;
- **Linear Elamite (OCLEI):** 62 inskrypcje z `elamicon.js`;
- **Średnioegipski (AES Tübinger Stelen):** 247 zdań / 6 213 tokenów.

**Wyniki typologii pisma (zrównane długością `N = 1080`, `exp01/typology_fingerprint.png`):**

| System pisma (`N ≈ 1080`) | Liczba typów `V` | Wykładnik Heapsa `β` | Entropia `H1` | `IC` | Hapax % | `MI_corr` (skoryg. o bias) | Status względem Byblos |
|---|---:|---:|---:|---:|---:|---:|---|
| **Byblos Full Dunand (`a–n`, `syl9`)** | **93** | **0.417** | **5.820** | **0.0219** | **17.2%** | **0.390 (`d`: 0.435)** | **OBSERWACJA** |
| Czyste abjady (Fenicki / Ugarycki / Egipski) | 21–29 | 0.06–0.12 | 3.85–4.21 | 0.057–0.072 | 0–4% | 0.25–0.44 | **SFALSYFIKOWANE** |
| Abjad + 3× losowe alografy | 64 | 0.174 | 5.45 | 0.024 | 2.9% | 0.221 | **SFALSYFIKOWANE** |
| Abjad + 3× pozycyjne alografy | 64 | 0.210 | 5.46 | 0.025 | 4.9% | 1.038 | **SFALSYFIKOWANE** |
| Losowy szum Zipf-70 (Null) | 70 | 0.34 | 5.65 | 0.023 | 14% | −0.009 | **SFALSYFIKOWANE** |
| Linear B (sylabariusz CV) | 64 | 0.29 | 5.41 | 0.024 | 11% | 0.380 | Zgodny rząd wielkości (`V` wyższe w Byblos) |
| **Fenicki CV/C(V) (Haelewyck, ~110 zn.)** | **101.6** | **0.363** | **5.59** | **0.032** | **25.6%** | **0.41** | **NAJBLIŻSZY TYPOLOGICZNIE** |

- **Długości realnych wyrazów ograniczonych separatorem `syl9_001` (`n = 23`):** średnia **`3,26 ± 1,36`** znaku, mediana `3,0`, histogram długości `1..6 = [2, 6, 5, 5, 4, 1]` — dokładnie między abjadami północno-zachodniosemickimi (`2,81–2,97`) a sylabicznym pismem linearnym B (`3,54`).
- **Krytyczne odkrycie kalibracyjne (błąd Rund 3–6):** przy `N_tr = 450, N_te = 215` nieograniczona optymalizacja SA wielo-do-jednego (`V = 65 → 22` spółgłoski) daje **czystemu losowemu szumowi Zipf-65 wynik `test_z = +6.18` (`−3.8372`), wyższy niż prawdziwemu sylabicznemu fenickiemu (`−4.0993`, `z = +5.28`, odzysk spółgłosek tylko `5,1%` przy losowości `4,5%`)!** Zmusza to do stosowania wyłącznie celów z **karą KL na rozkład brzegowy** i **czystego sekwencyjnego transferu PMI (`SeqGain = lp2 − lp1`)**.

![Odcisk typologiczny pisma Byblos](experiments/exp01_typology_benchmark/typology_fingerprint.png)

### 13.3. Etap C (`exp02_structural_full_corpus`): Pełnokorpusowa analiza strukturalna bez fonetyki

1. **Punkt zmiany na tabliczce `d` (`30 | 31`) PRZEŻYWA pełną korektę selekcji maksimum:** skan wszystkich 32 podziałów `k = 5..36` wskazuje maksimum dokładnie w `30 | 31`: dla `min_n = 3`: **`z = 6.233`, `p_max = 0.0006`** (40,2% vs 7,6% pokrycia powtórzeń); dla `min_n = 4`: **`z = 5.576`, `p_max = 0.0146`** (30,5% vs 3,8%). Nie jest to artefakt strony awers/rewers (`22 | 23`), ponieważ wiersze rewersu `d23–d30` utrzymują najwyższą gęstość powtórzeń (~45%).
2. **Kreski liczbowe (ciągi ≥ 3):** potwierdzono w 4 zabytkach `BYBL`: `c15` (`E19×7`), `e3` (`E19×5`), `q2` (`G13×7`) oraz nowo odnotowane **`l10` (`syl9_083×4`)**.
3. **Audyt alografów:** jedynie scalenie **`A6 + A8 + A8'` (`syl9_035`)** ma silnie dodatnie poparcie kontekstowe (`+0.360` fwd / `+1.050` bwd bitów/zdarzenie). Pozostałe scalenia `syl9` (`B8+B9`, `A21+D9`, `A14+A18`, `D6+D7+D8`, `E1+E2+B12`) oraz `B11+G1` dają wyniki ujemne (`−0.166 .. −0.538`).
4. **Dwudzielność spektralna (`λ_min = −0.4862`):** wyklucza alfabet spółgłoskowo-samogłoskowy (V/C).
5. **Ważne wyniki negatywne:**
   - **HMM nie generalizuje na 12 niewidzianych artefaktów Dunanda** (423 tokeny, 48 UNK): wygładzony unigram (`α = 2.0`, `6.2779` bitów) pokonuje bigram (`7.0611`) i wszystkie `HMM_2..6` (`6.578..6.323`).
   - **Nienadzorowane segmentery nie przewidują realnych separatorów `syl9_001`:** `Neg_PMI AUC = 0.474`, `Branching_Entropy AUC = 0.522`, `Line_Edge AUC = 0.447`, `MDL p = 0.755`. Brak korelacji krawędzi wiersza z separatorem (`r = −0.026 / +0.034, p > 0.75`) dowodzi przenoszenia wyrazów między wierszami (*scriptio continua*).
   - **Alternacje Kober na pełnym korpusie pod Euler-shuffle są nieistotne** (`p = 0.14..1.0`).

![Punkt zmiany 30|31 na brązowej tabliczce d](experiments/exp02_structural_full_corpus/tablet_d_changepoint.png)

### 13.4. Etap D (`exp03_paleography_and_keys`): Macierz paleograficzna i ślepa falsyfikacja opublikowanych kluczy

Zbudowano pełną macierz źródeł `data/processed/paleographic_prior_matrix.json` i przetestowano **wszystkie konkurencyjne klucze** (Colless C, Colless pełny CV, Cartwright, kotwice Baalat/Gebal, Colless+Hoch, Colless+Morenz, Colless+Mäder) na **12 nigdy wcześniej niebadanych artefaktach Dunanda (`HeldOut_12_Dunand`)** w 5 językach oraz w teście zerowej segmentacji na realnych wyrazach ograniczonych separatorem `syl9_001`:

1. **Rozstrzygająca falsyfikacja klucza Collessa (1992–2021):**
   - **Upadek sekwencyjności i kierunkowości na 12 ślepych artefaktach:** na `HeldOut_12_Dunand` klucz Collessa wypada **GORZEJ w przód niż OD TYŁU (`←`) w KAŻDYM z czterech testowanych języków!**
     - Fenicki: `SeqGain = −0.5248` (`z = −0.49`, `p = 0.675`) vs od tyłu `−0.3828` (`Comp`: fwd `−4.8213` vs **rev `−4.8132`**);
     - Ugarycki: fwd `−4.5809` vs **rev `−4.3840`** (+0,20 bita na korzyść czytania od tyłu!);
     - Hurycki i średnioegipski: **czytanie od tyłu również bije przód.**
     - Pozornie wysoki wynik `Comp z ≈ +3.0..+5.3` z Rund 4–6 pochodził wyłącznie z **niezależnego od kierunku dopasowania częstości unigramów** (przypisania częstych znaków Byblos częstym spółgłoskom `m, n, t, b, l`) oraz nadmiernego dopasowania do `c`/`d`.
   - **Test pełnych sylab CV Collessa (Test D3 vs Haelewyck CV Fenicki):** na `Explored_c+d`: `p_seq = 0.811`; na **`HeldOut_12_Dunand`: `obs_seq = −0.5394` vs null `−0.0676`, `p_seq = 0.981` (dolne 2% losowych permutacji!)**.
   - **Test całych wyrazów ograniczonych separatorem `syl9_001` (Test D2):** z 11 całkowicie zmapowanych wyrytych słów w `b` i `i`, Colless trafia `5/11` w połączonym leksykonie północno-zachodniosemickim (`p = 0.176`), tyle samo co tekst czytany **od tyłu (`rev = 5/11`)**, przy **0/4 trafień dla słów 4–5-znakowych** (`kybs`, `ḥ'mtt`, `rḥbk`, `mkṭw`).
2. **Brak istotnego transferu dla pozostałych kluczy:** Cartwright (`p_sq = 0.444` fen., `0.083` ugar.), kotwice Baalat (`p_sq = 0.387`), Colless+Hoch (`0.655`), Colless+Morenz (`0.610`) oraz Colless+Mäder (`0.458`) również **nie osiągają istotności statystycznej** na 12 ślepych artefaktach.

### 13.5. Etap E (`exp04` i `exp05`): Skalibrowany hybrydowy model wielojęzyczny i granice informacyjne deszyfrowalności

Skonstruowano skalibrowany solver `J(m) = mean_PMI(m) − 1.5 · KL(p_mapped ‖ p_target)` (z wersją 1-do-1 dla sylabariuszy CV, wersją z kontrolą brzegową dla systemów spółgłoskowych oraz **zredukowanym 8× faktoryzowanym modelem siatki `(C, V)`**), przetestowany na 6 docelowych systemach oraz na ślepych pozytywnych i negatywnych kontrolach (`exp04/multilang_decipherment_benchmark.png`, `exp05/phase_transition_and_ocp.png`):

| Eksperyment / cel (`c+d → 12 ślepych artefaktów`) | Tryb | `ho_seq` (PMI) | `ho_rev` (od tyłu) | `z`-score | `p`-val | Zgodność restartów | Prawdziwa dokładność (kontrola) |
|---|---|---:|---:|---:|---:|---:|---:|
| **KONTROLA POZ.: Fenicki Abjad (`V=22, N=648`)** | biject. | **−0.0166** | −0.3772 | **+2.79** | **0.0020** | **16.9%** | **80.2% tokenów!** |
| **KONTROLA POZ.: Fenicki CV Faktoryzowany `(C,V)` (`N=350`)** | `(C,V)` | **−0.3688** | −1.1317 | **+1.74** | **0.0400** | — | **42.9% C / 32.9% V** |
| KONTROLA POZ.: Linear B CV nie-fakt. (`V=60, N=648`) | biject. | −0.6586 | −0.5805 | −1.72 | 0.9700 | 6.7% | 2.5% |
| KONTROLA NEG.: Potasowany Byblos vs Fenicki Abjad | many→1 | −0.5417 | −0.6236 | +0.70 | 0.2428 | 7.6% | — (0 fałszywych alarmów) |
| **Byblos vs Fenicki Abjad (22)** | many→1 | −0.6497 | −0.6978 | +0.38 | 0.3537 | 4.2% | — |
| **Byblos vs Ugarycki nieskompresowany (30)** | many→1 | −0.3380 | −0.3834 | +1.48 | 0.0609 | 6.4% | — (`p_bonf = 0.365`) |
| **Byblos vs Średnioegipski (23)** | many→1 | −0.7152 | −0.8629 | +1.53 | 0.0659 | 6.5% | — (`p_bonf = 0.395`) |
| **Byblos vs Hurycki (30)** | many→1 | −0.6067 | −0.5901 | −0.20 | 0.5954 | 6.9% | — |
| **Byblos vs Fenicki CV (`biject.` / `(C,V)`)** | CV | −0.225 / −1.043 | −0.529 / −0.928 | −0.95 / −0.74 | 0.818 / 0.769 | 2.1% | — |
| **Byblos vs Linear B Grecki CV (`biject.` / `(C,V)`)** | CV | −0.463 / −0.194 | −0.388 / −0.198 | −1.22 / −0.10 | 0.888 / 0.540 | 3.1% | — |

**Kluczowe wnioski Etapu E:**
1. **Empiryczne przejście fazowe deszyfrowalności (`exp05/phase_transition_and_ocp.png`):**
   - Prawdziwy **22-znakowy abjad fenicki** przechodzi gwałtowne przejście fazowe między `N = 1 100` (śr. 25,4%, maks. 53,4%) a **`N = 2 000` (śr. 70,0%, maks. 99,4% dokładności tokenów)**.
   - Prawdziwy **~60-znakowy sylabariusz CV (Linear B)** — nawet z 8× redukcją parametrów w modelu faktoryzowanym `(C, V)` — pozostaje **poniżej progu identyfikowalności nawet przy `N = 4 800` tokenów (>4× cały zachowany korpus Byblos!)**, osiągając zaledwie `6,2%–16,1%` dokładności dokładnego CV (`28,9%` spółgłosek).
   - **Dowód granicy informacyjnej:** ślepe kryptograficzne odzyskanie ~93-znakowego sylabariusza CV/logosylabicznego z `N = 1 108` tokenów (i zaledwie 22 separatorami wyrazów) **jest informacyjnie niezdeterminowane bez zewnętrznej bilingwy, paraleli onomastycznej lub wielokrotnie większego korpusu.**
2. **Bezkliczowy inwariant antygeminacji (OCP) `R_self = P(x_t = x_{t-1}) / IC`:** tabliczka `d` wykazuje silne tłumienie bezpośrednich powtórzeń znaku **`R_self = 0.471`**, mieszczące się dokładnie w paśmie pism semickich/afroazjatyckich i linearnego B (`Phoenician_CV = 0.354`, `Phoenician_Abjad = 0.360`, `Linear_B = 0.388`, `Ugaritic = 0.532`, `Hurrian = 0.579`).

![Skalibrowany benchmark wielojęzycznej deszyfracji](experiments/exp04_hybrid_multilang_decipherment/multilang_decipherment_benchmark.png)

![Empiryczne przejście fazowe deszyfrowalności i OCP](experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/phase_transition_and_ocp.png)

### 13.6. Etap F (`exp06_tablet_d_deep_structure`): Zweryfikowana architektura strukturalna tabliczki `d` i sieć międzyartefaktowa

Niezależnie od braku potwierdzonego odczytu fonetycznego, pełnokorpusowa analiza (`exp06/tablet_d_structural_architecture.png`) ustala z wysoką pewnością strukturę tekstową **brązowej tabliczki `d`** oraz jej powiązania z pozostałymi zabytkami Dunanda:

1. **Trójdzielna makrostruktura tabliczki `d` (`d1–d41`):**
   - **Strefa 1 — Awers (`d1–d22`):** wprowadza główne powtarzające się formuły (`E6-B5-E8`, `G4-E8-B3`, `G1-A10-E7`, `D3-E11-F3-F5` w `d1, d10, d19`), dokładną **6-znakową formułę wspólną z tabliczką `c` (`c08` i `d16`: `A14-A18-B8-D3-D4-G6`)** oraz pierwsze pełne wystąpienie **4-gramowego mostu `d ↔ a` (`G13-G1-A10-E7`, `d09`)**.
   - **Strefa 2 — Kulminacja formułowa rewersu (`d23–d30`):** tuż po odwróceniu tabliczki następuje maksymalne zagęszczenie powtórzeń: w 6 kolejnych wierszach (`d24–d29`) czterokrotnie pojawia się pełny 4-gram **`E6-B5-E8-E7`** (`d24, d25, d28, d29`, przesuwający się w lewo poz. `9 → 8 → 4 → 3`), otaczając `G4-E8-B3` (`d26`) oraz drugie pełne wystąpienie mostu **`G13-G1-A10-E7`** (`d27`).
   - **Strefa 3 — Coda / kolofon (`d31–d41`, punkt zmiany `p_max = 0.0006`):** gwałtowny spadek powtórzeń (`40,2% → 7,6%`), całkowity zanik znaków `A3` (`11→0`), `E11` (`11→0`), `D4` (`10→0`) oraz formuł `G4-E8-B3`, `G1-A10-E7` i `G13-G1-A10-E7`.
2. **Statystycznie istotne przesunięcie rejestru `d_coda ↔ c`:** profil znakowy cody tabliczki `d` (`d31–41`) jest **bliższy tabliczce `c` (`cos = 0.7794`) niż głównemu korpusowi samej tabliczki `d` (`cos(d_body, c) = 0.7303`, test permutacji wierszy `p = 0.0422`)**, a także wyraźnie zbliża się do szpatułki `b` (`0.59` vs `0.40`). Sugeruje to, że `d31–41` zawiera konwencjonalną formułę końcową (np. kolofon, klauzulę sankcyjną, dedykację lub listę świadków/bóstw) wspólną gatunkowo z rejestrem tabliczki `c` i szpatułki `b`.
3. **Nowo skatalogowane mosty międzyartefaktowe i potwierdzona epigraficznie granica morfemu:**
   - Poza mostami `c ↔ d` (`A14-A18-B8-D3-D4-G6`, `E20-E7-E10-E19`, `E23-B8-E10`) i `a ↔ d` (`G13-G1-A10-E7`), pełny korpus ujawnia nowe wspólne 3-gramy: `A17-E5-G6` (`d` 2×, `f recto` 1×), `A17-B3-B11` (`b` 1×, `e` 1×), `F1-G17-B3` (`c` 1×, `g` 1×), `A17-G17-E22` (`c` 1×, `k` 1×).
   - **Potwierdzony epigraficznie morfem `G17-E22`:** w inskrypcji `k:4` ciąg `G17-E22` jest **jawnie odcięty wyrytym separatorem wyrazu `syl9_001`**, po `A17` — dokładnie ten sam ciąg `G17-E22` zamyka wielokrotnie wiersze tabliczki `c` (`c1, c2, c6, c10`) oraz występuje po `A17` w `c13`.
   - **Podział gatunkowy korpusu Dunanda:** analiza podobieństwa kosinusowego wyodrębnia wyraźny klaster monumentalno-tabliczkowy (`d_body`, `d_coda`, `c`, stela `a`, `g`) oraz osobny klaster szpatułek brązowych (`b ↔ e = 0.49`, `b ↔ f = 0.45`).

![Trójdzielna architektura tabliczki d i sieć podobieństwa korpusu](experiments/exp06_tablet_d_deep_structure/tablet_d_structural_architecture.png)

### 13.7. Eksperyment `exp07` (Ataki nie-bigramowe: morfologia wyrytych słów, diagnostyka logosylabiczna i PPMI-SVD)

Po wykazaniu bariery informacyjnej dla metod bigramowych wykonano trzy niezależne testy strukturalne (`experiments/exp07_onomastic_csp_and_logosyllabic/`):
- **Morfologia wyrytych słów (`syl9_001`) i selekcja `BYBL?`:** na szpatułce `i` potwierdzono parę rdzeń + sufiks (`W15 = E15-H1` vs `W18 = E15-H1-A18-E20`), wspólną rodzinę słów `E22 / G7 / syl9_072-G13` między `i` a `k` oraz dwa 1-znakowe wyrazy (`E19` jako samodzielny liczebnik w `b:1` oraz `| syl9_088 |` w `i:9`). Spośród 14 niepewnych zabytków `BYBL?` inskrypcje `t`, `u` (wspólny 3-gram `F6-B10-G17`) i `v` należą w 100% do inwentarza Byblos, podczas gdy `b'a–c` i `y` są spoza systemu. Łączny solver CSP całych słów na 23 wyrazach osiąga wyniki równe lub niższe od potasowanych kontroli zerowych (fenicki `72.96` vs `null_max = 72.96`; ugarycki `15/23` vs `null_mean = 16.4/23`).
- **Diagnostyka logosylabiczna:** **35 rdzennych sylabogramów** (33% typów) generuje **76,0% (909/1 196)** tokenów, ale Byblos ma **3,2× wyższy odsetek znaków ograniczonych do pojedynczego artefaktu (`27,6%`) niż czysty sylabariusz Linear B (`8,5%`)** przy zrównanych długościach dokumentów — co wspiera model sylabariusza z „ogonem” logogramów/liczebników (`B5`, `C2`, `A12`, `G4`, `syl9_017`, `E19`, `syl9_088`) i asymetrycznych afiksów/determinatywów (`H_L − H_R`: prefiksowe `B5, E11, G4, E10`; sufiksowe `A15, E23, A17, G17, E19`).
- **Kontekstowe bliźniaki PPMI-SVD i audyt wycieku (`verify_leakfree_svd.py`):** pełnokorpusowe SVD niezależnie sparowało oba znaki kresek liczbowych **`E19 ↔ syl9_083` (`cos = 0.790`)** oraz `A3 ↔ A6` (`0.854`), a SVD liczone ściśle tylko na `c + d` wytypowało jako #2 parę **`B11 ↔ G1` (`cos = 0.896`)** (wymienną w formule `G13-(B11/G1)-A10-E7` między `c`, `d` i `a`). Po usunięciu wycieku danych scalanie bliźniaków z samego `c + d` nie daje jednak istotnej poprawy generalizacji na 12 ślepych artefaktach (`p = 0.150..0.795`).

![Diagnostyka logosylabiczna i asymetria kontekstowa](experiments/exp07_onomastic_csp_and_logosyllabic/logosyllabic_and_asymmetry_diagnostic.png)

### 13.8. Co musiałoby się pojawić, aby jednoznacznie złamać pismo Byblos?

Na podstawie udowodnionej w `exp05` granicy informacyjnej oraz falsyfikacji wszystkich dotychczasowych kluczy w `exp03`–`exp04`, jednoznaczne, naukowo weryfikowalne rozszyfrowanie fonetyczne pisma z Byblos wymaga **co najmniej jednego** z poniższych nowych źródeł zewnętrznych:
1. **Krótkiej bilingwy** (np. egipsko-bybloskiej lub akadyjsko-bybloskiej inskrypcji królewskiej z Byblos z II tys. p.n.e., dostarczającej ≥ 8–12 pewnych wartości znaków poprzez imiona władców i bóstw, np. *bʿlt gbl* / imiona królewskie z epoki Średniego lub Nowego Państwa);
2. **Rozszerzenia korpusu do ≥ 4 000–6 000 czytelnych tokenów** (lub kilkuset wyrytych wyrazów oddzielonych `syl9_001` z powtarzającą się morfologią paradygmatyczną jak w tabliczkach z Pylos dla linearnego B), co przeniosłoby problem ponad próg przejścia fazowego udokumentowany w `exp05`;
3. **Katalogu wariantów graficznych o wysokiej rozdzielczości (3D/RTI)** dla wszystkich 43 zabytków (zwłaszcza pieczęci cylindrycznych i fragmentów `a–s`), pozwalającego bezpiecznie zredukować inwentarz alografów z 93 do rzeczywistej liczby grafemów bez arbitralnego scalania.

### 13.9. Reprodukowalność Fazy II (komendy uruchomienia)

Wszystkie eksperymenty Fazy II uruchamiają się deterministycznie (stałe ziarna `SEED`) z katalogu głównego `BYBLOS_Codex_Handoff` (Python 3.14, `numpy`, `scipy`, `pandas`, `matplotlib`, `requests`):
```bash
python experiments/exp00_corpus_audit/run.py
python experiments/exp01_typology_benchmark/run.py
python experiments/exp02_structural_full_corpus/run.py
python experiments/exp03_paleography_and_keys/run.py
python experiments/exp04_hybrid_multilang_decipherment/run.py
python experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/run.py
python experiments/exp06_tablet_d_deep_structure/run.py
python experiments/exp07_onomastic_csp_and_logosyllabic/run.py
python experiments/exp07_onomastic_csp_and_logosyllabic/verify_leakfree_svd.py
```
Każdy katalog `experiments/exp0*` zawiera `run.py`, `config.json`, `metrics.json`, `notes.md` oraz wygenerowane wykresy PNG.

