"""Prompt 20 part D: arrows, marks and premoves on the boards.

Desktop: right-click marks a square, right-drag draws an arrow (Shift = green), left-click clears them,
marks never count as a move, a premove made while the scripted reply is coming is played right after it,
an illegal premove is dropped quietly, and right-click cancels a premove.
Phone: press and hold marks a square without picking the piece up, hold and slide draws an arrow,
and a normal tap-tap still moves (part A).
Run: python tests/p20d.py [port]   (needs the test server and test.html from tests/mktest2.py)
"""
import os, sys
from playwright.sync_api import sync_playwright

PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []

def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok: fails.append(name)

SETUP = ("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));"
         "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1')")

def open_italian(pg):
    pg.goto(URL); pg.wait_for_timeout(900); pg.evaluate(SETUP); pg.reload(); pg.wait_for_timeout(1300)
    pg.evaluate("__t.openTrainer('italian')"); pg.wait_for_timeout(700)
    pg.evaluate("(()=>{const b=document.querySelector('[data-m=drill]');if(b&&__t.T().mode!=='drill')b.click()})()"); pg.wait_for_timeout(500)

def center(pg, sq):
    b = pg.locator('#board .sq[data-sq="%s"]' % sq).bounding_box()
    return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2

T = lambda pg: pg.evaluate("(()=>{const t=__t.T();return {ply:t.ply,mist:t.mist,turn:t.game.turn(),hist:t.game.history(),mode:t.mode}})()")
ST = lambda pg: pg.evaluate("(()=>{const s=__bd.st('board');return s?{marks:s.marks,arrows:s.arrows,pm:s.pm?s.pm.from+s.pm.to:null,pmSel:s.pmSel}:null})()")
NOV = "(()=>{const v=document.querySelector('#board svg.bd-ov');return v?{c:v.querySelectorAll('circle').length,a:v.querySelectorAll('polygon').length}:{c:0,a:0}})()"

with sync_playwright() as pw:
    # ---------- desktop, mouse ----------
    br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1280, "height": 800}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    open_italian(pg)
    t0 = T(pg)
    check("Italian drill is open with White to move", t0["mode"] == "drill" and t0["turn"] == "w" and t0["ply"] == 0, t0)

    x, y = center(pg, "e4"); pg.mouse.click(x, y, button="right"); pg.wait_for_timeout(100)
    x1, y1 = center(pg, "b1"); x2, y2 = center(pg, "c3")
    pg.keyboard.down("Shift"); pg.mouse.move(x1, y1); pg.mouse.down(button="right"); pg.mouse.move(x2, y2, steps=6); pg.mouse.up(button="right"); pg.keyboard.up("Shift")
    pg.wait_for_timeout(100)
    s = ST(pg); ov = pg.evaluate(NOV)
    check("right-click marks e4 with a ring", s["marks"].get("e4") == "o" and ov["c"] == 1, (s, ov))
    check("Shift + right-drag draws a green arrow b1 to c3", s["arrows"].get("b1c3") == "g" and ov["a"] == 1, (s, ov))
    check("marks and arrows are not moves", T(pg)["ply"] == 0 and T(pg)["mist"] == 0, T(pg))
    pg.mouse.click(x, y, button="right"); pg.wait_for_timeout(80)
    check("right-click again clears the ring", "e4" not in ST(pg)["marks"], ST(pg))
    pg.mouse.click(*center(pg, "h5")); pg.wait_for_timeout(100)
    check("left-click clears marks and arrows", ST(pg)["arrows"] == {} and pg.evaluate(NOV)["a"] == 0, ST(pg))

    # premove that stays legal: 1.e4, then premove Ng1-f3 while Black's reply is coming
    pg.mouse.click(*center(pg, "e2")); pg.mouse.click(*center(pg, "e4")); pg.wait_for_timeout(60)
    pg.mouse.click(*center(pg, "g1")); pg.mouse.click(*center(pg, "f3")); pg.wait_for_timeout(30)
    s = ST(pg); hl = pg.evaluate("document.querySelectorAll('#board .sq.pm').length")
    check("premove g1-f3 is saved and highlighted while Black is to move", s["pm"] == "g1f3" and hl == 2, (s, hl, T(pg)))
    pg.wait_for_timeout(1500)
    t = T(pg)
    check("premove is played right after the reply (1.e4 e5 2.Nf3)", t["hist"][:3] == ["e4", "e5", "Nf3"] and t["mist"] == 0, t)
    check("premove highlight is gone after it plays", pg.evaluate("document.querySelectorAll('#board .sq.pm').length") == 0)

    # wait for Black's reply to 2.Nf3 if not in yet, then play 3.Bc4 and premove an illegal move (pawn e4-e5 into a blocked square)
    pg.wait_for_function("__t.T().game.turn()==='w'", timeout=4000)
    t = T(pg); nxt = None
    want = pg.evaluate("__t.T().toks[__t.T().ply]")
    mv = pg.evaluate("(()=>{const g=__t.T().game,w=__t.T().toks[__t.T().ply];const m=g.moves({verbose:true}).find(x=>x.san===w);return m?[m.from,m.to]:null})()")
    pg.mouse.click(*center(pg, mv[0])); pg.mouse.click(*center(pg, mv[1])); pg.wait_for_timeout(60)
    if T(pg)["turn"] == "b":
        pg.mouse.click(*center(pg, "e4")); pg.mouse.click(*center(pg, "e5")); pg.wait_for_timeout(30)
        pre = ST(pg)["pm"]
        pg.wait_for_timeout(1500); t2 = T(pg)
        check("an illegal premove (e4-e5, square blocked) is dropped quietly", pre == "e4e5" and t2["turn"] == "w" and t2["mist"] == 0
              and ST(pg)["pm"] is None and pg.evaluate("document.querySelectorAll('#board .sq.sel').length") == 0, (pre, t2))
        # right-click cancels a premove
        mv = pg.evaluate("(()=>{const g=__t.T().game,w=__t.T().toks[__t.T().ply];const m=g.moves({verbose:true}).find(x=>x.san===w);return m?[m.from,m.to]:null})()")
        if mv:
            ply = T(pg)["ply"]
            pg.mouse.click(*center(pg, mv[0])); pg.mouse.click(*center(pg, mv[1])); pg.wait_for_timeout(60)
            if T(pg)["turn"] == "b":
                pg.mouse.click(*center(pg, "d2")); pg.mouse.click(*center(pg, "d3")); pg.wait_for_timeout(30)
                had = ST(pg)["pm"]
                pg.mouse.click(*center(pg, "a6"), button="right"); pg.wait_for_timeout(30)
                gone = ST(pg)["pm"] is None and not ST(pg)["marks"]
                pg.wait_for_timeout(1400)
                check("right-click cancels a premove (and draws nothing)", had == "d2d3" and gone and "d3" not in T(pg)["hist"], (had, ST(pg), T(pg)["hist"]))
    else:
        check("line continued after 3rd move", False, T(pg))

    # setting off: no premoves, no marks
    pg.evaluate("localStorage.setItem('ot_board',JSON.stringify({marks:false,premove:false}))")
    pg.mouse.click(*center(pg, "h4"), button="right"); pg.wait_for_timeout(60)
    check("with arrows and marks turned off, right-click draws nothing", not ST(pg)["marks"], ST(pg))
    # play against the engine (#yboard): premove 2.d4 while the engine thinks about its reply to 1.e4
    pg.evaluate("localStorage.removeItem('ot_board')")
    pg.evaluate("__bd.play('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',{col:'w'})"); pg.wait_for_timeout(1200)
    yb = lambda sq: pg.locator('#yboard .sq[data-sq="%s"]' % sq)
    yb("e2").click(); yb("e4").click(); pg.wait_for_timeout(40)
    yb("d2").click(); yb("d4").click(); pg.wait_for_timeout(30)
    ypm = pg.evaluate("(()=>{const s=__bd.st('yboard');return s&&s.pm?s.pm.from+s.pm.to:null})()")
    try: pg.wait_for_function("__bd.PL().g.history().length>=3", timeout=20000)
    except Exception: pass
    h = pg.evaluate("__bd.PL().g.history()")
    check("play vs engine: premove 2.d4 is played right after the engine's reply", ypm == "d2d4" and len(h) >= 3 and h[0] == "e4" and h[2] == "d4", (ypm, h))
    check("desktop: no page errors", not errs, errs)
    br.close()

    # ---------- phone, touch ----------
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=3)
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    open_italian(pg)
    pg.locator("#board").scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    cdp = ctx.new_cdp_session(pg)
    def touch(kind, pts):
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": p[0], "y": p[1]} for p in pts]})
    x, y = center(pg, "e2")
    touch("touchStart", [(x, y)]); pg.wait_for_timeout(700); touch("touchEnd", []); pg.wait_for_timeout(300)
    s = ST(pg); t = T(pg)
    check("phone: press and hold marks the square", s and s["marks"].get("e2") == "o", s)
    check("phone: holding does not pick the piece up or move it", t["ply"] == 0 and pg.evaluate("document.querySelectorAll('#board .sq.sel').length") == 0, t)
    a, b = center(pg, "g1"), center(pg, "f3")
    touch("touchStart", [a]); pg.wait_for_timeout(650)
    for k in range(1, 7): touch("touchMove", [(a[0] + (b[0] - a[0]) * k / 6, a[1] + (b[1] - a[1]) * k / 6)]); pg.wait_for_timeout(30)
    touch("touchEnd", []); pg.wait_for_timeout(300)
    s = ST(pg)
    check("phone: hold and slide draws an arrow g1 to f3", s["arrows"].get("g1f3") == "o" and T(pg)["ply"] == 0, (s, T(pg)))
    pg.locator('#board .sq[data-sq="e2"]').tap(); pg.wait_for_timeout(120); pg.locator('#board .sq[data-sq="e4"]').tap(); pg.wait_for_timeout(200)
    t = T(pg)
    check("phone: a normal tap-tap still moves (1.e4) and clears the marks", t["hist"][:1] == ["e4"] and ST(pg)["marks"] == {}, (t, ST(pg)))
    check("phone: no page errors", not errs, errs)
    br.close()

print("FAILS:", fails)
sys.exit(1 if fails else 0)
