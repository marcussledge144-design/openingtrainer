"""Prompt 20 checks. Part A: every button works on the first tap on a phone.

Marcus had to press "Next" many times in the King's Indian course: click handlers read
e.target.id, so a tap on the word or icon inside a button did nothing. Now they use eid(e).
Run: python tests/p20.py   (needs the test server on 8765 and test.html from tests/mktest2.py)
"""
import os, re, sys
from playwright.sync_api import sync_playwright

PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []

def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok: fails.append(name)

# 1. no click handler reads the exact tapped element's id (keyboard/input handlers may)
src = open(os.path.join(ROOT, "src", "template.html"), encoding="utf-8").read()
bad = [l.strip()[:90] for l in src.split("\n") if "e.target.id" in l
       and not re.search(r"oninput|onchange|onkeydown|\"keydown\"", l)]
check("click handlers use eid(e), not e.target.id", not bad, bad)

with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=3)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(1200)
    pg.evaluate("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));"
                "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1')")
    pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("__t.showTab('openings')"); pg.wait_for_timeout(500)
    pg.evaluate("[...document.querySelectorAll('#openGrid button')].find(x=>/^King.s Indian Defense/.test(x.textContent)).click()")
    pg.wait_for_timeout(800)
    moves = lambda: pg.evaluate("document.getElementById('trMoves').innerHTML")

    def tap_all(sel, n):
        ok = 0
        for _ in range(n):
            b = moves(); pg.locator(sel).first.tap(); pg.wait_for_timeout(250)
            ok += moves() != b
        return ok

    k = tap_all("#bNext span", 10)
    check("King's Indian course: 10 taps on the word Next = 10 moves", k == 10, k)
    k = tap_all("#bNext svg", 3)
    check("tap on the arrow icon inside Next moves too", k == 3, k)
    k = tap_all("#bPrev span", 3)
    check("tap on the word Back goes back", k == 3, k)
    check("no page errors", not errs, errs)
    br.close()

print("FAILS:", fails)
sys.exit(1 if fails else 0)
