"""Weekly self-review guard (added 7.12.2026). Fails when the newest review in PRZEGLADY.md is older than 8 days
or is missing a section / the 1-5 score. Run daily by .github/workflows/claude-przeglad.yml, so a skipped review
turns GitHub red. No internet, no extra packages.
Usage: python3 .claude/testy/test_przeglad.py [--today RRRR-MM-DD] [--file PATH]
"""
import argparse, datetime, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAX_AGE = 8
SECTIONS = ["Co poszło dobrze", "Błędy i poprawki", "Decyzje i ich skutki", "Agent Pomysłów", "Co wisi",
            "Zasady na przyszłość"]

ap = argparse.ArgumentParser()
ap.add_argument("--today", default=None)
ap.add_argument("--file", default=os.path.join(ROOT, "PRZEGLADY.md"))
args = ap.parse_args()
today = datetime.date.fromisoformat(args.today) if args.today else datetime.date.today()
fails = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


text = open(args.file, encoding="utf-8").read() if os.path.isfile(args.file) else ""
check(bool(text), f"plik {os.path.basename(args.file)} istnieje")
heads = list(re.finditer(r"^## Przegląd (\d{4}-\d{2}-\d{2}) \(tydzień [^)]+\) – ocena ([1-5])/5\s*$", text, re.M))
loose = re.findall(r"^## Przegląd .*$", text, re.M)
check(len(heads) >= 1, "jest co najmniej jeden przegląd")
check(len(heads) == len(loose), "każdy nagłówek przeglądu ma datę, tydzień i ocenę N/5")
if heads:
    dates = [datetime.date.fromisoformat(h.group(1)) for h in heads]
    check(dates == sorted(dates, reverse=True), "przeglądy od najnowszego")
    age = (today - dates[0]).days
    check(0 <= age <= MAX_AGE, f"najnowszy przegląd {dates[0]} ma {age} dni (limit {MAX_AGE})")
    end = heads[1].start() if len(heads) > 1 else len(text)
    entry = text[heads[0].start():end]
    for s in SECTIONS:
        m = re.search(rf"^### {re.escape(s)}\n(.*?)(?=^##|\Z)", entry, re.M | re.S)
        check(bool(m and m.group(1).strip()), f"najnowszy przegląd: sekcja „{s}” niepusta")
    rules = re.search(r"^### Zasady na przyszłość\n(.*?)(?=^##|\Z)", entry, re.M | re.S)
    n = len(re.findall(r"^- ", rules.group(1), re.M)) if rules else 0
    check(1 <= n <= 3, f"najnowszy przegląd: {n} zasad na przyszłość (1–3)")
check("{" + "{" not in text and "{" + "%" not in text, "bez znaków, które psują Jekylla")

print(f"\n{'NIE PRZESZŁO: ' + str(len(fails)) if fails else 'Wszystko OK'}")
sys.exit(1 if fails else 0)
