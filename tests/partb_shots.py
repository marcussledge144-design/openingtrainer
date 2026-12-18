"""Before/after screenshots for Prompt 12 Part B: lesson, rated puzzle, review at 390/1280, light/dark."""
import sys, os, json, time
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
PGN = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_game.pgn")).read()
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, theme in [(390, "light"), (390, "dark"), (1280, "light"), (1280, "dark")]:
        tag = ("phone" if w < 600 else "desk") + "-" + theme
        pg = b.new_page(viewport={"width": w, "height": 844 if w < 600 else 800})
        pg.route("https://yjrdzbxigktpqspdiqzm.supabase.co/**", lambda r: r.abort())
        pg.goto("http://localhost:8765/test.html")
        pg.evaluate("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'%s'}));localStorage.setItem('ot_pro','true');localStorage.setItem('ot_hr','891');localStorage.setItem('ot_pn','12');localStorage.setItem('ot_pg',JSON.stringify({r:891,rd:150,v:0.06}))" % theme)
        pg.reload(); pg.wait_for_timeout(900); pg.evaluate("document.documentElement.dataset.theme='%s'" % theme)
        # lesson
        pg.evaluate("__t.showTab('basics')"); pg.wait_for_timeout(400)
        pg.evaluate("(()=>{const b=document.querySelector('#bList .bls button');if(b)b.click()})()"); pg.wait_for_timeout(700)
        if pg.evaluate("!document.querySelector('#lintro').hidden"): pg.click("#lintro [data-li=go]"); pg.wait_for_timeout(1200)
        pg.screenshot(path=f"{OUT}/{tag}_lesson.png", full_page=w<600)
        for k, txt in [("no", "Not quite: Kb1 isn't it. Look at what they just left undefended."), ("ok", "<b>Correct!</b> That piece was free.")]:
            pg.evaluate("([k,t])=>{const m=document.querySelector('#bMsg');m.className='msg '+k;m.innerHTML=t}", [k, txt]); pg.wait_for_timeout(150)
            pg.screenshot(path=f"{OUT}/{tag}_lesson_{k}.png")
        # rated puzzle
        pg.evaluate("__t.showTab('puzzles')"); pg.wait_for_timeout(500); pg.click("#pStartRated"); pg.wait_for_timeout(3000)
        pg.screenshot(path=f"{OUT}/{tag}_puzzle.png")
        # review
        pg.evaluate("__t.showTab('leaks')"); pg.evaluate("(p)=>{__t.GR().games=__t.grParse(p,'marcuddi');__t.ogr(0)}", PGN)
        pg.wait_for_function("__t.GR().cur&&__t.GR().cur.an.done", timeout=180000); pg.wait_for_timeout(500)
        pg.screenshot(path=f"{OUT}/{tag}_review.png")
        pg.click("[data-gc=start]"); pg.wait_for_timeout(400); pg.click("[data-gc=next]"); pg.wait_for_timeout(1500)
        if pg.evaluate("!!document.querySelector('[data-gc=key]')"): pg.click("[data-gc=key]"); pg.wait_for_timeout(2500)
        pg.screenshot(path=f"{OUT}/{tag}_review_key.png")
        pg.close()
    b.close()
