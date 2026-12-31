"""Overnight Dec 22: tab bar, All features screen, first-time tour.

Phone (390x844): the bar shows on Home, every tab opens its screen and marks itself current, it hides
while a board is on screen and comes back after; All features lists every feature and each row opens
something; the tour starts by itself once on Home for a new member, walks 6 steps, Escape ends it and
it never comes back; after a payment its first card thanks the member. Desktop (1280): the bar sits in
the header and stays up while a board is on screen.
Run: python tests/nav.py [port]   (needs the test server and test.html from tests/mktest2.py)
"""
import os, sys
from playwright.sync_api import sync_playwright

PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []

def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok: fails.append(name)

SETUP = ("localStorage.clear();sessionStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));"
         "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1')")
BAR = "(()=>{const n=document.querySelector('#tbar');return {hidden:n.hidden,inHeader:!!n.closest('header'),cur:(n.querySelector('[aria-current=page]')||{}).dataset?.nav||null}})()"

def fresh(pg, tour=False):
    pg.goto(URL); pg.wait_for_timeout(800); pg.evaluate(SETUP)
    if tour: pg.evaluate("sessionStorage.setItem('ot_justpaid','1')")
    pg.reload(); pg.wait_for_timeout(1500)

with sync_playwright() as pw:
    br = pw.chromium.launch()
    # ---------- phone ----------
    ctx = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    fresh(pg)
    pg.evaluate("document.querySelector('#homeBtn').hidden||document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(400)
    b = pg.evaluate(BAR)
    check("bar shows at the bottom on Home", not b["hidden"] and not b["inHeader"] and b["cur"] == "home", b)
    for k, sec in [("basics", "#tab-basics"), ("puzzles", "#tab-puzzles"), ("openings", "#tab-openings"), ("more", "#tab-more"), ("home", "#tab-home")]:
        pg.tap('#tbar [data-nav="%s"]' % k); pg.wait_for_timeout(500)
        b = pg.evaluate(BAR); vis = pg.is_visible(sec)
        check("tab %s opens its screen" % k, vis and b["cur"] == k and not b["hidden"], (vis, b))
    check("Review is in More on phones, not the bar", not pg.is_visible('#tbar [data-nav="leaks"]'))
    pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(400)
    rows = pg.evaluate("[...document.querySelectorAll('#moreBody [data-more]')].map(b=>b.dataset.more)")
    need = ["basics", "daily", "puzzles", "endg", "skills", "openings", "rep", "explorer", "leaks", "blunders", "play", "goal", "stats", "acct", "settings", "tour"]
    check("All features lists every feature", all(n in rows for n in need), rows)
    check("legal links on All features", pg.evaluate("['privacy.html','terms.html','cookies.html','refunds.html','accessibility.html','contact.html'].every(h=>document.querySelector('#moreBody a[href=\"'+h+'\"]'))"))
    for k, sec in [("rep", "#tab-rep"), ("explorer", "#tab-explorer"), ("endg", "#tab-endg"), ("stats", "#tab-stats"), ("goal", "#tab-goal")]:
        if pg.evaluate(BAR)["hidden"]: pg.evaluate("document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(400)
        pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(300)
        pg.tap('#moreBody [data-more="%s"]' % k); pg.wait_for_timeout(700)
        check("More > %s opens" % k, pg.is_visible(sec))
    if pg.evaluate(BAR)["hidden"]: pg.evaluate("document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(400)
    pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(300)
    pg.tap('#moreBody [data-more="play"]'); pg.wait_for_timeout(900)
    b = pg.evaluate(BAR)
    check("More > Play the engine opens a board and the bar hides", pg.is_visible("#yboard") and b["hidden"], b)
    pg.evaluate("document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(500)
    check("bar comes back on Home", not pg.evaluate(BAR)["hidden"])
    pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(300)
    pg.tap('#moreBody [data-more="settings"]'); pg.wait_for_timeout(400)
    check("More > Settings opens Settings and the bar hides", pg.is_visible("#setup") and pg.evaluate(BAR)["hidden"])
    # Board vision
    pg.evaluate("localStorage.setItem('ot_tour','1')"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelector('#homeBtn').hidden||document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(300)
    pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(300); pg.tap('#moreBody [data-more="vision"]'); pg.wait_for_timeout(400)
    check("More > Board vision opens with an empty board", pg.is_visible("#vboard") and pg.evaluate("document.querySelectorAll('#vboard .sq').length") == 64 and pg.evaluate("!document.querySelector('#vboard .pc')"))
    pg.tap("#vGo"); pg.wait_for_timeout(200)
    for i in range(3):
        q = pg.evaluate("__vs.st().tgt"); pg.tap('#vboard .sq[data-sq="%s"]' % q); pg.wait_for_timeout(120)
    q = pg.evaluate("__vs.st().tgt"); wrong = "a1" if q != "a1" else "h8"; pg.tap('#vboard .sq[data-sq="%s"]' % wrong); pg.wait_for_timeout(120)
    check("vision: 3 right taps score 3, a wrong tap shows the right square", pg.inner_text("#vScore") == "3" and pg.evaluate("!!document.querySelector('#vboard .sq.vs-show[data-sq=\"%s\"]')" % q))
    pg.evaluate("__vs.end()"); pg.wait_for_timeout(400)
    st = pg.evaluate("JSON.parse(localStorage.getItem('ot_vision'))")
    check("vision: time up saves the best and says so", st and st.get("w") == 3 and "3 squares" in pg.inner_text("#vMsg"), (st, pg.inner_text("#vMsg")))
    pg.tap('#vSide [data-v="b"]'); pg.wait_for_timeout(100)
    check("vision: Black flips the board", pg.evaluate("document.querySelector('#vboard .sq').dataset.sq") == "h1")
    pg.tap('#vCo [data-v="0"]'); pg.wait_for_timeout(100)
    check("vision: coordinates can be hidden", not pg.is_visible("#vboard .coord"))
    pg.tap('#vCo [data-v="1"]'); pg.tap('#vSide [data-v="w"]'); pg.tap('#vMode [data-v="name"]'); pg.wait_for_timeout(100); pg.tap("#vGo"); pg.wait_for_timeout(200)
    q = pg.evaluate("__vs.st().tgt")
    check("name it: the square lights up and 4 choices include it", pg.evaluate("!!document.querySelector('#vboard .sq.vs-show[data-sq=\"%s\"]')" % q) and pg.evaluate("[...document.querySelectorAll('#vChoices [data-vn]')].map(b=>b.dataset.vn)").count(q) == 1 and pg.evaluate("document.querySelectorAll('#vChoices [data-vn]').length") == 4)
    pg.tap('#vChoices [data-vn="%s"]' % q); pg.wait_for_timeout(100)
    q2 = pg.evaluate("__vs.st().tgt"); wrong = pg.evaluate("[...document.querySelectorAll('#vChoices [data-vn]')].map(b=>b.dataset.vn).find(x=>x!=='%s')" % q2)
    pg.tap('#vChoices [data-vn="%s"]' % wrong); pg.wait_for_timeout(100)
    check("name it: right choice scores, wrong choice is marked", pg.inner_text("#vScore") == "1" and pg.evaluate("!!document.querySelector('#vChoices .vs-wrong')"))
    pg.evaluate("__vs.end()"); pg.wait_for_timeout(400)
    check("name it: best saved apart from find the square", pg.evaluate("JSON.parse(localStorage.getItem('ot_vision'))").get("nw") == 1 and not pg.is_visible("#vChoices"))
    # Puzzle sprint
    pg.tap('#tbar [data-nav="puzzles"]') if pg.is_visible('#tbar [data-nav="puzzles"]') else (pg.evaluate("document.querySelector('#homeBtn').click()"), pg.tap('#tbar [data-nav="puzzles"]'))
    pg.wait_for_timeout(400); pg.tap('#pSet [data-s="sprint"]'); pg.wait_for_timeout(600)
    check("Puzzles > Sprint opens the sprint", pg.is_visible("#sboard") and pg.is_visible("#spGo"))
    pg.tap("#spGo"); pg.wait_for_timeout(1500)
    def solve_one():
        for _ in range(12):
            pg.wait_for_function("__sp.st().run && !__sp.st().busy", timeout=5000)
            w = pg.evaluate("__sp.want()")
            if not w: return
            n0 = pg.evaluate("__sp.st().n")
            pg.tap('#sboard .sq[data-sq="%s"]' % w[:2]); pg.wait_for_timeout(60); pg.tap('#sboard .sq[data-sq="%s"]' % w[2:4]); pg.wait_for_timeout(450)
            if pg.evaluate("__sp.st().n") > n0: return
    solve_one(); solve_one()
    check("sprint: tapping the right moves solves 2 puzzles", pg.inner_text("#spScore") == "2", pg.inner_text("#spScore"))
    d1 = pg.evaluate("__sp.st().d")
    pg.wait_for_function("__sp.st().run && !__sp.st().busy", timeout=5000)
    w = pg.evaluate("__sp.want()"); legal = pg.evaluate("(()=>{const g=__sp.st().g;return g.moves({verbose:true}).map(m=>m.from+m.to)})()")
    bad = next((m for m in legal if m != w[:4]), None)
    pg.tap('#sboard .sq[data-sq="%s"]' % bad[:2]); pg.wait_for_timeout(60); pg.tap('#sboard .sq[data-sq="%s"]' % bad[2:4]); pg.wait_for_timeout(300)
    check("sprint: a wrong move costs a life and names the right move", pg.evaluate("__sp.st().lives") == 2 and "The move was" in pg.inner_text("#spMsg"), pg.inner_text("#spMsg"))
    pg.evaluate("__sp.end()"); pg.wait_for_timeout(700)
    st = pg.evaluate("JSON.parse(localStorage.getItem('ot_sprint'))")
    check("sprint: time up saves the best, rating untouched", st and st.get("best") == 2 and pg.evaluate("localStorage.getItem('ot_prate')") is None, st)
    check("phone: no page errors", not errs, errs[:3])
    ctx.close()

    # ---------- tour on a real first visit ----------
    ctx = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    ctx.add_init_script("window.__TOUR_TEST=true")
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    fresh(pg, tour=True)
    pg.evaluate("document.querySelector('#homeBtn').hidden||document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(1500)
    on = pg.is_visible("#tour .tour-card")
    check("tour starts by itself on Home", on)
    if on:
        t0 = pg.inner_text("#tourT")
        check("after paying, the first card says thanks", "Thanks" in t0, t0)
        seen = [t0]
        for i in range(8):
            if not pg.is_visible("#tour .tour-card"): break
            pg.click('[data-tour="next"]'); pg.wait_for_timeout(300)
            if pg.is_visible("#tour .tour-card"): seen.append(pg.inner_text("#tourT"))
        check("tour has 6 steps and ends with Done", len(seen) == 6 and not pg.is_visible("#tour .tour-card"), seen)
        check("tour points at More last", seen[-1] == "Everything else", seen)
    pg.reload(); pg.wait_for_timeout(2500)
    check("tour does not come back after it ends", not pg.is_visible("#tour .tour-card"))
    pg.evaluate("localStorage.removeItem('ot_tour')"); pg.reload(); pg.wait_for_timeout(2500)
    if pg.is_visible("#tour .tour-card"):
        check("first card is the welcome when not just paid", "Welcome" in pg.inner_text("#tourT"))
        pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
        check("Escape closes the tour and saves it", not pg.is_visible("#tour .tour-card") and pg.evaluate("localStorage.getItem('ot_tour')") is not None)
    else:
        check("tour shows again after ot_tour is cleared", False)
    check("tour: no page errors", not errs, errs[:3])
    ctx.close()

    # ---------- desktop ----------
    pg = br.new_page(viewport={"width": 1280, "height": 800}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    fresh(pg)
    pg.evaluate("document.querySelector('#homeBtn').hidden||document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(400)
    b = pg.evaluate(BAR)
    check("desktop: bar sits in the header with Review", b["inHeader"] and not b["hidden"] and pg.is_visible('#tbar [data-nav="leaks"]'), b)
    pg.click('#tbar [data-nav="leaks"]'); pg.wait_for_timeout(600)
    check("desktop: Review opens", pg.is_visible("#tab-leaks") and pg.evaluate(BAR)["cur"] == "leaks")
    pg.evaluate("__bd.play('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',{col:'w'})"); pg.wait_for_timeout(700)
    check("desktop: bar stays while a board is up", not pg.evaluate(BAR)["hidden"])
    # blunder warning vs the engine
    pg.evaluate("__bd.play('rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 2',{col:'w'})"); pg.wait_for_timeout(600)
    pg.click('#yboard .sq[data-sq="d1"]'); pg.click('#yboard .sq[data-sq="g4"]'); pg.wait_for_timeout(300)
    h = pg.evaluate("__bd.PL().g.history().length")
    check("warning: Qg4 waits and the coach names the queen", h == 0 and "queen on g4" in pg.inner_text("#yMsg"), (h, pg.inner_text("#yMsg")))
    check("warning: the board dims except the move and the piece in danger", pg.evaluate("document.querySelector('#yboard').classList.contains('plw-stage') && document.querySelectorAll('#yboard .plw-hot').length>=2"))
    pg.click('[data-plw="no"]'); pg.wait_for_timeout(200)
    check("warning: Pick another move keeps the position", pg.evaluate("__bd.PL().g.history().length") == 0)
    check("warning: the board lights back up after the choice", not pg.evaluate("document.querySelector('#yboard').classList.contains('plw-stage')"))
    pg.click('#yboard .sq[data-sq="g1"]'); pg.click('#yboard .sq[data-sq="f3"]'); pg.wait_for_timeout(300)
    check("warning: a safe move plays straight away", pg.evaluate("__bd.PL().g.history()[0]") == "Nf3")
    pg.evaluate("__bd.play('rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 2',{col:'w'})"); pg.wait_for_timeout(600)
    pg.click('#yboard .sq[data-sq="d1"]'); pg.click('#yboard .sq[data-sq="g4"]'); pg.wait_for_timeout(300); pg.click('[data-plw="go"]'); pg.wait_for_timeout(300)
    check("warning: Play it anyway plays it", pg.evaluate("__bd.PL().g.history()[0]") == "Qg4")
    # keyboard only: e2-e4 in the Italian drill
    pg.evaluate("__t.openTrainer('italian')"); pg.wait_for_timeout(700)
    pg.evaluate("(()=>{const b=document.querySelector('[data-m=drill]');if(b&&__t.T().mode!=='drill')b.click()})()"); pg.wait_for_timeout(500)
    pg.focus('#board .sq[data-sq="e2"]'); pg.keyboard.press("Enter"); pg.wait_for_timeout(200)
    f1 = pg.evaluate("document.activeElement.dataset.sq")
    pg.keyboard.press("ArrowUp"); pg.keyboard.press("ArrowUp"); f2 = pg.evaluate("document.activeElement.dataset.sq")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
    h = pg.evaluate("__t.T().game.history()")
    check("keyboard: Enter keeps focus on the square, arrows move it, Enter plays e4", f1 == "e2" and f2 == "e4" and h[:1] == ["e4"], (f1, f2, h))
    check("desktop: no page errors", not errs, errs[:3])
    br.close()

print("FAILS:", fails)
sys.exit(1 if fails else 0)
