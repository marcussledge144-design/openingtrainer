"""The daily plan (Jan 1, 2027): yesterday's games, common mistakes and puzzles, in one set of 10.
- Yesterday's games are fetched once a day for a linked username and checked; the costliest moves become positions.
- Today's 10 is always 10 positions, mixed, and never names the idea before it is solved.
- No username, no games yesterday, the site down, no internet: the plan still works and says what happened.
- First-try results are counted honestly, set how hard tomorrow's puzzles are, and missed mistakes come back.
Run: python tests/plan.py [port]
"""
import os, sys, json, datetime as dt
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else str(info)[:600], flush=True)
    if not ok: fails.append(name)

def game(day, white, black, res, moves, tc="600", hour=18, site="https://lichess.org/abcd1234"):
    """One PGN that started `day` days ago at `hour` local time (the PGN itself is in UTC, as both sites send it)."""
    t = (dt.datetime.now().replace(hour=hour, minute=5, second=0, microsecond=0) - dt.timedelta(days=day)).astimezone(dt.timezone.utc)
    return ('[Event "Rated game"]\n[Site "%s"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n[UTCDate "%s"]\n[UTCTime "%s"]\n'
            '[WhiteElo "820"]\n[BlackElo "830"]\n[TimeControl "%s"]\n\n%s %s') % (site, white, black, res, t.strftime("%Y.%m.%d"), t.strftime("%H:%M:%S"), tc, moves, res)
# White drops the queen on move 4 (Qxe5+ would have won a pawn; Qg4 loses the queen to the d7 pawn's bishop)
HANG = "1. e4 e5 2. Qh5 Nc6 3. Nc3 d6 4. Qg5 Qxg5 5. Nf3 Qg6 6. d3 Nf6 7. Be2 Be7 8. O-O O-O 9. h3 Bd7 10. a3 a6"
# Black misses Scholar's mate
MATED = "1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7#"
# Black leaves the knight to be taken and never gets it back
KNIGHT = "1. e4 e5 2. Nf3 Nc6 3. Bb5 Nd4 4. Nxd4 Nf6 5. Nf3 a6 6. Ba4 b5 7. Bb3 d6 8. O-O Be7 9. d4 O-O 10. dxe5 dxe5"
# an illegal move in the middle (5... d6 leaves the king in check): the analysis can't read it, and the plan mustn't wait for it
BROKEN = "1. e4 e5 2. Nf3 Nc6 3. Bb5 Nd4 4. Nxd4 Nf6 5. Nf3 d6 6. O-O Be7 7. d4 O-O 8. dxe5 dxe5"
CLEAN = "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Be7 6. Re1 b5 7. Bb3 d6 8. c3 O-O"
YDAY = "\n\n".join([game(1, "Me", "maria", "0-1", HANG), game(1, "pieter", "Me", "1-0", KNIGHT, "300+3", 19), game(1, "Me", "sam", "1/2-1/2", CLEAN, "180", 20), game(1, "broken", "Me", "1-0", BROKEN, "600", 21), game(0, "Me", "today-only", "0-1", HANG, "600", 0), game(5, "Me", "older", "0-1", HANG)])

def seed(**kw):
    o = {"ot_setup": {"style": "classic", "level": "intermediate", "sound": False, "theme": "light"}, "ot_trialseen": "1", "ot_tour": "1", "ot_pro": True, "ot_hr": 820, "ot_elo": 820, "ot_goal": 1200, "ot_mins": 10}
    o.update(kw)
    return "(()=>{localStorage.clear();const o=%s;for(const k in o)localStorage.setItem(k,typeof o[k]==='string'?o[k]:JSON.stringify(o[k]))})()" % json.dumps(o)
LINK = {"ot_accts": {"lichess": "Me", "last": "lichess"}}

with sync_playwright() as pw:
    br = pw.chromium.launch()
    def page(w=390, h=844, auto=False, lichess=None, chesscom=None, **kw):
        c = br.new_context(viewport={"width": w, "height": h}, service_workers="block"); p = c.new_page(); p.errs = []; p.asked = []
        p.on("pageerror", lambda e: p.errs.append(str(e)))
        def sb(r):
            if "functions/v1/chesscom" in r.request.url and chesscom is not None:
                p.asked.append(r.request.url); s, b = chesscom(r.request.url); return r.fulfill(status=s, body=b, headers={"Access-Control-Allow-Origin": "*"})
            return r.abort()
        p.route("https://*.supabase.co/**", sb)
        def li(r):
            p.asked.append(r.request.url); s, b = lichess(r.request.url) if lichess else (404, "")
            return r.fulfill(status=s, body=b, headers={"Access-Control-Allow-Origin": "*"})
        p.route("https://lichess.org/**", li)
        if auto: p.add_init_script("window.__DP_AUTO=1")
        p.goto(URL); p.evaluate(seed(**kw)); p.reload(); p.wait_for_function("()=>!!(window.__t&&window.__p&&window.__p.dpMix)"); p.evaluate("__t.unlockApp()"); p.evaluate("__p.homeRender()")
        return p
    txt = lambda p: p.inner_text("#weekPlan")
    games_row = lambda p: p.inner_text("#weekPlan .dp-mix li:first-child")
    def start(p):
        p.evaluate("__p.homeRender()"); p.click("#weekPlan [data-dpgo]"); p.wait_for_function("__t.BZ()&&__t.BZ().daily", timeout=15000); p.wait_for_timeout(200)
    # solve (or miss first, then solve) the position on the board, without waiting for the animations
    SOLVE = """(miss)=>{const B=__t.BZ();if(!B.cur)return null;const t=B.cur.title||"",own=!!B.cur.bid,crumb=document.querySelector('#bCrumb .crumb').textContent;if(miss)B.missed=true;__t.got('ok');
      const after=document.querySelector('#bCrumb .crumb').textContent;const quiz=!!document.querySelector('#bMsg [data-se]'),r={t,own,crumb,after,quiz,all:!!B.doneAll,right:B.right};if(!B.doneAll){clearTimeout(B.t);const n=document.querySelector('#bNextItem');if(n)n.click()}return r}"""

    # 1. nothing linked: a full plan anyway, and a way to add a username
    p = page(); t = txt(p)
    check("no username: the plan shows its three parts", "Today's plan" in t and "Common mistakes" in t and "Puzzles" in t, t)
    check("no username: offers to add one", p.locator("#weekPlan [data-go2=leaks]").count() == 1, t)
    check("the plan is right under the rating on a phone", p.evaluate("document.querySelector('#weekPlan').previousElementSibling.classList.contains('climb-h')"))
    check("one ink button on Home", p.evaluate("[...document.querySelectorAll('#tab-home .btn.primary')].filter(b=>b.offsetParent).length") == 1, p.evaluate("[...document.querySelectorAll('#tab-home .btn.primary')].filter(b=>b.offsetParent).map(b=>b.textContent)"))
    M = p.evaluate("__p.dpMix()"); start(p)
    n = p.evaluate("[__t.BZ().need,new Set([__t.BZ().cur,...__t.BZ().queue].map(x=>x.id||x.bid)).size]")
    check("always 10 different positions", n == [10, 10], [n, M])
    rt = p.evaluate("[__t.BZ().cur,...__t.BZ().queue].map(x=>x.rating).filter(Boolean)"); tg = p.evaluate("__p.dpTarget()")
    check("puzzles sit a little under the member's rating", tg == 670 and sum(1 for x in rt if abs(x - tg) <= 150) >= 6, [tg, rt])
    res = [p.evaluate(SOLVE, i in (0, 1, 2)) for i in range(13)]
    check("the idea isn't named before it's solved", all(r["crumb"] == "Mixed ideas" for r in res), [r["crumb"] for r in res])
    check("the idea is named once it's solved", any(r["t"] and r["t"] in r["after"] for r in res), [(r["t"], r["after"]) for r in res])
    asked = [r for r in res if r["quiz"]]
    check("the quick check's answer isn't on screen above it", all(r["t"] not in r["after"] for r in asked), asked)
    end = p.inner_text("#bMsg")
    check("three missed: the end says 7 of 10 first try", res[-1]["all"] and "7 of 10 right first try" in end, [res[-1], end])
    check("the end gives one thing to do in the next game", "In your next game: If " in end, end)
    check("a hard day makes tomorrow's puzzles easier or leaves them", p.evaluate("__p.dpState().adj") in (-60, 0), p.evaluate("__p.dpState()"))
    p.evaluate("__t.showTab('home')"); p.wait_for_timeout(200); t = txt(p)
    check("done: the plan says so with the score and has no start button", "Today's 10 is done: 7 of 10 right first try" in t and p.locator("#weekPlan [data-dpgo]").count() == 0, t)
    check("done: still one ink button, the next lesson", p.evaluate("[...document.querySelectorAll('#tab-home .btn.primary')].filter(b=>b.offsetParent).length") == 1)
    check("no page errors (no username)", not p.errs, p.errs); p.context.close()

    # 2. a perfect day moves the puzzles up
    p = page(ot_hr=1100); start(p)
    for i in range(10): r = p.evaluate(SOLVE, False)
    check("a perfect day: 10 of 10, and tomorrow's puzzles go up", r["all"] and "10 of 10 right first try" in p.inner_text("#bMsg") and p.evaluate("__p.dpState().adj") == 40 and p.evaluate("__p.dpTarget()") == 990, [p.inner_text("#bMsg"), p.evaluate("__p.dpState()")]); p.context.close()

    # 3. yesterday's games, fetched and checked by the app itself, the way a member gets it
    p = page(auto=True, lichess=lambda u: (200, YDAY), **LINK)
    p.wait_for_function("/Finding your costliest|Looking for new games|Your costliest moves against/.test(document.querySelector('#weekPlan').innerText)", timeout=15000)
    p.wait_for_function("__p.dpState().fin===1", timeout=90000); p.wait_for_timeout(300)
    D = p.evaluate("__p.dpState()"); B = p.evaluate("JSON.parse(localStorage.ot_blunders||'[]')"); t = txt(p)
    check("asks Lichess once, for the last week only", len(p.asked) == 1 and "since=" in p.asked[0], p.asked)
    check("counts yesterday's games only", [D["n"], D["w"], D["l"], D["dr"]] == [4, 0, 3, 1], D)
    check("finds 1 to 3 positions, none from today or last week", 1 <= len(D["ids"]) <= 3 and all(b["opp"] in ("maria", "pieter", "sam") for b in B), B)
    check("finds the lost queen", any(b["opp"] == "maria" and b["played"] == "Qg5" and b["habit"] == "hung" for b in B), B)
    check("the better moves don't include the one played", all(b["accept"] and b["played"] not in b["accept"] for b in B), B)
    check("the card names the day, the games and the move", "4 games yesterday: 3 lost and 1 drawn" in t and "Yesterday's games" in t and "You played" in t and "maria" in t, t)
    check("the card shows the position", p.evaluate("!!document.querySelector('#weekPlan .dp-top .mb .pc')"))
    check("the rule to watch for matches the mistake", p.evaluate("__p.dpRule()") == "If I've picked a move, then I check what could take that piece before I let go of it.", p.evaluate("[__p.dpRule(),__p.dpHabits()]"))
    k = len(D["ids"]); start(p); q = p.evaluate("[__t.BZ().cur,...__t.BZ().queue].map(x=>x.bid||null)")
    check("yesterday's positions are in today's set of 10", len(q) == 10 and len([x for x in q if x in D["ids"]]) == k, q)
    res = []
    for i in range(14):
        own = p.evaluate("!!__t.BZ().cur.bid"); first = p.evaluate("__t.BZ().cur.bid") if own else None
        miss = own and not any(r.get("m") for r in res); r = p.evaluate(SOLVE, miss); r["m"] = miss; r["id"] = first; res.append(r)
        if r["all"]: break
    missed = [r["id"] for r in res if r["m"]][0]
    check("a missed mistake comes back in the same set", [r["id"] for r in res].count(missed) == 2, [r["id"] for r in res])
    B = {b["id"]: b for b in p.evaluate("JSON.parse(localStorage.ot_blunders)")}
    check("each of them is due again tomorrow", all(0.9 < (B[i]["due"] - p.evaluate("Date.now()")) / 864e5 < 1.1 and B[i]["box"] == 1 for i in D["ids"]), B)
    p.evaluate("__t.showTab('home')"); p.wait_for_timeout(200)
    check("done: says how many come back tomorrow", "back tomorrow" in txt(p), txt(p))
    p.reload(); p.wait_for_function("()=>!!(window.__p&&window.__p.dpMix)"); p.wait_for_timeout(2500)
    check("doesn't ask again the same day", len(p.asked) == 1, p.asked)
    # the next day, nothing new played: the same games aren't used twice and the old positions are due as common mistakes
    p.evaluate("(()=>{const d=JSON.parse(localStorage.ot_day);d.d='2000-1-1';localStorage.ot_day=JSON.stringify(d);localStorage.ot_daily='{\"last\":null,\"streak\":0}';const b=JSON.parse(localStorage.ot_blunders);b.forEach(x=>x.due=0);localStorage.ot_blunders=JSON.stringify(b)})()")
    p.reload(); p.wait_for_function("()=>!!(window.__p&&window.__p.dpMix)"); p.wait_for_function("__p.dpState().st==='none'", timeout=15000); p.wait_for_timeout(200)
    M = p.evaluate("__p.dpMix()")
    check("the next day: the same games aren't used twice", len(M["games"]) == 0 and len(M["own"]) == k and "Nothing new yet" in games_row(p), [M, games_row(p)])
    check("no page errors (linked account)", not p.errs, p.errs); p.context.close()

    # 4. no games yesterday: the latest day is used, and named
    p = page(**LINK); p.evaluate("g=>{__p.dpTake(g,'Me')}", game(3, "Me", "maria", "0-1", HANG)); D = p.evaluate("__p.dpRun()"); p.evaluate("__p.homeRender()")
    day = (dt.datetime.now() - dt.timedelta(days=3)).strftime("%A")
    check("no games yesterday: uses the last day with games and names it", D["fin"] == 1 and (day + "'s games") in games_row(p), games_row(p)); p.context.close()
    # a clean day
    p = page(**LINK); p.evaluate("g=>{__p.dpTake(g,'Me')}", game(1, "Me", "sam", "1-0", CLEAN)); D = p.evaluate("__p.dpRun()"); p.evaluate("__p.homeRender()")
    check("a clean day is praised, not padded", D["fin"] == 1 and D["ids"] == [] and "No big mistakes in 1 game" in games_row(p), [D, games_row(p)]); p.context.close()
    # a short game can't be checked, and mustn't leave the card waiting
    p = page(**LINK); n = p.evaluate("g=>__p.dpTake(g,'Me')", game(1, "foe", "Me", "1-0", MATED))
    check("a very short game never leaves the plan waiting", n == 0 and "checked" not in games_row(p), [n, games_row(p)]); p.context.close()

    # 5. Chess.com: this month's file, and last month's only when the week reaches into it
    now = dt.datetime.now(dt.timezone.utc); months = {now.strftime("%Y/%m"), (now - dt.timedelta(days=8)).strftime("%Y/%m")}
    p = page(chesscom=lambda u: (200, game(1, "Me", "maria", "0-1", HANG, site="Chess.com")) if now.strftime("%Y%%2F%m") in u or len(months) > 1 and (now - dt.timedelta(days=8)).strftime("%Y%%2F%m") not in u else (404, ""), **{"ot_accts": {"chesscom": "Me", "last": "chesscom"}})
    p.evaluate("__p.dpCheck()"); D = p.evaluate("__p.dpRun()")
    check("Chess.com: reads %d monthly file(s)" % len(months), len(p.asked) == len(months) and D["n"] >= 1, [p.asked, D]); p.context.close()

    # 6. the site is down: said plainly, and the rest of the plan still runs
    p = page(lichess=lambda u: (503, ""), **LINK); p.evaluate("__p.dpCheck()"); p.wait_for_timeout(300); p.evaluate("__p.homeRender()")
    check("site down: says so", "Couldn't reach Lichess" in games_row(p), games_row(p)); start(p)
    check("site down: Today's 10 still has 10 positions", p.evaluate("__t.BZ().need") == 10); p.context.close()
    # no internet for the puzzles
    p = page(); p.route("**/puzzles/**", lambda r: r.abort()); p.evaluate("()=>{const L=__p.LPC();Object.keys(L).forEach(k=>delete L[k])}"); p.click("#weekPlan [data-dpgo]"); p.wait_for_timeout(1200)
    check("no internet: a plain message and the button still works", "Couldn't load today's puzzles" in txt(p) and p.locator("#weekPlan [data-dpgo]").is_enabled(), txt(p)); p.context.close()

    # 7. started before the check was done: yesterday's positions still get into the set
    p = page(**LINK); p.evaluate("g=>{__p.dpTake(g,'Me')}", game(1, "Me", "maria", "0-1", HANG)); start(p); p.evaluate("__p.dpRun()"); p.wait_for_timeout(300)
    q = p.evaluate("[__t.BZ().cur,...__t.BZ().queue].map(x=>x.bid||null)")
    check("started early: the finished check still reaches the set, which stays at 10", len(q) == 10 and sum(1 for x in q if x) >= 1, q); p.context.close()

    # 7b. the quick check after a puzzle: the idea shows above the board once it's answered, not before; a camp check doesn't name ideas either
    p = page(); start(p)
    got = p.evaluate("""()=>{const B=__t.BZ(),c=B.cur;c.title='Forks';c.puz=true;delete c.bid;c.seAsked=0;__t.got('ok');clearTimeout(B.t);const cr=()=>document.querySelector('#bCrumb .crumb').textContent,a=cr(),q=document.querySelector('#bMsg [data-se]');q.click();return [a,!!q,cr()]}""")
    check("quick check: the idea appears above the board only after you answer", got[1] and "Forks" not in got[0] and "Forks" in got[2], got)
    p.evaluate("()=>{__t.showTab('basics')}"); p.evaluate("()=>{__p.openCamp(0)}"); p.wait_for_function("()=>__t.BZ()&&__t.BZ().check", timeout=15000); p.wait_for_timeout(300)
    got = p.evaluate("()=>[__t.BZ().cur.title,document.querySelector('#bCrumb .crumb').textContent]")
    check("a camp check doesn't name the idea above the board", bool(got[0]) and got[0] not in got[1], got); p.context.close()

    # 8. a brand-new beginner: the first lesson leads, and wide screens put the plan at the top of the second column
    p = page(1280, 800, ot_setup={"style": "classic", "level": "beginner", "sound": False, "theme": "light"}, ot_hr=400)
    b = p.evaluate("[...document.querySelectorAll('#tab-home .btn.primary')].filter(b=>b.offsetParent).map(b=>b.textContent)")
    check("new beginner: the lesson is the one ink button", len(b) == 1 and "today" not in b[0].lower(), b)
    check("wide screen: the plan tops the second column", p.evaluate("(()=>{const w=document.querySelector('#weekPlan').getBoundingClientRect(),s=document.querySelector('#homeSplits').getBoundingClientRect(),r=document.querySelector('#runPanel').getBoundingClientRect();return w.left>r.right-1&&w.bottom<=s.top+1})()"))
    # minutes a day change what comes after the 10, every day of the week
    days = p.evaluate("""()=>{const D=Date,out=[];for(let i=0;i<7;i++){window.Date=class extends D{constructor(...a){if(a.length)super(...a);else super(D.now()+i*864e5)}};for(const m of [5,10,20,30]){localStorage.ot_mins=m;__p.homeRender();out.push([i,m,[...document.querySelectorAll('#weekPlan .wp-today li')].map(x=>x.innerText.replace(/\\s+/g,' ')).join('; ')])}}window.Date=D;localStorage.ot_mins=10;__p.homeRender();return out}""")
    check("30 minutes a day gives more to do than 5, on every weekday", all(days[i * 4 + 3][2] and days[i * 4 + 3][2] != days[i * 4][2] for i in range(7)), days)
    p.evaluate("document.querySelector('#weekPlan details').open=true"); p.wait_for_timeout(50)
    p.set_viewport_size({"width": 390, "height": 844}); p.wait_for_timeout(300)
    check("turning the screen keeps one plan", p.locator("#weekPlan").count() == 1 and p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    check("no page errors (beginner)", not p.errs, p.errs); p.context.close()
    br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
