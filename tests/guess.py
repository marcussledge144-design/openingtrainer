"""Overnight Dec 23: Guess the move (More > Guess the move).
Every game is legal and ends in checkmate, has one note per guessed move; a full right run scores all moves
and saves the best; a wrong guess plays the real move, explains it, and doesn't score.
Run: python tests/guess.py [port]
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
         "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_tour','1')")
with sync_playwright() as pw:
    br = pw.chromium.launch(); ctx = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(800); pg.evaluate(SETUP); pg.reload(); pg.wait_for_timeout(1500)
    bad = pg.evaluate("""__mg.games.map(g=>{const c=new Chess();for(const m of g.moves)if(!c.move(m))return g.id+' illegal '+m;if(!c.in_checkmate())return g.id+' no mate';
      const mine=g.moves.filter((m,i)=>(i%2===0)===(g.side==='w')).length;return mine===g.notes.length?null:g.id+' notes '+g.notes.length+' vs '+mine}).filter(Boolean)""")
    check("every game is legal, ends in mate, one note per guessed move", bad == [], bad)
    pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(300); pg.tap('#moreBody [data-more="games"]'); pg.wait_for_timeout(300)
    check("More > Guess the move lists the games", pg.evaluate("document.querySelectorAll('#mgList [data-mg]').length") == 4)
    pg.tap('#mgList [data-mg="reti"]'); pg.wait_for_timeout(200)
    n = 0
    for _ in range(40):
        pg.wait_for_function("__mg.st().wait || __mg.st().i>=__mg.st().g.moves.length", timeout=5000)
        if pg.evaluate("__mg.st().i>=__mg.st().g.moves.length"): break
        u = pg.evaluate("__mg.want()"); pg.tap('#gboard .sq[data-sq="%s"]' % u[:2]); pg.wait_for_timeout(40); pg.tap('#gboard .sq[data-sq="%s"]' % u[2:4]); pg.wait_for_timeout(80)
        n += 1; pg.tap('[data-mgb="next"]')
    pg.wait_for_timeout(300)
    check("a perfect run scores 11 of 11 and saves it", "11 of 11" in pg.inner_text("#mgMsg") and pg.evaluate("JSON.parse(localStorage.getItem('ot_models')).reti.best") == 11, pg.inner_text("#mgMsg"))
    pg.tap('[data-mgb="again"]'); pg.wait_for_function("__mg.st().wait", timeout=5000)
    pg.tap('#gboard .sq[data-sq="a2"]'); pg.tap('#gboard .sq[data-sq="a3"]'); pg.wait_for_timeout(200)
    check("a wrong guess plays the real move, explains it and scores 0", "The game went" in pg.inner_text("#mgMsg") and pg.inner_text("#mgScore") == "0" and pg.evaluate("__mg.st().c.history()[0]") == "e4")
    pg.tap('[data-mgb="next"]'); pg.wait_for_function("__mg.st().wait", timeout=5000)
    check("the game carries on after Next", pg.evaluate("__mg.st().c.history().length") == 2)
    pg.evaluate("document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(300)
    check("Home hides it", not pg.is_visible("#tab-games"))
    check("no page errors", not errs, errs[:3])
    br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
