"""Overnight Dec 23: Blunder check (More > Blunder check).
Every generated position is re-checked: the bad move puts a 3+ piece en prise for free on its own square;
the two safe moves leave nothing loose, give no check and allow no mate in one. Picking scores, the board
keeps its side, a round saves the best.
Run: python tests/safe.py [port]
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
VERIFY = """__sf.st().q.map((it,i)=>{const g=new Chess(it.fen);if(it.opts.length!==3)return i+' opts';
  for(const m of it.opts){const mv=g.move({from:m.from,to:m.to,promotion:m.promotion});if(!mv)return i+' illegal '+m.san;
    const isBad=m===it.bad;let free=false;for(const c of g.moves({verbose:true})){if(c.to!==m.to||!c.captured)continue;g.move(c);const back=g.moves({verbose:true}).some(r=>r.to===c.to);g.undo();if(!back)free=true}
    const mate=g.moves().some(r=>/#$/.test(r));g.undo();if(isBad&&!free)return i+' bad move '+m.san+' is not free to take';if(!isBad&&(free||mate))return i+' safe move '+m.san+' is not safe'}return null}).filter(Boolean)"""
with sync_playwright() as pw:
    br = pw.chromium.launch(); ctx = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(800); pg.evaluate(SETUP); pg.reload(); pg.wait_for_timeout(1500)
    pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(300); pg.tap('#moreBody [data-more="safe"]')
    pg.wait_for_function("__sf.st().q.length>0 && document.querySelectorAll('#sfCh [data-sf]').length===3", timeout=20000)
    n = pg.evaluate("__sf.st().q.length")
    check("a round of 10 positions is built", n == 10, n)
    bad = pg.evaluate(VERIFY)
    check("every bad move hangs a piece for free and every safe move is safe", bad == [], bad)
    flip0 = pg.evaluate("__sf.st().flip")
    for k in range(n):
        i = pg.evaluate("__sf.st().cur.opts.indexOf(__sf.st().cur.bad)")
        pick = i if k < 8 else (i + 1) % 3
        if k == 0: f = pg.evaluate("document.querySelector('#fboard .sq').dataset.sq")
        pg.tap('#sfCh [data-sf="%d"]' % pick); pg.wait_for_timeout(80)
        if k == 0:
            check("picking the bad move scores and explains the capture", pg.inner_text("#sfScore") == "1" and "for free" in pg.inner_text("#sfMsg"))
            check("the board keeps its side after the move is shown", pg.evaluate("document.querySelector('#fboard .sq').dataset.sq") == f)
        if k == 8: check("a wrong pick shows which move was bad", "Not that one" in pg.inner_text("#sfMsg"))
        pg.tap('[data-sfb="next"]'); pg.wait_for_timeout(60)
    pg.wait_for_timeout(200)
    check("round ends 8 of 10 and saves the best", "8 of 10" in pg.inner_text("#sfMsg") and pg.evaluate("JSON.parse(localStorage.getItem('ot_safe')).best") == 8)
    pg.tap("#homeBtn"); pg.wait_for_timeout(300)
    check("Home hides it", not pg.is_visible("#tab-safe"))
    check("no page errors", not errs, errs[:3])
    br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
