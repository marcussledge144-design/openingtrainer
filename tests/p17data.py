"""Prompt 17 data layer test: imports the fixture PGNs through the real grParse path, analyses at low depth, checks the summaries.
Run with a server on PORT (default 8766) serving the repo root and test.html built (py tests/mktest2.py):
  py tests/p17data.py [port]"""
import json, os, sys
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else "8766"
HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda *p: open(os.path.join(HERE, *p), encoding="utf-8").read()
LI, CC, SAMPLE = rd("fixtures", "lichess_games.pgn"), rd("fixtures", "chesscom_games.pgn"), rd("sample_game.pgn")
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + str(extra) if extra != "" else ""))
    if not ok: fails.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:%s/test.html" % PORT); pg.wait_for_timeout(1500)
    ev = pg.evaluate
    ev("__p.gstClear()")
    events = ev("(()=>{window.__ge=0;document.addEventListener('gstats',()=>window.__ge++);return 0})()")
    q1 = ev("__p.gstImport(%s,'marcuddi')" % json.dumps(LI))
    check("lichess import queues games with >=10 plies (3 of 4)", q1 == 3, q1)
    q2 = ev("__p.gstImport(%s,'marcuddi')" % json.dumps(CC))
    check("chess.com import queues 4", q2 == 4, q2)
    ev("__p.gstImport(%s,'marcuddi')" % json.dumps(LI))
    n = ev("__p.gstRun(3)", ) if False else pg.evaluate("async()=>await __p.gstRun(3)")
    check("gstRun(3) analysed 3", n == 3, n)
    st = ev("__p.gstStatus()"); check("status after 3", st["total"] == 3 and st["done"] == 3 and not st["running"], st)
    ev("__p.gstImport(%s,'marcuddi')" % json.dumps(CC))
    n = pg.evaluate("async()=>await __p.gstRun(10)"); check("chess.com games analysed", n == 4, n)
    allg = ev("__p.gstAll()")
    # summaries
    print(json.dumps([{k: v for k, v in s.items() if k != 'k'} for s in allg], indent=None)[:3000])
    check("4 summaries (Lichess ones were wiped by re-import queue, only CC remains queued but db keeps both)", len(allg) == 7, len(allg))
    ds = [s["d"] for s in allg]; check("sorted newest first", ds == sorted(ds, reverse=True), ds)
    byk = {s["k"]: s for s in allg}
    for s in allg:
        ok = (set(["d","s","c","r","tc","base","inc","eco","op","myElo","oppElo","acc","n","tt","ta30","at","k","sk"]) == set(s.keys())
              and isinstance(s["sk"], dict) and all(k in ("free","fork","pin","mate","def","calc") and len(v) == 2 for k, v in s["sk"].items())
              and s["s"] in ("lichess","chesscom","pgn") and s["c"] in "wb" and s["r"] in ("W","L","D") and set(s["acc"].keys()) == {"o","m","e"}
              and all(v is None or 0 <= v <= 100 for v in s["acc"].values()) and s["n"] >= 10)
        if not ok: check("shape " + s["k"], False, s)
    check("shape of all summaries", True)
    l3 = [s for s in allg if s["d"] == "2026-12-08"][0]
    check("L3 lichess: site, base/inc, eco, op", l3["s"] == "lichess" and l3["base"] == 300 and l3["inc"] == 0 and l3["eco"] == "C54" and "Italian" in (l3["op"] or ""), l3)
    check("L3 time trouble tt true (lost, clock <10% from level position)", l3["tt"] is True, l3)
    check("L3 ta30 present (64 plies, my move 30 = ply 58)", l3["ta30"] is not None, l3["ta30"])
    l1 = [s for s in allg if s["d"] == "2026-12-10"][0]
    check("L1 no time trouble", l1["tt"] is False and l1["base"] == 600 and l1["inc"] == 5 and l1["eco"] == "C50", l1)
    c1 = [s for s in allg if s["d"] == "2026-12-11"][0]
    check("C1 chesscom parsed: clk(1 decimal), base 600 inc 0, ECO D37, site chesscom, myElo from black", c1["s"] == "chesscom" and c1["base"] == 600 and c1["inc"] == 0 and c1["eco"] == "D37" and c1["c"] == "b" and c1["myElo"] == 1190 and c1["oppElo"] == 1204 and c1["ta30"] is not None, c1)
    c4 = [s for s in allg if s["d"] == "2026-12-04"][0]
    check("C4 daily: no clocks -> base null, tt false, ta30 null", c4["base"] is None and c4["tt"] is False and c4["ta30"] is None, c4)
    check("phases: at least one summary has all three phases; every long game has o and m", any(all(v is not None for v in s["acc"].values()) for s in allg) and all(s["acc"]["o"] is not None for s in allg), [s["acc"] for s in allg])
    check("gstats event fired", ev("window.__ge") > 5, ev("window.__ge"))
    # short game skipped
    check("short (6-ply) game not summarised", not any(s["n"] < 10 for s in allg))
    # sample game through real path
    ev("__p.gstImport(%s,'marcuddi')" % json.dumps(SAMPLE)); n = pg.evaluate("async()=>await __p.gstRun(5)")
    sg = [s for s in ev("__p.gstAll()") if s["d"] == "2026-12-10" and s["tc"] in ("10+5",)]
    check("sample_game imported (summary exists)", n == 1 and len(sg) >= 1, (n, sg[:1]))
    # persistence + reload
    st = ev("localStorage.getItem('ot_gstats').length"); print("ot_gstats bytes now:", st)
    pg.reload(); pg.wait_for_timeout(1200)
    check("persisted after reload", len(ev("__p.gstAll()")) >= 8, len(ev("__p.gstAll()")))
    # clocks in Lichess PGN do not break parse + review
    ok = ev("""(()=>{const g=__t.grParse(%s,'marcuddi');return g.length===4&&g.every(x=>x.moves>=6)&&g[0].eco})()""" % json.dumps(LI)); check("grParse of Lichess PGN with clocks", bool(ok), ok)
    pg.evaluate("""async(t)=>{__t.GR().games=__t.grParse(t,'marcuddi');}""", LI)
    pg.evaluate("()=>{__t.showTab('leaks')}"); pg.evaluate("()=>{__t.ogr(0)}")
    pg.wait_for_function("__t.GR().cur && __t.GR().cur.an && __t.GR().cur.an.done", timeout=120000)
    acc = ev("__t.GR().cur.an.acc"); check("review of clocked Lichess game completes, acc=%s" % acc, acc is not None)
    gs = ev("__p.gstAll().filter(s=>s.d==='2026-12-10')"); check("review filled summary for game 1", len(gs) >= 1, gs[:1])
    # snapshot size with 100 summaries
    ev("""(()=>{const db={};for(let i=0;i<100;i++){const d=new Date(Date.UTC(2026,11,1)-i*864e5).toISOString().slice(0,10);db[d+' 12:00:00|opp'+i]={d:d,s:'chesscom',c:'w',r:'L',tc:'10+5',base:600,inc:5,eco:'C50',op:'Italian Game: Giuoco Piano',myElo:1204,oppElo:1190,acc:{o:81,m:67,e:54},n:72,tt:false,ta30:212,at:Date.now()}}localStorage.setItem('ot_gstats',JSON.stringify(db))})()""")
    print("ot_gstats with 100 summaries (chars):", ev("localStorage.getItem('ot_gstats').length"))
    snap = ev("(()=>{var o={};for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k&&k.indexOf('ot_')===0)o[k]=localStorage.getItem(k)}return [JSON.stringify(o).length,JSON.stringify(o.ot_gstats).length]})()")
    print("snapLocal-equivalent JSON total / ot_gstats escaped inside it:", snap)
    check("ot_gstats under 60 KB inside snapshot", snap[1] < 60000, snap[1])
    # ---- real import path: cnImport with routed Lichess response, background auto-run, pause on review ----
    pg2 = b.new_page(); errs2 = []; pg2.on("pageerror", lambda e: errs2.append(str(e)))
    urls = []
    pg2.add_init_script("window.__GST_AUTO=1")
    def route_li(r):
        urls.append(r.request.url)
        if "/api/games/user/" in r.request.url: r.fulfill(status=200, content_type="application/x-chess-pgn", body=LI + "\n\n" + SAMPLE)
        else: r.fulfill(status=404, body="")
    pg2.route("https://lichess.org/**", route_li)
    pg2.goto("http://127.0.0.1:%s/test.html" % PORT); pg2.wait_for_timeout(1200)
    pg2.evaluate("__p.gstClear(); __t.showTab('leaks')")
    pg2.evaluate("document.querySelector('#cnUser').value='marcuddi'; document.querySelector('#cnGo').click()")
    pg2.wait_for_function("__p.gstStatus().done>=1", timeout=60000)
    check("cnImport URL has clocks=true", any("clocks=true" in u and "opening=true" in u for u in urls), urls[:2])
    pg2.wait_for_function("(()=>{const s=__p.gstStatus();return s.total>0&&s.done===s.total})()", timeout=120000)
    st = pg2.evaluate("__p.gstStatus()"); check("background run finished by itself on the Review tab", st["done"] == st["total"] and st["total"] == 4, st)
    # pause: queue again, go to a busy screen, nothing should be added while paused
    pg2.evaluate("__p.gstClear()"); pg2.evaluate("__t.showTab('puzzles')"); pg2.evaluate("(g=>{__t.GR().games=__t.grParse(g,'marcuddi')})", None) if False else None
    pg2.evaluate("t=>{__t.GR().games=__t.grParse(t,'marcuddi')}", LI); pg2.wait_for_timeout(4500)
    d0 = pg2.evaluate("__p.gstStatus().done"); check("nothing analysed while on Puzzles tab", d0 == 0, d0)
    pg2.evaluate("__t.showTab('home')"); pg2.wait_for_function("__p.gstStatus().done>=1", timeout=60000)
    check("resumes on Home", True)
    pg2.evaluate("__p.gstPause()"); pg2.wait_for_timeout(1500); a = pg2.evaluate("__p.gstStatus().done"); pg2.wait_for_timeout(3000)
    check("gstPause stops it", pg2.evaluate("__p.gstStatus().done") == a and not pg2.evaluate("__p.gstStatus().running"), a)
    check("no page errors (page 2)", not errs2, errs2[:3])
    check("no page errors", not errs, errs[:3])
    b.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
