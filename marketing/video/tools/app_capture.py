"""Capture real ChessSplits screens at phone width for the "app" short.

  py tests/mktest2.py                       # test.html with the __t / __p hooks
  py -m http.server 8766                    # from the repo root, in another shell
  py marketing/video/tools/app_capture.py [--port 8766] [--out marketing/video/templates/app/screens]

Writes home.png, learn.png, learn-full.png, puzzle.png, review-summary.png, review.png (390 px wide CSS, 3x pixels).
No sign-in, no Stripe: the paywall is skipped with the test hooks, Supabase calls are blocked.
"""
import os, sys, json, time
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
args = dict(zip(sys.argv[1::2], sys.argv[2::2]))
PORT = args.get("--port", "8766")
OUT = os.path.abspath(args.get("--out", os.path.join(ROOT, "marketing/video/templates/app/screens")))
URL = "http://localhost:%s/test.html" % PORT
NAME = "pawnclimber"   # neutral player name on screen (the test PGN uses a real handle)
PGN = open(os.path.join(ROOT, "tests/sample_game.pgn")).read().replace("marcuddi", NAME)
DAY = int(time.time() // 86400)
STATE = {"ot_hr": 891, "ot_rhist": [[DAY - 21, 700], [DAY - 14, 780], [DAY - 7, 840], [DAY, 891]], "ot_goal": 1200, "ot_lv": 6}
os.makedirs(OUT, exist_ok=True)


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3)
        pg.route("https://*.supabase.co/**", lambda r: r.abort())
        pg.goto(URL); pg.wait_for_load_state("networkidle")
        js = "localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));localStorage.setItem('ot_pro','true');localStorage.setItem('ot_mins','15');localStorage.setItem('ot_trialseen','1');"
        for k, v in STATE.items():
            js += "localStorage.setItem(%s,%s);" % (json.dumps(k), json.dumps(json.dumps(v)))
        pg.evaluate(js); pg.reload(); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(600)
        pg.evaluate("document.documentElement.dataset.theme='light'")
        try: pg.evaluate("__t.unlockApp()")
        except Exception: pass
        shot = lambda name, full=False: pg.screenshot(path=os.path.join(OUT, name + ".png"), full_page=full)

        pg.evaluate("__t.showTab('home')"); pg.wait_for_timeout(800); shot("home")
        pg.evaluate("__t.showTab('basics')"); pg.wait_for_timeout(1200); shot("learn-full", True)
        pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(300); shot("learn")

        pg.evaluate("__t.showTab('puzzles')"); pg.wait_for_timeout(800)
        pg.click("#pStartRated"); pg.wait_for_function("!!(__p.BZ()&&__p.BZ().rated)", timeout=20000); pg.wait_for_timeout(1500)
        pg.evaluate("scrollTo(0,0)"); shot("puzzle")

        pg.evaluate("__t.showTab('leaks')"); pg.wait_for_timeout(500)
        pg.evaluate("(p)=>{__t.GR().games=__t.grParse(p.pgn,p.name);__t.ogr(0)}", {"pgn": PGN, "name": NAME})
        pg.wait_for_function("__t.GR().cur&&__t.GR().cur.an.done", timeout=180000); pg.wait_for_timeout(600)
        shot("review-summary")
        pg.click("[data-gc=start]"); pg.wait_for_timeout(500)
        for i in range(14):   # step through the guided review to the first of your own mistakes ("Rewind!")
            if not pg.is_visible("[data-gc=next]"): break
            pg.click("[data-gc=next]"); pg.wait_for_timeout(1200)
            if "better move than" in pg.evaluate("(document.querySelector('#grNow')||document.body).innerText"): break
        pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(300); shot("review")
        b.close()
    print(json.dumps({"ok": True, "out": OUT, "files": sorted(os.listdir(OUT))}))


main()
