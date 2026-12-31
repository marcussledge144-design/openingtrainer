"""Prompt 20 checks. A: every button works on the first tap on a phone. B: review board and coach note fit on screen together.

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
    moves = lambda: (pg.wait_for_function("!__ol.st().busy"), pg.evaluate("__ol.st().ply"))[1]

    def tap_all(sel, n):
        ok = 0
        for _ in range(n):
            b = moves(); pg.locator(sel).first.tap(); pg.wait_for_timeout(250)
            ok += moves() != b
        return ok

    k = tap_all('#trBtns [data-ol="next"] span', 7)
    check("King's Indian course: 7 taps on the word Next = 7 of your moves", k == 7, k)
    k = tap_all('#trBtns [data-ol="next"] svg', 2)
    check("tap on the arrow icon inside Next moves too", k == 2, k)
    k = tap_all('#trBtns [data-ol="back"] svg', 3)
    check("tap on the back arrow goes back", k == 3, k)
    check("no page errors", not errs, errs)
    br.close()

    # Part B: in game review the board and the whole coach note can be seen together (small iPhone and desktop)
    PGN = open(os.path.join(ROOT, "tests", "sample_game.pgn")).read()
    MEAS = """async()=>{const b=document.querySelector('#gReview .gr-bwrap'),n=document.getElementById('grNow'),hd=document.querySelector('.top').getBoundingClientRect().bottom;
      const vis=r=>r.top>=hd-1&&r.bottom<=innerHeight+1;let rb=b.getBoundingClientRect(),rn=n.getBoundingClientRect();
      const a={board:vis(rb),noteTop:rn.top<innerHeight-60};n.scrollIntoView({block:'end'});await new Promise(r=>setTimeout(r,60));
      rb=b.getBoundingClientRect();rn=n.getBoundingClientRect();a.boardAtEnd=vis(rb);a.noteEnd=rn.bottom<=innerHeight+1;
      a.ok=a.board&&a.noteTop&&a.boardAtEnd&&a.noteEnd;a.h=Math.round(rn.height);return a}"""
    for W, H in ((375, 667), (1280, 800)):
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_timeout(1000)
        pg.evaluate("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));"
                    "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1')")
        pg.reload(); pg.wait_for_timeout(1200)
        pg.evaluate("__t.showTab('leaks')"); pg.wait_for_timeout(300)
        pg.evaluate("(p)=>{__t.GR().games=__t.grParse(p,'marcuddi');__t.ogr(0)}", PGN)
        pg.wait_for_function("__t.GR().cur&&__t.GR().cur.an.done", timeout=180000); pg.wait_for_timeout(400)
        res = []
        for i in range(pg.evaluate("__t.GR().cur.hist.length")):
            pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(120); res.append(pg.evaluate(MEAS))
        pg.keyboard.press("Home"); pg.wait_for_timeout(200); pg.click("[data-gc=start]"); pg.wait_for_timeout(600)
        for _ in range(6):
            res.append(pg.evaluate(MEAS))
            nx = pg.locator("[data-gc=next]:not([disabled])")
            if not nx.count(): break
            nx.first.click(); pg.wait_for_timeout(900)
        bad = [x for x in res if not x["ok"]]
        check("review %dx%d: board and whole note visible together at every step (%d steps, tallest note %dpx)" % (W, H, len(res), max(x["h"] for x in res)), not bad, bad[:2])
        check("review %dx%d: no page errors" % (W, H), not errs, errs)
        br.close()

    # Part B (lessons): Learn, puzzles, Today's 10 and blunder drills share #bLesson; check Today's 10 at the start and after a wrong move
    LM = """async()=>{const b=document.getElementById('bboard'),n=document.querySelector('#bLesson .coach-row'),bt=document.getElementById('bBtns'),hd=document.querySelector('.top').getBoundingClientRect().bottom;
      const btTop=()=>{const r=bt.getBoundingClientRect();return bt.offsetHeight&&r.top<innerHeight?Math.min(r.top,innerHeight):innerHeight};
      const vis=r=>r.top>=hd-1&&r.bottom<=innerHeight+1;let rb=b.getBoundingClientRect(),rn=n.getBoundingClientRect();
      const a={board:vis(rb),msgTop:(rn.left>=rb.right-1||rn.top>=rb.bottom-1)&&rn.top<btTop()-20,h:Math.round(rn.height)};
      for(let k=0;k<20&&n.getBoundingClientRect().bottom>btTop()+1;k++){window.scrollBy(0,Math.min(60,n.getBoundingClientRect().bottom-btTop()+2));await new Promise(r=>setTimeout(r,30))}
      rb=b.getBoundingClientRect();rn=n.getBoundingClientRect();a.boardAtEnd=vis(rb);a.msgEnd=rn.bottom<=btTop()+1;
      a.ok=a.board&&a.msgTop&&a.boardAtEnd&&a.msgEnd;return a}"""
    for W, H in ((375, 667), (1280, 800)):
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_timeout(900)
        pg.evaluate("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));"
                    "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_hr','891')")
        pg.reload(); pg.wait_for_timeout(1200)
        pg.evaluate("__t.showTab('openings')"); pg.wait_for_timeout(300); pg.click("[data-tact=daily]"); pg.wait_for_timeout(2500)
        res = [pg.evaluate(LM)]
        pg.evaluate("""async()=>{const m=__p.BZ().game.moves({verbose:true})[0];document.querySelector('#bboard .sq[data-sq="'+m.from+'"]').click();
          await new Promise(r=>setTimeout(r,80));document.querySelector('#bboard .sq[data-sq="'+m.to+'"]').click()}"""); pg.wait_for_timeout(1200)
        res.append(pg.evaluate(LM))
        bad = [x for x in res if not x["ok"]]
        check("Today's 10 %dx%d: board and whole coach message visible together, start and after a move (message up to %dpx)" % (W, H, max(x["h"] for x in res)), not bad, res)
        check("Today's 10 %dx%d: no page errors" % (W, H), not errs, errs)
        br.close()

print("FAILS:", fails)
sys.exit(1 if fails else 0)
