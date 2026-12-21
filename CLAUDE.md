# Repozytorium „Radek” – notatki dla Claude

Ten plik Claude czyta na początku każdej rozmowy z tym repozytorium, także w każdym wątku projektu w Claude Code. Mówi, co
tu jest, co ustaliliśmy z Radkiem i na czym skończyliśmy. **Na koniec każdej sesji pracy zaktualizuj sekcję „Na czym
skończyliśmy”** (data, co zrobione, co sprawdzić) i wypchnij zmianę. Ważne nowe decyzje Radka dopisz też do osi czasu
w `gole/HISTORIA.md`.

**Gdzie rozmawiamy:** od 18.10.2026 rozmowy o agencie do obstawiania (Linia Goli) toczą się w projekcie w Claude Code
(claude.ai/code → Projects) na tym repozytorium. Agent Tradingowy (akcje) to osobny projekt Radka, poza tym repozytorium.

**Historia wszystkich rozmów i ustaleń (od 14.10.2026), wczytywana automatycznie:** @gole/HISTORIA.md

## Na czym skończyliśmy – 21.10.2026 (ostatni wpis: 21.12.2026)

Sesja „naprawa błędów i skuteczność agenta” (szczegóły i liczby: `gole/HISTORIA.md`, 21.10). Stan przed zmianami:
portfel £1001.60, 4 rozliczone zakłady (2 trafione), 4 otwarte, 7 z 8 zakładów na Under, „vs zamknięcie” −4.6%.

- **Naprawione:** test `test_skills.py` (liczył też zakłady rozliczone wcześniej naprawdę – błąd testu, nie agenta);
  ClubElo zapisuje prawdziwą przyczynę błędu (`status.sources.clubelo.tried`) i próbuje co 6 h; zapasowa wczorajsza kopia
  ClubElo znów się wczytuje; nieudane pobranie zastąpione starą kopią widać w `status.sources.football_data.stale`
  (i `espn.stale`); na stronie i w `stan.py` ostrzeżenie, gdy najnowszy wynik ligi ma 3+ dni, a rozegrane mecze czekają
  (`status.results`).
- **ClubElo:** serwer API (api.clubelo.com) odpowiada HTTP 502 na każde zapytanie, także o stare daty; https nie działa;
  strona clubelo.com działa. Awaria po ich stronie – agent liczy Elo z wyników lig. Nic do naprawy po naszej stronie.
- **Pinnacle zniknął z football-data** w połowie sezonu 2025/26 (26/27: 0 meczów). Są kursy giełdy Betfair (BFE, BFEC).
  „Vs zamknięcie” liczy się teraz z Pinnacle → giełdy Betfair (gdy rynek nie jest płytki) → średniej (`agent.fair_ou`).
- **Test na historii** (`gole/testy/historia.py`, 11 lig, ok. 11 tys. meczów, bez zaglądania w przyszłość): skrzywienie
  modelu w over 2.5 w pełnych sezonach −0.4 do −2.4 pkt proc.; w 26/27 −7.4, ale rynek też −4.5 (sezon bramkowy, 60% overów).
  Kalibracja nie poprawia log loss (0.6784 → 0.6787) – Radek: nie dodawać. Model nie dodaje informacji ponad rynek.
  Stary dobór wagi modelu: 538 typów (66% Under), CLV −4.7%; nowy: 82 typy (42 Over / 40 Under), CLV −2.2%.
- **Decyzje Radka 21.10** (wszystkie wdrożone w kodzie): uczciwa cena z Pinnacle i giełd (The Odds API, parametr
  `bookmakers`, ten sam koszt); waga modelu dobierana na 2 pełnych sezonach + bieżącym, model dostaje wagę tylko przy
  poprawie log loss o 0.001+ (`TUNE_SEASONS`, `W_OU_MIN_GAIN`); bez kalibracji; ESPN jako zapas wyników piłki.
- Przebieg diagnostyczny (tylko odczyt, nic nie zapisuje): `.github/workflows/linia-goli-diagnoza.yml` – uruchamia się
  przy pushu `gole/testy/historia.py` lub `diagnoza_zrodel.py` na gałęzi `claude/**` (albo ręcznie); wynik w logu przebiegu.
- **Wdrożone do `main` 21.10 ok. 10:30 (UK)**; pierwsza aktualizacja z nowym kodem (09:30 UTC) bez błędów; strona na 390 px
  bez błędów. Waga modelu (`w_ou`) po zmianie: 0 w 10 ligach, 0.5 w Premier League. Uczciwa cena „giełda” (Matchbook) już
  w części meczów E0, SP1, I1; Pinnacle dojdzie przy najbliższym odświeżeniu kursów danej ligi (mecz w ciągu 54 h).
- Aktualny stan (liczby zmieniają się co 4 godziny): `git pull && python3 gole/stan.py`.

- **21.10 później – Over i Under:** Radek chce, żeby agent grał nie tylko Under. Sprawdzone: bukmacherzy agenta wyceniają
  Over i Under tak samo (marża ok. 7% po obu stronach vs giełda), Undery brały się z modelu – po zmianie wag oceny
  wskazują Over 10 razy, Under 3 razy. Wymuszanie równowagi odradzone (zakład bez przewagi traci średnio ok. 7%);
  Radek wybrał licznik: `summary.sides` (oceny i zakłady Over/Under z 7 i 30 dni) – na stronie (Nauka → „Over czy
  Under?”) i w `stan.py`.

- **21.10 wieczorem – skille z grafik** (Radek wysłał 4 grafiki: „Claude Mastery Map”, „AI Dev Skills”, „AI Engineer's
  Stack”, „26 Claude Skill Ideas” i napisał „zastosuj te skille”). Wybrał (z opcji): komendy-skille, hooki-bezpieczniki,
  testy automatyczne na GitHubie, cotygodniową rutynę Claude, „Zdrowie agenta” i „Raport tygodnia”. Pominięte: płatne
  i do dużych systemów (AWS, Docker, bazy wektorowe, LangChain, płatne modele AI) oraz niezwiązane (posty na LinkedIn itp.).
  Szczegóły w sekcji „Skille i bezpieczniki Claude” niżej.

- **21.10 – „jeżeli model spodziewa się 2.6, niech stawia Over”:** sprawdzone na historii (11 lig): przy 2.6–2.7 gola over
  wchodzi w 51.6% meczów, a kurs ok. 1.90 wymaga 53%; reguła „2.6+ → Over” traciła (6247 zakładów, −3.7%, CLV −4.7%).
  Radek wybrał: taktyka na sucho `xg` (agent przejdzie na nią sam, gdy się sprawdzi). Opis po meczu pokazuje teraz też
  szansę na over („Model spodziewał się 2.6 gola (szansa na over 2.5: 48%)”).

- **23.10 wieczorem – Godziny pracy** (poza agentem): Radek poprosił o kalendarz godzin pracy z tygodniowym rozliczeniem
  i odjęciem 45 minut od każdego dnia. Wybrał (z opcji): osobna strona `godziny/` i wpisywanie „od – do”. Przetestowane
  w Chromium na 390 px (jasny i ciemny motyw, zmiana nocna, zmiana przerwy, odświeżenie strony). Przy okazji `sw.js` List
  kasuje już tylko swoje pamięci podręczne (wcześniej kasowałby też pamięć Godzin).
  24.10: na Androidzie Radka stuknięcie w pole godziny nic nie otwierało (natywne `<input type="time">`) – zamiast niego
  własny panel wyboru (godziny 00–23, minuty co 5, „Teraz”, podpowiedź z ostatniego wpisu, po początku sam otwiera koniec).
  Potem: w okienku w aplikacji (Custom Tab z linku) panel-nakładka nie pokazał się, a zablokował przewijanie – teraz wybór
  rozwija się pod danym dniem (bez nakładki i blokady). Na dole strony numer wersji, a błędy JS pokazują się na ekranie
  (Radek może przysłać zrzut). Instalacja z okienka w aplikacji kończy się „Nie udało się otworzyć aplikacji” – instalować
  z Chrome (⋮ → Otwórz w Chrome → ⋮ → Dodaj do ekranu głównego).

- **24.10 – wtyczki z TikToka:** Radek wysłał 4 grafiki z listami skilli i wtyczek do Claude Code. Włączone (jego wybór):
  `superpowers`, `impeccable`, `ponytail` – razem 19 wtyczek; szczegóły w „Skille i bezpieczniki Claude”.

- **25.10 – „32 things to install in Claude”** (grafika z TikToka, „zainstaluj, jeśli nie masz”): Radek wybrał karpathy-skills
  i „duże paczki”, a po ostrzeżeniu o koszcie – „wszystko z grafiki”. Doszło 201 wtyczek (razem 219), gstack (skrypt startowy)
  i skill `find-skills`. Rozmowa zaczyna się od ok. 117 tys. tokenów (wcześniej ok. 60 tys.; zmierzone w testowej sesji). Szczegóły i co pominięte:
  „Skille i bezpieczniki Claude”. **Odkrycie:** w chmurze wtyczki spoza katalogu Anthropic w ogóle się nie wczytują
  (`SKIP_PLUGIN_MARKETPLACE=true`) – także superpowers, impeccable, ponytail i document-skills z 23–24.10. Działają tylko po
  instalacji przed startem Claude: `.claude/instaluj-wtyczki.sh` w skrypcie instalacyjnym środowiska (czeka na Radka, niżej). Radek: zostawić wszystkie; zmiany w `main` od 25.10.

- **26.10 – poniedziałkowe sprawdzenie (rutyna):** aktualizacje GitHuba z 25–26.10 wszystkie zielone, 0 błędów agenta,
  kod bez zmian (testów nie trzeba było puszczać). Portfel £1001.60, 4 rozliczone (2 trafione), 7 otwartych (6 z meczami
  już rozegranymi 24–25.10, czekają na wynik; wszystkie Under). Raport tygodnia 19–25.10 jest (4 nowe zakłady, 0 Over / 4 Under,
  vs zamknięcie −4.6%). Over/Under: oceny 7 dni 121 Over / 74 Under, ale zakłady 0 / 4. **Do uwagi:** football-data wciąż
  spóźnia się z wynikami (E0 do 19.10, B1 do 11.10, reszta 18–21.10) – stąd brak rozliczeń z weekendu; ESPN rozliczy mecze
  z 24.10 najwcześniej 27.10 ok. 15:00 (72 h) – sprawdzić we wtorek, czy zadziałało (`res_src: "ESPN"`). ClubElo nadal
  nie działa (502, bez znaczenia). Limit kursów: 163 zapytania (ok. 6 dni miesiąca do końca = OK). Bez zmian w kodzie i zasadach.

- **2.11 – poniedziałkowe sprawdzenie (rutyna):** 6 ostatnich aktualizacji GitHuba zielonych, 0 błędów agenta, kod bez zmian
  od 26.10 (testów nie puszczano). Portfel £1037.67 (+£37.67), rozliczone 11 (7 trafionych; NBA 1 – Under 76ers–Knicks +£14.03),
  otwarte 7 (4 mecze z 31.10 rozegrane, czekają na wynik; 3 przyszłe). „Vs zamknięcie” −4.9% (piłka −5.4%) – kursy wciąż
  gorsze niż zamknięcie, gotowość na prawdziwe pieniądze: nie (dzień 16/90, zakłady 11/200). Raport tygodnia 26.10–1.11 jest
  (7 rozliczonych, 5 trafionych, 7 nowych: 1 Over / 6 Under). Over/Under: oceny 7 dni 118/70, zakłady 1/5 – pierwszy Over
  postawiony (Volos – Kifisia). Wszystkie rozliczone zakłady z football-data (ESPN jeszcze nie był potrzebny; 72 h dla
  meczów z 31.10 mija 3.11 ok. 15:00 – sprawdzić we wtorek `res_src: "ESPN"`). **Do uwagi:** football-data nadal spóźnia się
  z wynikami (E0, D1, N1, B1 do 25.10, F1, P1, SP1, T1 do 26.10; 6 lig z `stale`). Zapytania o kursy: 469 (nowy miesiąc),
  agent ma kursy we wszystkich 11 ligach; HTTP 429 tylko dla lig spoza agenta (ARG, CHN, POL) – „Zdrowie” pokazuje 4 przebiegi
  z problemem `odds`, bez wpływu na agenta. ClubElo nadal 502. Bez zmian w kodzie i zasadach.

- **4.11 – find-skills w chmurze** (Radek w czacie w aplikacji Claude: „zainstaluj skill /find skill”): skill był już
  od 25.10 (kopia 1:1 oryginału Vercel), ale w chmurze nie działał – `npx skills find` nie dochodzi do skills.sh (proxy),
  a `npx skills add -g` instaluje do folderu, który znika po rozmowie. Radek wybrał (z opcji): poprawka + odblokowanie,
  zapis prosto na `main`. Zrobione: sekcja „Poprawka dla tego repo” na końcu `.claude/skills/find-skills/SKILL.md`
  (instalacja do repo `-a claude-code --copy -y`, nigdy `-g`; gdy skills.sh zablokowane – WebSearch + GitHub; przed
  poleceniem czyta skill i odrzuca podejrzane; tylko darmowe), test `.claude/testy/test_skille.py` (nagłówki wszystkich
  skilli w `.claude/skills` + poprawka; sprawdzony też na wersji bez poprawki – łapie brak) i przebieg „Skille Claude –
  test” (`.github/workflows/claude-skille.yml`) – pierwszy przebieg na `main` zielony, GitHub Pages przebudowane bez
  błędów. Agent i jego dane bez zmian. **Czeka na Radka:** odblokować `skills.sh`
  i `www.skills.sh` w ustawieniach środowiska (Network access → Custom, z zaznaczoną domyślną listą).

- **9.11 – poniedziałkowe sprawdzenie (rutyna):** aktualizacje GitHuba (ostatnie 4 pary) zielone, 0 błędów agenta, kod bez zmian
  od 4.11 (testów nie puszczano). Portfel £1053.86 (+£53.86), rozliczone 17 (10 trafionych; NBA 3), otwarte 11 (3 piłkarskie
  z 6–7.11 czekają na wynik, 1 NBA, 7 na 21–23.11 – wszystkie Under). „Vs zamknięcie” −4.8% (piłka −5.9%) – wciąż gorsze niż
  zamknięcie; gotowość na prawdziwe pieniądze: nie (dzień 23/90, zakłady 17/200). Raport tygodnia 2–8.11 jest (6 rozliczonych,
  3 trafione, 9 nowych: 0 Over / 9 Under). Over/Under piłka: oceny 7 dni 86/58, zakłady 0/7 (30 dni 2/22) – oceny wskazują Over,
  a agent stawia Under (nie zmieniano; do obserwacji). **Do uwagi:** football-data nadal spóźnia się z wynikami (najnowszy 4.11,
  10 lig `stale`); ESPN jeszcze nie rozliczył żadnego meczu (`res_src` wszędzie football-data) – mecz z 6.11 20:00 dojdzie do
  progu 72 h 9.11 ok. 20:00, sprawdzić we wtorek. Zapytania o kursy: 367 (OK), HTTP 429 tylko dla SWE (poza agentem). ClubElo nadal 502.
  Skills.sh nadal czeka na odblokowanie przez Radka. Bez zmian w kodzie i zasadach.

- **9.11 – Godziny: zarobek na rękę** (wersja 5: na górze karty duża kwota „na czysto” jak „Payment” na payslipie, wyliczenie pod „Jak to wyszło”, godziny niżej; poza agentem; Radek z czatu w aplikacji, na podstawie jednego paska, „później wyślę
  więcej”). Strona `godziny/` (wersja 4, `sw.js` → `godziny-v4`) liczy dla każdego tygodnia kwotę na rękę: godziny po przerwie
  (2 miejsca po przecinku) × stawka + holiday pay za godzinę, podatek PAYE 2026/27 jak przy kodzie 1257L w1m1 (każdy tydzień
  osobno: wolne £12579/52, dochód do opodatkowania w dół do pełnych funtów, 20% do £725, 40%, 45%), NI tabela A (8% od £242
  do £967, 2% powyżej). Widać: karta tygodnia (brutto, podatek, NI, wypłata ok. w piątek po tygodniu), lista tygodni, suma
  miesiąca (tygodnie kończące się w miesiącu), tekst do wysłania. **Stawki nie ma w kodzie** (repo publiczne) – Radek wpisuje
  ją raz w Ustawieniach (zapis w telefonie, `rate`, `hol`); bez stawki strona prosi o nią. Wzór zgodny z paskiem co do pensa
  (sprawdzone poza repo); test: `godziny/testy/test_zarobek.py` (zmyślone stawki, Chromium 390 px, jasny i ciemny; sprawdzony
  też na zepsutej stawce podatku – łapie). **Wersja 6 (9.11, prośba Radka):** bez osobnego holiday pay – jedna stawka
  brutto za godzinę razem z holiday pay (stare `hol` dodaje się do `rate` przy wczytaniu) i osobna **stawka w sobotę**
  (`sat`; pusta = zwykła; zmiana nocna liczy się do dnia, w którym się zaczęła). Stawki wpisuje się raz, zostają w telefonie.
  Przy jednej stawce brutto może różnić się od paska o 1p (pasek zaokrągla osobno pracę i holiday pay). Test łapie złą
  sobotę (sprawdzone). Zmiana stawki nie przebudowuje strony, gdy wartość się nie zmieniła (żeby nie zjadać stuknięcia –
  błędu nie udało się odtworzyć w teście). Drugi pasek (tydzień do 1.11): 22 h zwykłych + 11.5 h po wyższej stawce
  (18.47 + 2.53 holiday = 21.00, czyli sobota razem z holiday pay), kod nadal 1257L w1m1 – strona z sobotą 21 daje £534.78,
  pasek £534.79 (1p z zaokrąglenia). **Gdy Radek przyśle kolejne paski:** porównać kwoty, sprawdzić nadgodziny/inne
  stawki i czy kod podatkowy nadal ma w1m1.

- **16.11 – poniedziałkowe sprawdzenie (rutyna):** 8 ostatnich aktualizacji GitHuba zielonych, 0 błędów agenta, w kodzie agenta
  bez zmian od 9.11 (doszły tylko Godziny; testów agenta nie puszczano, „Linia Goli – testy” ostatni raz 21.10 – zielone).
  Portfel £1013.68 (+£13.68; tydzień −£40.18), rozliczone 23 (11 trafionych; piłka 17 i +£26.88, NBA 6 i −£13.20), otwarte 8
  (1 NBA na 17.11, 7 piłkarskich na 21–23.11 – wszystkie Under, 5 z Premier League). „Vs zamknięcie” −4.6% (piłka −5.9%, NBA 0.0%)
  – wciąż gorsze niż zamknięcie; gotowość: nie (dzień 31/90, zakłady 23/200). Raport tygodnia 9–15.11 jest (6 rozliczonych,
  1 trafiony, 3 nowe: 2 Over / 1 Under – NBA). Słaby tydzień to głównie NBA: 4 zakłady, 4 przegrane. Over/Under piłka: 7 dni
  oceny 22/20, zakłady 0/0 (przerwa na reprezentacje, mało meczów); 30 dni oceny 237/166, zakłady 2/22. Rozliczenia w porządku:
  nic nie czeka dłużej niż 2 dni, każdy rozliczony zakład ma ocenę po meczu; 1 zakład NBA bez „vs zamknięcie” (Utah – Miami,
  postawiony 36 min przed meczem, nie było późniejszego kursu – tak ma być, `pm_cat: bez_porownania`). **ESPN zadziałał pierwszy
  raz:** ocena meczu Leuven – Mechelen (B1, 7.11) rozliczona z ESPN (`res_src: "ESPN"` w `agent_analizy.json`; zakładu tam nie
  było). football-data: najnowszy wynik 8.11 we wszystkich ligach (weekend 14–15.11 bez meczów ligowych), `stale` B1, P1, SC0
  (po 1 meczu). Zapytania o kursy: 301 (OK, 15 dni do końca miesiąca), kursy we wszystkich 11 ligach. „Zdrowie”: 2 z 42 przebiegów
  z problemem `odds` (ostatni 13.11), bez wpływu. ClubElo nadal 502. Skills.sh i skrypt wtyczek nadal czekają na Radka.
  Bez zmian w kodzie i zasadach. **Propozycja dla Radka (do decyzji, nic nie zmienione):** waga modelu w Premier League wzrosła
  do 0.6 (`w_ou`; w pozostałych 10 ligach 0) i to stamtąd jest większość Underów, a kursy tych zakładów są gorsze niż zamknięcie.
  Opcje: (a) zostawić – nauka agenta sama zareaguje po 30 rozliczonych zakładach piłkarskich (jest 17); (b) puścić `/diagnoza`
  i sprawdzić na historii, czy waga 0.6 w E0 naprawdę poprawia wynik; (c) ograniczyć wagę modelu z góry (np. do 0.3).

- **16.11 – skill `watch` (oglądanie filmów)** (Radek wysłał zrzut z TikToka: github.com/bradautomates/claude-video,
  „zainstaluj tego skila”): kod przeczytany (MIT, bez wysyłania danych; łączy się tylko z YouTube, Google Gemini i –
  na życzenie – Groq/OpenAI), skopiowany do `.claude/skills/watch` (wersja 0.3.2, commit 03ceb42) z sekcją „Poprawka dla
  tego repo” na końcu `SKILL.md`. Sprawdzone w chmurze: plik wideo → klatki działa (ffmpeg jest); YouTube zablokowany
  przez proxy (403), więc linki tylko przez silnik `gemini`. Radek wybrał (z opcji): zapis na `main` i darmowy klucz
  Gemini (wpisywany w bezpiecznym okienku środowiska, nie w repo). Test skilli zielony. Agent i jego dane bez zmian.
  **Czeka na Radka:** klucz Gemini – okienko na klucz (`request_credential`) nie otworzyło się w jego wersji aplikacji
  na telefonie; trzeba poprosić ponownie z claude.ai na komputerze albo po aktualizacji aplikacji (host
  `generativelanguage.googleapis.com`, nagłówek `x-goog-api-key`). Do tego czasu skill ogląda tylko pliki wideo z rozmowy.
  **20.11:** Radek poprosił o skill github.com/mikefutia/claude-vision („video-analyzer”, MIT, film → Gemini → raport).
  Kod przeczytany (czysty), ale to duplikat `watch` (ten sam klucz Gemini, starszy model `gemini-3-flash-preview`, bez
  trybu bez klucza) – Radek wybrał (z opcji): **nie instalować**. Klucz Gemini: zamiast `request_credential` – „Network
  secret” środowiska (Edit cloud environment → Network secrets → Add secret: host `generativelanguage.googleapis.com`,
  nagłówek `x-goog-api-key` bez prefiksu); Radek dodaje go sam z laptopa. **Do sprawdzenia po dodaniu:** domyślny model
  `watch` `gemini-3.7-flash` nie figuruje w cenniku Google (20.11: są `gemini-3.8-flash`, `gemini-3.6-flash`) – gdy da 404,
  ustawić zmienną środowiska `WATCH_GEMINI_MODEL=gemini-3.8-flash` (to nie sekret). Darmowy poziom Gemini: Google używa
  treści do ulepszania usług – tylko publiczne filmy.

- **17.11 – Godziny wersja 7** (Radek z czatu w aplikacji: screeny dla agencji CLS): nazwy dni (Monday…Sunday, skróty
  Mon…Sun w podsumowaniu) i miesięcy po angielsku; reszta napisów po polsku. `sw.js` → `godziny-v7`. Test
  `test_zarobek.py` sprawdza angielskie nazwy (pada na wersji 6 – sprawdzone). Jeśli Radek zechce, przetłumaczyć też
  „W pracy”, „przerwa”, „wolne”, „Tydzień”, „dziś”.
  **Wersja 8 (17.11, ten sam czat):** Radek chce screeny dla agencji, „wszystko po angielsku”. Cała strona po angielsku
  (tytuł „Work Hours”, manifest, daty 16/11, podsumowanie do wysłania) i przycisk **Timesheet**: osobny ekran (bez nakładki),
  biała karta z całym tygodniem na jednym ekranie: Day, Date, Start, Finish, Break, Hours (zmiana nocna „+1”, pusty dzień
  „Day off”), Total hours, Days worked, Time on site, Breaks, strzałki tygodni, „‹ Back”. Wybory Radka (z opcji): tylko godziny,
  bez pieniędzy; przycisk zamiast stale ściśniętej strony; kolumny Start/Finish/Break/Hours; imię i nazwisko na górze –
  pole „Your name” w Settings, zapis tylko w telefonie (`name`), nie w repo. Test `godziny/testy/test_timesheet.py`
  (brak polskich słów, 7 wierszy, sumy, bez £, mieści się w 390×700, bez wychodzenia tabeli za kartę przy 390 i 360 px –
  sprawdzone, że łapie zbyt szeroką tabelę). `sw.js` → `godziny-v8`. Podsumowanie „Share week summary” nadal zawiera
  kwotę na rękę, jeśli jest stawka (nie zmieniano). Wersja 9 (17.11): bez linijki wyjaśnienia pod sumami (prośba Radka; test pilnuje). **Wersja 10 (17.11):** przerwa zawsze 45 min – „agencja zawsze odlicza 45 minut”; Radek wybrał (z opcji) blokadę na stałe: stała `BREAK`, każdy dzień liczy 45 min także przy starym zapisanym `b` i przy wczytaniu kopii, ustawienie przerwy usunięte, kolumna Break zostaje (test pilnuje). **Wersja 11 (17.11):** Radek chce screen bez paska Chrome, godziny telefonu i przycisków. Pod kartą Timesheet: „Full screen” (`body.shot` chowa Back/strzałki/przyciski + `requestFullscreen`, co na Androidzie chowa pasek Chrome i pasek telefonu; stuknięcie albo gest Wstecz wraca) i „Save image” (PNG karty rysowany z tego, co na ekranie, słowo po słowie, ×3; udostępnianie przez share sheet, a bez niego pobranie pliku `timesheet-week-47-2026.png`). Test sprawdza oba (share na atrapie). W okienku w aplikacji (Custom Tab) pełny ekran może nie zadziałać – wtedy znikają tylko przyciski. **Wersja 12 (17.11): nauka z payslipów.** Radek chce, żeby strona uczyła się stawki z cotygodniowych payslipów.
  Wybory (z opcji): zdjęcie payslipa wysyła Claude w czacie, Claude odpisuje linijką do wklejenia; nauka stawek + poprawki
  netto; średnia z 4 ostatnich; ostrzeżenie, gdy zapłacone godziny ≠ wpisane; pola stawek uzupełniają się same; 2 stare paski
  dodane na start (linijki dostał w czacie – prawdziwych kwot NIE ma w repo). **Format linijki (Claude tworzy ją ze zdjęcia):**
  `PAYSLIP w/c DD/MM/YYYY | basic H h £PAY | sat H h £PAY | gross £G | tax £T | NI £N | net £NET` – w/c = poniedziałek tygodnia
  pracy (nie data wypłaty), basic = godziny i kwota zwykłe razem z holiday pay, sat = wyższa stawka (sobota, razem z holiday
  pay), net = „Payment”; basic + sat musi dać gross (±5p), inne potrącenia (emerytura) strona liczy sama jako gross − tax − NI − net.
  Kilka linijek naraz można wkleić. Strona: sekcja „Payslips” (pole, „Add payslip”, lista z ×, „Learned from…”), `state.slips`
  (klucz = poniedziałek; `bh bp sh sp g t ni n`), `learn()`: stawka = suma kwot ÷ suma godzin z 4 ostatnich, `state.corr` =
  średnia (net z paska − net ze wzoru strony dla tego samego gross), doliczana do szacunku. Tydzień z paskiem pokazuje kwotę
  z paska (✓ na liście tygodni, suma miesiąca też), ostrzeżenie „⚠ Payslip paid … h, your log has … h”. Kopia zapasowa
  przenosi paski. Timesheet bez zmian (bez pieniędzy). Test `godziny/testy/test_payslips.py` (zmyślone kwoty; sprawdzony
  na 3 zepsutych wersjach – łapie: wszystkie paski zamiast 4, brak poprawki, brak ostrzeżenia). Gdy Radek przyśle payslip
  z innymi pozycjami (nadgodziny, niedziela, bonus): dopytać i ewentualnie rozszerzyć format. **Wersja 13 (17.11): night outy.** Radek
  „czasami robię night-outy”. Wybory (z opcji): przycisk 🌙 przy każdym dniu (`entry.n = 1`, też dzień bez godzin; odznaczenie
  pustego dnia usuwa wpis), noc przypisana do dnia, po którym spał w kabinie; na Timesheet 🌙 przy nazwie dnia i „Night outs: N 🌙”
  na dole (bez pieniędzy); karta tygodnia i podsumowanie liczą noce; kopia zapasowa je przenosi. **Zapłata za night out
  jeszcze nieznana** (Radek nie wie, ile CLS płaci) – strona nie dolicza pieniędzy. Gdy przyjdzie payslip z night outem:
  jeśli kwota jest w gross, obecna linijka PAYSLIP zostanie odrzucona (basic + sat ≠ gross) – trzeba rozszerzyć format
  (np. `| nights N £X`) i naukę o stawkę za noc (uwaga: czy opodatkowana). Test `godziny/testy/test_nightout.py`
  (sprawdzony na 2 zepsutych wersjach – łapie utratę nocy przy edycji godziny i w kopii).
- **5.12 – Godziny wersja 14** (Radek z czatu, screen Timesheet + wiadomość z biura „02.12.26 - HAY607, 03.12.26 - HAY608 …
  night out codes on your Haywards time sheet and your agency time sheet”): z Timesheet usunięta liczba dziesiętna przy sumie
  („(62.50 h)”; w karcie tygodnia i w podsumowaniu do wysłania została). Kody nocek: pod każdym dniem z 🌙 pole „🌙 Night out
  code” (`entry.nc`, wielkie litery, do 20 znaków, zapis przy każdym znaku bez przerysowania listy), odznaczenie 🌙 kasuje kod,
  zmiana godziny go zachowuje (`savePicker`); na Timesheet pod sumami tabelka „Night out | Code” (np. „Wed 2/12 – Thu 3/12 |
  HAY607”, brak kodu = „—”), więc jest też na obrazku „Save image”; kod w podsumowaniu („+ night out HAY607”) i w kopii
  zapasowej. `sw.js` → `godziny-v14`. Test `godziny/testy/test_nightout.py` rozszerzony o kody (sprawdzony na 2 zepsutych
  wersjach: zmiana godziny gubi kod; suma z liczbą dziesiętną). Wysokość arkusza na 390 px (zmierzone): 3 nocki – dół 675 px
  (test „jeden ekran” ma limit 700), 5 nocek – 746 px; w „Full screen” pasek przycisków znika, więc na telefonie powinno się
  zmieścić, ale tego nie sprawdzano na prawdziwym telefonie.

- **23.11 – poniedziałkowe sprawdzenie (rutyna):** 8 ostatnich aktualizacji GitHuba zielonych (ale co ok. 8–9 h zamiast
  co 4 h – opóźnienia harmonogramu GitHuba, bez wpływu), 0 błędów agenta, kod agenta bez zmian od 9.11 (testów nie puszczano).
  Portfel £1022.81 (+£22.81), rozliczone 24 (12 trafionych; piłka 17 i +£26.88, NBA 7 i −£4.07), otwarte 13 (6 meczów
  z 21–22.11 rozegranych, czekają na wynik; 7 przyszłych) – **wszystkie Under, 11 z 13 z Premier League**, taktyka „Model +
  rynek”. „Vs zamknięcie” −4.6% (piłka −5.9%) – wciąż gorsze niż zamknięcie; gotowość: nie (dzień 37/90, zakłady 24/200).
  Raport tygodnia 16–22.11 jest (1 rozliczony – NBA, trafiony +£9.13; 3 nowe: 0 Over / 3 Under; krytyk zablokował 2).
  Over/Under piłka: 7 dni oceny 94/85, zakłady 0/6; 30 dni oceny 276/193, zakłady 1/19. Rozliczenia w porządku: brak
  zakładu z pustą oceną po meczu; 2 zakłady NBA bez „vs zamknięcie” (`bez_porownania`, tak ma być); CLV z giełdy Betfair 13,
  ostatni kurs u bukmachera 5, średnia 4. football-data: najnowszy wynik 8.11 we wszystkich ligach (14–15.11 przerwa,
  weekend 21–22.11 jeszcze nie opublikowany); „stale” B1, D1, F1, P1, SP1 to piątkowe mecze 20.11 bez zakładów – normalne.
  Jedyny stary mecz bez wyniku: Estoril – Maritimo (P1, 8.11, bez zakładu; ESPN też go nie rozliczył – pewnie przełożony).
  Zapytania o kursy: 167 (8 dni do końca miesiąca, OK); „Zdrowie”: 5 z 42 przebiegów z problemem `odds` (chwilowe, bez błędów
  w ostatnim). ClubElo nadal nie działa (teraz timeout zamiast 502). Waga modelu: E0 nadal 0.6, pozostałe 10 lig 0.
  Bez zmian w kodzie i zasadach. **Propozycja z 16.11 nadal czeka na Radka i jest pilniejsza:** prawie wszystkie zakłady
  to Under w Premier League z wagi modelu 0.6, a kursy tych zakładów są gorsze niż zamknięcie. Opcje: (a) zostawić – nauka
  zareaguje po 30 rozliczonych zakładach piłkarskich (jest 17, a 13 otwartych dojdzie w ciągu 10 dni); (b) `/diagnoza` –
  sprawdzić na historii, czy waga 0.6 w E0 poprawia wynik; (c) ograniczyć wagę modelu z góry (np. do 0.3).

- **30.11 – poniedziałkowe sprawdzenie (rutyna):** 10 ostatnich aktualizacji GitHuba zielonych (nadal tylko ok. 2 na dobę
  zamiast 6 – opóźnienia harmonogramu GitHuba, bez wpływu), 0 błędów agenta, kod bez zmian od 23.11 (testów nie puszczano).
  Portfel £1016.34 (+£16.34; od 25.11 bez zmian, bo nic się nie rozliczyło), rozliczone 31 (48% trafionych; piłka 24
  i +£20.41, NBA 7 i −£4.07), otwarte 14 – **wszystkie Under, 10 z Premier League**; 6 z nich rozegranych 28–29.11, czekają
  na wynik. „Vs zamknięcie” −3.8% (piłka −4.6%); gotowość: nie (dzień 43/90, zakłady 31/200). Raport tygodnia 23–29.11
  jeszcze nie powstał – pisze go pierwsza aktualizacja w poniedziałek (ostatnia była w niedzielę 22:43 UTC), ostatni jest
  16–22.11. Over/Under piłka: 7 dni oceny 73/122 (pierwszy raz więcej Underów), zakłady 0/12; 30 dni oceny 224/205,
  zakłady 1/25. Rozliczenia w porządku: nic nie czeka dłużej niż 2 dni, każdy rozliczony zakład ma ocenę po meczu,
  2 zakłady NBA bez „vs zamknięcie” (`bez_porownania`, tak ma być); CLV z giełdy Betfair 20, ostatni kurs 5, średnia 4.
  football-data: najnowsze wyniki 22–24.11 (weekend 28–29.11 jeszcze nie opublikowany – normalne w poniedziałek rano);
  P1 ostatni 8.11, jedyny stary mecz bez wyniku nadal Estoril – Maritimo (8.11, bez zakładu, pewnie przełożony).
  ESPN w tym tygodniu niczego nie rozliczył (nie było potrzeby). Zapytania o kursy: 35 na ostatni dzień miesiąca (od 1.12
  nowe 500); „Zdrowie”: 8 z 42 przebiegów z problemem `odds` (28 i 29.11, chwilowe; ostatni bez błędu). ClubElo nadal
  nie działa (timeout). Bez zmian w kodzie i zasadach. **Propozycja z 16.11 nadal czeka na Radka** (waga modelu 0.6 w E0
  → prawie same Undery w Premier League, kursy gorsze niż zamknięcie): (a) zostawić – nauka zareaguje po 30 rozliczonych
  zakładach piłkarskich (jest 24, 6 rozegranych czeka na wynik, więc pewnie w tym tygodniu); (b) `/diagnoza` na historii
  dla wagi 0.6 w E0; (c) ograniczyć wagę modelu z góry (np. do 0.3).

- **7.12 – poniedziałkowe sprawdzenie (rutyna):** 12 ostatnich aktualizacji GitHuba zielonych (nadal ok. 2–3 na dobę,
  jedna przerwa ok. 27 h 2–4.12 – opóźnienia harmonogramu GitHuba), 0 błędów agenta, kod agenta bez zmian (doszły tylko
  Godziny v14; testów agenta nie puszczano). Portfel £1021.11 (+£21.11), rozliczone 45 (49% trafionych; piłka 36 i +£6.82,
  NBA 9 i +£14.29), otwarte 8 – wszystkie Under (7 rozegranych 4–6.12, czekają na wynik; Cagliari – Venezia 12.12).
  „Vs zamknięcie” −4.4% (piłka −5.0%, NBA 0.0%); gotowość: nie (dzień 52/90, zakłady 45/200). Raport tygodnia 30.11–6.12
  jeszcze nie powstał (pisze go pierwsza poniedziałkowa aktualizacja), ostatni 23–29.11 (7 rozliczonych, −£6.47, 0 Over /
  12 Under). Over/Under piłka: 7 dni oceny 74/116, zakłady 0/7; 30 dni oceny 202/214, zakłady 0/21. Rozliczenia w porządku:
  brak zakładu bez oceny po meczu, 4 zakłady NBA bez „vs zamknięcie” (`bez_porownania`, postawione 1–2 h przed meczem – tak
  ma być); CLV z giełdy Betfair 32, ostatni kurs 5, średnia 4; ESPN rozliczył 1 ocenę w B1 (bez zakładu). football-data
  spóźnia się: E0 do 3.12, reszta 29.11–2.12 (8 lig `stale`). Zapytania o kursy: 426 (nowy miesiąc, OK); „Zdrowie”: 11 z 42
  przebiegów z chwilowym problemem `odds`, ostatni bez błędu. ClubElo nadal nie działa (timeout). Piłka ma już 36
  rozliczonych zakładów (nauka aktywna), ale żaden krok nauki jeszcze nic nie zmienił. Bez zmian w kodzie i zasadach.
  **Ważne – propozycja z 16.11 załatwiła się sama:** waga modelu w Premier League (`w_ou`) spadła 1.12 z 0.7 do 0
  (automatyczny dobór wagi na historii), teraz 0 we wszystkich 11 ligach. Od 30.11 agent nie postawił żadnego nowego zakładu
  piłkarskiego (otwarte Undery są sprzed zmiany). Do obserwacji: czy przy samym rynku agent znajdzie zakłady (gra, gdy
  bukmacher płaci 3%+ ponad uczciwą cenę) i czy pojawią się Overy.

- **14.12 – poniedziałkowe sprawdzenie (rutyna):** 14 ostatnich aktualizacji GitHuba zielonych (nadal ok. 2 na dobę zamiast
  6 – opóźnienia harmonogramu GitHuba), 0 błędów agenta, kod agenta bez zmian (doszły tylko Godziny v15–v17; testów agenta
  nie puszczano, „Linia Goli – testy” ostatni raz 21.10 – zielone). Portfel £1019.19 (+£19.19), rozliczone 54 (48% trafionych;
  piłka 43 i +£6.01, NBA 11 i +£13.18), otwarty 1: Cagliari – Venezia Under (12.12, rozegrany, czeka na wynik).
  „Vs zamknięcie” −3.7% (piłka −4.2%, NBA 0.0%); gotowość: nie (dzień 58/90, zakłady 54/200). Raport tygodnia 7–13.12 jest
  (9 rozliczonych, 4 trafione, −£1.92; 2 nowe – oba NBA Under; krytyk zablokował 1). Over/Under piłka: 7 dni oceny 76/76,
  zakłady 0/0; 30 dni oceny 201/224, zakłady 0/20; NBA 30 dni zakłady 1/4. Rozliczenia w porządku: brak zakładu bez oceny
  po meczu, 6 zakładów NBA bez „vs zamknięcie” (`bez_porownania`, tak ma być), CLV: giełda Betfair 39, ostatni kurs 5,
  średnia 4; ESPN w tym tygodniu nic nie rozliczył, poprawek brak. football-data: najnowsze wyniki 6–7.12 (weekend 12–13.12
  jeszcze nie opublikowany – normalne w poniedziałek rano), B1 do 29.11; 9 lig `stale` po 1 czekającym meczu. Zapytania o kursy:
  306 (OK); „Zdrowie”: 12 z 42 przebiegów z problemem `odds` (HTTP 429 m.in. P1 – chwilowe, kursy są we wszystkich 11 ligach).
  ClubElo nadal nie działa (timeout). Waga modelu (`w_ou`) 0 we wszystkich 11 ligach. **Do obserwacji:** od 30.11 agent
  nie postawił żadnego nowego zakładu piłkarskiego (142 oceny najbliższych meczów, 0 zakładów) – przy samym rynku bukmacherzy
  agenta rzadko płacą 3%+ ponad uczciwą cenę (marża ok. 7%). Nauka piłki jest aktywna (43 rozliczone), ale zasad jeszcze nie
  zmieniła. Taktyki na sucho: „Model + rynek” 21 typów +33.8%, „Duża przewaga” 11 typów +32.2% (za mało typów, by coś znaczyło).
  Bez zmian w kodzie i zasadach. **Możliwa propozycja dla Radka, jeśli przestój potrwa (nic nie zmienione):** (a) zostawić –
  brak zakładów bez przewagi to poprawne zachowanie; (b) sprawdzić `/diagnoza`, czy w innych rynkach/ligach jest więcej
  okazji; (c) obniżyć próg przewagi z ręki (odradzane – progi zmienia nauka agenta).

- **21.12 – poniedziałkowe sprawdzenie (rutyna):** 16 ostatnich aktualizacji GitHuba zielonych (nadal ok. 2–3 na dobę zamiast
  6 – opóźnienia harmonogramu GitHuba), 0 błędów agenta, kod agenta bez zmian od 14.12 (testów nie puszczano; „Linia Goli –
  testy” ostatni raz 21.10 – zielone). Portfel £1038.00 (+£38.00), rozliczone 58 (50% trafionych; piłka 44 i +£16.17, NBA 14
  i +£21.83), otwartych 0. „Vs zamknięcie” −3.5% (piłka −3.8%, NBA 0.0%); gotowość: nie (dzień 65/90, zakłady 58/200).
  Raport tygodnia 14–20.12 jest (3 rozliczone, 2 trafione, +£9.55, vs zamknięcie +10.7%; 3 nowe – wszystkie NBA Under; krytyk
  zablokował 1). Over/Under piłka: 7 dni oceny 67/41, zakłady 0/0; 30 dni oceny 221/232, zakłady 0/20; NBA 30 dni zakłady 1/6.
  Rozliczenia w porządku: każdy rozliczony zakład ma ocenę po meczu, 9 zakładów NBA bez „vs zamknięcie” (`bez_porownania`, tak
  ma być), CLV: giełda Betfair 40, ostatni kurs 5, średnia 4; brak zakładów z ESPN i poprawek. football-data: najnowsze wyniki
  13–16.12 (weekend 19–20.12 jeszcze nie opublikowany); `stale` B1, D1, G1, I1, N1, T1 – czekają tylko oceny, nie zakłady
  (B1 1 ocena z ESPN). Zapytania o kursy: 195 (10 dni do końca miesiąca, OK); „Zdrowie”: 9 z 42 przebiegów z chwilowym problemem
  `odds`, ostatni bez błędu. ClubElo nadal nie działa (timeout). Waga modelu (`w_ou`) 0 we wszystkich 11 ligach agenta.
  **Do uwagi:** ostatni zakład piłkarski 30.11 – już 3 tygodnie bez zakładów w piłce (105 ocen najbliższych meczów, 0 zakładów);
  całe obstawianie to teraz NBA. Nauka piłki nadal nic nie zmieniła (dziennik zmian: tylko start). Bez zmian w kodzie i zasadach.
  **Propozycja dla Radka (do decyzji, nic nie zmienione):** (a) zostawić – brak zakładów bez przewagi to poprawne zachowanie
  (marża bukmacherów ok. 7%, próg 3%); (b) `/diagnoza` – sprawdzić, czy przy samym rynku w innych ligach albo u innych
  bukmacherów z over/under 2.5 jest więcej okazji; (c) obniżyć próg przewagi z ręki (odradzane – progi zmienia nauka agenta).

**Do sprawdzenia w najbliższych dniach:**

0. **Nowe skille:** w poniedziałek 26.10 „Raport tygodnia” za 19–25.10 (karta na stronie Agent, `agent.json` → `weekly`);
   czy Radek utworzył rutynę w Routines (tekst w `.claude/rutyna-poniedzialkowa.md`); „Zdrowie agenta” (Nauka) – paski powinny być zielone, złote = źródło nie odpowiedziało.
   Przebieg „Linia Goli – testy” przy każdej zmianie kodu powinien być zielony.
0. **Over/Under:** czy w liczniku pojawiają się zakłady na Over, gdy kursy mają przewagę (licznik w `stan.py`).
1. **Nowa uczciwa cena.** Po pierwszej aktualizacji z nowym kodem: w `gole/liga/<kod>.json` pole `fair.ou_src` powinno
   mieć „Pinnacle” (albo „giełda”) zamiast „UK”; w `status.sources.odds` brak błędów; zapytań ubywa jak dotąd (2 na ligę).
   Pinnacle w The Odds API podaje zwykle linię 2.75 – silnik przelicza ją na 2.5 (`engine.over25_from_line`).
2. **Mniej zakładów.** Waga modelu w większości lig spadnie do 0 (`data.json` → `leagues[].params.w_ou`), więc „Model + rynek”
   gra tylko, gdy bukmacher agenta płaci 3%+ ponad Pinnacle. Kilka zakładów tygodniowo albo mniej jest w porządku.
   Patrz, czy „vs zamknięcie” nowych zakładów jest bliżej zera albo na plusie.
3. **ESPN jako zapas:** mecz bez wyniku w football-data 72 h po pierwszym gwizdku rozlicza się z ESPN (`res_src: "ESPN"`);
   gdy football-data go opublikuje, dopisuje się CLV, a przy innym wyniku zakład jest poprawiany (`note` „Poprawka”).
   Dopasowanie nazw drużyn ESPN ↔ football-data (`engine.team_sim`, próg 1.3) sprawdzone tylko na Anglii i Grecji.
4. **Krytyk:** zmiana źródła uczciwej ceny (UK → Pinnacle) nie liczy się jako ruch rynku (`pk_src`); sprawdź, czy
   `rynek_przeciw` nie blokuje nagle wielu meczów.
5. **NBA:** 21.10 rozegrane 3 mecze; kod bez błędów. Agent zacznie obstawiać, gdy każda drużyna rozegra 5 meczów.
   Strojenie modelu NBA (np. Pinnacle jako uczciwa linia) – później.
6. **Limit kursów:** 21.10 zostało 318 zapytań do końca miesiąca (ok. 26 dziennie).
7. **Pierwsza nauka:** po 30 rozliczonych zakładach w danym sporcie agent zacznie sam zmieniać zasady.
8. **find-skills (4.11):** gdy Radek odblokuje skills.sh – w nowej sesji w chmurze `npx skills find playwright` powinno
   pokazać listę skilli (wcześniej błąd sieci). Przebieg „Skille Claude – test” przy zmianach w `.claude/skills` – zielony.

## Szybki start w nowej rozmowie

- `git pull` – bot dopisuje dane co 4 godziny.
- `python3 gole/stan.py` – portfel, zakłady, taktyki, nauka, krytyk, kalibracja, źródła danych, błędy (skrypt tylko czyta).
- `gh run list -R rzarzycki98-hash/Radek -L 5` – czy automatyczne aktualizacje przechodzą.
- Strona agenta: https://rzarzycki98-hash.github.io/Radek/gole/ (Listy: https://rzarzycki98-hash.github.io/Radek/).

## Co jest w repozytorium

- **Główny folder: „Listy”** – prosta aplikacja PWA (Zadania, Zakupy): `index.html`, `app.js`, `style.css`, `sw.js`,
  `manifest.webmanifest`, `icons/`. Dawno bez zmian.
- **`godziny/`: Godziny pracy** (23.10.2026) – osobna aplikacja PWA (`index.html` z CSS i JS w środku, `sw.js`,
  `manifest.webmanifest`, `icons/`): Radek wpisuje każdy dzień „od – do”, strona odejmuje przerwę (domyślnie 45 min,
  do zmiany w Ustawieniach; każdy dzień pamięta przerwę z chwili wpisu) i liczy sumę tygodnia (pon–nd), listę tygodni
  i sumę miesiąca. Koniec przed początkiem = zmiana przez północ. Dane tylko w telefonie (localStorage `godziny-v1`),
  kopia do pliku JSON; „Wyślij podsumowanie tygodnia” udostępnia albo kopiuje tekst. Od 9.11 też kwota na rękę
  (stawka i holiday pay wpisane w Ustawieniach, podatek i NI jak na pasku; test `godziny/testy/test_zarobek.py`). Adres:
  https://rzarzycki98-hash.github.io/Radek/godziny/ (działa po wejściu zmian do `main`).
- **`gole/`: Linia Goli + agent.**

| Plik | Co robi |
| --- | --- |
| `gole/engine.py` | silnik: dane z football-data.co.uk (38 lig, 6 sezonów), kursy z The Odds API, model Poissona z poprawką Dixona-Colesa (gole + strzały celne), test walk-forward każdej ligi, statystyki meczów, kontuzje z FPL (Premier League), dziennik typów, prognozy; na końcu wywołuje agenta |
| `gole/agent.py` | agent: portfel, ocena każdego meczu, taktyki na sucho, krytyk, stawianie zakładów, rozliczanie, analiza po meczu, nauka (zmiany zasad), kalibracja, wnioski, podsumowanie dla strony |
| `gole/nba.py` | NBA: wyniki, terminarz, najlepsi strzelcy i raport kontuzji z ESPN, model sumy punktów, kursy |
| `gole/zrodla.py` | siła drużyn z ClubElo, dopasowanie nazw drużyn, zastępcze Elo z wyników ligi |
| `gole/stan.py` | stan agenta w kilku linijkach (tylko czyta `agent.json`) |
| `gole/HISTORIA.md` | historia rozmów z Radkiem i jego decyzji (14–18.10.2026), pomysły i co się z nimi stało |
| `gole/testy/` | testy skilli agenta i strony (na kopiach, nigdy na prawdziwym stanie), test modelu na historii, diagnoza źródeł |
| `gole/index.html` | cała strona (HTML + CSS + JS w jednym pliku) |
| `gole/agent.json` | stan agenta: portfel, zakłady, zasady, dziennik zmian, podsumowanie, oceny meczów na 7 dni, status źródeł |
| `gole/agent_analizy.json` | ocena każdego meczu i jej wynik po meczu – dane do nauki (400 dni) |
| `gole/data.json`, `gole/liga/*.json` | ligi, mecze, ceny, statystyki, drużyny (dla strony) |
| `gole/journal.json`, `gole/predictions.json`, `gole/archiwum/` | stary dziennik typów i prognozy (silnik nadal liczy na nich oceny lig) |
| `gole/odds_cache.json`, `gole/names.json` | pamięć kursów (oszczędza limit) i nazwy drużyn u bukmacherów |
| `.github/workflows/linia-goli.yml` | automatyczna aktualizacja |
| `.github/workflows/linia-goli-testy.yml` | testy przy każdej zmianie kodu (test_skills.py + strona 390 px w Chromium) |
| `.github/workflows/linia-goli-diagnoza.yml` | diagnoza tylko do odczytu: model na historii i źródła danych |
| `.github/workflows/claude-skille.yml` | test skilli Claude (`.claude/testy/test_skille.py`) przy każdej zmianie w `.claude/skills` |
| `.claude/skills/`, `.claude/hooks/straznik.py`, `.claude/settings.json`, `.claude/testy/` | komendy-skille, bezpieczniki i test skilli dla Claude (patrz „Skille i bezpieczniki Claude”) |

## Jak to działa automatycznie

- Workflow `.github/workflows/linia-goli.yml`: co 4 godziny (cron `17 */4 * * *`, czas UTC), ręcznie (Actions → Run workflow)
  i po pushu zmian w `gole/engine.py`, `agent.py`, `nba.py`, `zrodla.py` lub w samym workflow. Python 3.12 + numpy,
  sekret `ODDS_API_KEY`, pamięć pobranych plików w `gole/.cache` (actions/cache).
- `engine.run()`: wyniki 38 lig → start agenta (`AG.Agent`) i NBA (`NBA.prepare`: ESPN + kursy) → kursy piłkarskie
  (`OddsAPI.refresh`, z rezerwą na NBA) → dla każdej ligi: test, ceny meczów, dziennik typów i `ag.football(...)`
  dla 11 lig agenta → `ag.nba(...)` → `ag.finish(...)` (stawia zakłady, uczy się, zapisuje oba pliki agenta).
- Bot commituje dane („Linia Goli: aktualizacja danych …”), GitHub Pages publikuje stronę.
- „Linia Goli – testy” (`linia-goli-testy.yml`): przy pushu kodu (`gole/*.py`, `gole/index.html`, `gole/testy/`) na `main`
  i `claude/**` oraz przy PR – `test_skills.py` i `test_page.py` (Chromium, 390 px); zrzuty strony w artefaktach przebiegu.
- „Skille Claude – test” (`claude-skille.yml`, od 4.11): przy zmianach w `.claude/skills/`, `.claude/testy/` albo w samym
  workflow (push na `main` i `claude/**`, PR) – `python3 .claude/testy/test_skille.py`; kilkanaście sekund, bez danych agenta.
- Agent nie może zatrzymać aplikacji: jego wywołania są w try/except, błędy trafiają do `agent.json` → `status.errors`.
- Zadania zaplanowane w Claude: brak aktywnych – „Linia Goli: poniedziałkowe sprawdzenie” czeka, aż Radek utworzy ją
  w zakładce Routines (patrz „Skille i bezpieczniki Claude”). Wcześniej: brak aktywnych (dokończenie „Sprawdzenia rozliczeń Linii Goli” odbyło się 20.10 ok. 10:30 czasu UK,
  w rozmowie sprzed projektu; potem nic) i wyłączone „Linia Goli: odświeżanie na żądanie” (stara wersja strony). Nowe sprawdzenia ustawiaj w projekcie
  (rutyny w zakładce Routines).

## Agent – decyzje Radka (17.10.2026)

| Co | Ustalenie |
| --- | --- |
| Portfel | £1000 wirtualne, wspólny dla piłki i NBA |
| Stawka | 1% aktualnego portfela; najwyżej 30% portfela w otwartych zakładach |
| Piłka | gole over/under 2.5 w 11 ligach: E0, SP1, I1, D1, F1 (Top 5), N1, P1, B1, T1, SC0, G1 |
| Bukmacherzy – piłka | William Hill, Grosvenor, Casumo, LeoVegas: w darmowych danych tylko oni mają over/under 2.5 (Ladbrokes i BetVictor mają tam tylko 1X2) |
| Uczciwa cena – piłka (21.10) | Pinnacle i giełdy (Betfair, Matchbook) z The Odds API, za tę samą liczbę zapytań; agent dalej gra tylko u 4 bukmacherów wyżej |
| NBA | suma punktów over/under; Ladbrokes i BetVictor, a gdy nie mają linii – inny bukmacher z UK (bez giełd) |
| Które mecze | ocenia każdy mecz swoich lig; stawia tylko wtedy, gdy kurs daje przewagę wymaganą przez aktywną taktykę |
| Kursy | nie starsze niż 12 h; piłka 1.50–3.20, NBA 1.60–2.40 |
| Nauka | sam zmienia zasady po 30 rozliczonych zakładach (osobno piłka i NBA), najwyżej raz na 7 dni, każda zmiana z powodem w dzienniku |
| Taktyki | wszystkie typują na sucho; pieniądze idą na aktywną; przejście na inną po 50+ (piłka) / 80+ (NBA) typach, przy zysku, kursie lepszym niż zamknięcie i wyniku o 3+ pkt proc. lepszym od aktywnej |
| Gotowość na prawdziwe pieniądze | tylko informacja: 90+ dni, 200+ zakładów, portfel na plusie, kursy lepsze niż zamknięcie |
| Skille (18.10.2026) | krytyk przed każdym zakładem, analiza po meczu, kalibracja, wnioski – „wszystkie przydatne”, budowane od razu |
| Dane | tylko darmowe; bez płatnej AI do czytania newsów i składów |
| Raport | tylko na stronie (bez powiadomień na telefon) |
| Strona | zbudowana wokół agenta: Agent (start: portfel i dzisiejsze zakłady), Mecze, Nauka, Wyniki, Ligi; zostały tabela drużyn (w Ligach) i analiza meczu; usunięte „Moje zakłady” i stary dziennik „Typy” |

### Taktyki (klucz, nazwa, wymagana przewaga na start)

Piłka: `blend` Model + rynek 3% (aktywna na start) · `market` Kurs ponad rynek 2% · `stats` Statystyki potwierdzają 2% ·
`model` Sam model 5% · `big` Duża przewaga 6% · `elo` Siła drużyn 1% (różnica Elo 150+ → Over, do 40 → Under) ·
`inj` Kontuzje 2% (Premier League, dane FPL) · `move` Za ruchem rynku 0% (rynek przesunął się o 3+ pkt proc.) ·
`xg` Model: 2.6+ goli → Over (pomysł Radka 21.10; Over zawsze, gdy model spodziewa się 2.6+ gola, bez wymogu przewagi;
na historii −3.7% na stawkę, CLV −4.7%, więc tylko na sucho, dopóki sama się nie sprawdzi – `XG_OVER` w `agent.py`).

NBA: `blend` Model + rynek 3% (aktywna na start) · `model` Sam model 5% · `big` Duża przewaga 6% · `b2b` Zmęczenie 1%
(Under, gdy drużyna grała dzień wcześniej) · `inj` Kontuzje gwiazd 2% (ok. −3 pkt za brakującą gwiazdę) · `move` Za ruchem
linii 0% (linia przesunęła się o 1.5+ pkt).

Przewaga = szansa × kurs − 1. „Vs zamknięcie” (CLV) = nasz kurs × uczciwa szansa tuż przed meczem − 1 (Pinnacle bez marży,
a od 2025/26, gdy football-data go nie ma, giełda Betfair bez marży; ostatecznie średnia rynku). Uczciwa cena przed meczem
(od niej przewaga): Pinnacle z The Odds API → giełdy → football-data → mediana bukmacherów z UK (decyzja 21.10.2026).

### Kroki nauki (`Agent.adapt`, w tej kolejności, najwyżej jedna zmiana naraz)

zmiana taktyki → krytyk (wyłączenie albo włączenie blokady, patrz „Skille agenta”) →
wyłączenie ligi (15+ zakładów, wynik poniżej −10%, CLV poniżej 0) → włączenie ligi (20+ typów na sucho
od wyłączenia, zysk) → wyłączenie strony Over/Under (20+ zakładów, wynik poniżej −15%) → wyższa przewaga (ostatnie 50 zakładów
na minusie: +1 pkt proc., max 10%) → niższa przewaga (50+ zakładów na plusie, a pominięte tuż pod progiem też by zarobiły:
−0.5 pkt proc., min 1%) → niższy najwyższy kurs → filtr statystyk włącz/wyłącz → NBA: waga własnego modelu (100+ meczów).

### Skille agenta (18.10.2026)

Wszystkie w `gole/agent.py`, widoczne na stronie (Nauka → Skille agenta) i w `stan.py`:

- **Krytyk** (multi-agent): drugi, niezależny przegląd każdego zakładu przed postawieniem (`Agent.warnings`/`review`).
  5 ostrzeżeń, każde blokuje zakład: `rozjazd` (model i rynek różnią się o 12+ pkt proc., NBA 20+), `rynek_przeciw`
  (kursy ruszyły w drugą stronę o 3+ pkt proc., NBA linia o 1.5+ pkt), `kontuzje_przeciw`, `poczatek_sezonu` (drużyna < 4 mecze),
  `slaba_liga` (na 60+ rozliczonych ocenach ligi agent gorszy od rynku). Zablokowane mecze mają `veto` w ocenie i są śledzone
  na sucho (`cf`). Krok nauki `step_critic` (zaraz po zmianie taktyki): 20+ zablokowanych z zyskiem i CLV > 0 → blokada
  wyłączona (`rules.<sport>.critic_off`); zakłady postawione mimo wyłączonego ostrzeżenia (`bet.flags`) przegrywają
  (15+, wynik < −10%, CLV < 0) → blokada wraca.
- **Analiza po meczu** (memory): każdy rozliczony zakład dostaje `pm_cat` (zasluzona, szczescie, pech, zla_cena,
  bez_porownania – z wyniku i CLV) i `lesson` (z xG albo prognozą sumy NBA). `summary.luck`: zysk vs „uczciwy” wynik
  według kursów zamknięcia (szczęście czy umiejętność).
- **Kalibracja** (evaluation): `summary.calib` – na wszystkich rozliczonych ocenach: błąd (log loss) agenta, rynku i modelu,
  przedziały „agent daje X% → weszło Y%”, skrzywienie, osobno każda liga (z tego korzysta krytyk).
- **Wnioski** (memory): `summary.insights` – do 8 prostych zdań (najlepsza/najsłabsza liga, strona, kurs, bukmacher od 10+
  zakładów, kalibracja od 50+ meczów, szczęście od 20+ zakładów, blokady krytyka od 15+).
- **Zdrowie agenta** (monitoring, 21.10): `agent.json` → `runs` – każda aktualizacja (ok. 3 tygodnie): źródła `ok` (fd, odds,
  elo, fpl, espn), liczba błędów, zapytania o kursy, oceny, nowe zakłady, portfel. Strona: Nauka → „Zdrowie agenta” (paski,
  tabela dni, wykres „vs zamknięcie” narastająco). ClubElo nie liczy się do koloru (agent ma zastępcze Elo).
- **Raport tygodnia** (podsumowanie, 21.10): `agent.json` → `weekly` (12 ostatnich) – pisany raz, w pierwszej aktualizacji
  nowego tygodnia, o tygodniu pon–nd: portfel, rozliczone, vs zamknięcie, Over/Under, najlepszy/najsłabszy, krytyk, zmiany.
  Strona: Agent → „Raport tygodnia”; `stan.py` na końcu.
- **Over czy Under?** (licznik, 21.10): `summary.sides` – oceny i zakłady Over/Under z 7 i 30 dni (Nauka, `stan.py`).

## Skille i bezpieczniki Claude (21.10.2026)

Dla Claude pracującego nad tym repozytorium (każdy wątek projektu je ma):

- **Komendy-skille** (`.claude/skills/`): `/stan-agenta` (stan + przebiegi GitHuba, tylko czyta), `/sprawdz-rozliczenia`,
  `/diagnoza` (model na historii i źródła przez „Linia Goli – diagnoza”), `/przekazanie` (na koniec rozmowy: „Na czym
  skończyliśmy”, HISTORIA.md, bezpieczny push).
- **Bezpiecznik** (`.claude/hooks/straznik.py`, hook PreToolUse w `.claude/settings.json`): blokuje `engine.py` bez `--out`
  albo z `--out gole`, ręczne zmiany `gole/agent.json` / `gole/agent_analizy.json` (Edit/Write, `>`, `sed -i`, `rm`, `mv`,
  `cp` na nie) i force push. Czytanie i kopiowanie tych plików do folderu tymczasowego działa. Uwaga: blokuje też polecenia,
  które tylko zawierają taki tekst (np. test z napisem force push) – takie rzeczy rób przez plik ze skryptem.
- **Testy automatyczne**: „Linia Goli – testy” i (od 4.11) „Skille Claude – test” na GitHubie (wyżej, „Jak to działa
  automatycznie”). Nowy skill w `.claude/skills` → najpierw `python3 .claude/testy/test_skille.py`.
- **Wtyczki Claude Code (23.10.2026, Radek wysłał screen z filmu i napisał „zainstaluj te wtyczki”)** – włączone
  w `.claude/settings.json` (`enabledPlugins` + `extraKnownMarketplaces`), więc każdy wątek projektu ładuje je sam:
  `claude-code-setup` (podpowiada automatyzacje dla repo), `document-skills` (Word, Excel, PowerPoint, PDF) i `skill-creator`
  (tworzenie własnych skilli) – to „Agent Skills” z filmu, `frontend-design` (wygląd stron), `security-guidance` (po każdej
  zmianie kodu Claude sam sprawdza bezpieczeństwo; przegląd zużywa trochę limitu użycia Claude). Pakiet `example-skills`
  pominięty – dubluje frontend-design i skill-creator.
  Tego samego wieczoru Radek: „zainstaluj wszystkie możliwe wtyczki” → wybrał (z opcji) wszystkie darmowe wtyczki Anthropic,
  które działają bez kont: `claude-md-management`, `code-simplifier`, `feature-dev`, `hookify`, `commit-commands`,
  `claude-security`, `playground`, `project-artifact`, `session-report`, `pyright-lsp` oraz styl **tłumaczący**
  (`explanatory-output-style` – Claude wyjaśnia swoje wybory; odpowiadaj dalej po polsku). Razem 16 wtyczek, ok. 3.5 tys.
  tokenów na sesję. Pominięte: ok. 270 łączników do firm (konta, często płatne; w chmurze Claude Code wtyczki-łączniki
  MCP i tak są wyłączone), `learning-output-style` (Radek wybrał tłumaczący), języki programowania spoza repo, matematyka,
  `ralph-loop` (zjada limit), `code-review`/`pr-review-toolkit` (tylko do pull requestów), `agent-sdk-dev` (płatne API).
  Uwaga: `/commit-commands:commit-push-pr` nie robi rebase – przed pushem i tak `git fetch origin main && git rebase origin/main`.
- **Wtyczki od niezależnych autorów (24.10.2026, Radek wysłał 4 grafiki z TikToka)** – Radek wybrał (z opcji) trzy,
  każda z własnym marketplace w `.claude/settings.json`: `superpowers` (obra/superpowers-marketplace: planowanie, testy,
  debugowanie, samosprawdzanie; skrypt startowy tylko wczytuje jej opis), `impeccable` (pbakaus/impeccable: dopracowanie
  wyglądu stron, komendy `/impeccable polish|audit|critique`; przy pierwszym starcie pobiera swój program z jej wydań na
  GitHubie, sprawdza sumę kontrolną, potem po każdej zmianie pliku ocenia wygląd, ok. 0.1 s) i `ponytail`
  (DietrichGebert/ponytail: jak najmniej kodu, wymaga Node.js; wyłączenie w rozmowie: „stop ponytail”, poziomy
  `/ponytail lite|full|ultra`; webhook pusty, więc nic nie wysyła). Sprawdzone w chmurze: instalacja ręczna i skrypty
  startowe bez błędów, nic nie zapisują w repozytorium – ale same z ustawień projektu się nie wczytują (patrz niżej, 25.10). Odradzone i pominięte: OmniRoute (kod szedłby do obcych firm AI, wymaga
  kluczy, w chmurze nie działa), Caveman (urywane odpowiedzi, realna oszczędność 1–3%), Onyx, Scrapling, REA, Humanizer,
  Last 30 Days, Graphify, Archify, Understand Anything, Awesome Claude Skills (niepotrzebne w małym repo albo nie do tego).
  Uwaga: to kod obcych autorów, aktualizowany przez nich – gdy któraś zacznie przeszkadzać, usuń ją z `enabledPlugins`.
- **„32 things to install in Claude” (25.10.2026, grafika z TikToka)** – Radek: „wszystko z grafiki” (świadomie, mimo kosztu
  ok. 57 tys. tokenów więcej na start każdej rozmowy). Włączone w `.claude/settings.json`: `wshobson/agents` (marketplace
  `claude-code-workflows`, 92 wtyczki), `alirezarezvani/claude-skills` (`claude-code-skills`, 103), `marketingskills`,
  `claude-seo`, `repomix` (3, w tym serwer MCP przez npx) i `andrej-karpathy-skills`. **gstack** (garrytan/gstack, 60+ skilli
  jak `/review`, `/qa`, `/ship`, `/investigate`) to nie wtyczka: `.claude/hooks/gstack.sh` (SessionStart) w chmurze klonuje go
  w tle do `~/.claude/skills/gstack` i uruchamia `./setup` (ok. 40 s, 1.8 GB; skille pojawiają się same, przeglądarka gstack
  w chmurze się nie instaluje). **find-skills** (Vercel, MIT) skopiowany do `.claude/skills/find-skills`; 4.11 dopisana na końcu poprawka
  na chmurę (instaluje do repo, nie `-g`; bez skills.sh szuka przez WebSearch i GitHub) – sam `npx skills find` zadziała
  dopiero po odblokowaniu `skills.sh` i `www.skills.sh` w ustawieniach środowiska (czeka na Radka). Pominięte z paczek: `protect-mcp` i `review-agent-governance` (po każdym
  narzędziu `npx protect-mcp sign` zapisywał `receipts/` i klucz w repozytorium), `caveman` (odrzucony 24.10), `seo-cockpit`
  (płatne API SEO i konto Google). Z grafiki już były: superpowers, frontend-design, skill-creator, anthropic skills, GitHub
  (wbudowany), Playwright (testy strony), humanizer (odrzucony 24.10). Niemożliwe/bez sensu: granola, slack, notion, kondo,
  zapier, higgsfield, perplexity, firecrawl, codex, hyperframes, claude-for-legal, financial-services (konta, często płatne –
  łączniki dodaje się w claude.ai → Ustawienia → Łączniki), context7 (proxy chmury blokuje mcp.context7.com), claude-mem
  i oh-my-claudecode (Radek nie wybrał), vibe-kanban (aplikacja na komputer). Wtyczki `agent-memory` i `handoff` zapisują
  `.memory/` i `.handoff/` w repozytorium – są w `.gitignore` (repo publiczne). Gdy rozmowy będą za wolne albo limit będzie
  się kończył: usuń z `enabledPlugins` wpisy `@claude-code-skills` (najwięcej opisów) i `@claude-code-workflows`.
- **Wtyczki spoza Anthropic w chmurze (25.10.2026):** sesje w chmurze mają `SKIP_PLUGIN_MARKETPLACE=true`, więc katalogi
  z `extraKnownMarketplaces` nie są pobierane i wczytuje się tylko 15 oficjalnych wtyczek (sprawdzone: `~/.claude/plugins/
  installed_plugins.json` puste). Instalacja w trakcie rozmowy nie pomaga (wtyczki czytane raz, przy starcie; same skille
  w `~/.claude/skills` wczytują się na bieżąco – dlatego gstack działa z hooka). Rozwiązanie: `.claude/instaluj-wtyczki.sh`
  (pobiera `settings.json` z `main`, klonuje każdy katalog na przypiętym commicie `ref`, instaluje włączone wtyczki;
  przetestowane: 205/205, ok. 5.5 min, sesja z `SKIP_PLUGIN_MARKETPLACE=true` je wczytuje). Musi go wpisać Radek: menu
  środowiska w pasku tytułu sesji → Edit → Setup script, jedna linia:
  `curl -fsSL https://raw.githubusercontent.com/rzarzycki98-hash/Radek/main/.claude/instaluj-wtyczki.sh | bash`.
  Wersje są przypięte (`ref` w `extraKnownMarketplaces`, `GSTACK_SHA` w `gstack.sh`) – aktualizacja = zmiana commita
  po przejrzeniu zmian.
- **Cotygodniowa rutyna Claude – jeszcze nieaktywna.** Rutyny utworzone narzędziem z rozmowy dostają sesję bez podpiętego
  repozytorium: dwa testy 21.10 sprawdziły stan, ale push dostał 403 (i poszło powiadomienie). Obie usunięte. Rutynę musi
  utworzyć Radek w claude.ai/code → Routines (repozytorium `rzarzycki98-hash/Radek` z prawem zapisu, poniedziałek ok. 7:45
  czasu UK, bez powiadomień); gotowy tekst polecenia: `.claude/rutyna-poniedzialkowa.md`. Zostaje pusta sesja
  „Linia Goli – rutyna poniedziałkowa” (nieużywana, można ją zarchiwizować).

## Źródła danych (wszystkie darmowe)

- **football-data.co.uk** – wyniki, gole, strzały celne, kursy zamknięcia; zakończone sezony pobierane raz. Od połowy
  2025/26 bez Pinnacle – są kursy giełdy Betfair (BFE przed meczem, BFEC na zamknięcie).
- **The Odds API** – 500 zapytań na miesiąc; piłka: 10 wybranych bukmacherów (`engine.FOOT_BOOKMAKERS`: Pinnacle, Betfair,
  Matchbook, 4 bukmacherów agenta, Ladbrokes, BetVictor) – kosztuje tyle co cały region UK, 2 zapytania na ligę (1X2 + gole);
  NBA 1 (region UK); kursy tylko dla lig
  z meczem w ciągu 54 h, odświeżane co 10 h; przydział dzienny = (zostało − 10 − rezerwa NBA) / dni do końca miesiąca.
- **ClubElo** – ranking siły klubów (CSV raz dziennie, po błędzie kolejna próba po 6 h); gdy nie działa → Elo z wyników
  ligi. Od 17.10.2026 API ClubElo odpowiada HTTP 502 (awaria po ich stronie).
- **Fantasy Premier League** – kontuzje i zawieszenia w Premier League.
- **ESPN** – NBA: wyniki i terminarz (dzień po dniu, zakończone dni z pamięci), najlepsi strzelcy, raport kontuzji (co 3 h).
  Piłka (od 21.10.2026): zapasowe wyniki (`zrodla.ESPNScores`) dla meczów, których football-data nie ma 72 h po meczu – tylko
  do rozliczeń, model uczy się wyłącznie na football-data.

## Zasady pracy w tym repozytorium

- **Środowisko chmurowe Claude nie ma dostępu do football-data.co.uk, ESPN ani ClubElo** (proxy je blokuje). Prawdziwe
  dane pobiera tylko GitHub Actions; lokalnie testuj na kopiach i na danych symulowanych.
- **Nigdy nie uruchamiaj `engine.py --out gole` lokalnie i nie wypychaj wyniku** – nadpisałbyś stan agenta.
  Testy zawsze do folderu tymczasowego.
- **Nie edytuj ręcznie `gole/agent.json` ani `gole/agent_analizy.json`** – rozjedzie się portfel. Zmiany formatu tylko
  w kodzie (`Agent.__init__` uzupełnia nowe klucze zasad). Reset agenta (usunięcie obu plików → start od £1000) tylko na
  wyraźną prośbę Radka.
- Gałąź `main`; bot commituje co 4 godziny, więc przed pushem zawsze `git fetch origin main && git rebase origin/main`.
  Nigdy force push.
- Po pushu kodu: poczekaj na przebieg „Linia Goli – aktualizacja danych”, potem `git pull`, `python3 gole/stan.py`
  i sprawdź, czy nie ma błędów.
- Commity i teksty na stronie po polsku, komentarze w kodzie po angielsku; liczby z kropką (2.5, 1.85), kwoty w £.
- Strona: jeden plik, najpierw telefon, jasny i ciemny motyw, bez poziomego przewijania przy szerokości 390 px.
- GitHub Pages przepuszcza pliki .md przez Jekylla: **w plikach .md nie wpisuj dwóch klamer otwierających obok siebie
  ani klamry z procentem** – publikacja strony by się wywaliła.
- Repozytorium jest publiczne – żadnych danych prywatnych ani kluczy (klucz Odds API jest w sekretach repozytorium).

### Jak testowaliśmy

- Cały silnik offline: `python3 gole/engine.py --local DIR --today 2026-10-17 --out /tmp/out --only E0 --fixtures-from-results`
  (w `DIR/data/E0/` pliki `season-2122.csv` … `season-2627.csv` w formacie football-data, mogą być symulowane).
- Agent na prawdziwych meczach: `fixtures` z `gole/liga/<kod>.json` → `Agent(folder_tymczasowy, now).football(kod, nazwa, fixtures, [])`
  → `finish({})`; rozliczenie: drugie wywołanie z listą wyników (pola `d`, `h`, `a`, `hg`, `ag`, `ouc`).
- Skille: `python3 gole/testy/test_skills.py` (prawdziwy `agent.json` i mecze z `gole/liga/*.json`, rozliczenie na wynikach
  symulowanych, nauka krytyka w obie strony) i `gole/testy/test_page.py` (strona; sposób użycia na górze pliku).
- NBA: podmieniony `ESPNSource._get` (symulowany sezon) i prosty obiekt zamiast `OddsAPI` (pola `key`, `c`, metoda `_get`).
- Model na historii: `python3 gole/testy/historia.py` (tylko z internetem, czyli na GitHub Actions – przebieg „Linia Goli –
  diagnoza”; lokalnie `--local DIR` na danych symulowanych). Źródła danych z GitHuba: `gole/testy/diagnoza_zrodel.py`.
- Playwright w chmurze Claude: `pip install playwright==1.56.0` (pasuje do Chromium w `/opt/pw-browsers`).
- Strona: kopia `gole/` w folderze tymczasowym, `python3 -m http.server`, Playwright + Chromium na szerokości 390 px
  (w chmurze Claude: `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`); bez błędów JS i bez poziomego przewijania.

## Do zrobienia przy okazji

- W `gole/index.html` zostały nieużywane stare widoki: `viewMatches`, `viewJournal`, `viewMyBets`, `viewReport`,
  `viewLeagues`, `viewTeams`, `betForm` (i powiązane `matchRow`, `worthRow`, `tipRow`, `saveBet`, `backup`). Można je usunąć;
  `leagueCard()` jest nadal używane w szczegółach ligi. Ręcznie wpisane zakłady Radka zostały w pamięci telefonu
  (localStorage `linia-goli-bets`) – widok można przywrócić, jeśli poprosi.
- Silnik nadal liczy wszystkie 38 lig (testy modelu, dziennik typów), a strona pokazuje tylko 11 lig agenta i NBA.
- Odłożone lub odrzucone: czytanie newsów przez AI (płatne), zakłady na żywo (brak darmowych kursów na żywo),
  rynek 1X2 dla agenta (Radek wybrał gole), powiadomienia na telefon (Radek wybrał tylko stronę), ligi młodzieżowe U19/U20
  (jeszcze nie ma – trzeba znaleźć darmowe źródło ich wyników i kursów).

## Jak pracować z Radkiem

- Pisze po polsku – odpowiadaj po polsku, prosto, bez żargonu; przy instrukcjach krok po kroku daj bezpośredni link do każdego kroku.
- Tylko darmowe narzędzia i dane.
- Gdy nie wiesz dokładnie, o co mu chodzi – pytaj (najlepiej z gotowymi opcjami), aż będzie jasne; po skończeniu zawsze
  sprawdź, że wszystko działa (testy, przebieg na GitHubie, strona na telefonie).
- Chce, żeby to, co buduje, działało jako samodzielne agenty, które uczą się na swoich wynikach – on uczy się razem z nimi.
- Rozmowy o agencie prowadzi w projekcie w Claude Code. Ustalenia z rozmów zapisuj w repozytorium (ten plik albo
  `gole/HISTORIA.md`), żeby kolejne wątki projektu je znały.
- Ma też osobny projekt „Agent Tradingowy” (akcje) – nie jest częścią tego repozytorium.

## Historia

Pełna oś czasu jest w `gole/HISTORIA.md`. W skrócie: 14.10 pierwsza wersja Linii Goli i repozytorium; 15.10 Linia Goli v3
(38 lig, model, test lig, statystyki, kontuzje, kalkulator na żywo); 17.10 agent, NBA i strona wokół agenta; 18.10 skille
agenta i przejście rozmów do projektu w Claude Code.
