"""Importing games and opening one must never lock up the page. (Dec 31: both replayed every opening line with chess.js and
froze it for 21 and 12 seconds. Jan 1: reading 80 imported games with chess.js took 5 more; Chess.com sends three whole months.) Measures the longest time the page can't react to a tap.
Run: python tests/freeze.py [port]
"""
import sys
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else "8765"
LIMIT = 2000  # ms; about 200 on a normal computer, more on a busy test server
GAMES = [("Rival1", "tester", "0-1", "e4 e5 Nf3 Nc6 Bc4 Nf6 Nc3 Bc5 d3 d6 Be3 Bxe3 fxe3 O-O Nd5 Nxd5 exd5 Ne7 Qe2 c6 dxc6 bxc6 c3 d5 Bb3 e4"),
         ("tester", "Rival2", "1-0", "e4 c6 f4 d5 exd5 cxd5 Nf3 Bg4 Be2 Nf6 O-O e6 d4 Nc6 Nc3 a6 Ne5 Bxe2 Qxe2 Nxd4 Qd3 Bc5"),
         ("Rival3", "tester", "1-0", "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 b6 cxd5 Nxd5")]
GAMES *= 40  # 120 games, about what an active player brings in
def pgn(i, g):
    m = " ".join(("%d. %s" % (k // 2 + 1, x) if k % 2 == 0 else x) for k, x in enumerate(g[3].split()))
    tags = [("Event", "rated game"), ("Site", "https://lichess.org/test%04d" % i), ("Date", "2026.12.31"), ("White", g[0]), ("Black", g[1]), ("Result", g[2]),
            ("UTCDate", "2026.12.31"), ("UTCTime", "%02d:%02d:00" % (i // 60, i % 60)), ("WhiteElo", "1300"), ("BlackElo", "1300"), ("Variant", "Standard"), ("TimeControl", "600+0")]
    return "\n".join('[%s "%s"]' % t for t in tags) + "\n\n" + m + " " + g[2] + "\n\n\n"
fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info)
    if not ok: fails.append(name)
with sync_playwright() as pw:
    br = pw.chromium.launch(); c = br.new_context(viewport={"width": 390, "height": 844}); p = c.new_page(); p.set_default_timeout(60000); errs = []
    p.on("pageerror", lambda e: errs.append(str(e)))
    c.route("https://lichess.org/api/**", lambda r: r.fulfill(status=200, content_type="application/x-chess-pgn", headers={"Access-Control-Allow-Origin": "*"}, body="".join(pgn(i, g) for i, g in enumerate(GAMES))))
    p.goto("http://127.0.0.1:%s/test.html" % PORT); p.wait_for_timeout(500)
    p.evaluate("""localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_tour','1');localStorage.setItem('ot_pro','true')""")
    p.reload(); p.wait_for_timeout(1200); p.evaluate("__t.unlockApp()")
    p.evaluate("()=>{window.__gap=0;let l=performance.now();setInterval(()=>{const n=performance.now();window.__gap=Math.max(window.__gap,n-l);l=n},20)}")
    p.evaluate("__p.opCatalog&&__p.opCatalog()")  # all 175 openings loaded, as for a member who has opened Practice
    p.locator(".tb-i:visible").filter(has_text="More").first.click(); p.get_by_text("Review my games").first.click(); p.fill("#cnUser", "tester")
    p.evaluate("window.__gap=0"); p.click("#cnGo"); p.wait_for_selector(".gr-row"); p.wait_for_timeout(500)
    g = p.evaluate("Math.round(window.__gap)"); check("importing games never freezes the page", g < LIMIT, "longest wait %d ms" % g)
    p.evaluate("window.__gap=0"); p.locator(".gr-row").nth(1).click()
    p.wait_for_function("typeof GR!=='undefined'?GR.cur&&GR.cur.an&&GR.cur.an.bookDone:__t.GR&&__t.GR().cur&&__t.GR().cur.an&&__t.GR().cur.an.bookDone"); p.wait_for_timeout(300)
    g = p.evaluate("Math.round(window.__gap)"); check("opening a game never freezes the page", g < LIMIT, "longest wait %d ms" % g)
    r = p.evaluate("(()=>{const G=(typeof GR!=='undefined'?GR:__t.GR()).cur;return [G.an.bookEnd,G.an.opening]})()")
    check("book moves and the opening's name still show", r[0] >= 2 and "Caro-Kann" in (r[1] or ""), r)
    check("no page errors", not errs, errs[:3]); br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
