"""Overnight Dec 23: Checkmate ladder (More > Checkmate ladder).
Solves a mate in 1, misses one twice (retry in place, then the answer is shown and the puzzle is queued to
come back), checks the count, the save, and that Mate in 2 opens after 25 mates and plays its replies.
Run: python tests/ladder.py [port]  (needs the test server and test.html from tests/mktest2.py)
"""
import os, sys, json
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok: fails.append(name)
SETUP = ("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));"
         "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_tour','1')")
def ready(pg):
    pg.wait_for_function("window.__ld && __ld.st().cur && !__ld.st().busy && __ld.st().ply%2===1", timeout=15000)
def play(pg, u):
    pg.tap('#mboard .sq[data-sq="%s"]' % u[:2]); pg.wait_for_timeout(60); pg.tap('#mboard .sq[data-sq="%s"]' % u[2:4])
def wrong(pg):
    return pg.evaluate("""(()=>{const s=__ld.st(),w=__ld.want(),g=new Chess(s.g.fen());for(const m of g.moves({verbose:true})){if(m.from+m.to===w.slice(0,4))continue;g.move(m);const mate=g.in_checkmate();g.undo();if(!mate)return m.from+m.to}return null})()""")
with sync_playwright() as pw:
    br = pw.chromium.launch(); ctx = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(800); pg.evaluate(SETUP); pg.reload(); pg.wait_for_timeout(1500)
    pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(300); pg.tap('#moreBody [data-more="ladder"]')
    ready(pg)
    check("More > Checkmate ladder opens on Mate in 1 with the total", pg.is_visible("#mboard") and pg.inner_text("#ldOf").startswith("of ") and "mates" in pg.inner_text("#ldOf"), pg.inner_text("#ldOf"))
    check("only Mate in 1 is open", pg.evaluate("[...document.querySelectorAll('#ldRungs button')].map(b=>b.disabled)") == [False, True, True, True])
    first = pg.evaluate("__ld.st().cur.id"); play(pg, pg.evaluate("__ld.want()")); pg.wait_for_timeout(300)
    check("a mate counts 1 and pulses", pg.inner_text("#ldCount") == "1" and "Checkmate" in pg.inner_text("#ldMsg"))
    ready(pg); second = pg.evaluate("__ld.st().cur.id")
    check("the next mate loads", second != first)
    w = wrong(pg); play(pg, w); pg.wait_for_timeout(900)
    check("a miss keeps the same position for another try", pg.evaluate("__ld.st().cur.id") == second and "Try again" in pg.inner_text("#ldMsg") and not pg.evaluate("__ld.st().busy"))
    play(pg, wrong(pg)); pg.wait_for_timeout(1000)
    st = pg.evaluate("JSON.parse(localStorage.getItem('ot_ladder'))")
    check("a second miss shows the mate and queues it to come back", "The move was" in pg.inner_text("#ldMsg") or "comes back" in pg.inner_text("#ldMsg"))
    check("saved: 1 solved, index 2, one to try again", st["n"]["1"] == 1 and st["i"]["1"] == 2 and st["back"]["1"] == [second], st)
    # open rung 2 after 25 mates
    pg.evaluate("localStorage.setItem('ot_ladder',JSON.stringify({r:1,i:{1:25},n:{1:25},back:{}}))"); pg.reload(); pg.wait_for_timeout(1200)
    pg.evaluate("__ld.open(2)"); ready(pg)
    check("Mate in 2 opens after 25 mates", pg.evaluate("__ld.st().r") == 2 and pg.evaluate("[...document.querySelectorAll('#ldRungs button')][1].getAttribute('aria-selected')") == "true")
    play(pg, pg.evaluate("__ld.want()")); pg.wait_for_function("__ld.st().done || (__ld.st().ply%2===1 && !__ld.st().busy)", timeout=5000)
    if not pg.evaluate("__ld.st().done"):
        check("the opponent replies in a mate in 2", pg.evaluate("__ld.st().ply") == 3)
        play(pg, pg.evaluate("__ld.want()")); pg.wait_for_timeout(300)
    check("mate in 2 solved counts on rung 2", pg.evaluate("JSON.parse(localStorage.getItem('ot_ladder')).n['2']") == 1)
    pg.evaluate("document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(300)
    check("Home hides the ladder", not pg.is_visible("#tab-ladder"))
    check("no page errors", not errs, errs[:3])
    br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
