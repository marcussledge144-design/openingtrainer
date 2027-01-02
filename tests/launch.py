"""Launch checklist items 4, 7 and 9 (Dec 20).
Run: python3 tests/launch.py [port]   (needs test.html and a server on the port, default 8765)

  4. A new visitor who picks the skills test in onboarding takes it with no paywall, no account and no card;
     the results show a starting level, the weekly plan and "Start your free week", which opens the trial screen.
     Leaving the results brings the paywall back. The trial screen links to the free test.
  7/9. The trial screen shows the 7-day refund rule and marcus@chesssplits.com; yearly is selected by default.
"""
import json
import sys
from playwright.sync_api import sync_playwright

PORT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].isdigit() else "8765"
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok:
        fails.append(name)


ONB = """async()=>{for(let i=0;i<20;i++){const o=document.getElementById('onb');if(!o||o.hidden)return i;
 const bs=[...o.querySelectorAll('[data-ob]')].filter(b=>b.offsetParent);
 const p=bs.find(b=>b.dataset.ob==='diag:yes')||bs.find(b=>b.dataset.ob==='finish')||bs.find(b=>/none|nouser/.test(b.dataset.ob))
   ||bs.find(b=>!/back|skip|signin|have|find|sty:/.test(b.dataset.ob));if(!p)return -1;p.click();await new Promise(r=>setTimeout(r,300))}return -2}"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate(ONB); pg.wait_for_timeout(2500)
    st = pg.evaluate("({ft:__ft(),setup:document.getElementById('setup').hidden,crumb:document.getElementById('bCrumb').textContent})")
    check("onboarding goes to the free test, no paywall", st["ft"] == "test" and st["setup"] and "Skills test" in st["crumb"], st)
    pg.evaluate("""async()=>{for(let i=0;i<24;i++){__p.diagResult(i%3!==0);await new Promise(r=>setTimeout(r,30));if(i<23)__p.diagNext()}
      await new Promise(r=>setTimeout(r,200));document.getElementById('bDiagNext').click()}"""); pg.wait_for_timeout(2500)
    r = pg.evaluate("""(()=>{const b=document.getElementById('skillsBody');return {ft:__ft(),skills:!document.getElementById('tab-skills').hidden,
      cta:b.querySelectorAll('[data-ftgo]').length,plan:!!b.querySelector('#weekPlan'),level:!!b.querySelector('.sk-start'),
      btn:(b.querySelector('[data-ftgo]')||{}).textContent,setup:document.getElementById('setup').hidden}})()""")
    check("results: level, weekly plan, Start your free week", r["skills"] and r["plan"] and r["level"] and r["cta"] == 2 and r["btn"] == "Start your free week" and r["setup"], r)
    pg.click("[data-ftgo]"); pg.wait_for_timeout(500)
    t = pg.evaluate("""(()=>{const s=document.getElementById('setup');return {shown:!s.hidden,start:!!s.querySelector('#tiStart'),
      year:!!s.querySelector('[data-tp=year].on'),foot:[...s.querySelectorAll('.ti-foot')].map(x=>x.textContent).join(' '),terms:!!s.querySelector('a[href="terms.html"]'),free:(s.querySelector('#tiFree')||{}).textContent||''}})()""")
    check("button opens the trial screen", t["shown"] and t["start"], t)
    check("yearly selected by default", t["year"], t)
    check("refund rule and support address on the trial screen", "7 days" in t["foot"] and "marcus@chesssplits.com" in t["foot"], t)
    check("trial screen links to the terms and says starting the trial agrees to them", t["terms"] and "agree to the Terms of Service" in t["foot"], t)
    check("trial screen links back to the results", "results" in t["free"], t)
    pg.click("#tiFree"); pg.wait_for_timeout(1500)
    check("results open again without a card", pg.evaluate("!document.getElementById('tab-skills').hidden&&document.getElementById('setup').hidden"))
    pg.evaluate("document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(600)
    check("leaving the results brings the paywall back", pg.evaluate("!document.getElementById('setup').hidden&&!!document.getElementById('tiStart')"))
    pg.evaluate("localStorage.removeItem('ot_diag')"); pg.reload(); pg.wait_for_timeout(2000)
    f = pg.evaluate("(document.getElementById('tiFree')||{}).textContent||''")
    check("returning visitor sees the free test link", "free skills test" in f, f)
    pg.click("#tiFree"); pg.wait_for_timeout(2500)
    check("free test link starts the test", pg.evaluate("__ft()==='test'&&document.getElementById('setup').hidden"))
    # opening search forgives apostrophes (incl. the phone's curly one), word order, hyphens, accents and "defence"
    bad = pg.evaluate("""(()=>{var q=document.getElementById('q'),g=document.getElementById('openGrid'),out=[];
      [["kings indian","King's Indian Defense"],["king\\u2019s indian","King's Indian Defense"],["indian king","King's Indian Defense"],
       ["nimzo indian","Nimzo-Indian"],["carokann","Caro-Kann"],["grunfeld","Gr\\u00fcnfeld"],["dutch defence","Dutch Defense"],["najdorf sicilian","Najdorf"]]
      .forEach(function(p){q.value=p[0];q.dispatchEvent(new Event('input',{bubbles:true}));if(g.textContent.indexOf(p[1])<0)out.push(p[0])});
      q.value='';q.dispatchEvent(new Event('input',{bubbles:true}));return out})()""")
    check("opening search finds loosely typed names", not bad, bad)
    tp = br.new_page(); tp.goto(URL.replace("test.html", "terms.html"))
    tt = tp.evaluate("document.body.innerText")
    check("terms page loads with the owner, refund rule and law", all(k in tt for k in ["Marcus Sledge", "within 7 days of any charge", "Washington", "Effective"]) and "[CHECK]" not in tt and "[DATE]" not in tt, tt[:200])
    tp.close()

    # live checkout, with a made-up account; nothing reaches Stripe or Supabase
    LIVE = {"month": "https://buy.stripe.com/6oU4gBezG6UXerJbMu5ZC01", "year": "https://buy.stripe.com/dRm7sNezG9356Zh3fY5ZC02"}
    PORTAL = "https://billing.stripe.com/p/login/6oU3cxezGgvx3N58Ai5ZC00"
    ctx = br.new_context(viewport={"width": 390, "height": 844})
    lp = ctx.new_page(); lp.on("pageerror", lambda e: errs.append(str(e)))
    went = []
    ctx.route("**://*.supabase.co/**", lambda r: r.fulfill(status=200, content_type="application/json", body="[]"))
    ctx.route("**://buy.stripe.com/**", lambda r: (went.append(r.request.url), r.fulfill(status=200, content_type="text/html", body="checkout"))[1])
    lp.goto(URL); src = lp.content()
    check("no test-mode Stripe links left in the page", "stripe.com/test_" not in src and "login/test_" not in src)
    SEED = """()=>{localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({lvl:1,name:'T'}));localStorage.setItem('ot_code',JSON.stringify('CHESS10'));
      localStorage.setItem('ot_owner','u1');localStorage.setItem('ot_sess',JSON.stringify({access_token:'a',refresh_token:'r',exp:Date.now()+36e5,uid:'u1',email:'t@example.com'}))}"""
    for plan in ("month", "year"):
        lp.goto(URL); lp.evaluate(SEED); lp.reload(); lp.wait_for_timeout(1800)
        lp.evaluate("document.getElementById('tiStart')||__t.openTrialIntro()"); lp.wait_for_timeout(300)
        lp.click("[data-tp=%s]" % plan); lp.wait_for_timeout(200)
        if plan == "month":
            b = lp.evaluate("document.getElementById('setup').innerText")
            check("an old demo code changes nothing: 7 days, no 20% off", "Start 7-day free trial" in b and "14-day" not in b and "14 days" not in b and "20%" not in b, b[:400])
            check("the test-card note is hidden", lp.evaluate("document.getElementById('demoNote').parentNode.hidden"))
            bill = lp.evaluate("document.getElementById('billNote').textContent")
            check("no promise of an email before the trial ends", "email you before your trial" not in bill and "Cancel before the trial ends" in bill, bill)
        lp.click("#tiStart"); lp.wait_for_timeout(1200)
        u = went[-1] if went else ""
        check("%s opens its live checkout, tied to the account, with no code" % plan, u.startswith(LIVE[plan] + "?") and "client_reference_id=u1" in u and "promo" not in u, u)
    for plan in ("month", "year"):
        lp.goto(URL); lp.evaluate(SEED); lp.goto(URL + "?paid=1&plan=" + plan); lp.wait_for_timeout(1500)
        lp.evaluate("__t.showTab('goal')"); lp.wait_for_timeout(300)
        m = lp.evaluate("""(()=>{const e=document.getElementById('myPlan');return {shown:!e.hidden,text:e.textContent,links:[...e.querySelectorAll('a')].map(a=>a.href),
          fake:e.querySelectorAll('#cancelPlan,#renewSw,#undoCancel').length,days:Math.round((JSON.parse(localStorage.getItem('ot_sub')).trial))}})()""")
        check("just paid (%s): only Stripe can cancel, 7-day trial" % plan, m["shown"] and m["links"] == [PORTAL] and m["fake"] == 0 and m["days"] == 7 and "email you before your trial" not in m["text"] and "the email you paid with" in m["text"], m)

    # every Manage plan button says which email Stripe wants; free Pro given by Marcus has no Stripe page to manage
    ME = """(()=>{__t.showTab('goal');__t.acctOpen('');const t=i=>{const e=document.getElementById(i);return {text:e.innerText,portal:e.querySelectorAll('a[href*="billing.stripe.com"]').length}};
      const r={acct:t('acct')};document.querySelector('#acct [data-acct=x]')&&document.querySelector('#acct [data-acct=x]').click();r.plan=t('myPlan');__t.showTab('more');r.more=t('moreBody');return r})()"""
    for kind in ("month", "comp"):
        row = [{"pro": True, "plan": kind, "pro_until": None if kind == "comp" else "2027-02-01T00:00:00Z"}]
        ctx.unroute("**://*.supabase.co/**")
        ctx.route("**://*.supabase.co/**", lambda r, _q=None, row=row: r.fulfill(status=200, content_type="application/json", body=json.dumps(row if "/profiles" in r.request.url else [])))
        lp.goto(URL); lp.evaluate(SEED); lp.reload(); lp.wait_for_timeout(2500)
        w = lp.evaluate(ME)
        if kind == "month":
            check("a paying member sees which email to use, in all three places", all(w[k]["portal"] == 1 and "email you paid with" in w[k]["text"] for k in w), w)
        else:
            check("free Pro: no end date, no Stripe link anywhere", all(w[k]["portal"] == 0 for k in w) and "no end date" in w["acct"]["text"] and "complimentary" in w["plan"]["text"], w)
    # a creator's link (?code=): the first code this device saw is kept, and rides along to checkout as
    # "<account>__<CODE>" only when REF_CHECKOUT is on (turned on here by __REF_TEST; off on the live site until the new webhook is out)
    ctx.unroute("**://*.supabase.co/**"); ctx.route("**://*.supabase.co/**", lambda r: r.fulfill(status=200, content_type="application/json", body="[]"))
    def to_checkout(pg, q=""):
        pg.goto(URL + q); pg.wait_for_timeout(1500); pg.evaluate("document.getElementById('tiStart')||__t.openTrialIntro()"); pg.wait_for_timeout(300)
        pg.click("[data-tp=month]"); pg.wait_for_timeout(200); pg.click("#tiStart"); pg.wait_for_timeout(1200); return went[-1] if went else ""
    lp.goto(URL); lp.evaluate(SEED); lp.goto(URL + "?code=maya10"); lp.wait_for_timeout(800); lp.goto(URL + "?ref=other2"); lp.wait_for_timeout(800)
    check("a creator code from a link is kept, first one wins", lp.evaluate("localStorage.getItem('ot_ref')") == '"MAYA10"', lp.evaluate("localStorage.getItem('ot_ref')"))
    u = to_checkout(lp)
    check("with the switch off, checkout carries only the account id", u.startswith(LIVE["month"] + "?") and "client_reference_id=u1&" in u + "&" and "MAYA10" not in u, u)
    rp = ctx.new_page(); rp.add_init_script("window.__REF_TEST=1"); rp.on("pageerror", lambda e: errs.append(str(e)))
    u = to_checkout(rp)
    check("with the switch on, the creator code rides along to checkout", u.startswith(LIVE["month"] + "?") and "client_reference_id=u1__MAYA10" in u and "promo" not in u, u)
    rp.goto(URL); rp.evaluate("localStorage.removeItem('ot_ref')"); u = to_checkout(rp, "?code=bad%20code!")
    check("a malformed code from a link is ignored", "client_reference_id=u1&" in u + "&" and rp.evaluate("localStorage.getItem('ot_ref')") is None, u)
    rp.close()
    ctx.close()
    check("no page errors", not errs, errs)
    br.close()

print("FAILS:", fails)
sys.exit(1 if fails else 0)
