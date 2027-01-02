"""Problems found in the January 2, 2027 check of every screen, each one replayed.
   python tests/fixes.py [port] [--only=review,learn,...]   (build index.html and test.html first, and serve the repo root)"""
import sys, os, json, datetime as dt
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf-8")
PORT = next((a for a in sys.argv[1:] if a.isdigit()), "8765")
ONLY = next((a[7:].split(",") for a in sys.argv[1:] if a.startswith("--only=")), None)
URL = "http://127.0.0.1:%s/test.html" % PORT
fails, errs = [], []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else str(info)[:500])
    if not ok:
        fails.append(name)
        if os.environ.get("GITHUB_ACTIONS"): print("::error title=fixes test::" + (name + " | " + str(info)[:500]).replace("\n", " "))
NOW = dt.datetime.now(dt.timezone.utc)
BASE = {"ot_setup": {"style": "classic", "level": "beginner", "sound": False, "theme": "light"}, "ot_pro": True, "ot_mins": 15, "ot_trialseen": 1, "ot_tour": 1}
MOVES = "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Be7 6. Re1 b5 7. Bb3 d6 8. c3 O-O"
def game(hours, res="1-0", moves=MOVES, elo=1000):
    t = NOW - dt.timedelta(hours=hours)
    return '[Event "Rated game"]\n[Site "x"]\n[White "Me"]\n[Black "opp"]\n[Result "%s"]\n[UTCDate "%s"]\n[UTCTime "%s"]\n[WhiteElo "%s"]\n[BlackElo "990"]\n[TimeControl "600"]\n\n%s %s' % (res, t.strftime("%Y.%m.%d"), t.strftime("%H:%M:%S"), elo, moves, res)
def lichess(games, rapid=1000):
    def h(r):
        ok = {"Access-Control-Allow-Origin": "*"}
        if "/games/" in r.request.url: return r.fulfill(status=200, body="\n\n".join(games), headers=ok)
        r.fulfill(status=200, body=json.dumps({"perfs": {"rapid": {"rating": rapid, "games": 30}}}), headers=ok)
    return h
def page(seed=None, li=None, w=390, h=844, init=""):
    c = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 500, is_mobile=w < 500, service_workers="block"); p = c.new_page(); p.set_default_timeout(9000)
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.route(lambda u: not u.startswith("http://127.0.0.1"), lambda r: r.abort())
    if li: p.route("https://lichess.org/**", li)
    o = dict(BASE); o.update(seed or {})
    p.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;localStorage.clear();const o=%s;for(const k in o)localStorage.setItem(k,JSON.stringify(o[k]))}" % json.dumps(o))
    if init: p.add_init_script(init)
    p.goto(URL); p.wait_for_function("window.__t&&window.__p"); p.evaluate("__t.unlockApp()"); p.wait_for_timeout(400); return p
get = lambda p, k: p.evaluate("k=>JSON.parse(localStorage.getItem(k)||'null')", k)
txt = lambda p, s: p.evaluate("s=>{const e=document.querySelector(s);return e&&e.offsetParent!==null?e.innerText.replace(/\\s+/g,' ').trim():''}", s)
def load(p):
    p.evaluate("__t.showTab('leaks')")
    if p.is_visible("#cnUser"): p.fill("#cnUser", "Me"); p.click("#cnGo")
    else: p.click('[data-rev="refresh"]')
    p.wait_for_function("()=>document.querySelector('#leakOut').innerText.length>20", timeout=20000); p.wait_for_timeout(600)

def review():
    p = page({"ot_lv": 1, "ot_accts": {"lichess": "Me"}}, lichess([game(2), game(5, "0-1"), game(8, "*", ""), game(11, "*")])); load(p); body = txt(p, "#leakOut")
    check("import: the line ends with what to do next, not Analyzing", "Analyzing" not in txt(p, "#revStat") and "Tap a game to review it" in txt(p, "#revStat"), txt(p, "#revStat"))
    rows = p.evaluate("[...document.querySelectorAll('.gr-res')].map(e=>e.textContent)")
    check("a game with no moves isn't listed; one without a result isn't called a draw", rows == ["Won", "Lost", "No result"], rows)
    check("Review says which level your lessons are really on", "Your lessons are still on Trailhead I" in body and "That's the level of The Ridge I" in body, body[:400])
    p.click("[data-lvup]"); p.wait_for_timeout(400); check("... and one tap moves the lessons up", get(p, "ot_lv") == 11 and p.is_visible("#tab-basics"), get(p, "ot_lv")); p.context.close()
    p = page(None, lichess([game(2)])); load(p); check("import: one game is '1 game'", "Imported 1 game and" in p.evaluate("document.querySelector('#cnMsg').textContent"), p.evaluate("document.querySelector('#cnMsg').textContent"))
    check("first link: the level moves by itself and the panel says it plainly", "That puts you in The Ridge I" in txt(p, "#leakOut") and not p.is_visible("[data-lvup]"), txt(p, "#leakOut")[:300]); p.context.close()

def goal():
    p = page({"ot_hr": 1000, "ot_prate": 1000}); a = txt(p, "#runPanel"); p.evaluate("()=>{localStorage.ot_hr='1149'}"); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(300); c = txt(p, "#runPanel")
    check("the goal on Home stays put when the rating moves", "goal of 1200" in a and "goal of 1200" in c and "1149" in c, (a[:120], c[:160]))
    p.evaluate("()=>{localStorage.ot_hr='1210'}"); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(300); d = txt(p, "#runPanel")
    check("a suggested goal that's passed moves up, with no false 'goal reached'", "goal of 1400" in d and "You reached" not in d, d[:160])
    p.evaluate("()=>{localStorage.ot_hr='600'}"); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(300); check("a first real rating far below makes a new suggestion", "goal of 800" in txt(p, "#runPanel"), txt(p, "#runPanel")[:160])
    p.evaluate("()=>{localStorage.ot_goal='900'}"); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(300); check("a goal you chose always wins", "goal of 900" in txt(p, "#runPanel"), txt(p, "#runPanel")[:160])
    p.evaluate("__t.showTab('goal')"); p.evaluate("()=>{const s=(i,v)=>document.querySelector(i).value=v;s('#gCur',1000);s('#gGoal',1200);s('#gHrs',6);s('#gWks',24)}"); p.evaluate("document.querySelector('#gRun').click()"); p.wait_for_timeout(300); v = txt(p, "#goalOut .verdict")
    check("goal planner never says 36 is above 36", not ("above the typical" in v and v.split("about ")[1].split(" ")[0] == v.split("typical ")[1].split(" ")[0]), v); p.context.close()

def more():
    p = page(); p.evaluate("__t.showTab('more')"); p.click('[data-more="rep"]'); p.wait_for_timeout(500); vis = p.evaluate("[...document.querySelectorAll('[id^=\"tab-\"]')].filter(e=>!e.hidden).map(e=>e.id)")
    check("My repertoire opens alone, without the More list under it", vis == ["tab-rep"], vis); p.context.close()

def sticky():
    p = page(); css = p.evaluate("[...document.styleSheets].flatMap(s=>[...s.cssRules]).flatMap(r=>r.cssRules?[...r.cssRules]:[r]).filter(r=>/#gReview .tr-wrap > div:first-child|#bLesson .tr-wrap > div:first-child/.test(r.selectorText||'')&&r.style.position==='sticky').map(r=>r.style.top)")
    check("pinned boards make room for the iPhone's notch", len(css) == 3 and all("safe-area-inset-top" in t for t in css), css); p.context.close()

def solve(p, right=True):
    """plays the puzzle on the board: every move right, or three misses in a row"""
    p.wait_for_function("()=>{try{return !!__ot.bsol()&&!__ot.bz().done}catch(e){return false}}"); p.wait_for_timeout(150)
    if not right: p.click("#bSkipR"); return
    for _ in range(14):
        m = p.evaluate("()=>{try{const s=__ot.bsol();return __ot.bz().done?null:[s.from,s.to,s.promotion]}catch(e){return null}}")
        if not m: return
        for q in m[:2]: p.click('#bboard [data-sq="%s"]' % q); p.wait_for_timeout(60)
        if m[2] and p.is_visible("#promo"): p.click('#promo [data-pp="%s"]' % m[2])
        p.wait_for_timeout(900)
def start(p): p.evaluate("__t.showTab('puzzles')"); p.wait_for_selector("#pStartRated"); p.click("#pStartRated")
alive = lambda p: p.evaluate("()=>new Promise(r=>setTimeout(()=>r(1),50))") == 1

def puzzles():
    # a slow connection: the next puzzle's files are still on their way when Next is tapped
    held = []; p = page({"ot_hr": 895, "ot_prate": 895}); start(p); solve(p, False); p.wait_for_function("()=>!__ot.bz().done"); n0 = get(p, "ot_pn")
    p.route("**/puzzles/r2/1[3-9]_*", lambda r: held.append(r)); p.evaluate("()=>{localStorage.ot_prate='1490'}"); p.click("#bSkipR"); p.evaluate("()=>{localStorage.ot_prate='1490'}"); p.wait_for_timeout(700)
    check("slow connection: says it's loading, and the page still answers", alive(p) and ("Loading the next puzzle" in txt(p, "#bMsg") or not held), (txt(p, "#bMsg"), len(held)))
    [r.continue_() for r in held]; p.unroute("**/puzzles/r2/1[3-9]_*"); p.wait_for_function("()=>!__ot.bz().done", timeout=9000); check("... and carries on once they arrive", p.is_visible("#bSkipR"), txt(p, "#bMsg")); p.context.close()
    # no connection at all
    asks = []; p = page({"ot_hr": 895, "ot_prate": 895}); start(p); p.wait_for_function("()=>!__ot.bz().done"); p.route("**/puzzles/**", lambda r: (asks.append(1), r.abort())); p.evaluate("()=>{localStorage.ot_prate='2100'}")
    p.click("#bSkipR"); p.evaluate("()=>{localStorage.ot_prate='2100'}"); p.wait_for_timeout(1500); n = len(asks)
    check("no connection: never a storm of requests, never stuck", alive(p) and n < 30 and (p.is_visible("#bNextItem") or p.is_visible("#bSkipR")), (n, txt(p, "#bMsg")))
    p.evaluate("()=>{const B=__ot.bz();B.big=true}"); p.context.close()
    p = page({"ot_hr": 895, "ot_prate": 895}); start(p); p.wait_for_function("()=>!__ot.bz().done"); p.route("**/puzzles/**", lambda r: r.abort()); p.evaluate("()=>{Object.defineProperty(window,'__far',{value:1});const g=localStorage.getItem.bind(localStorage);Storage.prototype.getItem=function(k){return k==='ot_prate'?'2100':g(k)}}"); p.click("#bSkipR"); p.wait_for_selector("#bNextItem"); msg = txt(p, "#bMsg")
    check("no connection: says so, with a Try again button", "didn't load" in msg and "Try again" in txt(p, "#bBtns"), msg); p.unroute("**/puzzles/**"); p.click("#bNextItem"); p.wait_for_function("()=>!__ot.bz().done", timeout=9000); check("... and Try again works once it's back", p.is_visible("#bSkipR")); p.context.close()
    # how far one puzzle moves the number on Home
    p = page({"ot_hr": 1000, "ot_prate": 1000, "ot_ratings": {"site": "lichess", "u": "Me", "at": 1, "r": {"rapid": {"r": 1000, "n": 30}}}}); start(p); solve(p); p.wait_for_function("()=>__ot.bz().done"); up = get(p, "ot_hr") - 1000
    check("one solved puzzle moves a known rating a little, not by 150", 10 <= up <= 60, up); p.context.close()
    p = page({"ot_lv": 1}); start(p); a = p.evaluate("__ot.bz().cur.rating"); p.evaluate("()=>{}"); p.click("#bSkipR"); p.wait_for_timeout(500); hr = get(p, "ot_hr"); d = get(p, "ot_phist")[-1]
    check("a beginner who misses their first puzzle never gains points for it", d[3] <= 0 and 300 <= hr < 400, (a, hr, d)); p.context.close()
    # leaving a rated puzzle and coming back
    p = page({"ot_hr": 895, "ot_prate": 895}); start(p); p.wait_for_function("()=>!__ot.bz().done"); i = p.evaluate("__ot.bz().cur.id"); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(200); start(p); p.wait_for_timeout(600)
    check("leaving a rated puzzle brings the same one back", p.evaluate("__ot.bz().cur.id") == i, i); p.click("#bSkipR"); p.wait_for_function("i=>__ot.bz().cur.id!==i", arg=i); check("... until it's counted", get(p, "ot_pn") == 1); p.context.close()

def sprint():
    p = page(); p.route("**/puzzles/**", lambda r: r.abort()); p.evaluate("__t.showTab('sprint')"); p.click("#spGo"); p.wait_for_timeout(700)
    check("sprint without a connection: says so, saves no zero run, and the button is back", "didn't load" in txt(p, "#spMsg") and get(p, "ot_sprint") is None and p.is_visible("#spGo"), (txt(p, "#spMsg"), get(p, "ot_sprint"))); p.context.close()

PARTS = [review, goal, more, sticky, puzzles, sprint]
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for f in PARTS:
        if ONLY and f.__name__ not in ONLY: continue
        try: f()
        except Exception as e: check(f.__name__ + " ran to the end", False, str(e)[:300])
    check("no page errors", not errs, errs[:3]); b.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
