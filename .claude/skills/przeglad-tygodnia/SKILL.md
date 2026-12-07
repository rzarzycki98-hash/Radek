---
name: przeglad-tygodnia
description: Cotygodniowy przegląd wsteczny pracy Claude z Radkiem – co Claude zrobił w obu repo (Radek i agent-stl) w ostatnich 7 dniach, czy to działało, jakie były błędy i poprawki, czy decyzje Radka sprzed tygodni dały efekt w liczbach; ocena 1–5, lekcje i zasady na przyszłość w PRZEGLADY.md. Używaj w poniedziałkowej rutynie, gdy przypomnienie na starcie rozmowy mówi, że przegląd jest zaległy, albo gdy Radek pisze „przegląd”, „oceń swoją pracę”, „co poszło źle w tym tygodniu”.
---

# Przegląd tygodnia (Claude ocenia własną pracę)

Cel: co tydzień spojrzeć wstecz na NASZĄ pracę (nie tylko na agenta) i uczyć się z niej. Wynik trafia na górę
`PRZEGLADY.md`. Test `.claude/testy/test_przeglad.py` (przebieg „Przegląd tygodnia – pilnowanie” na GitHubie,
codziennie) robi się czerwony, gdy najnowszy przegląd ma więcej niż 8 dni. Hook na starcie rozmowy
(`.claude/hooks/przeglad.py`) przypomina o zaległym przeglądzie i podaje zasady z ostatniego.

## Zasady oceniania

- Uczciwie. Ocena 5 to tydzień bez błędów, wszystko sprawdzone i nic nie wisi; za każdą poprawkę „drugi raz”,
  niesprawdzoną zmianę, złamaną zasadę z `CLAUDE.md` albo propozycję, która utknęła bez odpowiedzi, odejmij.
- Tylko fakty z dowodem: hash commita, nazwa przebiegu GitHuba, liczba z `stan.py`, linijka pliku. Liczby licz
  w Pythonie. Brak danych = „brak danych”, nigdy nie zgaduj.
- Oceniasz pracę, nie szczęście: wynik agenta za tydzień to nie ocena Claude; ocena to czy Claude robił rzeczy
  dobrze (sprawdzał, testował, pytał, zapisywał).
- Przegląd sam niczego nie naprawia w kodzie. Mały, oczywisty błąd wolno naprawić według `CLAUDE.md` (testy, push,
  zielony przebieg) i odnotować; resztę zapisz jako propozycję dla Radka z opcjami.

## Kroki

1. Najnowszy `main` (`git fetch origin main` i fast-forward). Przeczytaj poprzedni przegląd w `PRZEGLADY.md` –
   zwłaszcza „Zasady na przyszłość”: czy w tym tygodniu ich przestrzegano?
2. **Praca w repo Radek:** `git log --since=<poniedziałek tydzień temu> --no-merges` bez commitów bota
   („Linia Goli: aktualizacja danych”). Dla każdego commita Claude: co miał zrobić, czy były testy (które), czy
   przebiegi GitHuba po nim zielone (`gh api repos/rzarzycki98-hash/Radek/actions/runs?per_page=100`), czy w kolejnych
   dniach trzeba było go poprawiać (to samo miejsce zmieniane znowu = sygnał), czy `CLAUDE.md` i `gole/HISTORIA.md`
   zostały uzupełnione.
3. **Praca w repo agent-stl (Agent Pomysłów):** sklonuj tylko do odczytu (`add_repo` rzarzycki98-hash/agent-stl,
   access read, albo publiczny klon, jeśli działa). Commity z tygodnia, czy sobotni przebieg był (lub czy jest
   zamrożony – od 26.11.2026 zamrożony do zakupu drukarki), oceny Radka w `oceny.md` (średnia, trend), błędy
   w `knowledge/mistakes.md`. Nic w tym repo nie zmieniasz.
4. **Decyzje i ich skutki:** weź z `gole/HISTORIA.md` i `CLAUDE.md` decyzje Radka sprzed 2+ tygodni i sprawdź
   liczbami, czy dały to, czego się spodziewaliśmy (np. „vs zamknięcie”, udział Over/Under, liczba zakładów,
   `w_ou`). Napisz wprost: działa / nie działa / za wcześnie (i od ilu danych będzie wiadomo).
5. **Co wisi:** propozycje bez odpowiedzi Radka i rzeczy „czeka na Radka” – od ilu dni. Powyżej 14 dni: w przeglądzie
   zaproponuj, jak to zamknąć (zapytać jeszcze raz z opcjami, porzucić, zrobić inaczej). Lista „Do sprawdzenia”
   w `CLAUDE.md`: które punkty są załatwione albo nieaktualne.
6. **Zapisz przegląd na górze `PRZEGLADY.md`** (pod wstępem, nad poprzednim), dokładnie w tym układzie:

```
## Przegląd RRRR-MM-DD (tydzień D.MM–D.MM) – ocena N/5

### Co poszło dobrze
### Błędy i poprawki
### Decyzje i ich skutki
### Agent Pomysłów
### Co wisi
### Zasady na przyszłość
```

   Każda sekcja: 1–6 krótkich punktów po polsku, prosto. „Zasady na przyszłość”: 1–3 konkretne zasady (zaczynają
   się od „- ”), które następne rozmowy mają stosować – hook pokazuje je na starcie każdej rozmowy. Zasadę ważną
   na stałe przenieś też do `CLAUDE.md` („Jak pracować z Radkiem” albo „Zasady pracy”).
7. `python3 .claude/testy/test_przeglad.py` musi przejść. W plikach .md nie wpisuj dwóch klamer otwierających obok
   siebie ani klamry z procentem (Jekyll). Commit „Przegląd tygodnia RRRR-MM-DD: ocena N/5”, potem
   `git fetch origin main && git rebase origin/main` i push na `main` (nigdy force push).
8. Radkowi 2–3 zdania: ocena, najważniejszy błąd, jedna rzecz do decyzji.
