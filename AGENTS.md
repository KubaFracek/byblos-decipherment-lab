# BYBLOS — instrukcje dla agenta

Zakres pracy określa bieżące zadanie. Przy przeglądzie tylko do odczytu pomiń uruchamianie eksperymentów i zapisywanie zmian.


## Cel
Kontynuuj rzeczywiste badania nad rozszyfrowaniem tabliczek c/d z Byblos, z priorytetem d. Nie ograniczaj się do planowania: w każdym cyklu wdrażaj i uruchamiaj testy, zapisuj wyniki, oceniaj hipotezy i przechodź do następnej uzasadnionej metody w ramach dostępnych zasobów. Nie wymyślaj wyników ani tłumaczeń. Nie ma gwarancji, że dostępny korpus wystarczy.

## Najpierw
1. Przeczytaj REPORT.md oraz README.md. Przejrzyj `original/` (logi to zapis dotychczasowych eksperymentów) i `src/`. Zachowaj oryginały bez zmian.
2. Utwórz repozytorium i nowy katalog eksperymentów. Odtwórz podstawowe statystyki. Zapisz środowisko, seedy, hash wejścia i metryki. Dodaj testy parsera i maskowania; c=217, d=459, łącznie 77 typów przy dotychczasowych konwencjach, d 41 wierszy. Różnice po audycie dokumentuj jako nowe wersje korpusu.
3. Pozyskaj i zweryfikuj pełne dane Byblos z edycji pierwotnych i badań Mädera/Vita-Zamora. Sprawdź ręczne mapowania, transkrypcje i granice stron. Nie nadpisuj danych źródłowych.
4. Zaprojektuj i zamroź nowy zbiór testowy według całych artefaktów przed optymalizacją; jeśli nie jest możliwy, wyraźnie zaznacz brak niezależnej walidacji. Dotychczasowe c/d nie są ślepym holdoutem.

## Iteracyjna pętla
- Wybierz hipotezę o dużym potencjale informacyjnym. Przed testem zapisz jej przewidywania, null, metrykę, kryterium odrzucenia i koszt. Implementuj i uruchamiaj; po zakończeniu rejestruj wynik wraz z błędami i ograniczeniami. Nie powtarzaj odrzuconej metody bez istotnej zmiany założeń.
- Priorytet: audyt korpusu → benchmark deszyfracji znanych pism przy tej samej wielkości i braku separatorów → segmentacja HMM/HSMM/MDL i Kober → niezależna paleografia → pełne modele sylabiczne/logosylabiczne i porównanie języków → test na nowych inskrypcjach.
- Nie przyjmuj, że Colless, Cartwright, Baalat/Gebal, H1=pa lub bšnt=rok to prawda. To konkurencyjne hipotezy. Stosuj priory miękkie i eksperymenty ablacyjne. Nie wymuszaj scalenia B11/G1, dla którego test poza kotwicą wypadł negatywnie.
- Używaj prostych baseline'ów. Porównuj wielkość efektu i przedziały niepewności, kalibruj p i korekty selekcji. Na danych testowych nie dobieraj hiperparametrów. p nie oznacza prawdopodobieństwa poprawnego odczytu.
- Dla każdego eksperymentu zapisuj konfigurację, hash danych, seed, baseline, wynik treningowy/testowy, surowe wyniki, klucze i odrzucone hipotezy. Wprowadź `experiments/<id>/config.json`, `metrics.json`, `notes.md`, `run.py` (lub referencję do kodu), `predictions.json` gdy właściwe.
- Generuj hipotezy przy pomocy LLM, ale sprawdzaj je kodem, źródłem i niezależnym materiałem. Nie cytuj LLM jako źródła faktów.

## Kryteria postępu
A. Struktura: wynik predykcyjny lepszy od mocnego baseline'u na nowych danych z oszacowaną niepewnością. B. Fonetyka: stabilne wartości znaku w niezależnych przebiegach i nowych kontekstach, niezależne źródło lub przewidywanie. C. Odczyt: spójna gramatyka, segmentacja i fonetyka, brak dowolnego dostosowywania, udokumentowane wyjątki. D. Pełne rozszyfrowanie: konsekwentny klucz dla wielu zabytków, trafne przewidywania niewykorzystanego materiału, weryfikacja przez specjalistę. Nie oznaczaj celu jako wykonany wyłącznie na podstawie dobrego score.

## Zasoby
Wcześniejszy kontekst sprzętowy użytkownika: RTX 5060 Ti 8 GB VRAM i 16 GB RAM. Sprawdź faktyczną konfigurację środowiska, używaj CPU dla małych modeli i CUDA opcjonalnie, ogranicz równoległość/pamięć. Korzystaj z lokalnych plików, sieci i narzędzi tylko w ramach realnego dostępu i licencji; raportuj blokady. Nie pobieraj ogromnych zbiorów bez sprawdzenia potrzeby i rozmiaru. Nie obiecuj nieograniczonej pracy ani wyniku, którego nie potwierdzono.

## Pierwsze zadanie po otwarciu
Przeprowadź audyt transkrypcji c/d i pierwsze testy reprodukowalności, a następnie rozpocznij pozyskiwanie pełnego korpusu oraz benchmark syntetycznych szyfrów. Jeżeli źródła są niedostępne, wykonaj benchmark na dostępnych próbkach, oznaczając ograniczenie, i zapisz plan odzyskania danych. Przekazuj konkretne artefakty i wyniki, nie tylko listę przyszłych pomysłów.
