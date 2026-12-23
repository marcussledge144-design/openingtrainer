"""Design pass Dec 23: welcome board and Home's one next step.
- Welcome: the fork board shows and loops; "Get started" stays on screen at phone and laptop sizes.
- New beginner: one ink button, the skills test as a text link; the button names the same lesson as the
  Learn row and opens that lesson (the Learn row used to show a lesson from the old 5-level map).
- Someone who knows the rules: "Find your strengths" is the one ink button, the rest are links.
Run: python tests/home.py [port]
"""
import os, sys, json
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok: fails.append(name)
def setup(level, lv=None):
    js = ("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:%s,sound:false,theme:'light'}));"
          "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_tour','1')") % json.dumps(level)
    if lv: js += ";localStorage.setItem('ot_lv','%d')" % lv
    return js
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for vw, vh in [(390, 844), (1280, 720)]:
        ctx = br.new_context(viewport={"width": vw, "height": vh}); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_timeout(600); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
        check("%dx%d welcome shows the fork board" % (vw, vh), pg.evaluate("!!document.querySelector('#obDemo .board .sq')"))
        cap0 = pg.inner_text("#obDemoCap"); pg.wait_for_timeout(3000)
        check("%dx%d the board moves on" % (vw, vh), pg.inner_text("#obDemoCap") != cap0, cap0)
        b = pg.evaluate("(()=>{const r=document.querySelector('.ob-go').getBoundingClientRect();return r.bottom<=innerHeight})()")
        check("%dx%d Get started is on screen" % (vw, vh), b)
        check("%dx%d no 2000 claim on the welcome" % (vw, vh), "2000" not in pg.inner_text("#onb"))
        check("%dx%d no page errors" % (vw, vh), not errs, errs[:2])
        ctx.close()
    ctx = br.new_context(viewport={"width": 390, "height": 844}); pg = ctx.new_page()
    pg.goto(URL); pg.wait_for_timeout(600)
    for lv in (None, 2):
        pg.evaluate(setup("beginner", lv)); pg.reload(); pg.wait_for_timeout(1800)
        tag = "level %s" % (lv or 1)
        prim = pg.evaluate("[...document.querySelectorAll('#tab-home .homeL .btn.primary')].filter(b=>b.offsetParent).map(b=>b.textContent)")
        check(tag + ": one ink button on Home", len(prim) == 1, prim)
        go = pg.inner_text("#goBtn"); sub = pg.inner_text("#startHereSub")
        nxt = sub.split("next: ")[-1]
        check(tag + ": the button names the Learn row's next lesson", go == "Start: " + nxt, (go, sub))
        names = pg.evaluate("__p.levels()[__p.curLv()-1].ch[0].lessons.map(l=>l.title)")
        check(tag + ": that lesson is in the current level", nxt in names, (nxt, names))
        h1 = pg.inner_text("#runPanel h1")
        check(tag + ": headline fits", (h1 == "Start with lesson 1.") == (lv is None), h1)
        check(tag + ": skills test is a link", pg.evaluate("!!document.querySelector('.cl-acts.after .cl-link[data-diag]')"))
        pg.click("#goBtn"); pg.wait_for_timeout(1500)
        check(tag + ": the button opens that lesson", pg.inner_text("#bTitle") == nxt, pg.inner_text("#bTitle"))
    pg.evaluate(setup("intermediate")); pg.reload(); pg.wait_for_timeout(1800)
    prim = pg.evaluate("[...document.querySelectorAll('#tab-home .homeL .btn.primary')].filter(b=>b.offsetParent).map(b=>b.textContent)")
    check("knows the rules: Find your strengths is the one ink button", prim == ["Find your strengths"], prim)
    check("knows the rules: the lesson button reads as a quiet link", pg.evaluate("document.querySelector('#goBtn').classList.contains('cl-link') && /^Or /.test(document.querySelector('#goBtn').textContent)"))
    br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
