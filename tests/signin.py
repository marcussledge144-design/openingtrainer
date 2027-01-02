"""Signing in: the Sign in button, passwords, emailed codes, a forgotten password and setting a password later.
The backend is faked here, so no account is made and nothing leaves the machine.
  py tests/signin.py [port]"""
import re, sys, json
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
PORT = next((a for a in sys.argv[1:] if a.isdigit()), "8765"); URL = "http://127.0.0.1:%s/test.html" % PORT; fails = []
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + str(extra)[:500]) if extra != "" and not ok else ""), flush=True)
    if not ok: fails.append(name)
SETUP = json.dumps({"style": "classic", "level": "beginner", "sound": False, "theme": "light"})
SEED = {"ot_setup": SETUP, "ot_tour": "1", "ot_trialseen": "1"}
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}
GOOD = "made-up-pass-1"   # made up for this file; it opens nothing

with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    class Server:
        """Just enough of Supabase Auth: who has which password, and the emailed code 123456."""
        def __init__(s, pw=None, pro=False, weak=False): s.pw, s.pro, s.weak, s.calls = dict(pw or {}), pro, weak, []; s.down = False; s.slow = ""; s.held = []; s.setup = SETUP; s.nosave = s.noplan = s.new = False; s.saved = []; s.at = "2026-12-28T00:00:00Z"; s.data = None
        def names(s): return [c[0] for c in s.calls]
        def __call__(s, r):
            q = r.request; u = q.url; body = {}
            try: body = json.loads(q.post_data or "{}")
            except Exception: pass
            def say(o, st=200): r.fulfill(status=st, content_type="application/json", body=json.dumps(o), headers=CORS)
            if q.method == "OPTIONS": return r.fulfill(status=200, headers=CORS)
            sess = lambda em: {"access_token": "tok:" + em, "refresh_token": "r", "expires_in": 99999, "user": {"id": "u-" + em, "email": em}}
            if s.slow and s.slow in u: s.held.append(r); return   # answered later with release()
            if "/auth/v1/settings" in u: return say({"external": {"google": True}})
            if "grant_type=password" in u:
                s.calls.append(("password", body)); return say(sess(body["email"])) if s.pw.get(body["email"]) == body["password"] else say({"error_code": "invalid_credentials", "msg": "Invalid login credentials"}, 400)
            if "/auth/v1/otp" in u: s.calls.append(("code", body)); return say({})
            if "/auth/v1/verify" in u: s.calls.append(("verify", body)); return say(sess(body["email"])) if body["token"] == "123456" else say({"msg": "expired"}, 403)
            if "/auth/v1/user" in u and q.method == "PUT":
                em = (q.headers.get("authorization") or "").replace("Bearer tok:", ""); s.calls.append(("setpw", em))
                if s.weak: s.weak = False; return say({"error_code": "weak_password", "msg": "weak"}, 422)
                if s.pw.get(em) == body["password"]: return say({"error_code": "same_password", "msg": "same"}, 422)
                s.pw[em] = body["password"]; return say({"id": "u-" + em, "email": em})
            if "/profiles" in u and s.noplan: return say({"msg": "down"}, 500)
            if "/profiles" in u: return say([{"pro": s.pro, "plan": "year" if s.pro else None, "pro_until": None, "stripe_subscription": "sub" if s.pro else None}])
            if "/progress" in u and s.down: s.calls.append(("progress-failed-" + q.method, None)); return say({"msg": "down"}, 500)
            if "/progress" in u and q.method in ("POST", "PATCH"):   # like the real table: a save names the copy it replaces, and changes nothing if that copy is gone
                if s.nosave: return say({"msg": "down"}, 500)
                was = (parse_qs(urlparse(u).query).get("updated_at") or [""])[0].replace("eq.", "", 1)
                if (was != s.at) if q.method == "PATCH" else not s.new: return say([])
                s.calls.append(("progress-POST", None)); s.data, s.at, s.new = body["data"], body["updated_at"].replace("Z", "+00:00"), False; s.saved.append(s.data.get("ot_hr")); return say([{"updated_at": s.at}])
            if "/progress" in u:
                s.calls.append(("progress-GET", None)); return say([] if s.new else [{"data": s.data or {"ot_setup": s.setup, "ot_hr": "600"}, "updated_at": s.at}])
            say({})
        def release(s): h, s.held, s.slow = s.held, [], ""; [s(r) for r in h]
    def page(srv, seed=SEED, w=390, h=844):
        c = b.new_context(viewport={"width": w, "height": h}, service_workers="block"); pg = c.new_page(); pg.set_default_timeout(9000); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://*.supabase.co/**", srv); pg.goto(URL); pg.evaluate("d=>{localStorage.clear();for(const k in d)localStorage.setItem(k,d[k])}", seed); pg.reload(); pg.wait_for_function("window.__t&&window.__p"); pg.wait_for_timeout(700); return pg
    txt = lambda pg, s="#acct": pg.evaluate("s=>{const e=document.querySelector(s);return e&&!e.hidden?e.innerText.replace(/\\s+/g,' '):''}", s)
    act = lambda pg, k: pg.click('#acct [data-acct="%s"]' % k)
    said = lambda pg, t: pg.wait_for_function("t=>(document.querySelector('#acct .amsg')||{}).textContent.includes(t)", arg=t)
    sess = lambda pg: pg.evaluate("()=>(JSON.parse(localStorage.ot_sess||'null')||{}).email||null")
    stored = lambda pg, v: pg.evaluate("v=>JSON.stringify(localStorage).includes(v)||JSON.stringify(sessionStorage).includes(v)", v)

    # a signed-in member solves a puzzle: it counts, it's remembered, and it reaches the account (?v=54 broke this; no other test solves one signed in)
    srv = Server(pro=True); pg = page(srv, dict(SEED, ot_pro="true", ot_owner="u-a", ot_synced="1", ot_seen='["old1","old2"]', ot_sess=json.dumps({"access_token": "tok:a", "refresh_token": "r", "exp": 9e15, "uid": "u-a", "email": "a"}))); n0 = len(errs)
    pg.wait_for_timeout(1500); pg.click('#tbar [data-nav="puzzles"]'); pg.click("#pStartRated"); pg.wait_for_function("()=>{try{return !!__ot.bsol()}catch(e){return false}}"); pid = pg.evaluate("__ot.bz().cur.id")
    for _ in range(12):
        m = pg.evaluate("()=>{try{const s=__ot.bsol();return __ot.bz().done?null:[s.from,s.to,s.promotion]}catch(e){return null}}")
        if not m: break
        for sq in m[:2]: pg.click('#bboard [data-sq="%s"]' % sq); pg.wait_for_timeout(120)
        if m[2]: pg.click('#promo [data-pp="%s"]' % m[2])
        pg.wait_for_timeout(1300)
    seen = json.loads(pg.evaluate("localStorage.ot_seen||'[]'"))
    check("signed in: a solved puzzle counts", pg.evaluate("__ot.bz().done") is True and pg.evaluate("localStorage.ot_pn") == "1", (pg.inner_text("#bMsg"), errs[n0:]))
    check("signed in: it joins the list of puzzles already done", pid in seen and "old1" in seen and "old2" in seen, (pid, seen)); pg.context.close()

    # a member signing in, plan answer slow: the account window must not call them unsubscribed or offer them a trial in the meantime
    srv = Server({"a@example.test": GOOD}, pro=True); pg = page(srv); pg.evaluate("__t.acctOpen('')"); pg.wait_for_selector("#acEmail"); srv.slow = "/profiles"
    pg.evaluate("window.__said=[];new MutationObserver(()=>{const d=document.querySelector('#acct');if(d&&!d.hidden)__said.push(d.innerText)}).observe(document.querySelector('#acct'),{childList:true,subtree:true})")
    pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login"); pg.wait_for_timeout(1500); mid = txt(pg); pg.evaluate("__t.acctPaint&&__t.acctPaint()"); srv.release(); pg.wait_for_timeout(1800)
    try: all_said = " ".join(pg.evaluate("window.__said||[]"))
    except Exception: all_said = ""
    check("signing in with a slow plan answer: never says No subscription or offers a trial", "No subscription" not in mid + all_said and "Start free trial" not in mid + all_said, (mid[:300], all_said[-300:]))
    check("signing in with a slow plan answer: Pro is on once it arrives", pg.evaluate("localStorage.ot_pro") == "true"); pg.context.close()

    # the button is on screen at once, on the first screen and on the plans page, on small phones too
    for w, h in ((375, 667), (390, 844), (1280, 800)):
        for name, seed, sel in (("first screen", {}, '#onb [data-ob="signin"]'), ("plans page", SEED, "#setup [data-tisignin]")):
            pg = page(Server(), seed, w, h); r = pg.evaluate("s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect(),t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {t:e.innerText,over:[...document.querySelectorAll('#trialH')].some(x=>{const g=document.createRange();g.selectNodeContents(x);return [...g.getClientRects()].some(q=>q.bottom>r.top&&q.top<r.bottom-3&&q.right>r.left)}),top:r.top,bottom:r.bottom,right:r.right,h:r.height,hit:t===e}}", sel)
            check("%s: a Sign in button shows without scrolling, %d wide" % (name, w), r and r["t"] == "Sign in" and r["top"] >= 0 and r["bottom"] <= h and r["right"] <= w and r["h"] >= 44 and r["hit"] and not r["over"], r); pg.context.close()

    # first screen: sign in with a password
    srv = Server({"a@example.test": GOOD}, pro=True); pg = page(srv, {})
    pg.click('#onb [data-ob="signin"]'); pg.fill("#acEmail", "a@example.test"); act(pg, "login"); said(pg, "Type your password")
    pg.fill("#acPass", "wrong-one"); act(pg, "login"); said(pg, "don't match")
    check("a wrong password says so, keeps the email and offers a code", pg.input_value("#acEmail") == "a@example.test" and "Email me a code" in txt(pg) and sess(pg) is None, txt(pg))
    act(pg, "show"); shown = pg.get_attribute("#acPass", "type"), txt(pg, '#acct [data-acct="show"]'); act(pg, "show")
    check("Show and Hide work on the password", shown == ("text", "Hide") and pg.get_attribute("#acPass", "type") == "password", shown)
    pg.fill("#acPass", GOOD); pg.keyboard.press("Enter"); pg.wait_for_function("()=>localStorage.ot_sess&&localStorage.ot_hr==='600'&&document.querySelector('#acct').hidden&&document.querySelector('#onb').hidden&&document.querySelector('#setup').hidden"); pg.wait_for_timeout(1500)   # the page reloads once the account's progress is in
    check("the right password signs in, brings the progress back and opens the app", sess(pg) == "a@example.test" and "code" not in srv.names(), srv.names())
    n = srv.names(); check("the account's progress is loaded before this device's is saved", n.index("progress-GET") < n.index("progress-POST"), n)
    check("the password is not kept on the device", not stored(pg, GOOD)); pg.context.close()

    # a member signing in on a new phone keeps the setup saved in their account, here and on the server
    srv = Server({"a@example.test": GOOD}, pro=True); srv.setup = json.dumps({"style": "modern", "level": "advanced", "sound": False, "theme": "light"}); pg = page(srv, {})
    pg.click('#onb [data-ob="signin"]'); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login"); pg.wait_for_function("()=>localStorage.ot_hr==='600'&&document.querySelector('#acct').hidden&&document.querySelector('#onb').hidden"); pg.wait_for_timeout(1500)
    got = json.loads(pg.evaluate("localStorage.ot_setup")); check("signing in on a new phone keeps the account's own setup", got.get("level") == "advanced" and got.get("style") == "modern", got); pg.context.close()

    # closing the window from the first screen goes back to it, whatever was open in it
    for how in ("x", "Escape"):
        pg = page(Server(), {}); pg.click('#onb [data-ob="signin"]'); act(pg, "toup"); act(pg, "x") if how == "x" else pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
        check("closing with %s goes back to the first screen" % how, pg.is_visible('#onb [data-ob="signin"]') and not pg.is_visible("#acct")); pg.context.close()

    # new account with a password: short ones are refused, the code proves the email, then the password is saved
    srv = Server(); pg = page(srv); pg.click("#tiStart"); pg.wait_for_selector("#acct h2")
    check("starting the trial opens Create account", pg.is_visible('#acct [data-acct="create"]') and "No password" not in txt(pg) and "Step 1 of 2" in txt(pg), txt(pg))
    pg.evaluate("()=>{window.__gone=0;__t.acctOpen('Create your account',null,'','up')}")
    act(pg, "create"); said(pg, "Type your email first"); pg.fill("#acEmail", "new@example"); act(pg, "create"); said(pg, "valid email")
    pg.fill("#acEmail", "new@example.test"); pg.fill("#acPass", "short"); act(pg, "create"); said(pg, "at least 8"); check("nothing is sent for a short password", srv.calls == [], srv.calls)
    pg.fill("#acPass", GOOD); act(pg, "create"); pg.wait_for_selector("#acCode"); check("no password is saved before the code is checked", srv.names() == ["code"] and not srv.pw and "password" not in json.dumps(srv.calls), srv.calls)
    pg.fill("#acCode", "999999"); act(pg, "verify"); said(pg, "didn't work"); act(pg, "send"); pg.wait_for_timeout(300); pg.fill("#acCode", "123456"); act(pg, "verify"); pg.wait_for_function("()=>localStorage.ot_sess")
    pg.wait_for_timeout(1500); check("the right code creates the account with that password", srv.pw == {"new@example.test": GOOD} and sess(pg) == "new@example.test", (srv.pw, srv.names())); check("the new password is not kept on the device", not stored(pg, GOOD)); pg.context.close()

    # the server turns a password down after the code: the person picks another and is still signed in
    srv = Server(weak=True); pg = page(srv); pg.evaluate("__t.acctOpen('',null,'','up')"); pg.fill("#acEmail", "w@example.test"); pg.fill("#acPass", "password1"); act(pg, "create"); pg.wait_for_selector("#acCode"); pg.fill("#acCode", "123456"); act(pg, "verify"); pg.wait_for_selector('#acct [data-acct="savepw"]')
    check("a refused password asks for another one", "too easy" in txt(pg), txt(pg)); pg.fill("#acPass", GOOD); act(pg, "savepw"); pg.wait_for_function("()=>localStorage.ot_sess"); check("the second password is saved", srv.pw == {"w@example.test": GOOD}, srv.pw); pg.context.close()

    # forgot password: a code, then a new one. Nothing syncs until that's done, so this device can't overwrite the account
    srv = Server({"f@example.test": "old-password"}); pg = page(srv); pg.click("#setup [data-tisignin]"); act(pg, "forgot"); said(pg, "Type your email first"); pg.fill("#acEmail", "f@example.test"); act(pg, "forgot"); pg.wait_for_selector("#acCode")
    check("the code screen says what happens next", "choose a new password" in txt(pg), txt(pg)); pg.fill("#acCode", "123456"); act(pg, "verify"); pg.wait_for_selector('#acct [data-acct="savepw"]'); pg.evaluate("()=>{const s=localStorage;s.setItem('ot_hr','1');document.dispatchEvent(new Event('visibilitychange'))}"); pg.wait_for_timeout(2800)
    check("no progress is sent while the new password is being chosen", not any(x.startswith("progress") for x in srv.names()) and sess(pg) is None, srv.names())
    pg.fill("#acPass", GOOD); act(pg, "savepw"); pg.wait_for_function("()=>localStorage.ot_sess"); pg.wait_for_timeout(1200)
    check("the new password replaces the old one", srv.pw == {"f@example.test": GOOD} and sess(pg) == "f@example.test", srv.pw); pg.context.close()
    srv = Server({"f@example.test": "old-password"}); pg = page(srv); pg.evaluate("__t.acctOpen()"); pg.fill("#acEmail", "f@example.test"); act(pg, "forgot"); pg.wait_for_selector("#acCode"); pg.fill("#acCode", "123456"); act(pg, "verify"); pg.wait_for_selector('#acct [data-acct="savepw"]'); pg.keyboard.press("Escape"); pg.wait_for_function("()=>localStorage.ot_sess")
    check("closing that step still signs in and leaves the old password", srv.pw == {"f@example.test": "old-password"}); pg.context.close()

    # a code alone still works, and never touches the password
    srv = Server({"c@example.test": "old-password"}); pg = page(srv); pg.evaluate("__t.acctOpen()"); pg.fill("#acEmail", "c@example.test"); pg.fill("#acPass", "typed-by-mistake"); act(pg, "send"); pg.wait_for_selector("#acCode"); pg.fill("#acCode", "123456"); act(pg, "verify"); pg.wait_for_function("()=>localStorage.ot_sess"); pg.wait_for_timeout(800)
    check("signing in by code leaves the password alone", srv.pw == {"c@example.test": "old-password"} and "setpw" not in srv.names(), srv.names()); pg.context.close()

    # already signed in with Google or a code: set a password from the account window; a background save doesn't wipe what's being typed
    srv = Server(pro=True); pg = page(srv, dict(SEED, ot_pro="true", ot_owner="u-g@example.test", ot_sess=json.dumps({"access_token": "tok:g@example.test", "refresh_token": "r", "exp": 4102444800000, "uid": "u-g@example.test", "email": "g@example.test"}), ot_hr="600"))
    pg.click("#acctBtn"); act(pg, "pw"); pg.fill("#acPass", GOOD); n = srv.names().count("progress-POST"); pg.evaluate("localStorage.ot_mins='11';__t.syncPush()"); pg.wait_for_timeout(500); check("a background save leaves the typed password alone", srv.names().count("progress-POST") > n and pg.input_value("#acPass") == GOOD, srv.names())
    act(pg, "savepw"); said(pg, "Your password is saved"); check("a member without a password can set one", srv.pw == {"g@example.test": GOOD} and "Your account" in txt(pg), (srv.pw, txt(pg)))
    act(pg, "pw"); pg.fill("#acPass", GOOD); act(pg, "savepw"); said(pg, "Your password is saved"); check("typing the same password again is fine", True)
    act(pg, "pw"); act(pg, "skip"); check("Cancel goes back to the account window", "Your account" in txt(pg)); check("the plans page's Sign in button is only for people signed out", not pg.query_selector("[data-tisignin]")); pg.context.close()
    # the account's progress won't load: nothing may be saved over it, and it arrives once the server is back
    for name, extra in (("a new device", {}), ("someone else's device", {"ot_owner": "u-other", "ot_hr": "1500"})):
        srv = Server({"a@example.test": GOOD}, pro=True); srv.down = True; pg = page(srv, dict(SEED, ot_hr="450", **extra) if not extra else dict(SEED, **extra))
        pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login"); pg.wait_for_function("()=>document.querySelector('#acct').hidden&&localStorage.ot_sess"); pg.wait_for_timeout(300)
        pg.evaluate("()=>window.__t.syncPush()"); pg.wait_for_timeout(300)
        check("%s: progress that didn't load is never saved over" % name, not any(c.endswith("POST") for c in srv.names()) and sess(pg) == "a@example.test", srv.names())
        srv.down = False; pg.evaluate("()=>{window.__t.syncPush()}"); pg.wait_for_function("()=>localStorage.ot_hr==='600'&&localStorage.ot_owner==='u-a@example.test'")
        n = srv.names(); check("%s: it loads once the server is back, before any save" % name, "progress-POST" not in n or n.index("progress-GET") < n.index("progress-POST"), n); pg.context.close()
    # ... and signing out before it loads leaves what was on the device alone
    srv = Server({"a@example.test": GOOD}, pro=True); srv.down = True; pg = page(srv, dict(SEED, ot_hr="450")); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login")
    pg.wait_for_function("()=>document.querySelector('#acct').hidden&&localStorage.ot_sess"); pg.wait_for_timeout(300); pg.click("#acctBtn"); act(pg, "out"); pg.wait_for_function("()=>!localStorage.ot_sess"); pg.wait_for_timeout(500)
    check("signing out before it loads keeps this device's own progress", pg.evaluate("localStorage.ot_hr") == "450" and not any(c.endswith("POST") for c in srv.names()), (pg.evaluate("localStorage.ot_hr"), srv.names())); pg.context.close()

    # someone already signed in: each visit looks at the account's saved copy before saving over it
    IN = {"ot_sess": json.dumps({"access_token": "tok:a@example.test", "refresh_token": "r", "exp": 9e15, "uid": "u-a@example.test", "email": "a@example.test"}), "ot_pro": "true", "ot_hr": "450"}
    MINE = dict(SEED, ot_owner="u-a@example.test", ot_synced="1000", **IN); NOW = "2030-01-01T00:00:00Z"; OLD = "1970-01-01T00:00:00Z"
    srv = Server(pro=True); srv.at = NOW; srv.down = True; pg = page(srv, MINE); srv.saved.clear(); ok = pg.evaluate("()=>window.__t.syncPush()")
    check("already signed in, saved progress can't be read: nothing is saved over it", ok is False and not srv.saved and "progress-failed-POST" not in srv.names(), (ok, srv.saved, srv.names()))
    srv.down = False; pg.evaluate("()=>{window.__t.syncPush()}"); pg.wait_for_function("()=>localStorage.ot_hr==='600'"); pg.wait_for_timeout(900); check("... then another device's newer progress loads, and the older one never went up", "450" not in srv.saved, srv.saved); pg.context.close()
    for name, seed in (("already signed in", MINE), ("signed in long ago, before ot_owner", {k: v for k, v in MINE.items() if k != "ot_owner"})):
        srv = Server(pro=True); srv.at = OLD; pg = page(srv, seed); ok = pg.evaluate("()=>window.__t.syncPush()")
        check("%s, this device is newer: it is kept and saved" % name, ok is True and srv.saved[-1:] == ["450"] and pg.evaluate("localStorage.ot_hr") == "450", (ok, srv.saved, pg.evaluate("localStorage.ot_hr")))
        srv.nosave = True; pg.evaluate("localStorage.ot_mins='15'"); pg.click("#acctBtn"); act(pg, "sync"); said(pg, "Couldn't save right now"); check("%s, Save now that fails says so" % name, True); pg.context.close()
    srv = Server(); srv.new = True; pg = page(srv, dict(SEED, ot_hr="450")); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); act(pg, "send"); pg.fill("#acCode", "123456"); act(pg, "verify"); said(pg, "no subscription")
    check("a brand-new account gets what was done on this device", srv.saved[:1] == ["450"] and pg.evaluate("localStorage.ot_hr") == "450", srv.saved); pg.context.close()
    # signing out while the account's progress is still on its way leaves none of it behind
    srv = Server(pro=True); srv.slow = "/progress"; pg = page(srv, dict(SEED, **IN)); pg.click("#acctBtn"); act(pg, "out"); srv.release(); pg.wait_for_function("()=>!localStorage.ot_sess"); pg.wait_for_timeout(700)
    check("signing out mid-load leaves none of the account's progress on the device", pg.evaluate("localStorage.ot_hr||''") != "600", pg.evaluate("localStorage.ot_hr")); pg.context.close()
    # a second tab: signing out in one clears the other
    srv = Server(pro=True); srv.at = OLD; pg = page(srv, MINE); two = pg.context.new_page(); two.route("https://*.supabase.co/**", srv); two.goto(URL); two.wait_for_function("window.__t&&window.__p"); two.wait_for_timeout(700); two.evaluate("window.same=1")
    pg.click("#acctBtn"); act(pg, "out"); two.wait_for_function("()=>!window.same&&window.__t&&!localStorage.ot_sess"); check("signing out in one tab refreshes the other", True); pg.context.close()

    # the plan can't be read: nobody is sent to pay, or told they have no subscription, until it can
    for name, pro in (("a member", True), ("someone without Pro", False)):
        srv = Server({"a@example.test": GOOD}, pro=pro); srv.noplan = True; pg = page(srv); paid = []; pg.context.route("**/*stripe.com/**", lambda r: (paid.append(r.request.url), r.fulfill(status=200, body="checkout")))
        pg.click("#tiStart"); act(pg, "toin"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login"); pg.wait_for_function("()=>/check your plan/.test((document.querySelector('#acct')||{}).innerText||'')")
        check("%s whose plan can't be read isn't sent to checkout" % name, not paid and "Nothing was charged" in txt(pg), (paid, txt(pg))); pg.click("#acct .btn.primary"); srv.noplan = False; pg.click("#tiStart")
        if pro: pg.wait_for_function("()=>localStorage.ot_pro==='true'&&document.querySelector('#setup').hidden"); pg.wait_for_timeout(900); check("... and gets the app on the next try", not paid and pg.is_visible("#tab-home"), paid)
        else: pg.wait_for_url(re.compile(r"^https://buy\.stripe\.com/"), wait_until="commit"); pg.wait_for_timeout(500); check("... and reaches checkout on the next try", len(paid) == 1, paid)
        pg.context.close()

    # a member who taps Start trial and then signs in already has Pro: they get the app, never the checkout
    srv = Server({"a@example.test": GOOD}, pro=True); pg = page(srv); paid = []; pg.context.route("**/*stripe.com/**", lambda r: (paid.append(r.request.url), r.fulfill(status=200, body="checkout")))
    pg.click("#tiStart"); act(pg, "toin"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login"); pg.wait_for_function("()=>localStorage.ot_pro==='true'&&document.querySelector('#setup').hidden&&document.querySelector('#acct').hidden"); pg.wait_for_timeout(1200)
    check("a member signing in on the way to checkout isn't asked to pay again", not paid and "127.0.0.1" in pg.url and pg.is_visible("#tab-home"), (paid, pg.url)); pg.context.close()
    srv = Server({"a@example.test": GOOD}); pg = page(srv); paid = []; pg.context.route("**/*stripe.com/**", lambda r: (paid.append(r.request.url), r.fulfill(status=200, body="checkout")))
    pg.click("#tiStart"); act(pg, "toin"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login"); pg.wait_for_url(re.compile(r"^https://buy\.stripe\.com/"), wait_until="commit"); pg.wait_for_timeout(500)
    check("someone without Pro still goes on to checkout", len(paid) == 1, paid); pg.context.close()

    # signed in with the wrong account: says so, with Sign out in reach
    srv = Server({"a@example.test": GOOD}); pg = page(srv, dict(SEED, ot_hr="600", ot_owner="u-a@example.test")); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login"); said(pg, "no subscription")
    check("no subscription on this account: says what to do, with Sign out there", "different email" in txt(pg) and pg.is_visible('#acct [data-acct="out"]') and not pg.is_visible("#setup [data-tisignin]"), txt(pg)); pg.context.close()

    # closing or moving on while a reply is on its way
    srv = Server({"a@example.test": GOOD}); pg = page(srv); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); srv.slow = "grant_type=password"; act(pg, "login"); pg.wait_for_timeout(200); act(pg, "x"); srv.release(); pg.wait_for_timeout(600)
    check("closing the window while it signs in cancels it", sess(pg) is None and not pg.is_visible("#acct")); pg.context.close()
    srv = Server({"a@example.test": GOOD}); pg = page(srv); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); act(pg, "forgot"); pg.fill("#acCode", "123456"); srv.slow = "/verify"; act(pg, "verify"); pg.wait_for_timeout(200); act(pg, "x"); srv.release()
    pg.wait_for_function("()=>localStorage.ot_sess&&localStorage.ot_hr==='600'"); pg.wait_for_timeout(1200); check("closing a reset while its code is checked signs in at once, and leaves nothing waiting", sess(pg) == "a@example.test"); pg.context.close()
    srv = Server(pro=True); pg = page(srv); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); act(pg, "send"); pg.fill("#acCode", "123456"); srv.slow = "/verify"; act(pg, "verify"); pg.wait_for_timeout(200); act(pg, "x"); pg.click("#setup [data-tisignin]"); srv.release()
    pg.wait_for_function("()=>localStorage.ot_sess&&localStorage.ot_hr==='600'"); pg.wait_for_timeout(1200); check("closing and reopening while the code is checked still signs in", sess(pg) == "a@example.test"); pg.context.close()
    srv = Server({"a@example.test": GOOD}); pg = page(srv); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); act(pg, "forgot"); pg.fill("#acCode", "123456"); srv.slow = "/verify"; act(pg, "verify"); pg.wait_for_timeout(200); act(pg, "back"); srv.release(); pg.wait_for_timeout(600)
    check("Different email while the code is checked: not signed in, still asking for an email", sess(pg) is None and pg.is_visible("#acEmail"), txt(pg)); pg.context.close()

    # keyboard: a failed button keeps the focus, New code says so, and nothing behind the window can be reached
    srv = Server({"a@example.test": GOOD}); pg = page(srv); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", "wrong-one"); pg.focus('#acct [data-acct="login"]'); pg.keyboard.press("Space"); said(pg, "don't match")
    where = "()=>{const a=document.activeElement;return a.dataset.acct||a.id||a.tagName}"; check("a wrong password leaves the focus on the button", pg.evaluate(where) == "login", pg.evaluate(where))
    out = [pg.keyboard.press("Tab") or pg.evaluate("()=>!!document.activeElement.closest('#setup,#onb,main,header')") for _ in range(25)]; check("Tab never reaches the page behind the window", not any(out), out)
    act(pg, "send"); pg.wait_for_selector("#acCode"); act(pg, "send"); said(pg, "New code sent"); check("New code says it was sent", True)
    act(pg, "x"); check("closing gives the page behind back, and the focus with it", pg.evaluate("()=>!document.querySelector('#setup').inert&&!!document.activeElement.closest('#setup')")); pg.context.close()
    pg = page(Server({"a@example.test": GOOD}, pro=True)); pg.click("#setup [data-tisignin]"); pg.fill("#acEmail", "a@example.test"); pg.fill("#acPass", GOOD); act(pg, "login"); pg.wait_for_function("()=>localStorage.ot_pro==='true'&&document.querySelector('#acct').hidden"); pg.wait_for_timeout(1200)
    # the top menu fits on tablets and on phones held sideways, so the account button can be reached
    wide = {}
    for w in (760, 768, 820, 844, 900, 932, 959, 960, 1024):
        pg.set_viewport_size({"width": w, "height": 800}); pg.wait_for_timeout(80); wide[w] = pg.evaluate("()=>{const r=document.querySelector('#acctBtn').getBoundingClientRect(),g=document.querySelector('#gearBtn').getBoundingClientRect(),n=[...document.querySelectorAll('#tbar .tb-i')].filter(e=>e.offsetWidth).map(e=>e.getBoundingClientRect());return document.documentElement.scrollWidth<=innerWidth&&r.width>0&&r.right<=innerWidth&&g.right<=innerWidth&&n.length>4&&n.every(x=>x.left>=0&&x.right<=r.left+1)}")
    check("the top menu and account button fit from 760 to 1024 wide", all(wide.values()), wide); pg.context.close()

    check("no page errors", not errs, errs); b.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
