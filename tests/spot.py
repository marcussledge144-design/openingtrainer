"""Overnight Dec 23: Spot the idea (More > Spot the idea).
A round of 10: name the idea (4 choices, the right one among them), then play the move. Right name +1,
right move +1, wrong move shows the answer. End of round saves per-theme results and the best.
Run: python tests/spot.py [port]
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
    pg.tap('#tbar [data-nav="more"]'); pg.wait_for_timeout(300); pg.tap('#moreBody [data-more="spot"]')
    pg.wait_for_function("__so.st().step===1", timeout=15000)
    ch = pg.evaluate("[...document.querySelectorAll('#soCh [data-so]')].map(b=>b.dataset.so)"); th = pg.evaluate("__so.st().cur.th")
    check("4 choices including the right idea", len(ch) == 4 and th in ch and len(set(ch)) == 4, (ch, th))
    for k in range(10):
        pg.wait_for_function("__so.st().step===1", timeout=15000)
        th = pg.evaluate("__so.st().cur.th")
        pick = th if k < 7 else pg.evaluate("[...document.querySelectorAll('#soCh [data-so]')].map(b=>b.dataset.so).find(x=>x!=='%s')" % th)
        pg.tap('#soCh [data-so="%s"]' % pick); pg.wait_for_timeout(80)
        if k == 0: check("naming it right scores and asks for the move", pg.inner_text("#soScore") == "1" and "Now play it" in pg.inner_text("#soMsg"))
        if k == 7: check("naming it wrong shows the right idea", "It's a" in pg.inner_text("#soMsg") and pg.evaluate("!!document.querySelector('#soCh .so-right')"))
        if k < 9:
            u = pg.evaluate("__so.want()"); pg.tap('#oboard .sq[data-sq="%s"]' % u[:2]); pg.wait_for_timeout(40); pg.tap('#oboard .sq[data-sq="%s"]' % u[2:4])
        else:
            bad = pg.evaluate("(()=>{const g=new Chess(__so.st().g.fen()),w=__so.want();for(const m of g.moves({verbose:true})){if(m.from+m.to===w.slice(0,4))continue;g.move(m);const mt=g.in_checkmate();g.undo();if(!mt)return m.from+m.to}})()")
            pg.tap('#oboard .sq[data-sq="%s"]' % bad[:2]); pg.wait_for_timeout(40); pg.tap('#oboard .sq[data-sq="%s"]' % bad[2:4])
            pg.wait_for_timeout(100); check("a wrong move shows the answer", "The move was" in pg.inner_text("#soMsg"))
        pg.wait_for_timeout(80); pg.tap('[data-sob="next"]')
    pg.wait_for_timeout(300)
    st = pg.evaluate("JSON.parse(localStorage.getItem('ot_spot'))")
    check("round ends 16 of 20 and saves best and per-theme counts", "16 of 20" in pg.inner_text("#soMsg") and st["best"] == 16 and sum(v["n"] for k, v in st.items() if k != "best") == 10, (pg.inner_text("#soMsg"), st))
    check("summary lists how often you name each idea", "How often you name each idea" in pg.inner_text("#soNote"))
    pg.evaluate("document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(300)
    check("Home hides it", not pg.is_visible("#tab-spot"))
    check("no page errors", not errs, errs[:3])
    br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
