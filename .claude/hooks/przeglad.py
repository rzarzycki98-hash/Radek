"""SessionStart hook: reminds Claude about the weekly self-review (PRZEGLADY.md) and shows the rules from the last one.
Prints plain text (added to Claude's context). Never fails the session: any error -> silent exit 0."""
import datetime, os, re, sys

MAX_AGE = 8  # days, same limit as .claude/testy/test_przeglad.py

try:
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    path = os.path.join(root, "PRZEGLADY.md")
    text = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
    m = re.search(r"^## Przegląd (\d{4}-\d{2}-\d{2})", text, re.M)
    today = datetime.date.today()
    if not m:
        print("PRZEGLĄD TYGODNIA: brak żadnego przeglądu w PRZEGLADY.md. Zrób go skillem /przeglad-tygodnia.")
        sys.exit(0)
    last = datetime.date.fromisoformat(m.group(1))
    age = (today - last).days
    entry = text[m.start():]
    nxt = re.search(r"^## Przegląd ", entry[3:], re.M)
    if nxt:
        entry = entry[: nxt.start() + 3]
    rules = re.search(r"^### Zasady na przyszłość\n(.*?)(?=^#|\Z)", entry, re.M | re.S)
    if age > MAX_AGE:
        print(f"PRZEGLĄD TYGODNIA ZALEGŁY: ostatni {last} ({age} dni temu, limit {MAX_AGE}). "
              "Zanim zaczniesz inną pracę, powiedz o tym Radkowi i zaproponuj przegląd skillem /przeglad-tygodnia.")
    else:
        print(f"Ostatni przegląd tygodnia: {last} ({age} dni temu). Stosuj jego zasady:")
    if rules:
        print(rules.group(1).strip())
except Exception:
    pass
sys.exit(0)
