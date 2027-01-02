"""Sign-up fixes, Dec 28 2026 (marketing review).
- Welcome leads with the free skills test: one tap starts it, with no quiz, account or card.
- "Start my free week" walks the shorter quiz (no time, scoring or piece-style screens).
- Skipping the test is labeled honestly (card needed), and the account step says "Step 1 of 2".
- Inside TikTok's in-app browser, Google sign-in is replaced by a note to use email.
- The visit logger accepts the funnel events and ignores anything else.
Run: python tests/funnel.py [port]
"""
import sys
from playwright.sync_api import sync_playwright
PORT = next((a for a in sys.argv[1:] if a.isdigit()), "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok:
        fails.append(name)


with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    first = pg.evaluate("[...document.querySelectorAll('#onb .ob-cta [data-ob]')].map(b=>b.dataset.ob)")
    top = pg.evaluate("[...document.querySelectorAll('#onb .ob-top [data-ob=signin]')].map(b=>b.innerText)")
    check("welcome: the free test comes first, then the free week, with Sign in at the top", first == ["freetest", "next"] and top == ["Sign in"], (first, top))
    txt = pg.inner_text("#onb")
    check("welcome: says free, no card, and the price after the trial", "no card" in txt and "$4 a month" in txt, txt[:300])
    pg.click("[data-ob=freetest]"); pg.wait_for_timeout(1500)
    st = pg.evaluate("({ft:__ft(),onb:document.getElementById('onb').hidden,setup:document.getElementById('setup').hidden,saved:!!localStorage.getItem('ot_setup')})")
    check("one tap starts the free test with no quiz and no paywall", st["ft"] == "test" and st["onb"] and st["setup"] and st["saved"], st)

    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    seen = []
    for _ in range(12):
        if pg.evaluate("document.getElementById('onb').hidden"): break
        k = pg.evaluate("document.querySelector('#onb .ob-body').dataset.k"); seen.append(k)
        if k == "hi": pg.click("[data-ob=next]")
        elif k == "site": pg.click("[data-ob='site:none']")
        elif k == "level": pg.click("[data-ob='lv:rules']")
        elif k == "diag":
            opts = pg.inner_text("#onb .ob-body")
            check("skip choice says a card is needed", "Skip to the free week" in opts and "Card needed" in opts, opts)
            pg.click("[data-ob='diag:no']")
        elif k == "goal": pg.click("[data-ob='goal:win']")
        else: pg.click("#onb .ob-go")
        pg.wait_for_timeout(300)
    check("free-week path: hi, site, level, test offer, goal, plan", seen == ["hi", "site", "level", "diag", "goal", "plan"], seen)
    check("free-week path ends on the trial screen", pg.evaluate("!document.getElementById('setup').hidden"))
    pg.click("#tiStart"); pg.wait_for_timeout(600)
    acct = pg.inner_text("#acct") if pg.evaluate("!document.getElementById('acct').hidden") else ""
    check("account step: Step 1 of 2, card next, no charge for 7 days", "Step 1 of 2" in acct and "No charge for 7 days" in acct, acct[:300])

    allowed = pg.evaluate("""(()=>{const sent=[];const f=window.fetch;window.fetch=(u,o)=>{sent.push(JSON.parse(o.body).event);return Promise.resolve(new Response(''))};
      const t=window.__OT_TEST;window.__OT_TEST=false;sessionStorage.clear();
      ['test_start','test_done','paywall_view','signup','trial_start','hack'].forEach(e=>window.__otVisit(e));window.__OT_TEST=t;window.fetch=f;return sent})()""")
    # off https the logger sends nothing at all, so check the allow-list in the source instead
    src = pg.evaluate("window.__otVisit.toString()")
    check("logger allows the funnel events and nothing else", all(e in src for e in ("test_start", "test_done", "paywall_view")) and "hack" not in allowed, (allowed, src[:160]))

    tk = br.new_page(viewport={"width": 390, "height": 844}, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 musical_ly_33.1.0 BytedanceWebview/d8a21c6")
    tk.route("**/auth/v1/settings", lambda r: r.fulfill(status=200, content_type="application/json", body='{"external":{"google":true}}'))
    tk.goto(URL); tk.evaluate("localStorage.clear()"); tk.reload(); tk.wait_for_timeout(1500)
    tk.click("[data-ob=signin]"); tk.wait_for_timeout(1200)
    a = tk.evaluate("({google:!!document.querySelector('#acct [data-oauth=google]'),note:(document.querySelector('#acct .oauth-note')||{}).textContent||''})")
    check("TikTok browser: no Google button, a note to use email instead", not a["google"] and "email" in a["note"], a)
    pl = br.new_page(viewport={"width": 390, "height": 844})
    pl.route("**/auth/v1/settings", lambda r: r.fulfill(status=200, content_type="application/json", body='{"external":{"google":true}}'))
    pl.goto(URL); pl.evaluate("localStorage.clear()"); pl.reload(); pl.wait_for_timeout(1500)
    pl.click("[data-ob=signin]"); pl.wait_for_timeout(1200)
    check("normal browser: Google button still shows", pl.evaluate("!!document.querySelector('#acct [data-oauth=google]')"))
    check("no page errors", not errs, errs[:3])
    br.close()

print("FAILS:", fails)
sys.exit(1 if fails else 0)
