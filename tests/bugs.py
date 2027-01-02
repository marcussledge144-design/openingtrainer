"""Bugs found and fixed on Dec 28, 2026, kept as checks so they don't come back. Nothing leaves the machine: the backend and Lichess are faked.
  py tests/bugs.py [port]"""
import sys, json, base64, time, datetime as dt
from playwright.sync_api import sync_playwright
PORT = next((a for a in sys.argv[1:] if a.isdigit()), "8765"); URL = "http://127.0.0.1:%s/test.html" % PORT; fails = []
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + str(extra)[:400]) if extra != "" and not ok else ""), flush=True)
    if not ok: fails.append(name)
SEED = {"ot_setup": json.dumps({"style": "classic", "level": "beginner", "sound": False, "theme": "light"}), "ot_pro": "true", "ot_trialseen": "1", "ot_tour": "1", "ot_hr": "891"}
def game(w, b, res, moves, t):
    return '[Event "Rated"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n[UTCDate "2026.12.20"]\n[UTCTime "%s"]\n[WhiteElo "900"]\n[BlackElo "900"]\n[TimeControl "600+0"]\n\n%s %s\n' % (w, b, res, t, moves, res)
G1 = game("testplayer", "alpha", "1-0", "1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. c3 Nf6 5. d4 exd4 6. cxd4 Bb4+ 7. Nc3 Nxe4 8. O-O Bxc3 9. d5 Bf6 10. Re1 Ne7", "12:00:00")
G2 = game("beta", "testplayer", "1-0", "1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7#", "11:00:00")
# how far each piece's ink is from the bottom and the sides of its square, as a share of the square
INK = """async b=>{const im=new Image();im.src='data:image/png;base64,'+b;await im.decode();const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d');x.drawImage(im,0,0);const q=im.width/8,out=[];
for(const [n,r,f] of [['r',0,0],['n',0,1],['b',0,2],['q',0,3],['k',0,4],['p',1,4],['R',7,0],['N',7,1],['Q',7,3],['K',7,4],['P',6,4]]){const d=x.getImageData(Math.round(f*q)+3,Math.round(r*q)+3,Math.floor(q)-6,Math.floor(q)-6),w=d.width,h=d.height,k0=8*w*4+16,bg=[...d.data.slice(k0,k0+3)];let L=w,R=0,B=0;
for(let j=0;j<h;j++)for(let i=0;i<w;i++){const k=(j*w+i)*4;if(Math.abs(d.data[k]-bg[0])+Math.abs(d.data[k+1]-bg[1])+Math.abs(d.data[k+2]-bg[2])>150){if(i<L)L=i;if(i>R)R=i;if(j>B)B=j}}
out.push({n,left:L/w,right:1-R/w,bottom:1-B/h})}return out}"""

with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    def page(w=1280, h=900, extra=None, at=None, tz="America/Los_Angeles", scale=1):
        c = b.new_context(viewport={"width": w, "height": h}, timezone_id=tz, device_scale_factor=scale); pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://*.supabase.co/**", lambda r: r.abort())
        pg.route("https://lichess.org/**", lambda r: r.fulfill(status=200, body=(G1 + "\n\n" + G2) if "api/games" in r.request.url else json.dumps({"perfs": {}}), headers={"Access-Control-Allow-Origin": "*"},
                 content_type="application/x-chess-pgn" if "api/games" in r.request.url else "application/json"))
        if at: pg.clock.install(time=at)
        pg.goto(URL); pg.evaluate("d=>{localStorage.clear();for(const k in d)localStorage.setItem(k,d[k])}", dict(SEED, **(extra or {}))); pg.reload(); pg.wait_for_function("window.__t&&window.__p"); pg.wait_for_timeout(700); return pg
    tap = lambda pg, bd, sq: pg.evaluate("([b,s])=>document.querySelector(b+' .sq[data-sq=\"'+s+'\"]').click()", [bd, sq])
    txt = lambda pg, s: pg.evaluate("s=>{const e=document.querySelector(s);return e?e.innerText.replace(/\\s+/g,' '):''}", s)

    # pieces stand on one line near the bottom of the square, centered left to right
    pg = page(390, 844, scale=2); pg.evaluate("__t.openTrainer('italian')"); pg.wait_for_timeout(700)
    pg.add_style_tag(content=".coord,.bd-ov{display:none!important}#board{border-radius:0!important;border:0!important;box-shadow:none!important}")
    ink = pg.evaluate(INK, base64.b64encode(pg.locator("#board").screenshot()).decode()); sides = [[i["bottom"] for i in ink if i["n"].isupper() == w] for w in (True, False)]   # white pieces have a dark outline, so each color is its own line
    check("pieces stand near the bottom of their square, all on one line", all(.02 <= v <= .16 for s in sides for v in s) and all(max(s) - min(s) <= .045 for s in sides), ink)
    check("pieces are centered left to right", all(abs(i["left"] - i["right"]) <= .07 for i in ink), ink)

    # a slow course file doesn't pull you back into a lesson you already left
    def slow(r): time.sleep(1); r.continue_()
    pg.route("**/openings/scotch.json*", slow); pg.evaluate("()=>{__t.showTab('openings');__t.openTrainer('scotch');setTimeout(()=>__t.showTab('home'),150)}"); pg.wait_for_timeout(2200)
    check("leaving before an opening has loaded keeps you where you went", pg.evaluate("()=>!document.querySelector('#trainer').classList.contains('on')&&!document.querySelector('#tab-home').hidden"))
    pg.context.close()

    # rated puzzles: Show answer, then Next at once
    pg = page(); pg.evaluate("__t.showTab('puzzles')"); pg.click("#pStartRated"); pg.wait_for_function("()=>{const z=__t.BZ();return z.cur&&z.cur.moves&&z.ply===1&&!z.busy}")
    w = pg.evaluate("()=>{const z=__t.BZ(),g=z.game;for(const m of g.moves({verbose:true})){if(m.from+m.to!==z.cur.moves[z.ply].slice(0,4)&&!m.promotion){g.move(m);const x=g.in_checkmate();g.undo();if(!x)return [m.from,m.to]}}}")
    tap(pg, "#bboard", w[0]); tap(pg, "#bboard", w[1]); pg.wait_for_selector("#bShowSol", timeout=6000); old = pg.evaluate("__t.BZ().cur.id")
    pg.click("#bShowSol"); pg.wait_for_timeout(100); pg.click("#bNextItem"); pg.wait_for_function("o=>{const z=__t.BZ();return z.cur&&z.cur.id!==o&&z.ply===1&&!z.busy}", arg=old); pg.wait_for_timeout(1500)
    z = pg.evaluate("()=>{const z=__t.BZ();return {ply:z.ply,mine:z.game.turn()===z.userColor,last:z.last&&z.last.from+z.last.to,first:z.cur.moves[0].slice(0,4)}}")
    check("the old answer doesn't play on inside the next puzzle", z["ply"] == 1 and z["mine"] and z["last"] == z["first"], z)

    # leaving a lesson stops its timers
    pg.evaluate("()=>__p.openNode(3,5)"); pg.wait_for_timeout(200)
    if pg.is_visible('#lintro [data-li="go"]'): pg.click('#lintro [data-li="go"]')
    pg.evaluate("()=>__t.BZ().game.load('7k/8/8/6Q1/8/8/8/K7 w - - 0 1')"); tap(pg, "#bboard", "g5"); tap(pg, "#bboard", "g6"); pg.click("#bBack"); pg.evaluate("()=>__p.openNode(2,1)"); pg.wait_for_timeout(2300)
    if pg.is_visible('#lintro [data-li="go"]'): pg.click('#lintro [data-li="go"]')
    check("a drill you left doesn't restart inside the next lesson", pg.evaluate("()=>__t.BZ().l.kind") != "drill" and txt(pg, "#bTitle") == "Promotion", txt(pg, "#bTitle"))

    # game review: a practice game goes to the top of the list and the rows still open their own game
    pg.evaluate("__t.showTab('leaks')"); pg.fill("#cnUser", "testplayer"); pg.click("#cnGo"); pg.wait_for_selector("#leakOut [data-rg='1']", timeout=90000)
    row = lambda i: pg.evaluate("i=>document.querySelector('#leakOut [data-rg=\"'+i+'\"] b').innerText", str(i)); opp = lambda: pg.evaluate("__t.GR().cur.opp")
    pg.click("#leakOut [data-rg='1']"); pg.wait_for_function("__t.GR().cur.an.done", timeout=60000); pg.click("[data-gr=first]"); pg.click("[data-gr=next]"); pg.click("#grNow [data-play]"); pg.wait_for_selector("#yBtns [data-pl=resign]")
    pg.wait_for_timeout(300); pg.click("#yBtns [data-pl=resign]"); pg.click("#yBtns [data-pl=review]"); pg.wait_for_function("__t.GR().cur.an.done", timeout=60000); pg.click("[data-gr=list]")
    bad = []
    for i in range(3):
        name = row(i); pg.click("#leakOut [data-rg='%d']" % i); pg.wait_for_timeout(150)
        if opp() not in name: bad.append((name, opp()))
        pg.click("[data-gr=list]")
    check("every row in the games list opens its own game", not bad, bad)
    pg.context.close()

    # midnight with the app open
    pg = page(390, 844, {"ot_daily": json.dumps({"last": "2026-12-28", "streak": 4}), "ot_plan": json.dumps({"2026-12-28": {"puzzles": 1}})}, at=dt.datetime(2026, 12, 29, 4, 58, tzinfo=dt.timezone.utc), tz="America/New_York")
    a = txt(pg, "#dailySub"); pg.clock.fast_forward("05:00"); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(300); z = txt(pg, "#dailySub")
    check("a new day starts at midnight without a reload", "Done for today" in a and "Done for today" not in z, (a, z)); pg.context.close()
    # streaks survive the night the clocks change
    pg = page(390, 844, {"ot_daily": json.dumps({"last": "2027-11-6", "streak": 30}), "ot_streak": json.dumps({"last": "2027-11-06", "n": 30})}, at=dt.datetime(2027, 11, 8, 4, 30, tzinfo=dt.timezone.utc), tz="America/New_York")
    check("a streak survives the clock change", "30" in txt(pg, "#puzV"), txt(pg, "#puzV")); pg.context.close()

    # settings: closing with X doesn't leave a half-changed theme; the level you pick is used
    pg = page(390, 844); pg.evaluate("localStorage.removeItem('ot_hr')"); pg.reload(); pg.wait_for_timeout(900)
    lv = pg.evaluate("__p.curLv()"); pg.click("#gearBtn"); pg.click("#thT"); pg.click("#setupX"); pg.wait_for_timeout(200)
    t = pg.evaluate("[document.documentElement.dataset.theme,JSON.parse(localStorage.ot_setup).theme]"); check("the theme on screen is the one that's saved", t[0] == t[1], t)
    pg.click("#gearBtn"); pg.click('#setup [data-lv="advanced"]'); pg.click("#setupDone"); pg.wait_for_timeout(300); n = pg.evaluate("__p.curLv()")
    check("choosing Advanced moves your level up", n > lv, (lv, n))
    pg.context.close()
    for wd, day in (("Thursday", 31), ("Friday", 32)):  # the plan has a slow game on some weekdays only, so compare its minutes, not its length
        pg = page(390, 844, at=dt.datetime(2026, 12, 1, 20, 0, tzinfo=dt.timezone.utc) + dt.timedelta(days=day - 1))
        plan = lambda: pg.evaluate("()=>[localStorage.ot_mins||null,[...document.querySelectorAll('#weekPlan h3,#weekPlan .wp-today')].map(x=>x.innerText).join(' | ')]")
        pg.click("#gearBtn"); pg.click('#setup [data-sd="1"]'); pg.click('#setup [data-sd="1"]'); s30 = txt(pg, "#setup"); pg.click("#setupDone"); pg.wait_for_timeout(300); big = plan()
        pg.click("#gearBtn"); [pg.click('#setup [data-sd="-1"]') for _ in range(4)]; pg.click("#setupDone"); pg.wait_for_timeout(300); small = plan()
        check("time a day can be changed in Settings and changes the plan (%s)" % wd, "30+ min" in s30 and big[0] == "30" and small[0] == "5" and big[1] and big[1] != small[1], (big, small)); pg.context.close()
    # signing in to another account without Pro: the last person's numbers are gone and the message explains why
    far = int(time.time() * 1000) + 10 ** 8; C = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}
    def fake(r):
        u = r.request.url; out = {}
        if "/profiles" in u: out = [{"pro": False, "plan": None, "pro_until": None}]
        elif "/progress" in u: out = [{"data": {"ot_setup": SEED["ot_setup"], "ot_hr": "600"}, "updated_at": "2026-12-28T00:00:00Z"}] if r.request.method == "GET" else []
        elif "/verify" in u: out = {"access_token": "x", "refresh_token": "y", "expires_in": 99999, "user": {"id": "userB", "email": "b@example.test"}}
        r.fulfill(status=200, content_type="application/json", body=json.dumps(out), headers=C)
    c = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block"); pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.route("https://*.supabase.co/**", fake); pg.goto(URL)
    pg.evaluate("d=>{localStorage.clear();for(const k in d)localStorage.setItem(k,d[k])}", {"ot_setup": SEED["ot_setup"], "ot_tour": "1", "ot_trialseen": "1", "ot_owner": "userA", "ot_prog": json.dumps({"italian:0": {"best": 0}}), "ot_hr": "1500"}); pg.reload(); pg.wait_for_timeout(1200)
    pg.click("#tiSignin"); pg.fill("#acEmail", "b@example.test"); pg.click('#acct [data-acct="send"]'); pg.wait_for_selector("#acCode"); pg.fill("#acCode", "123456"); pg.click('#acct [data-acct="verify"]')
    pg.wait_for_function("()=>/No subscription/.test((document.querySelector('#acct')||{}).innerText||'')", timeout=15000); pg.wait_for_timeout(500)
    got = pg.evaluate("()=>[localStorage.ot_owner,localStorage.ot_prog||null,document.querySelector('#runPanel').innerText.includes('1500')]")
    check("another account on the same device sees none of the last person's progress", got == ["userB", None, False], got); c.close()
    # a slow server reply must not redraw the sign-in window while someone types or taps in it
    for typed in (True, False):
        held = []; c = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block"); pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://*.supabase.co/**", lambda r: held.append(r) if "/settings" in r.request.url else fake(r)); pg.goto(URL)
        pg.evaluate("d=>{localStorage.clear();for(const k in d)localStorage.setItem(k,d[k])}", {"ot_setup": SEED["ot_setup"], "ot_tour": "1", "ot_trialseen": "1"}); pg.reload(); pg.wait_for_timeout(1200)
        pg.click("#tiSignin"); pg.click("#acEmail")
        if typed: pg.keyboard.type("b@example")
        pg.evaluate("()=>{window.__box=document.querySelector('#acEmail')}")
        for r in held: r.fulfill(status=200, content_type="application/json", body='{"external":{"google":true}}', headers=C)
        pg.wait_for_timeout(500); got = pg.evaluate("()=>{const i=document.querySelector('#acEmail');return [i===window.__box,document.activeElement===i,i.value,!!document.querySelector('#acct [data-oauth=google]')]}")
        check("a late reply leaves the email box alone" + (" while typing" if typed else " and still adds the Google button"), len(held) > 0 and got == ([True, True, "b@example", False] if typed else [True, True, "", True]), (len(held), got)); c.close()
    # Learn: a camp you tap opens or closes where it is; the page doesn't jump to your next lesson, and your own camp can close too
    for w, h in ((390, 844), (1280, 800)):
        pg = page(w, h); pg.evaluate("localStorage.removeItem('ot_mtopen')"); pg.evaluate("__t.showTab('basics')"); pg.wait_for_timeout(500); got = {}
        here = pg.evaluate("+document.querySelector('.mt-tier.here .mt-th').dataset.tierx")
        for i in range(6):
            pg.evaluate("i=>document.querySelector('[data-tierx=\"'+i+'\"]').scrollIntoView({block:'center'})", i); pg.wait_for_timeout(150)
            st = lambda: pg.evaluate("i=>{const b=document.querySelector('[data-tierx=\"'+i+'\"]');return [b.getAttribute('aria-expanded'),Math.round(b.getBoundingClientRect().top),!!b.parentNode.querySelector('.mt-body'),document.activeElement===b]}", i)
            a = st(); pg.click('[data-tierx="%d"]' % i); pg.wait_for_timeout(250); z = st(); pg.click('[data-tierx="%d"]' % i); pg.wait_for_timeout(250); e = st(); got[i] = (a, z, e)
        check("camps open and close where you tap them, %d wide" % w, all(z[0] != a[0] and z[2] == (z[0] == "true") and z[3] and abs(z[1] - a[1]) <= 2 and e[0] == a[0] for a, z, e in got.values()) and got[here][0][0] == "true", got)
        if w > 1000:
            pg.click('[data-tierx="%d"]' % here); pg.click('[data-mmcamp="%d"]' % here); pg.wait_for_timeout(200)
            check("the mountain picture opens your camp again", pg.evaluate("i=>document.querySelector('[data-tierx=\"'+i+'\"]').getAttribute('aria-expanded')", here) == "true")
        pg.context.close()
    # Puzzles: Hint and Show answer redraw the buttons; keyboard focus stays there
    pg = page(390, 844); pg.evaluate("__t.showTab('puzzles')"); pg.wait_for_timeout(300); pg.evaluate("document.querySelector('#pSet [data-s=trap]').click()"); pg.wait_for_timeout(300); foc = lambda: pg.evaluate("[document.activeElement.id,!!document.activeElement.closest('#pBtns')]")
    pg.focus("#pHint"); pg.keyboard.press("Enter"); pg.wait_for_timeout(200); f1 = foc(); pg.focus("#pShow"); pg.keyboard.press("Enter"); pg.wait_for_timeout(200); f2 = foc()
    check("Hint and Show answer keep your place on the keyboard", f1 == ["pHint", True] and f2[1], (f1, f2)); pg.context.close()
    # an iPhone zooms the page in when a text box under 16px is tapped, and the app can't be pinched back out (found by Marcus, Jan 1, 2027)
    for native in (False, True):
        c = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, service_workers="block"); pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://*.supabase.co/**", lambda r: r.abort())
        if native: pg.add_init_script("window.Capacitor={isNativePlatform:()=>true,Plugins:{}}")
        pg.goto(URL); pg.evaluate("s=>{localStorage.clear();for(const k in s)localStorage.setItem(k,s[k])}", SEED); pg.reload(); pg.wait_for_function("()=>!!window.__t"); pg.wait_for_timeout(600)
        small = pg.evaluate("""()=>{const out={},seen=new Set();const scan=w=>document.querySelectorAll('input,select,textarea').forEach(x=>{if(/checkbox|radio|range|hidden|file|button/.test(x.type))return;const f=parseFloat(getComputedStyle(x).fontSize),k=x.id||x.getAttribute('aria-label')||x.className;seen.add(k);if(f<16)out[k]=f});
          scan();try{__t.acctOpen('x')}catch(e){}scan();
          const d=document.createElement('div');d.innerHTML='<input class="in" id="acEmail2"><input class="in" id="tiCode2"><input class="in ob-in" id="obUser2"><select class="in" id="nRemT2"></select><div class="rp-ren"><input class="in" id="ren2"></div><div class="scroller vrow"><select id="vSel2"></select></div><textarea id="ta2"></textarea>';document.body.appendChild(d);scan();d.remove();
          return {small:out,n:seen.size,cn:seen.has('cnUser'),vp:document.querySelector('meta[name=viewport]').content,wide:document.documentElement.scrollWidth-innerWidth}}""")
        check("touch screens: every text box is 16px or more, so iPhones don't zoom in (%s)" % ("app" if native else "website"), not small["small"] and small["cn"] and small["n"] >= 18 and small["wide"] <= 0, small)
        edge = pg.evaluate("""()=>{const r=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}}),hit=[];const walk=(l,ok)=>l.forEach(x=>{if(x.media)walk([...x.cssRules],ok&&matchMedia(x.media.mediaText).matches);else if(ok&&x.selectorText&&/\\.ob-opt:hover/.test(x.selectorText))hit.push(x.style.borderColor)});walk(r,true);return hit}""")
        check("touch screens: a setup answer never looks chosen just because your last tap was there (%s)" % ("app" if native else "website"), edge and edge[-1] == "var(--line)", edge)
        check("zoom is locked in the app only; the website can still be pinched (%s)" % ("app" if native else "website"), ("maximum-scale=1" in small["vp"]) == native, small["vp"]); c.close()
    # the habit tip under "you lost a piece" shared its name with the habit list, so "[object Object]" appeared 12 seconds later (Jan 2, 2027)
    LOSE = """()=>{const B=__ot.bz(),s=__ot.bsol(),f=B.game.fen();for(const m of B.game.moves({verbose:true})){if(m.from===s.from||m.flags!=='n'||'kp'.includes(m.piece))continue;const a=new Chess(f);a.move(m);if(a.in_check())continue;
      for(const t of a.moves({verbose:true}))if(t.to===m.to){const z=new Chess(a.fen());z.move(t);if(!z.moves({verbose:true}).some(q=>q.to===m.to))return [m.from,m.to]}}return null}"""
    late = None
    for _ in range(12):
        pg = page(390, 844); pg.evaluate("()=>{const st=window.setTimeout;window.setTimeout=(f,ms,...a)=>st(f,ms===12000?900:ms,...a)}"); pg.click('#tbar [data-nav="puzzles"]'); pg.click("#pStartRated"); pg.wait_for_function("()=>{try{return !!__ot.bsol()}catch(e){return false}}"); pg.wait_for_timeout(1500); mv = pg.evaluate(LOSE)
        if mv:
            for sq in mv: pg.click('#bboard [data-sq="%s"]' % sq); pg.wait_for_timeout(120)
            pg.wait_for_timeout(2600); t = pg.inner_text("#bMsg"); late = t if "for free" in t else None
        pg.context.close()
        if late: break
    check("losing a piece in a puzzle: the habit tip is words, not [object Object]", late and "Habit to build" in late and "object" not in late, late)
    check("no page errors", not errs, errs[:4])
    b.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
