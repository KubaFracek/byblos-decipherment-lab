# BYBLOS Research Lab — Computational & Epigraphic Investigation of the Byblos Syllabary (Bronze Tablets `c`, `d` & Full OCBI Corpus)

> **Pełny, szczegółowy raport badawczy (Faza I: Rundy 1–6 + Faza II: Eksperymenty `exp00`–`exp07`) znajduje się w pliku [`REPORT.md`](REPORT.md).**

Repozytorium dokumentuje w pełni reprodukowalne, wieloetapowe badania obliczeniowe, kryptograficzne, lingwistyczne i epigraficzne nad nierozszyfrowanym **pismem pseudohieroglificznym z Byblos** (~II tys. p.n.e., Liban) — ze szczególnym uwzględnieniem dwóch najdłuższych zachowanych brązowych tabliczek (`c` i `d`) oraz całego korpusu inskrypcji **OCBI / GEAS** (43 rekordy, 14 kanonicznych zabytków Dunanda `a–n`, 1 196 potwierdzonych tokenów).

---

## Najważniejsze ustalenia (TL;DR)

1. **System pisma został rozstrzygnięty typologicznie (`exp01`, `exp07`):**
   - Pismo z Byblos **nie jest** czystym abjadem ani abjadem z 3× mnożeniem alografów (obie hipotezy jednoznacznie sfalsyfikowane wobec 10 zrównanych długością systemów odniesienia).
   - Dane (`V = 93`, wykładnik Heapsa `β = 0.417`, `H1 = 5.820`, `IC = 0.0219`, `Hapax = 17.2%`, `MI_corr = 0.390`, dwudzielność spektralna `λ_min = −0.4862`, długości realnych wyrazów ograniczonych wyrytym separatorem `syl9_001`: `3,26 ± 1,36` znaku) oraz **3,2× wyższa koncentracja znaków w pojedynczych zabytkach niż w czystym Linear B (`27,6%` vs `8,5%`)** wskazują na **~93–110-znakowy sylabariusz CV / C(V) z ~35-znakowym rdzeniem (76,0% tokenów) i „ogonem” logogramów/liczebników oraz asymetrycznych afiksów/determinatywów**.
2. **Rozstrzygająca falsyfikacja opublikowanych kluczy na 12 ślepych zabytkach (`exp03`):**
   - Na zamrożonym ślepym zbiorze testowym **12 niewidzianych artefaktów Dunanda (`a, b, e, f, g, h, i, j, k, l, m, n`)** wszystkie testowane klucze (Colless spółgłoskowy, Colless pełny CV, Cartwright, kotwice Baalat, Hoch, Morenz, wskazówki Mädera) **nie przechodzą testu czystego transferu sekwencyjnego (`SeqGain = lp2 − lp1`)**.
   - Klucz **Briana Collessa (1992–2021)** wypada na 12 ślepych zabytkach **gorzej czytany w przód niż od tyłu (`←`) we wszystkich czterech językach** (fenicki, ugarycki, hurycki, średnioegipski), jego pełne wartości CV lokują się w **dolnych 2% losowych permutacji (`p_seq = 0.981`)**, a na 11 całkowicie zmapowanych wyrytych wyrazach ograniczonych separatorem `syl9_001` trafia `0/4` słów 4–5-znakowych (tyle samo trafień od tyłu co w przód).
3. **Empiryczny dowód granicy informacyjnej (`exp04`–`exp05`):**
   - Skalibrowany hybrydowy solver (`PMI − 1.5·KL`, zero fałszywych alarmów na potasowanej kontroli negatywnej) łamie **prawdziwy 22-znakowy abjad fenicki** z dokładnością **80,2% przy `N = 648` (`p = 0.0020`)** i **99,4% przy `N = 2 000`**, a w wersji faktoryzowanej `(C, V)` odzyskuje **42,9% spółgłosek prawdziwego sylabicznego fenickiego już przy `N = 350` (`p = 0.040`)**.
   - Ten sam solver na 12 ślepych artefaktach Byblos nie daje istotnego sygnału dla żadnego z 6 testowanych języków/systemów (`p = 0.061..0.888`, brak zbieżności między niezależnymi restartami: `2,1%–6,9%`).
   - Krzywa przejścia fazowego na **prawdziwym piśmie linearnym B** dowodzi, że bez bilingwy lub paraleli onomastycznej nawet przy **`N = 4 800` znakach (>4× cały zachowany korpus Byblos!)** ślepy solver odzyskuje zaledwie `6–16%` dokładnych sylab CV. **Bez nowego materiału zewnętrznego (krótkiej bilingwy lub 4–5× większego korpusu) pełne fonetyczne tłumaczenie tabliczek jest informacyjnie niezdeterminowane.**
4. **Zweryfikowana makrostruktura tabliczki `d` i sieci korpusu (`exp02`, `exp06`, `exp07`):**
   - **Trójdzielna architektura brązowej tabliczki `d` (`d1–d41`):** Awers (`d1–22`, z 6-znakowym mostem `c08 ↔ d16: A14-A18-B8-D3-D4-G6` i pierwszym mostem `d ↔ a: G13-G1-A10-E7`) → Kulminacja formułowa rewersu (`d23–30`, 4× refren `E6-B5-E8-E7` + drugie `G13-G1-A10-E7`) → **Coda / kolofon (`d31–41`)** z punktem zmiany przeżywającym pełną korektę selekcji maksimum (**`z = 6.233, p_max = 0.0006`**), którego profil znakowy **przesuwa się statystycznie w stronę tabliczki `c` (`cos = 0.779 vs 0.730, p = 0.0422`)**.
   - **Potwierdzone granice morfologiczne i pary kontekstowe:** wyodrębniony separatorem `syl9_001` morfem `G17-E22` (`k:4` ↔ końce wierszy `c`), para rdzeń + sufiks `E15-H1` vs `E15-H1-A18-E20` na szpatułce `i`, samodzielny znak liczbowy `E19` po separatorze w `b:1` oraz kontekstowe pary PPMI-SVD **`B11 ↔ G1` (`cos = 0.896`)** i **`E19 ↔ syl9_083` (`cos = 0.790` — oba znaki kresek liczbowych)**.

---

## Przegląd wykresów i wyników eksperymentów

### 1. Odcisk typologiczny pisma Byblos vs 10 systemów odniesienia (`exp01`)
![Odcisk typologiczny pisma Byblos](experiments/exp01_typology_benchmark/typology_fingerprint.png)

### 2. Punkt zmiany `30 | 31` na brązowej tabliczce `d` (`exp02`)
![Punkt zmiany 30|31 na brązowej tabliczce d](experiments/exp02_structural_full_corpus/tablet_d_changepoint.png)

### 3. Skalibrowany benchmark wielojęzycznej deszyfracji (`exp04`)
![Skalibrowany benchmark wielojęzycznej deszyfracji](experiments/exp04_hybrid_multilang_decipherment/multilang_decipherment_benchmark.png)

### 4. Empiryczna krzywa przejścia fazowego (Abjad vs CV) i inwariant OCP (`exp05`)
![Empiryczne przejście fazowe deszyfrowalności i OCP](experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/phase_transition_and_ocp.png)

### 5. Trójdzielna architektura brązowej tabliczki `d` i sieć podobieństwa korpusu Dunanda (`exp06`)
![Trójdzielna architektura tabliczki d i sieć podobieństwa korpusu](experiments/exp06_tablet_d_deep_structure/tablet_d_structural_architecture.png)

### 6. Diagnostyka logosylabiczna i asymetria kierunkowa znaków (`exp07`)
![Diagnostyka logosylabiczna i asymetria kontekstowa](experiments/exp07_onomastic_csp_and_logosyllabic/logosyllabic_and_asymmetry_diagnostic.png)

---

## Mapa eksperymentów (`experiments/`)

| Eksperyment | Zakres | Kluczowy wynik | Dokumentacja |
|---|---|---|---|
| `exp00_corpus_audit` | Audyt `c`/`d`, pozyskanie pełnego korpusu OCBI/GEAS, separator `syl9_001`, zamrożony split `c+d → 12` | 43 rekordy, 1 108 tokenów Dunand `a–n`, 22 separatory, `A5555` = `DAMAGED` | [`notes.md`](experiments/exp00_corpus_audit/notes.md) |
| `exp01_typology_benchmark` | Porównanie typologii pisma przeciwko 6 korpusom starożytnym + kalibracja błędu SA | Abjad i alografy sfalsyfikowane; sylabariusz CV/C(V); wykrycie błędu `z = +6.18` na szumie | [`notes.md`](experiments/exp01_typology_benchmark/notes.md) |
| `exp02_structural_full_corpus` | Pełnokorpusowa struktura bez fonetyki: changepoint `30|31`, tallies, alografy, HMM, segmentacja, Kober | `30|31` potwierdzone (`p_max = 0.0006`); nowe `l10` (`syl9_083×4`); HMM & segmentery = null | [`notes.md`](experiments/exp02_structural_full_corpus/notes.md) |
| `exp03_paleography_and_keys` | Macierz paleograficzna + ślepy test kluczy Collessa (C i CV), Cartwrighta, Baalat, Hocha, Morenza | Falsyfikacja Collessa (rev > fwd we wszystkich 4 językach; CV `p = 0.981`) i pozostałych kluczy | [`notes.md`](experiments/exp03_paleography_and_keys/notes.md) |
| `exp04_hybrid_multilang_decipherment` | Skalibrowany solver `PMI − 1.5·KL` dla 6 systemów docelowych + kontrole poz./neg. + ablacja paleografii | Fenicki abjad: 80,2% (`p = 0.002`); szum: 0 fałszywych alarmów; Byblos: brak sygnału (`p ≥ 0.061`) | [`notes.md`](experiments/exp04_hybrid_multilang_decipherment/notes.md) |
| `exp05_factorized_cv_limits_and_tablet_d_grammar` | Faktoryzowany model `(C, V)`, krzywa przejścia fazowego `N = 200..4800`, bezkluczowy OCP `R_self` | Fenicki CV `(C,V)`: 42,9% C przy `N=350` (`p=0.04`); Linear B <16% nawet przy `N=4800`; `d` OCP `0.471` | [`notes.md`](experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/notes.md) |
| `exp06_tablet_d_deep_structure` | Kompletna architektura 41 wierszy tabliczki `d`, katalog mostów, klasteryzacja zabytków | Trójdzielność `d`; przesunięcie `d_coda ↔ c` (`p = 0.0422`); morfem `G17-E22` (`k:4` ↔ `c`) | [`notes.md`](experiments/exp06_tablet_d_deep_structure/notes.md) |
| `exp07_onomastic_csp_and_logosyllabic` | Ataki nie-bigramowe: CSP na 25 wyrytych słowach, selekcja `BYBL?`, diagnostyka logosylabiczna, PPMI-SVD | 35-znakowy rdzeń (76%), `27,6%` 1-doc znaków, `E15-H1(+A18-E20)`, `B11↔G1`, `E19↔syl9_083`, audyt wycieku | [`notes.md`](experiments/exp07_onomastic_csp_and_logosyllabic/notes.md) |

---

## Struktura repozytorium

- `REPORT.md` — pełny, szczegółowy raport naukowy (Rundy 1–6 + Faza II `exp00`–`exp07`).
- `experiments/exp00_*` – `exp07_*` — deterministyczne skrypty (`run.py`), konfiguracje (`config.json`), wyniki (`metrics.json`), notatki (`notes.md`) i wykresy PNG.
- `src/` — moduły korpusowe (`ocbi_corpus.py`, `comparanda.py`) oraz przenośne kopie skryptów z Fazy I.
- `data/` — źródłowe transkrypcje, zamrożony korpus zewnętrzny OCBI + 6 korpusów porównawczych (`data/external/`) oraz przetworzone zbiory (`data/processed/`).
- `original/` i `legacy_archives/` — nienaruszone artefakty historyczne z Fazy I (zweryfikowane sumami SHA-256 w `MANIFEST.sha256`).

---

## Reprodukowalność (Python 3.11+)

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt

# Uruchomienie wszystkich eksperymentów Fazy II (z katalogu głównego):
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

### Uruchomienie historycznych skryptów Fazy I (Rundy 1–6)
```bash
cd src
python byblos_analysis.py
python byblos_extra.py
python byblos_round3.py
python byblos_language_test.py
python byblos_anchor_validation.py
python byblos_constrained.py
python byblos_round4.py
python byblos_round4_compare.py
python byblos_round4_holdout.py
python byblos_round5.py
python byblos_round6.py
python byblos_round6_extra.py
```
