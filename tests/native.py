"""iPhone app paths (Capacitor), checked in a desktop browser with fake native plugins.
A stub window.Capacitor records every plugin call, so this runs on any machine (no Mac).
Checks: native class + viewport-fit; puzzles/r2 loads from chesssplits.com; links open in the in-app
browser; haptics on moves; daily reminder schedules; paywall shows Apple wording, store price and
Restore purchases, hides creator codes; buying uses RevenueCat and turns Pro on; restore; Google
sign-in goes out with the chesssplits://auth return; progress backup to native storage and restore.
Also: on the plain website none of this is active.
Run: python tests/native.py [port]
"""
import os, re, sys, json
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok:
        fails.append(name)
        if os.environ.get("GITHUB_ACTIONS"): print("::error title=iPhone app test::" + (name + " | " + str(info)[:500]).replace("\n", " "))
STUB = r"""
(()=>{const log=JSON.parse(sessionStorage.getItem('__nlog')||'[]');window.__nlog=log;const keep=()=>sessionStorage.setItem('__nlog',JSON.stringify(log));const rec=(p,m,ret)=>(...a)=>{log.push([p,m,a[0]]);keep();return Promise.resolve(typeof ret==='function'?ret(...a):ret)};
const store=JSON.parse(sessionStorage.getItem('__prefs')||'{}');
const ent={entitlements:{active:{chesssplits_pro:{productIdentifier:'chesssplits_year',expirationDate:'2027-12-30T00:00:00Z'}}}};
const pk=(id,price,pid)=>({identifier:id,product:{identifier:pid,priceString:price,price:+price.replace(/[^0-9.]/g,''),currencyCode:'USD',introPrice:window.__rcIntro==='none'?null:{price:0,priceString:'$0.00',cycles:1,period:'P1W',periodUnit:'WEEK',periodNumberOfUnits:1}}});
window.__rcOwned=sessionStorage.getItem('__rcOwned')==='1';
window.Capacitor={isNativePlatform:()=>true,Plugins:{
 Browser:{open:rec('Browser','open'),close:rec('Browser','close')},
 Haptics:{impact:rec('Haptics','impact'),notification:rec('Haptics','notification')},
 LocalNotifications:{requestPermissions:rec('LN','requestPermissions',{display:'granted'}),schedule:rec('LN','schedule'),cancel:rec('LN','cancel')},
 Preferences:{set:rec('Prefs','set',(o)=>{store[o.key]=o.value;sessionStorage.setItem('__prefs',JSON.stringify(store))}),remove:rec('Prefs','remove',(o)=>{delete store[o.key];sessionStorage.setItem('__prefs',JSON.stringify(store))}),get:rec('Prefs','get',(o)=>({value:store[o.key]||null}))},
 App:{addListener:(ev,fn)=>{log.push(['App','addListener',ev]);keep();(window.__appL=window.__appL||{})[ev]=fn}},
 StatusBar:{setStyle:rec('StatusBar','setStyle')},
 Purchases:{configure:rec('RC','configure'),logIn:rec('RC','logIn',()=>window.__rcMode==='hang'?new Promise(()=>{}):{}),
   getOfferings:rec('RC','getOfferings',()=>({current:{monthly:pk('$rc_monthly','$4.99','chesssplits_month'),annual:pk('$rc_annual','$39.99','chesssplits_year')}})),
   checkTrialOrIntroductoryPriceEligibility:rec('RC','elig',(o)=>Object.fromEntries(o.productIdentifiers.map(i=>[i,{status:window.__rcElig==null?2:window.__rcElig,description:''}]))),
   purchasePackage:rec('RC','purchasePackage',()=>{if(window.__rcMode==='noent')return {productIdentifier:'chesssplits_year',customerInfo:{entitlements:{active:{}}}};sessionStorage.setItem('__rcOwned','1');return {productIdentifier:'chesssplits_year',customerInfo:ent}}),
   restorePurchases:rec('RC','restorePurchases',()=>({customerInfo:window.__rcOwned?ent:{entitlements:{active:{}}}})),
   getCustomerInfo:rec('RC','getCustomerInfo',()=>({customerInfo:window.__rcOwned?ent:{entitlements:{active:{}}}}))}
}};})();
"""
SETUP = ("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));"
         "localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_tour','1')")
localStorage_pro_off = lambda pg: pg.evaluate("localStorage.getItem('ot_pro')!=='true'")
calls = lambda pg, p, m=None: pg.evaluate("__nlog.filter(x=>x[0]==%s%s)" % (json.dumps(p), "&&x[1]==%s" % json.dumps(m) if m else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch()
    # plain website: nothing native
    ctx = br.new_context(viewport={"width": 390, "height": 844}); pg = ctx.new_page()
    pg.goto(URL); pg.wait_for_timeout(1200)
    check("website: not native", pg.evaluate("__nt.native===false && !document.documentElement.classList.contains('native')"))
    h = pg.evaluate("__nt.oauth({apple:true,google:true})")
    check("website: no Apple button until APPLE_WEB is on, Google still shows", 'data-oauth="apple"' not in h and 'data-oauth="google"' in h, h[:200])
    ctx.close()
    ctx = br.new_context(viewport={"width": 390, "height": 844}); ctx.add_init_script(STUB); pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    hits = []
    ctx.route("https://chesssplits.com/puzzles/r2/**", lambda r: (hits.append(r.request.url), r.fulfill(status=200, content_type="application/json", body="[]")))
    pg.goto(URL); pg.wait_for_timeout(800); pg.evaluate(SETUP); pg.reload(); pg.wait_for_timeout(1800)
    check("native class and viewport-fit=cover", pg.evaluate("__nt.native && document.documentElement.classList.contains('native') && /viewport-fit=cover/.test(document.querySelector('meta[name=viewport]').content)"))
    pg.evaluate("fetch('puzzles/r2/index.json')"); pg.wait_for_timeout(400)
    check("puzzles/r2 loads from chesssplits.com", any("chesssplits.com/puzzles/r2/index.json" in h for h in hits), hits)
    pg.evaluate("(()=>{const a=document.createElement('a');a.href='https://lichess.org/';a.id='xl';a.textContent='x';document.body.appendChild(a);a.click()})()")
    check("outside links open in the in-app browser", any(c[2] and c[2].get("url") == "https://lichess.org/" for c in calls(pg, "Browser", "open")))
    pg.evaluate("__nt.sfx('move');__nt.sfx('good')")
    hp = calls(pg, "Haptics")
    check("a move taps, a right answer buzzes", any(c[1] == "impact" for c in hp) and any(c[1] == "notification" for c in hp), hp)
    pg.evaluate("localStorage.setItem('ot_haptics','false')")
    n0 = len(calls(pg, "Haptics")); pg.evaluate("__nt.sfx('move')")
    check("vibration can be turned off", len(calls(pg, "Haptics")) == n0)
    # paywall (no Pro): store price, Apple wording, restore, no creator code
    pg.wait_for_selector("#tiStart", timeout=8000)
    pg.evaluate("__nt.setKey('appl_test')"); pg.wait_for_timeout(500)
    box = pg.inner_text("#setup")
    check("paywall shows the App Store price", "$39.99" in box and "$4.99" in box, box[:300])
    check("yearly savings follow the store prices", "Save $20" in box and "about $3.33 a month" in box, box[:600])
    check("paywall has Apple's renewal wording", "renews automatically" in box and "Apple ID" in box)
    check("paywall has Restore purchases", pg.is_visible("#tiRestore"))
    check("no creator-code box in the app", not pg.is_visible("#tiCodeOpen"))
    check("no refund promise that only applies to Stripe", "Full refund" not in box)
    btn = lambda: pg.inner_text("#tiStart").strip()
    notes = lambda: pg.evaluate("window.__iapNotes||[]")
    check("Apple gives the free week: the paywall promises the trial", btn() == "Start 7-day free trial" and "when the free trial ends" in box, btn())
    # an Apple ID that already had its free week: the real price comes first, no trial promised
    pg.evaluate("window.__rcElig=1;__nt.setKey('appl_test')"); pg.wait_for_timeout(500)
    box = pg.inner_text("#setup")
    check("no free week for this Apple ID: the button shows the price", btn() == "Subscribe for $39.99 a year" and "No charge" not in box and "free trial ends" not in box
          and "already had its free trial" in box and "when you confirm" in box and "By subscribing" in box, btn() + " | " + box[:500])
    pg.click('[data-tp="month"]'); pg.wait_for_timeout(300)
    check("no free week, monthly plan: the monthly price", btn() == "Subscribe for $4.99 a month" and "$4.99 today" in pg.inner_text("#setup"), btn())
    pg.evaluate("__nt.setKey('appl_test')"); pg.wait_for_timeout(500)
    check("a missing free week is reported once per device", sum(("trial check" in n and "status 1" in n) for n in notes()) == 1, notes())
    # no free offer set up in App Store Connect
    pg.evaluate("window.__rcElig=3;window.__rcIntro='none';__nt.setKey('appl_test')"); pg.wait_for_timeout(500)
    check("no offer set up: no trial promised, and it's reported", btn() == "Subscribe for $4.99 a month" and any("intro none status 3" in n for n in notes()), btn())
    pg.evaluate("window.__rcElig=2;window.__rcIntro='';__nt.setKey('appl_test')"); pg.wait_for_timeout(500); pg.click('[data-tp="year"]'); pg.wait_for_timeout(300)
    check("free week back: the trial wording returns", btn() == "Start 7-day free trial" and "No charge for 7 days" in pg.inner_text("#setup"), btn())
    pg.click("#tiStart"); pg.wait_for_timeout(500)
    check("buying signed out asks for an account first", pg.is_visible("#acct") and not calls(pg, "RC", "purchasePackage"))
    # signed in: buying goes through RevenueCat and turns Pro on
    pg.evaluate("localStorage.setItem('ot_sess',JSON.stringify({access_token:'a',refresh_token:'r',exp:Date.now()+3e6,uid:'u-test',email:'t@example.com'}))")
    pg.reload(); pg.wait_for_timeout(1800)
    pg.route("**/rest/v1/**", lambda r: r.fulfill(status=200, content_type="application/json", body="[]"))
    pg.evaluate("__nt.setKey('appl_test')"); pg.wait_for_timeout(400)
    pg.wait_for_selector("#tiStart", timeout=8000); pg.click('[data-tp="year"]'); pg.click("#tiStart")
    pg.wait_for_timeout(2500)
    pp = calls(pg, "RC", "purchasePackage")
    check("Start trial buys the yearly package through RevenueCat", pp and pp[-1][2]["aPackage"]["identifier"] == "$rc_annual", pp)
    check("RevenueCat knows the account", any(c[2] and c[2].get("appUserID") == "u-test" for c in calls(pg, "RC", "logIn")))
    check("Pro is on after buying", pg.evaluate("localStorage.getItem('ot_pro')==='true' && JSON.parse(localStorage.getItem('ot_sub')).iap===true"))
    # a tap always ends in something visible: Apple not answering, or a purchase that doesn't turn Pro on
    pg.evaluate("sessionStorage.removeItem('__rcOwned');localStorage.removeItem('ot_pro');localStorage.removeItem('ot_sub');localStorage.removeItem('ot_paidat')")
    pg.reload(); pg.wait_for_timeout(1800); pg.evaluate("__nt.setKey('appl_test')"); pg.wait_for_timeout(400)
    pg.wait_for_selector("#tiStart", timeout=8000)
    pg.evaluate("window.__rcMode='hang';__nt.iap.wait=400")
    pg.click("#tiStart"); pg.wait_for_timeout(100)
    busy = pg.evaluate("(()=>{const b=document.getElementById('tiStart');return b.disabled&&/One moment/.test(b.textContent)})()")
    pg.wait_for_timeout(900)
    check("Start trial shows it's working, then says when the App Store doesn't answer", busy and pg.is_visible("#acct") and "didn't answer" in pg.inner_text("#acct"), pg.inner_text("#acct")[:200])
    check("the stuck step is reported and the button works again", any("timed out at setup" in n for n in pg.evaluate("window.__iapNotes||[]")) and pg.evaluate("!document.getElementById('tiStart').disabled"), pg.evaluate("window.__iapNotes||[]"))
    pg.click("#acct [data-acct=x] >> nth=-1"); pg.wait_for_timeout(200)
    pg.evaluate("window.__rcMode='noent';__nt.iap.wait=20000"); pg.wait_for_timeout(200)
    pg.click("#tiStart"); pg.wait_for_timeout(1200)
    check("a purchase that doesn't turn Pro on says so and points to Restore", pg.is_visible("#acct") and "Restore purchases" in pg.inner_text("#acct") and localStorage_pro_off(pg), pg.inner_text("#acct")[:200])
    pg.click("#acct [data-acct=x] >> nth=-1"); pg.wait_for_timeout(200)
    pg.evaluate("window.__rcMode=''"); pg.click("#tiStart"); pg.wait_for_timeout(2500)  # buy for real again, so the checks below have an App Store plan
    check("buying works again after a failed try", pg.evaluate("localStorage.getItem('ot_pro')==='true'"))
    # More: reminder, restore, licences
    pg.evaluate("__nt.more()"); pg.wait_for_timeout(200)
    check("More has an 'On this iPhone' section", pg.evaluate("!!document.querySelector('#nMore #nRem') && !!document.querySelector('#nRestore')"))
    pg.evaluate("(()=>{const s=document.querySelector('#nRemT');s.value='08:00';s.dispatchEvent(new Event('change',{bubbles:true}));document.querySelector('#nRem').click()})()"); pg.wait_for_timeout(400)
    sc = calls(pg, "LN", "schedule")
    check("daily reminder scheduled at the chosen time", sc and sc[-1][2]["notifications"][0]["schedule"]["on"] == {"hour": 8, "minute": 0}, sc)
    pg.evaluate("__nt.setKey('appl_test')"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#nRestore').click()"); pg.wait_for_timeout(800)
    check("Restore purchases asks the App Store", bool(calls(pg, "RC", "restorePurchases")))
    pg.evaluate("__nt.manageSub()"); pg.wait_for_timeout(200)
    check("Manage plan opens Apple's subscriptions page", any(c[2] and "apps.apple.com/account/subscriptions" in c[2].get("url", "") for c in calls(pg, "Browser", "open")))
    # deleting the account says the App Store subscription keeps running
    pg.evaluate("__t.acctOpen('Account')"); pg.wait_for_timeout(300)
    if pg.evaluate("!!document.querySelector('[data-acct=del]')"):
        pg.evaluate("document.querySelector('[data-acct=del]').click()"); pg.wait_for_timeout(200)
        check("delete account warns the App Store plan keeps running", "keeps running" in pg.inner_text("#acct"))
    else:
        check("delete account warns the App Store plan keeps running", False, "no delete button found")
    # Apple button: in the app when Supabase has Apple on; on the website only once APPLE_WEB is on
    check("Apple sign-in button shows in the app", 'data-oauth="apple"' in pg.evaluate("__nt.oauth({apple:true,google:true})"))
    # the Apple button stands out from the window behind it in both looks, and the title stays clear of the close button
    for th in ("light", "dark"):
        c = br.new_context(viewport={"width": 390, "height": 844}); c.add_init_script(STUB)
        c.route("**/auth/v1/settings", lambda r: r.fulfill(status=200, content_type="application/json", body='{"external":{"apple":true,"google":true}}'))
        p = c.new_page(); p.goto(URL); p.wait_for_timeout(400); p.evaluate(SETUP); p.evaluate("t=>{const s=JSON.parse(localStorage.ot_setup);s.theme=t;localStorage.setItem('ot_setup',JSON.stringify(s))}", th)
        p.reload(); p.wait_for_timeout(1500); p.evaluate("__t.acctOpen('Create your account first')"); p.wait_for_timeout(600)
        r = p.evaluate("""()=>{const b=document.querySelector('#acct .oauth.apple'),x=document.querySelector('#acct .box'),h=x.querySelector('h2'),c=x.querySelector('.closex').getBoundingClientRect(),g=document.createRange();g.selectNodeContents(h);
          const lum=e=>{const v=getComputedStyle(e).backgroundColor.match(/[\d.]+/g).slice(0,3).map(n=>{n/=255;return n<=.03928?n/12.92:((n+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},p=lum(b),q=lum(x);
          return {theme:document.documentElement.dataset.theme||'light',ratio:(Math.max(p,q)+.05)/(Math.min(p,q)+.05),hit:[...g.getClientRects()].some(t=>t.right>c.left&&t.left<c.right&&t.bottom>c.top&&t.top<c.bottom)}}""")
        check("Apple button stands out and the title clears the close button (%s)" % th, r["theme"] == th and r["ratio"] >= 3 and not r["hit"], r); c.close()
    # Google sign-in leaves with the app's return address
    pg.evaluate("localStorage.removeItem('ot_sess')"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.oauth='google';document.body.appendChild(b);b.click()})()"); pg.wait_for_timeout(300)
    check("Google sign-in returns to chesssplits://auth", any(c[2] and "redirect_to=chesssplits%3A%2F%2Fauth" in c[2].get("url", "") for c in calls(pg, "Browser", "open")))
    # backup: wipe web storage, restart, progress comes back from native storage
    pg.evaluate("localStorage.setItem('ot_basics',JSON.stringify({x_test:1}));__nt.nbSave()"); pg.wait_for_timeout(200)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(2500)
    check("progress restored after iOS clears web storage", pg.evaluate("localStorage.getItem('ot_basics')") == json.dumps({"x_test": 1}, separators=(",", ":")), pg.evaluate("localStorage.getItem('ot_basics')"))
    ctx.close()
    # first run in the app: Apple's own price or none, never Stripe, a card or the US price typed into the page
    def first(elig, prices=True):
        c = br.new_context(viewport={"width": 390, "height": 844}); c.add_init_script(STUB); c.add_init_script("window.__rcElig=%d" % elig)
        if not prices: c.add_init_script("window.Capacitor.Plugins.Purchases.getOfferings=()=>new Promise(()=>{})")
        p = c.new_page(); p.on("pageerror", lambda e: errs.append(str(e))); p.goto(URL); p.wait_for_timeout(1500)
        shots = os.environ.get("SHOTS"); seen = []; txt = []
        for _ in range(12):
            if p.evaluate("document.getElementById('onb').hidden"): break
            k = p.evaluate("document.querySelector('#onb .ob-body').dataset.k"); seen.append(k); txt.append(p.inner_text("#onb"))
            if shots and k in ("hi", "diag"): p.screenshot(path="%s/first_%d%s_%s.png" % (shots, elig, "" if prices else "np", k))
            p.click({"hi": "[data-ob=next]", "site": "[data-ob='site:none']", "level": "[data-ob='lv:some']", "diag": "[data-ob='diag:no']", "goal": "[data-ob='goal:blunders']"}.get(k, "#onb .ob-go")); p.wait_for_timeout(350)
        txt.append(p.inner_text("#setup"))
        if shots: p.screenshot(path="%s/first_%d%s_trial.png" % (shots, elig, "" if prices else "np"))
        p.click("#tiStart"); p.wait_for_timeout(500); txt.append(p.inner_text("#acct"))
        if shots: p.screenshot(path="%s/first_%d%s_acct.png" % (shots, elig, "" if prices else "np"))
        c.close(); return seen, txt
    bad = lambda t: [w for w in ("Stripe", "Card needed", "add a card", "$4 a month", "$35") if w in t]
    seen, t = first(2)
    check("first run: welcome shows the App Store's price, and no screen mentions Stripe or a card", "then $4.99 a month" in t[0] and "Start my free week" in t[0] and "Create your account first" in t[-1] and not bad(" ".join(t)), [seen, bad(" ".join(t)), t[0][-300:], t[-1][:200]])
    seen, t = first(1)
    check("first run, free week already used: no screen promises another one", "See the plans" in t[0] and "$4.99 a month" in t[0] and not any(w in " ".join(t) for w in ("No charge", "free week")) and not bad(" ".join(t)), [seen, t[0][-300:], t[3][:300]])
    seen, t = first(2, False)
    check("first run before the App Store answers: no price is guessed on the welcome screen", "No charge for 7 days. Cancel anytime." in t[0] and "$" not in t[0], t[0][-300:])
    # the App Store doesn't send the plans at first (seen on a phone minutes after each submission to Apple): keep asking by itself
    c = br.new_context(viewport={"width": 390, "height": 844}); c.add_init_script(STUB); c.add_init_script(SETUP.replace("localStorage.clear();", ""))
    c.add_init_script("(()=>{const P=window.Capacitor.Plugins.Purchases,ok=P.getOfferings;window.__asks=0;window.__fail=true;P.getOfferings=()=>{window.__asks++;return window.__fail?Promise.reject({code:'23',message:'None of the products'}):ok()}})()")
    p = c.new_page(); p.on("pageerror", lambda e: errs.append(str(e))); p.goto(URL); p.wait_for_timeout(900); p.evaluate("__t.openTrialIntro()"); p.wait_for_timeout(700)
    wait = lambda: p.evaluate("(()=>{const w=document.getElementById('tiWait');return w&&!w.hidden?w.textContent:''})()")
    check("plans not sent yet: the plans page says so", "keep trying" in wait(), wait())
    p.click("#tiStart"); p.wait_for_timeout(600); check("plans not sent yet: signed out, the button still starts with the account", p.is_visible("#acct") and "Create your account first" in p.inner_text("#acct")); p.keyboard.press("Escape"); p.wait_for_timeout(300)
    n = p.evaluate("__asks"); p.evaluate("window.__fail=false;window.dispatchEvent(new Event('online'))"); p.wait_for_timeout(900)
    check("plans arrive later: the prices show and the line goes away", "$4.99" in p.inner_text("#setup") and wait() == "" and p.evaluate("__asks") == n + 1, [wait(), n, p.evaluate("__asks")])
    nt = p.evaluate("window.__iapNotes||[]"); check("a failed price check is reported once, and so is the recovery", sum("prices: code 23" in x for x in nt) == 1 and any("prices came after" in x for x in nt), nt)
    c.close()
    c = br.new_context(viewport={"width": 390, "height": 844}); c.add_init_script(STUB); c.add_init_script(SETUP.replace("localStorage.clear();", ""))
    c.add_init_script("(()=>{const P=window.Capacitor.Plugins.Purchases,ok=P.getOfferings;let k=0;P.getOfferings=()=>++k<2?Promise.reject({code:'23',message:'None of the products'}):ok()})()")
    p = c.new_page(); p.on("pageerror", lambda e: errs.append(str(e))); p.goto(URL); p.wait_for_timeout(900); p.evaluate("__t.openTrialIntro()"); p.wait_for_function("document.querySelector('#setup').innerText.includes('$4.99')", timeout=9000)
    check("plans arrive on the second try without a tap", True); c.close()
    # who bills this plan? Once the server says Pro too, the app must still send App Store members to Apple, never to Stripe
    def plan(native, row, owned):
        c = br.new_context(viewport={"width": 390, "height": 844})
        if native: c.add_init_script(STUB)
        if owned: c.add_init_script("sessionStorage.setItem('__rcOwned','1')")
        c.route("**/rest/v1/profiles**", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps([row])))
        c.route("**/rest/v1/progress**", lambda r: r.fulfill(status=200, content_type="application/json", body="[]"))
        p = c.new_page(); p.on("pageerror", lambda e: errs.append(str(e))); p.goto(URL); p.wait_for_timeout(400); p.evaluate(SETUP)
        p.evaluate("localStorage.setItem('ot_sess',JSON.stringify({access_token:'a',refresh_token:'r',exp:Date.now()+3e6,uid:'u-test',email:'t@example.com'}))")
        p.reload(); p.wait_for_timeout(1800); p.click("#acctBtn"); p.wait_for_timeout(300)
        acct = p.inner_text("#acct"); b = p.locator("#acct a:has-text('Manage plan')"); href = b.get_attribute("href") if b.count() else ""
        p.click("#acct [data-acct=del]"); p.wait_for_timeout(150); dele = p.inner_text("#acct")
        if native: b.click(); p.wait_for_timeout(200)
        opened = [x[2]["url"] for x in calls(p, "Browser", "open") if x[2]] if native else []
        after = p.inner_text("#acct"); p.evaluate("__nt.more()"); more = p.text_content("#moreBody"); c.close()
        return acct, href, dele, opened, after, more
    P = {"pro": True, "plan": "year", "pro_until": "2027-12-30T00:00:00Z"}
    for name, row in (("App Store plan", dict(P, stripe_subscription=None)), ("App Store plan after an old web plan", dict(P, stripe_subscription="sub_1"))):
        acct, href, dele, opened, after, more = plan(True, row, True)
        check(name + ": the app sends you to Apple and never mentions Stripe", "apps.apple.com" in href and any("apps.apple.com/account/subscriptions" in u for u in opened) and "Stripe" not in acct + more and "Apple subscription settings" in acct and "Apple subscription settings" in more, [href, opened, acct[:300]])
        check(name + ": deleting the account warns that Apple's plan keeps running", "keeps running" in dele and "cancels Pro" not in dele, dele[:500])
    acct, href, dele, opened, after, more = plan(True, dict(P, stripe_subscription="sub_1"), False)
    check("web plan in the app: no Stripe page opens, it says to use chesssplits.com", "Stripe" not in acct + more and not any("stripe" in u for u in opened) and "Manage your plan on the web" in after and "cancels Pro" in dele, [opened, acct[:300], after[:200]])
    acct, href, dele, opened, after, more = plan(False, dict(P, stripe_subscription=None), False)
    check("App Store plan on the website: points to Apple, not Stripe", "apps.apple.com" in href and "Stripe" not in acct and "iPhone app" in acct and "keeps running" in dele, [href, acct[:300]])
    acct, href, dele, opened, after, more = plan(False, dict(P, stripe_subscription="sub_1"), False)
    check("web plan on the website: still Stripe's page", "billing.stripe.com" in href and "email you paid with" in acct and "cancels Pro" in dele, [href, acct[:300]])
    # the app goes to the background for a while and comes back: the iPhone's own signals do the job even if the page's visibilitychange never fires
    c = br.new_context(viewport={"width": 390, "height": 844}); c.add_init_script(STUB); c.add_init_script("window.__AI_AUTO=1"); acc = {"data": {"ot_basics": '{"p1":1}'}, "at": "2026-12-28T00:00:00+00:00", "rating": 870}
    def table(r):
        q = r.request
        if q.method == "GET": return r.fulfill(status=200, content_type="application/json", body=json.dumps([{"data": acc["data"], "updated_at": acc["at"]}]))
        based = re.search(r"updated_at=eq\.([^&]+)", q.url) # like the real server: a save based on an older copy changes nothing
        if based and unquote(based.group(1)) != acc["at"]: return r.fulfill(status=200, content_type="application/json", body="[]")
        d = json.loads(q.post_data); acc["data"], acc["at"] = d["data"], d["updated_at"].replace("Z", "+00:00"); r.fulfill(status=200, content_type="application/json", body=json.dumps([{"updated_at": acc["at"]}]))
    GAME = '[Event "Rated"]\n[White "Me"]\n[Black "sam"]\n[Result "1-0"]\n[UTCDate "2026.12.20"]\n[UTCTime "12:00:00"]\n[WhiteElo "860"]\n[BlackElo "900"]\n[TimeControl "600"]\n\n1. e4 e5 2. Nf3 Nc6 1-0'
    c.route("**/rest/v1/profiles**", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps([P]))); c.route("**/rest/v1/progress**", table)
    c.route("https://lichess.org/**", lambda r: r.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*"}, body=GAME if "/games/" in r.request.url else json.dumps({"perfs": {"rapid": {"rating": acc["rating"], "games": 50}}})))
    p = c.new_page(); p.on("pageerror", lambda e: errs.append(str(e))); p.goto(URL); p.wait_for_timeout(400); p.evaluate(SETUP)
    p.evaluate("()=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('ot_sess',{access_token:'a',refresh_token:'r',exp:Date.now()+3e6,uid:'u-test',email:'t@example.com'});localStorage.ot_owner='u-test';s('ot_pro',true);s('ot_basics',{p1:1});s('ot_hr',820);s('ot_lv',9);s('ot_accts',{lichess:'Me',last:'lichess'})}")
    p.reload(); home = lambda: p.inner_text("#runPanel .climb-h")
    def until(f, secs=25): # wait for the result, not for a fixed time: GitHub's machines are slower
        for _ in range(secs * 5):
            if f(): return True
            p.wait_for_timeout(200)
        return False
    until(lambda: p.query_selector("#runPanel .climb-h") and "870" in home()); until(lambda: '"ot_ratings"' in json.dumps(acc["data"]), 10)
    check("app: games and rating update by themselves on opening", "870" in home(), home())
    p.evaluate("()=>{localStorage.ot_stars='{\"p1\":3}';__appL.pause()}"); until(lambda: "ot_stars" in acc["data"], 10); check("app: putting it away saves to the account", acc["data"].get("ot_stars") == '{"p1":3}', list(acc["data"]))
    acc["data"] = dict(acc["data"], ot_basics='{"p1":1,"p2":1}'); acc["at"] = "2027-01-09T00:00:00+00:00"; acc["rating"] = 905; p.wait_for_timeout(4200)
    p.evaluate("()=>{__ai.st.last=Date.now()-301000;__appL.resume()}"); until(lambda: p.evaluate("localStorage.ot_basics") == '{"p1":1,"p2":1}' and "905" in home())
    check("app: coming back brings in the other device's progress and the new rating", p.evaluate("localStorage.ot_basics") == '{"p1":1,"p2":1}' and "905" in home(), (p.evaluate("localStorage.ot_basics"), home())); c.close()
    check("no page errors", not errs, errs[:3])
    br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
