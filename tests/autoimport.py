"""Prompt 21: a member's rating and games update by themselves when the app opens or comes back.
Lichess and Chess.com are faked here; nothing leaves the machine.
  py tests/autoimport.py [port] [page]"""
import sys, json, re, datetime as dt
from playwright.sync_api import sync_playwright
A = [a for a in sys.argv[1:] if not a.startswith("-")]; URL = "http://127.0.0.1:%s/%s" % (next((a for a in A if a.isdigit()), "8765"), next((a for a in A if not a.isdigit()), "test.html")); fails = []
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else " " + str(info)[:500]), flush=True)
    if not ok: fails.append(name)
NOW = dt.datetime.now(dt.timezone.utc); MOVES = "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Be7 6. Re1 b5 7. Bb3 d6 8. c3 O-O"
def game(hours, opp, elo, tc="600", extra="", me="Me"):
    t = NOW - dt.timedelta(hours=hours); d, h = t.strftime("%Y.%m.%d"), t.strftime("%H:%M:%S")
    return '[Event "Rated game"]\n[Site "x"]\n[White "%s"]\n[Black "%s"]\n[Result "1-0"]\n[UTCDate "%s"]\n[UTCTime "%s"]\n[WhiteElo "%s"]\n[BlackElo "830"]\n[TimeControl "%s"]\n[EndDate "%s"]\n[EndTime "%s"]\n%s\n%s 1-0' % (me, opp, d, h, elo, tc, d, h, extra, MOVES)
OK = {"Access-Control-Allow-Origin": "*"}
class Lichess:
    def __init__(s, rapid=870, games=None, n=40): s.rapid, s.games, s.n, s.asked, s.down, s.gone, s.hold, s.held, s.shy = rapid, games or [game(1, "newfriend", 862), game(30, "older", 820)], n, [], False, False, False, [], False
    def __call__(s, r):
        s.asked.append("games" if "/games/" in r.request.url else "rating")
        if s.hold: s.held.append(r); return
        s.answer(r)
    def answer(s, r):
        u = r.request.url
        if s.down: return r.abort()
        if s.gone: return r.fulfill(status=404, body="{}", headers=OK)
        if "/games/" in u: return r.fulfill(status=404 if s.shy else 200, body="\n\n".join(s.games), headers=OK)
        r.fulfill(status=200, body=json.dumps({"perfs": {"rapid": {"rating": s.rapid, "games": s.n}, "blitz": {"rating": 700, "games": 90}}}), headers=OK)
    def release(s): h, s.held, s.hold = s.held, [], False; [s.answer(r) for r in h]
    def n_games(s): return s.asked.count("games")
class ChessCom:
    def __init__(s, stats, games): s.stats, s.games, s.asked = stats, games, []
    def __call__(s, r):
        u = r.request.url
        if "functions/v1/chesscom" not in u: return r.abort()
        s.asked.append(u); m = NOW.strftime("%Y/%m")
        if "stats" in u: return r.fulfill(status=200, body=json.dumps(s.stats), headers=OK)
        if "archives" in u: return r.fulfill(status=200, body=json.dumps({"archives": ["https://api.chess.com/pub/player/me/games/2026/11", "https://api.chess.com/pub/player/me/games/" + m]}), headers=OK)
        r.fulfill(status=200, body="\n\n".join(s.games) if m in u.replace("%2F", "/") else game(1500, "ancient", 700), headers=OK)
LI = {"ot_accts": {"lichess": "Me", "last": "lichess"}}; CC = {"ot_accts": {"chesscom": "Me", "last": "chesscom"}}
def rated(site, r, hours=20, u="Me"): return {"ot_ratings": {"site": site, "u": u, "at": int((NOW - dt.timedelta(hours=hours)).timestamp() * 1000), "r": {"rapid": {"r": r, "n": 40, "prov": False}}}}

with sync_playwright() as pw:
    b = pw.chromium.launch(); errs = []
    def page(li=None, cc=None, auto=True, dp=False, tour=False, pro=True, w=390, wait=True, **kw):
        c = b.new_context(viewport={"width": w, "height": 844}, service_workers="block"); p = c.new_page(); p.set_default_timeout(9000); p.on("pageerror", lambda e: errs.append(str(e)))
        p.route("https://*.supabase.co/**", cc or (lambda r: r.abort())); p.route("https://lichess.org/**", li or (lambda r: r.abort()))
        o = {"ot_setup": {"style": "classic", "level": "intermediate", "sound": False, "theme": "light"}, "ot_trialseen": "1", "ot_tour": "1", "ot_pro": pro, "ot_hr": 820, "ot_elo": 820, "ot_goal": 1250, "ot_lv": 9, "ot_mins": 10}; o.update(kw)
        p.goto(URL); p.evaluate("o=>{localStorage.clear();for(const k in o)localStorage.setItem(k,JSON.stringify(o[k]))}", o)
        if auto: p.add_init_script("window.__AI_AUTO=1;" + ("window.__DP_AUTO=1;" if dp else "") + ("window.__TOUR_TEST=1;" if tour else ""))
        p.reload(); p.wait_for_function("window.__t&&window.__p")
        if wait: p.wait_for_timeout(2600)
        return p
    get = lambda p, k: p.evaluate("k=>JSON.parse(localStorage.getItem(k)||'null')", k); home = lambda p: p.inner_text("#runPanel .climb-h"); src = lambda p: p.evaluate("()=>{const e=document.querySelector('#rateSrc');return e&&e.offsetParent?e.textContent:''}")
    shut = lambda p: p.context.close()

    li = Lichess(); p = page(li, **LI, **rated("lichess", 820))
    check("a new rating is on Home without a tap", "870" in home(p), home(p)); check("... with where it's from and when", src(p) == "Your Lichess rapid rating, checked just now.", src(p))
    check("the Learn level and the goal are left alone", get(p, "ot_lv") == 9 and get(p, "ot_goal") == 1250, (get(p, "ot_lv"), get(p, "ot_goal")))
    p.click('#homeSplits [data-go="leaks"]') if p.is_visible('#homeSplits [data-go="leaks"]') else p.evaluate("__t.showTab('leaks')"); t = p.inner_text("#leakOut")
    check("Review opens with the new game already listed, and doesn't fetch again", "newfriend" in t and li.n_games() == 1, (t[:160], li.asked)); shut(p)

    li = Lichess(rapid=820); p = page(li, **dict(LI, ot_hr=851, ot_prate=851, ot_pn=30), **rated("lichess", 820))
    check("same rating as before: what puzzles added stays", "851" in home(p) and get(p, "ot_hr") == 851, home(p)); check("... and the line says so", src(p) == "Lichess rapid: 820, checked just now. Your puzzles count here too.", src(p))
    p.evaluate("__t.showTab('leaks')"); p.wait_for_timeout(300); p.evaluate("__t.showTab('home')"); check("... after a visit to Review too", get(p, "ot_hr") == 851, get(p, "ot_hr"))
    # a new game while the app was in the background
    li.rapid = 845; li.games.insert(0, game(0.1, "latest", 838)); wake = "()=>{document.dispatchEvent(new Event('visibilitychange'))}"
    p.evaluate(wake); p.wait_for_timeout(1500); check("back within 5 minutes: not asked again", li.n_games() == 1, li.asked)
    p.evaluate("()=>{__ai.st.last=Date.now()-301000}"); p.evaluate(wake); p.wait_for_timeout(2000); check("back after 5 minutes: the new rating is there", "845" in home(p) and li.n_games() == 2, (home(p), li.asked))
    p.evaluate("__t.showTab('leaks')"); check("... and the new game is in Review", "latest" in p.inner_text("#leakOut")); shut(p)

    # Chess.com: its stats page is behind, the newest game isn't
    day = int((NOW - dt.timedelta(hours=26)).timestamp()); st = {"chess_rapid": {"last": {"rating": 900, "date": day, "rd": 40}, "record": {"win": 20, "loss": 20, "draw": 1}}, "chess_blitz": {"last": {"rating": 650, "date": day, "rd": 40}, "record": {"win": 50, "loss": 50, "draw": 1}}}
    cc = ChessCom(st, [game(40, "old", 895), game(2, "fresh", 915, "900+10"), game(1, "odd", 1500, "600", '[Variant "Chess960"]\n'), game(0.5, "quick", 671, "180+2")]); p = page(cc=cc, **CC, **rated("chesscom", 900))
    R = get(p, "ot_ratings"); check("Chess.com behind: the newest game's rating is used", "915" in home(p) and R["r"]["rapid"]["r"] == 915, (home(p), R)); check("... each time control on its own, other variants skipped", R["r"]["blitz"]["r"] == 671 and R["r"]["rapid"]["n"] == 42, R)
    check("Chess.com is named", src(p) == "Your Chess.com rapid rating, checked just now.", src(p)); n = len(cc.asked); p.evaluate("()=>{__ai.st.last=0}"); p.evaluate(wake); p.wait_for_timeout(1500)
    check("a finished month isn't fetched twice", len(cc.asked) == n + 3, [u[-40:] for u in cc.asked]); shut(p)

    # trouble
    li = Lichess(); li.down = True; p = page(li, **LI, **rated("lichess", 820, 3)); check("site down: the rating stays and the line says when it was last checked", "820" in home(p) and src(p) == "Couldn't reach Lichess. Last checked 3 hours ago.", (home(p), src(p)))
    p.evaluate("__t.showTab('leaks')"); p.wait_for_timeout(900); check("... and Review explains what to do instead", "Couldn't reach Lichess from here" in p.evaluate("document.querySelector('#cnMsg').textContent"))
    li.down = False; p.evaluate("__t.showTab('home')"); p.evaluate("()=>{window.dispatchEvent(new Event('online'))}"); p.wait_for_timeout(2200); check("back online: it tries again at once", "870" in home(p) and "just now" in src(p), (home(p), src(p))); shut(p)
    li = Lichess(); li.gone = True; p = page(li, **LI, **rated("lichess", 820)); check("a name that no longer exists says so", src(p).startswith("No Lichess user named Me."), src(p)); shut(p)

    li = Lichess(); li.shy = True; p = page(li, **LI, **rated("lichess", 820)); check("a rating but no games (Lichess does this to browsers it takes for robots): the name isn't called wrong", "870" in home(p) and src(p) == "Your Lichess rapid rating, checked just now.", (home(p), src(p))); shut(p)

    # never in the way
    li = Lichess(); li.hold = True; p = page(li, tour=True, ot_tour=None, **LI, **rated("lichess", 820)); up = p.is_visible("#tour"); li.release(); p.wait_for_timeout(1200); a = home(p); p.click("[data-tour=skip]"); p.wait_for_timeout(900)
    check("the welcome tour is open: Home is redrawn once it's closed", up and "820" in a and "870" in home(p), (up, a, home(p))); shut(p)
    li = Lichess(); p = page(li, wait=False, **LI, **rated("lichess", 820)); p.evaluate("__t.showTab('puzzles')"); p.wait_for_timeout(2500); a = list(li.asked); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(2600)
    check("busy when it opens: waits, then updates on Home", a == [] and "870" in home(p), (a, home(p))); shut(p)
    li = Lichess(); li.hold = True; p = page(li, **LI, **rated("lichess", 820)); p.evaluate("__t.showTab('puzzles')"); li.release(); p.wait_for_timeout(1200); v = p.evaluate("document.querySelector('#pgnIn').value.length"); p.evaluate("__t.showTab('home')"); p.wait_for_timeout(2300)
    check("busy when the games arrive: they're read afterwards", v == 0 and "870" in home(p), (v, home(p))); shut(p)
    li = Lichess(); li.hold = True; p = page(li, **LI, **rated("lichess", 820)); p.evaluate("__t.showTab('leaks')"); m = p.evaluate("document.querySelector('#cnMsg').textContent"); li.release(); p.wait_for_function("()=>document.querySelector('#leakOut').innerText.includes('newfriend')")
    check("Review opened halfway joins the same import", m == "Importing…" and li.n_games() == 1, (m, li.asked)); shut(p)
    li = Lichess(); li.hold = True; p = page(li, **LI, **rated("lichess", 820)); p.evaluate("()=>{localStorage.ot_accts='{}'}"); li.release(); p.wait_for_timeout(800); check("a name removed halfway stays removed", get(p, "ot_accts") == {} and get(p, "ot_hr") == 820, get(p, "ot_accts")); shut(p)
    for name, kw in (("nothing linked", {}), ("not a member", dict(LI, pro=False))):
        li = Lichess(); p = page(li, **kw); check("%s: nothing is fetched" % name, li.asked == [] and (name != "nothing linked" or src(p) == ""), li.asked); shut(p)
    li = Lichess(); cc = ChessCom(st, [game(2, "fresh", 915)]); p = page(li, cc, ot_accts={"lichess": "Me", "chesscom": "Me", "last": "chesscom"}); check("both linked: the one used last", li.asked == [] and "915" in home(p), (li.asked, home(p))); shut(p)

    # shared with the daily plan, and light on the phone
    li = Lichess(games=[game(24 + i, "opp%d" % i, 820) for i in range(50)]); p = page(li, dp=True, **LI, **rated("lichess", 820)); p.wait_for_timeout(1500)
    check("the daily plan uses the same games: one request", li.n_games() == 1 and get(p, "ot_day").get("st") in ("ok", "none"), (li.asked, get(p, "ot_day"))); q = p.evaluate("()=>__ai.gst.q.length"); p.evaluate("__t.showTab('leaks')"); p.wait_for_timeout(200); q2 = p.evaluate("()=>__ai.gst.q.length")
    check("ten games at most wait in the background until Review is opened", q <= 10 and q2 > 30, (q, q2)); shut(p)
    # a big import on a phone 4 times slower: the page must not lock up (2.1 s before the work was split into steps, 0.2 s after; the limit is loose because GitHub's machines are slow)
    li = Lichess(games=[game(24 + i, "opp%d" % i, 820) for i in range(700)]); li.hold = True; p = page(li, **LI, **rated("lichess", 820)); p.evaluate("()=>{window.lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>lt.push(Math.round(e.duration)))).observe({type:'longtask'})}")
    p.context.new_cdp_session(p).send("Emulation.setCPUThrottlingRate", {"rate": 4}); li.release(); p.wait_for_function("()=>__ai.cni.done", timeout=30000); p.wait_for_timeout(600); t = p.evaluate("lt")
    check("700 games on a slow phone: no long freeze", max(t or [0]) < 700, t); shut(p)
    # linking a new name still sets the level from the rating
    li = Lichess(rapid=1500); p = page(li, auto=False); p.evaluate("__t.showTab('leaks')"); p.fill("#cnUser", "Me"); p.click("#cnGo"); p.wait_for_function("()=>document.querySelector('#leakOut').innerText.includes('newfriend')"); check("linking a name for the first time still sets the rating and level", get(p, "ot_hr") == 1500 and get(p, "ot_lv") > 9, (get(p, "ot_hr"), get(p, "ot_lv"))); shut(p)
    check("no page errors", not errs, errs[:3]); b.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
