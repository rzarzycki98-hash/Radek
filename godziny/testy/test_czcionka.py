"""Font size test (v15): page text is 19 px (v16, largest that keeps the layout; was 16), the Timesheet sheet keeps its v14 size (16 px) so the week
still fits one phone screen for the agency screenshot.
Usage (Claude cloud: PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers):
    python3 godziny/testy/test_czcionka.py godziny
"""
import os, shutil, sys, tempfile
from playwright.sync_api import sync_playwright

SRC = sys.argv[1]
site = tempfile.mkdtemp(prefix="godziny-font-")
shutil.copytree(SRC, os.path.join(site, "godziny"), ignore=shutil.ignore_patterns("testy"))
url = "file://" + os.path.join(site, "godziny", "index.html")

bad = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 700})
    pg.goto(url)
    body = pg.evaluate("parseFloat(getComputedStyle(document.body).fontSize)")
    root = pg.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
    if body != 19 or root != 19:
        bad.append(f"page text should be 19 px, is body {body} / root {root}")
    # effective size of 1rem text inside the sheet = 19 px x zoom; must equal the old 16 px
    eff = pg.evaluate("""(() => { const s = document.querySelector('.ts-sheet');
        const z = parseFloat(getComputedStyle(s).zoom) || 1; return 19 * z; })()""")
    if abs(eff - 16) > 0.05:
        bad.append(f"Timesheet sheet should stay at 16 px, is {eff:.2f} px")
    # week title: at most 2 lines (3 for a cross-month week, as in v14), never wider than the page, on small and normal phones, also for a cross-month week
    for w in (360, 390):
        for day in ("2026-12-12T10:00:00", "2026-12-03T10:00:00"):
            pg2 = b.new_page(viewport={"width": w, "height": 700}); pg2.clock.set_fixed_time(day); pg2.goto(url)
            n = pg2.evaluate("""(() => { const r = document.createRange(); r.selectNodeContents(document.getElementById('week-title'));
                return new Set([...r.getClientRects()].map(x => Math.round(x.top))).size; })()""")
            sw = pg2.evaluate("document.documentElement.scrollWidth")
            if n > (3 if day.startswith('2026-12-03') else 2) or sw > w:
                bad.append(f"week title at {w} px on {day[:10]}: {n} lines, page width {sw}")
            pg2.close()
    b.close()
shutil.rmtree(site)
if bad:
    print("\n".join(bad)); sys.exit(1)
print("OK – czcionka strony 19 px, Timesheet bez zmian (16 px)")
