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
BASE = {"ot_setup": {"style": "classic", "level": "beginner", "sound": False, "theme": "light"}, "ot_pro": True, "ot_mins": 15, "ot_trialseen": 1, "ot_tour": 1, "ot_lvmap": 1}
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
def page(seed=None, li=None, w=390, h=844, init="", at=None):
    c = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 500, is_mobile=w < 500, service_workers="block"); p = c.new_page(); p.set_default_timeout(9000)
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.route(lambda u: not u.startswith("http://127.0.0.1"), lambda r: r.abort())
    if li: p.route("https://lichess.org/**", li)
    o = {k: v for k, v in dict(BASE, **(seed or {})).items() if v is not None}
    p.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;localStorage.clear();const o=%s;for(const k in o)localStorage.setItem(k,JSON.stringify(o[k]))}" % json.dumps(o))
    if init: p.add_init_script(init)
    if at: p.clock.set_fixed_time(at)
    p.goto(URL); p.wait_for_function("window.__t&&window.__p")
    if "ot_setup" in o: p.evaluate("__t.unlockApp()")
    p.wait_for_timeout(400); return p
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

def learn():
    def last(lv, extra=None):
        """opens the last unfinished lesson of a level, finishes it, and returns what the buttons offer"""
        q = page(); allids = q.evaluate("()=>__t.levels().map(L=>L.ch[0].lessons.map(l=>l.id))"); q.context.close()
        done = {i: 1 for L in allids[:lv] for i in L}; left = allids[lv-1][-1]; del done[left]
        p = page(dict({"ot_lv": lv, "ot_basics": done}, **(extra or {}))); p.evaluate("__t.showTab('basics')")
        p.evaluate("i=>__t.openLesson(0,i)", len(allids[lv-1]) - 1); p.wait_for_timeout(700); p.click("[data-li=go]") if p.is_visible("[data-li=go]") else None
        p.wait_for_timeout(300); p.evaluate("()=>{const B=__ot.bz();B.right=B.need-1;B.missed=false}"); p.evaluate("__t.got('Done.')"); p.wait_for_timeout(200); return p
    p = last(1); t = txt(p, "#bBtns"); check("the end of a level offers the next level, not the end of Learn", "Start Trailhead II" in t and "every lesson" not in t, t)
    p.click("#bBtns .btn.primary"); p.wait_for_timeout(500); check("... and starts its first lesson", get(p, "ot_lv") == 2 and p.is_visible("#bLesson"), get(p, "ot_lv")); p.context.close()
    p = last(3); t = txt(p, "#bBtns"); check("the last level of a camp offers its camp check", "Trailhead camp check" in t, t); p.context.close()
    p = last(3, {"ot_camp": {"0": 1}}); t = txt(p, "#bBtns"); check("... and the next camp when the check is already passed", "Start Foothills" in t, t); p.context.close()
    p = page({"ot_lv": 12, "ot_hr": 1150}); h = txt(p, "#startHere"); check("a player on level 12 is still on level 12 after reopening the app", p.evaluate("__p.curLv()") == 12 and "The Ridge II" in h, h); p.context.close()
    p = last(20, {"ot_camp": {str(i): 1 for i in range(6)}}); t = txt(p, "#bBtns"); check("only level 20 ends the mountain", "every lesson" in t, t); p.context.close()
    # today's 10 that runs past midnight
    p = page({"ot_daily": {"last": "2027-1-1", "streak": 5}}, at=dt.datetime(2027, 1, 2, 23, 56)); p.evaluate("__t.openDaily()"); p.wait_for_function("()=>{const B=__ot.bz();return B&&B.daily}"); p.clock.set_fixed_time(dt.datetime(2027, 1, 3, 0, 6))
    p.evaluate("()=>{const B=__ot.bz();B.right=B.need-1;B.missed=false}"); p.evaluate("__t.got('Done.')"); d = get(p, "ot_daily"); check("Today's 10 finished just after midnight keeps the streak", d["streak"] == 6 and d["last"] == "2027-1-2", d); p.context.close()
    # the plan's lesson goes back to Home
    p = page({"ot_lv": 1}); p.evaluate("__t.planGo('lessons')"); p.wait_for_timeout(600); b = txt(p, "#bBack"); p.keyboard.press("Escape"); p.wait_for_timeout(200); check("a lesson from today's plan goes back to Home", "Home" in b and p.is_visible("#tab-home"), b); p.context.close()
    # buttons fit
    for w in (390, 320):
        p = page({"ot_lv": 1}, w=w); p.evaluate("()=>{__t.showTab('basics');__t.openLesson(0,0)}"); p.wait_for_timeout(500); p.click("[data-li=go]"); p.evaluate("()=>{document.querySelector('#bBtns').innerHTML='<button class=btn>Yes, the king catches it</button><button class=btn>No, the pawn queens</button>'}"); r = p.evaluate("()=>Math.max(...[...document.querySelectorAll('#bBtns .btn')].map(b=>b.getBoundingClientRect().right))"); check("lesson buttons fit at %d" % w, r <= w, r); p.context.close()

def keys():
    """keyboard and screen readers"""
    p = page({"ot_lv": 1}); p.evaluate("()=>{__t.showTab('basics');__t.openLesson(0,0)}"); p.wait_for_selector("[data-li=back]"); p.focus("[data-li=back]"); p.keyboard.press("Enter"); p.wait_for_timeout(250)
    check("Enter on the intro's Back button goes back", p.is_visible("#bList") and not p.is_visible("#bLesson"), txt(p, "#tab-basics")[:60])
    act = lambda q: q.evaluate("()=>{const a=document.activeElement;return a===document.body?'body':a.id||a.dataset.sq||a.className||a.tagName}"); check("... and the keyboard isn't left at the top of the page", act(p) != "body", act(p)); p.context.close()
    p = page({"ot_hr": 895, "ot_prate": 895}); start(p); p.wait_for_function("()=>{try{return !!__ot.bsol()&&!__ot.bz().busy}catch(e){return false}}"); p.wait_for_timeout(200); m = p.evaluate("()=>{const s=__ot.bsol();return [s.from,s.to]}")
    p.keyboard.press("Shift"); p.focus('#bboard [data-sq="%s"]' % m[0]); p.keyboard.press("Enter"); p.wait_for_timeout(150); lab = p.get_attribute('#bboard [data-sq="%s"]' % m[1], "aria-label")
    check("squares you can move to say so", lab.endswith("legal move"), lab); p.focus('#bboard [data-sq="%s"]' % m[1]); p.keyboard.press("Enter"); p.wait_for_timeout(1400); check("after a move the keyboard stays on the board", act(p) != "body", act(p))
    p.evaluate("()=>{const B=__ot.bz();if(!B.done)document.querySelector('#bSkipR').focus()}"); p.context.close()
    p = page({"ot_hr": 895, "ot_prate": 895}); start(p); p.wait_for_selector("#bSkipR"); p.focus("#bSkipR"); p.keyboard.press("Enter"); p.wait_for_timeout(900); check("Skip by keyboard lands on the next puzzle's button", act(p) == "bSkipR", act(p))
    check("the page title names the screen", p.title().startswith("Rated puzzles"), p.title()); p.evaluate("__t.showTab('vision')"); p.wait_for_timeout(50); check("... and changes with it", p.title().startswith("Board vision"), p.title())
    s = p.evaluate("()=>[...document.querySelectorAll('#vMode button')].map(b=>b.getAttribute('aria-pressed')).join()"); p.click("#vMode button:nth-child(2)"); p.wait_for_timeout(50); s2 = p.evaluate("()=>[...document.querySelectorAll('#vMode button')].map(b=>b.getAttribute('aria-pressed')).join()")
    check("which option is on is said, not just coloured", (s, s2) == ("true,false", "false,true"), (s, s2)); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(50); check("Home keeps the site's own title", "Board vision" not in p.title(), p.title()); p.context.close()
    p = page({"ot_setup": None, "ot_hr": None, "ot_pro": None}); p.wait_for_timeout(900); n = p.evaluate("()=>[...document.querySelectorAll('#obDemo .sq')].map(x=>x.tabIndex).filter(x=>x>=0).length"); k = p.locator("#obDemo .sq").count(); check("the welcome board isn't 64 stops for the Tab key", k == 64 and n == 0, (k, n)); p.context.close()

def endgames():
    p = page(); ids = [x["id"] for x in p.evaluate("__p.endgList()")]; bad = []
    for i in ids:
        p.evaluate("i=>__p.endgOpen(i)", i)
        n = p.evaluate("()=>document.querySelectorAll('#yboard .pc').length"); m = txt(p, "#yMsg") + txt(p, "#tab-play")
        if n < 3 or "undefined" in m: bad.append((i, n))
    check("all 30 endgame positions open with their pieces on the board", len(ids) == 30 and not bad, (len(ids), bad))
    side = p.evaluate("()=>GAMES.endg.map(x=>{const g=new Chess(x.fen);return g.fen().split(' ')[1]===x.fen.split(' ')[1]&&new Chess().validate_fen(x.fen).valid})"); check("... and the right side to move", all(side), side)
    p.evaluate("__p.endgOpen('e_bn_mate')"); r = p.evaluate("()=>{const PL=__p.PL();PL.okm=40;PL.hold=0;PL.lose=0;const w=__t.endgEvalEnd();PL.over=false;__p.endgOpen('e_lucena');return w}"); check("a winning endgame isn't called a draw after 40 moves", r is False, r)
    r = p.evaluate("()=>{__p.endgOpen('e_philidor');const PL=__p.PL();PL.okm=40;PL.hold=0;PL.lose=0;return [__t.endgEvalEnd(),document.querySelector('#yMsg').innerText]}"); check("... and a drawn one still ends in a hold", r[0] is True and "Held!" in r[1], r); p.context.close()

def engine():
    p = page(); p.route("**/engine/**", lambda r: r.abort()); p.evaluate("__p.playOpen(new Chess().fen(),{col:'b',from:'home'})"); p.wait_for_selector('[data-pl="retry"]', timeout=9000)
    check("the computer didn't load: says so, with Try again", "didn't load" in txt(p, "#yMsg"), txt(p, "#yMsg")); check("... and it didn't make up a move", p.evaluate("__p.PL().g.history().length") == 0)
    p.unroute("**/engine/**"); p.click('[data-pl="retry"]'); p.wait_for_function("()=>__p.PL().g.history().length===1", timeout=25000); p.wait_for_timeout(200); check("... and it works once the connection is back", "They played" in txt(p, "#yMsg"), txt(p, "#yMsg")); p.context.close()

def skills():
    NEW = {"ot_pro": None, "ot_setup": None, "ot_trialseen": None, "ot_mins": None, "ot_tour": None}
    def take(ans, pro=True, n=24, seed=None):
        p = page(seed if seed is not None else {}); p.evaluate("()=>{__t.planGo;}"); p.evaluate("__t.openDiag('home')"); p.wait_for_function("()=>{const B=__ot.bz();return B&&B.diag&&B.cur}")
        for i in range(n): p.evaluate("w=>{__p.diagResult(w)}", ans(i, p.evaluate("__ot.bz().cur.rating"))); p.evaluate("()=>{const b=document.querySelector('#bDiagNext');if(b)b.click()}")
        return p
    p = take(lambda i, r: True); p.wait_for_selector("#skillsBody h1"); hr = get(p, "ot_hr"); check("24 of 24 with no rating scores far above 600", hr > 1900, hr); p.context.close()
    p = take(lambda i, r: False); p.wait_for_selector("#skillsBody h1"); t = txt(p, "#skillsBody"); check("0 of 24 starts at the very first level", get(p, "ot_lv") == 1 and "Start at Trailhead I " in t + " " and "Around your level" not in t, (get(p, "ot_lv"), t[:300])); p.context.close()
    p = take(lambda i, r: r < 1250); p.wait_for_selector("#skillsBody h1"); hr = get(p, "ot_hr"); check("someone who solves everything under 1250 lands near it", 1080 <= hr <= 1420, hr); p.context.close()
    p = take(lambda i, r: r < 900, seed={"ot_hr": 900, "ot_prate": 900}); p.wait_for_selector("#skillsBody h1"); check("a member who has a rating keeps it", get(p, "ot_hr") == 900, get(p, "ot_hr")); p.context.close()
    # stopped halfway
    p = take(lambda i, r: i % 2 == 0, n=10); p.reload(); p.wait_for_function("window.__t&&window.__p"); p.evaluate("__t.unlockApp()"); p.wait_for_timeout(300); p.evaluate("__t.openDiag('home')"); p.wait_for_function("()=>{const B=__ot.bz();return B&&B.diag&&B.cur}")
    q = p.evaluate("[__ot.bz().qn,document.querySelector('#bCrumb').innerText,document.querySelector('#bText').innerText]"); check("a skills test stopped halfway picks up where it was", q[0] == 10 and "11 of 24" in q[1] and "left off" in q[2], q); p.context.close()
    p = page(NEW); p.wait_for_selector('[data-ob="freetest"]'); p.click('[data-ob="freetest"]'); p.wait_for_function("()=>{const B=__ot.bz();return B&&B.diag&&B.cur}"); p.evaluate("()=>{for(let i=0;i<5;i++){__p.diagResult(true);document.querySelector('#bDiagNext').click()}}"); p.reload(); p.wait_for_timeout(900); t = p.evaluate("document.body.innerText"); check("a visitor who stopped sees how to finish it", "Finish your skills test (5 of 24 done)" in t, t[:300]); p.context.close()
    # the welcome questions
    def quiz(lv):
        p = page(NEW); p.click('#onb [data-ob="next"]'); p.click('[data-ob="site:none"]'); p.click('[data-ob="lv:%s"]' % lv); p.wait_for_timeout(300); return p
    p = quiz("new"); h = txt(p, "#onb h1"); check("new to chess: isn't offered a 24-question test", "What do you want most" in h, h); p.click('[data-ob="goal:zero"]'); p.wait_for_timeout(300); b = txt(p, '[data-ob="finish"]'); check("the plan's button says the free week comes next", b == "Start my free week", b); p.context.close()
    p = quiz("test"); p.click('[data-ob="goal:win"]'); p.wait_for_timeout(300); b = txt(p, '[data-ob="finish"]'); p.click('[data-ob="finish"]'); p.wait_for_function("()=>{const B=__ot.bz();return B&&B.diag&&B.cur}"); check("not sure of your level: goes straight to the free test, no card", "skills test" in b and not p.is_visible("#setup"), b); p.context.close()

def week():
    # fixed clock: Monday, January 11, 2027, 9 AM. Last week = January 4 to 10 (day numbers 20822 to 20828)
    mon = (dt.date(2027, 1, 4) - dt.date(1970, 1, 1)).days; at = dt.datetime(2027, 1, 11, 9, 0)
    wk = {str(mon - 3): {"p": [9, 12]}, str(mon): {"p": [14, 20], "t": 1, "m": {"fork": [5, 8], "pin": [1, 6]}}, str(mon + 2): {"l": 2, "t": 1}, str(mon + 6): {"p": [6, 8], "t": 1}}
    S = {"ot_wk": wk, "ot_rhist": [[mon - 2, 845], [mon + 3, 872]], "ot_hr": 872, "ot_prate": 872}
    p = page(S, at=at); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(300); t = txt(p, "#wkCard")
    check("Monday: Home looks back at last week", "Your week" in t and "Jan 4 to Jan 10" in t and "20 puzzles solved" in t and "71% right" in t and "9 the week before" in t and "3 times you finished Today's 10" in t and "2 new lessons" in t and "+27" in t and "845 to 872" in t, t)
    check("... and names the idea you missed most", "missed forks most: 5 of 8" in t and "Practice forks" in t, t)
    check("... three days ticked, and read out", p.evaluate("[document.querySelectorAll('#wkCard .on').length,document.querySelector('.wk-days').getAttribute('aria-label')]") == [3, "You trained on 3 days: Monday, Wednesday, Sunday"])
    check("... and fits a phone", p.evaluate("document.documentElement.scrollWidth") <= 390)
    p.screenshot(path=os.path.join(os.environ.get("SHOTS", "."), "week.png"), full_page=True) if os.environ.get("SHOTS") else None
    p.click('#wkCard [data-wk=""]'); p.wait_for_timeout(200); check("Got it closes it", txt(p, "#wkCard") == ""); p.reload(); p.wait_for_function("window.__t&&window.__p"); p.evaluate("__t.unlockApp()"); p.wait_for_timeout(400); check("... for good", txt(p, "#wkCard") == ""); p.context.close()
    p = page(S, at=dt.datetime(2027, 1, 14, 9, 0)); check("Thursday: no recap", txt(p, "#wkCard") == ""); p.context.close()
    p = page(dict(S, ot_wk={str(mon): {"l": 1}}), at=at); check("a week with one day trained: no recap", txt(p, "#wkCard") == ""); p.context.close()
    p = page({}, at=dt.datetime(2027, 1, 13, 9, 0)); p.evaluate("()=>{__t.planGo;}"); p.evaluate("__t.wkAdd('p',true,['fork'])"); p.evaluate("__t.wkAdd('p',false,['fork'])"); p.evaluate("__t.wkAdd('l')"); d = list(get(p, "ot_wk").values())[0]
    check("puzzles and lessons are counted for the day", d == {"p": [1, 2], "m": {"fork": [1, 2]}, "l": 1}, d); p.context.close()

def tryit():
    # the playable welcome board is a proposal: off unless the address has ?try=1
    N = {"ot_pro": None, "ot_setup": None, "ot_trialseen": None, "ot_mins": None, "ot_tour": None}
    p = page(N); p.wait_for_selector("#obDemo .sq"); check("the welcome board is the looping one unless ?try=1", p.evaluate("!document.querySelector('#obDemo.try')&&document.querySelector('#obDemo').getAttribute('aria-hidden')==='true'"))
    p.goto(URL + "?try=1"); p.wait_for_selector("#obDemo.try .sq"); tap = lambda q: (p.click('#obDemo [data-sq="%s"]' % q), p.wait_for_timeout(100))
    tap("d5"); tap("f6"); a = txt(p, "#obDemoCap"); tap("b6"); h = p.evaluate("(document.querySelector('#obDemo .hint')||{dataset:{}}).dataset.sq"); tap("c7"); p.wait_for_timeout(1500); tap("a8"); z = txt(p, "#obDemoCap")
    check("?try=1: a visitor plays the fork, with help after two misses", "the rook gets away" in a and h == "c7" and "You won a rook" in z, (a, h, z)); p.context.close()

PARTS = [week, tryit, review, goal, more, sticky, puzzles, sprint, learn, keys, endgames, engine, skills]
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for f in PARTS:
        if ONLY and f.__name__ not in ONLY: continue
        try: f()
        except Exception as e: check(f.__name__ + " ran to the end", False, str(e)[:300])
    check("no page errors", not errs, errs[:3]); b.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
