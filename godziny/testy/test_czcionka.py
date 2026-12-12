"""Timesheet font test (v17): Timesheet text is as big as the layout allows - title, name and totals +15%,
table +4% (+10% on phones up to 380 px), the week line unchanged (it would wrap at 360 px) - and the rest of the page
stays at 16 px. Layout check: the week still fits one screen (700 px), the table stays inside the card, no sideways
scroll, the name, week line and totals keep their number of lines, at 360 and 390 px.
Usage (Claude cloud: PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers):
    python3 godziny/testy/test_czcionka.py godziny
"""
import json, os, shutil, sys, tempfile
from playwright.sync_api import sync_playwright

SRC = sys.argv[1]
site = tempfile.mkdtemp(prefix="godziny-font-")
shutil.copytree(SRC, os.path.join(site, "godziny"), ignore=shutil.ignore_patterns("testy"))
url = "file://" + os.path.join(site, "godziny", "index.html")
STATE = {"brk": 45, "rate": 15.0, "name": "Radoslaw Zarzycki", "days": {
    "2026-11-16": {"s": "03:30", "e": "18:30", "b": 45}, "2026-11-17": {"s": "07:00", "e": "", "b": 45},
    "2026-11-18": {"s": "22:00", "e": "06:00", "b": 45}, "2026-11-21": {"s": "06:00", "e": "14:00", "b": 45}}}
WANT = {"#ts-name": 1, "#ts-week": 1, "#ts-total": 1}
JS = """(() => { const s = document.querySelector('.ts-sheet'), t = document.querySelector('.ts-table');
  const lines = sel => { const r = document.createRange(); r.selectNodeContents(document.querySelector(sel));
    return new Set([...r.getClientRects()].map(x => Math.round(x.top))).size; };
  const px = sel => parseFloat(getComputedStyle(document.querySelector(sel)).fontSize);
  return { body: px('body'), title: px('.ts-title'), big: px('#ts-total'), table: px('.ts-table'), week: px('#ts-week'),
    bottom: s.getBoundingClientRect().bottom, sw: document.documentElement.scrollWidth,
    gap: s.getBoundingClientRect().right - parseFloat(getComputedStyle(s).paddingRight) - t.getBoundingClientRect().right,
    lines: Object.fromEntries(%s.map(k => [k, lines(k)])) }; })()""" % json.dumps(list(WANT))
bad = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, table_px in ((390, 0.87 * 16), (360, 0.83 * 16)):
        ctx = b.new_context(viewport={"width": w, "height": 700})
        ctx.add_init_script(f"localStorage.setItem('godziny-v1', {json.dumps(json.dumps(STATE))})")
        pg = ctx.new_page(); pg.clock.set_fixed_time("2026-11-20T10:00:00"); pg.goto(url)
        pg.locator("button", has_text="Timesheet").first.click(); pg.wait_for_timeout(200)
        r = pg.evaluate(JS)
        if r["body"] != 16: bad.append(f"{w}: rest of the page should stay 16 px, is {r['body']}")
        if abs(r["title"] - 1.5 * 16) > 0.1 or abs(r["big"] - 1.72 * 16) > 0.1:
            bad.append(f"{w}: Timesheet title/total not enlarged: {r['title']} / {r['big']}")
        if abs(r["table"] - table_px) > 0.1: bad.append(f"{w}: table text {r['table']} px, expected {table_px:.2f}")
        if r["bottom"] > 700: bad.append(f"{w}: Timesheet does not fit one screen (bottom {r['bottom']:.0f})")
        if r["gap"] < -0.5 or r["sw"] > w: bad.append(f"{w}: table sticks out (gap {r['gap']:.1f}, page {r['sw']})")
        for k, n in WANT.items():
            if r["lines"][k] != n: bad.append(f"{w}: {k} has {r['lines'][k]} lines, expected {n}")
        ctx.close()
    b.close()
shutil.rmtree(site)
if bad:
    print("\n".join(bad)); sys.exit(1)
print("OK – Timesheet powiększony, mieści się na 1 ekranie, reszta strony 16 px")
