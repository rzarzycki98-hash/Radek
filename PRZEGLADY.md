# Przeglądy tygodnia – Claude ocenia własną pracę

Co tydzień (poniedziałkowa rutyna, skill `/przeglad-tygodnia`) Claude patrzy wstecz na pracę z Radkiem w obu repo
(Radek i agent-stl): co zrobił, czy działało, co trzeba było poprawiać, czy decyzje Radka dały efekt. Najnowszy
przegląd na górze. Przebieg „Przegląd tygodnia – pilnowanie” na GitHubie robi się czerwony, gdy najnowszy ma więcej
niż 8 dni, a na starcie każdej rozmowy Claude widzi „Zasady na przyszłość” z ostatniego przeglądu.

## Przegląd 2026-12-07 (tydzień 30.11–6.12) – ocena 3/5

### Co poszło dobrze
- Agent Linii Goli działał sam cały tydzień: 29 przebiegów GitHuba od 30.11, wszystkie zielone, 0 błędów agenta.
- Godziny v14 (5.12, commit d654235): kody night outów zrobione tak, jak prosił Radek; test night outów rozszerzony
  i sprawdzony na zepsutych wersjach; `CLAUDE.md` uzupełniony tego samego dnia.
- Rutyna 7.12 (c4c7a74) zrobiła sprawdzenie i zapisała je w `CLAUDE.md`; liczby zgadzają się ze `stan.py`
  (portfel £1021.11, 45 rozliczonych, „vs zamknięcie” −4.4%).

### Błędy i poprawki
- **Godziny v14 zepsuła inny test i nikt tego nie zauważył:** z Timesheet zniknął element `#ts-dec` („(62.50 h)”),
  a `godziny/testy/test_timesheet.py` dalej na niego czekał (timeout po 30 s). Poprawione w tym przeglądzie: test
  sprawdza teraz, że liczby dziesiętnej NIE ma (na wersji 13 łapie). Przyczyna: przy zmianie uruchomiony był tylko
  test związany ze zmianą, nie wszystkie 4 testy Godzin, a Godziny nie mają przebiegu testów na GitHubie.
- Lista „Do sprawdzenia w najbliższych dniach” w `CLAUDE.md` jest z października (punkty 0–8); część załatwiona
  (raport tygodnia działa, ESPN rozlicza, nauka aktywna od 30+ zakładów), a wciąż wisi – rutyny jej nie czyszczą.
- Sesja w chmurze: `pip install playwright==1.56.0` z `CLAUDE.md` już nie pasuje do przeglądarki
  (`/opt/pw-browsers` ma wersję dla Playwright 1.63.0) – instrukcja nieaktualna.

### Decyzje i ich skutki
- **21.10 – waga modelu tylko przy realnej poprawie (`W_OU_MIN_GAIN`):** nie zadziałała od razu – w Premier League
  `w_ou` urosła do 0.6–0.7 i przez ok. 5 tygodni dawała prawie same Undery; spadła do 0 dopiero 1.12. „Vs zamknięcie”
  piłki: −5.4% (2.11) → −5.0% (7.12), czyli bez wyraźnej poprawy. Za wcześnie na ocenę po 1.12: od tego dnia 0 nowych
  zakładów piłkarskich; wiadomo będzie po ok. 20 nowych zakładach.
- **21.10 – licznik Over/Under zamiast wymuszania:** działa jako informacja; zakłady piłkarskie z 30 dni 0 Over / 21
  Under, oceny 202 / 214 – przewaga Underów brała się z wagi modelu (patrz wyżej).
- **26.11 – zamrożenie Agenta Pomysłów do zakupu drukarki:** wykonane (sobotnia rutyna wyłączona, Szef go nie sprawdza).

### Agent Pomysłów
- Zamrożony od 26.11 – w tym tygodniu 0 commitów i 0 kart (zgodnie z decyzją). Ostatnia praca: 21.11 (karta robocza
  tira z siodłem, krytyk „POPRAW”, Kupi 6).
- Oceny Radka: 14 kart, średnia 2.9/5; tylko 1 karta na 4 (dotykowe Sudoku), żadnej na 5 – zgodnie z decyzją 16.11
  agent ma oddawać 1 kartę „na 5” albo nic.

### Co wisi
- Propozycja z 16.11 (waga modelu w E0) – 3 tygodnie bez odpowiedzi Radka; załatwiła się sama 1.12. Wniosek: propozycje
  zapisane tylko w `CLAUDE.md` nie docierają do Radka.
- Odblokowanie skills.sh (od 4.11, 33 dni), skrypt instalacji wtyczek (od 25.10, 43 dni), klucz Gemini (od 16.11,
  21 dni) – wszystko „czeka na Radka”. Do zapytania jeszcze raz z opcjami: zrobić / porzucić.
- Poniedziałkowa rutyna „Linia goli:Poniedzialkowe sprawdzenie” jest od 7.12 08:23 wyłączona (po przebiegu o 8:03) –
  nie wiadomo, czy celowo; bez niej przegląd nie zrobi się sam.
- Godziny bez testów na GitHubie – propozycja: przebieg „Godziny – testy” przy zmianach w `godziny/` (jak „Linia Goli – testy”).

### Zasady na przyszłość
- Po każdej zmianie w aplikacji uruchom WSZYSTKIE jej testy (Godziny: 4 pliki w `godziny/testy/`), nie tylko test zmienionej funkcji.
- Propozycję do decyzji Radka zadawaj w rozmowie jako pytanie z opcjami; gdy po 14 dniach nie ma odpowiedzi – zapytaj jeszcze raz albo zamknij.
- Przy sprawdzeniu usuwaj z listy „Do sprawdzenia” w `CLAUDE.md` punkty załatwione i nieaktualne.
