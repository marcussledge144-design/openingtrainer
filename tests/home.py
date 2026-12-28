"""Design pass Dec 23: welcome board and Home's one next step.
- Welcome: the fork board shows and loops; "Get started" stays on screen at phone and laptop sizes.
- New beginner: one ink button, the skills test as a text link; the button names the same lesson as the
  Learn row and opens that lesson (the Learn row used to show a lesson from the old 5-level map).
- Someone who knows the rules: "Find your strengths" is the one ink button, the rest are links.
Run: python tests/home.py [port]
"""
import os, sys, json
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok: fails.append(name)
def setup(level, lv=None):
    js = ("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:%s,sound:false,theme:'light'}));"
          "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_tour','1')") % json.dumps(level)
    if lv: js += ";localStorage.setItem('ot_lv','%d')" % lv
    return js
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for vw, vh in [(390, 844), (1280, 720)]:
        ctx = br.new_context(viewport={"width": vw, "height": vh}); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_timeout(600); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
        check("%dx%d welcome shows the fork board" % (vw, vh), pg.evaluate("!!document.querySelector('#obDemo .board .sq')"))
        cap0 = pg.inner_text("#obDemoCap"); pg.wait_for_timeout(3000)
        check("%dx%d the board moves on" % (vw, vh), pg.inner_text("#obDemoCap") != cap0, cap0)
        b = pg.evaluate("(()=>{const r=document.querySelector('.ob-go').getBoundingClientRect();return r.bottom<=innerHeight})()")
        check("%dx%d Get started is on screen" % (vw, vh), b)
        check("%dx%d no 2000 claim on the welcome" % (vw, vh), "2000" not in pg.inner_text("#onb"))
        check("%dx%d no page errors" % (vw, vh), not errs, errs[:2])
        ctx.close()
    ctx = br.new_context(viewport={"width": 390, "height": 844}); pg = ctx.new_page()
    pg.goto(URL); pg.wait_for_timeout(600)
    for lv in (None, 2):
        pg.evaluate(setup("beginner", lv)); pg.reload(); pg.wait_for_timeout(1800)
        tag = "level %s" % (lv or 1)
        prim = pg.evaluate("[...document.querySelectorAll('#tab-home .homeL .btn.primary')].filter(b=>b.offsetParent).map(b=>b.textContent)")
        check(tag + ": one ink button on Home", len(prim) == 1, prim)
        go = pg.inner_text("#goBtn"); sub = pg.inner_text("#startHereSub")
        nxt = sub.split("next: ")[-1]
        check(tag + ": the button names the Learn row's next lesson", go == "Start: " + nxt, (go, sub))
        names = pg.evaluate("__p.levels()[__p.curLv()-1].ch[0].lessons.map(l=>l.title)")
        check(tag + ": that lesson is in the current level", nxt in names, (nxt, names))
        h1 = pg.inner_text("#runPanel h1")
        check(tag + ": headline fits", (h1 == "Start with lesson 1.") == (lv is None), h1)
        check(tag + ": skills test is a link", pg.evaluate("!!document.querySelector('.cl-acts.after .cl-link[data-diag]')"))
        pg.click("#goBtn"); pg.wait_for_timeout(1500)
        check(tag + ": the button opens that lesson", pg.inner_text("#bTitle") == nxt, pg.inner_text("#bTitle"))
    pg.evaluate(setup("intermediate")); pg.reload(); pg.wait_for_timeout(1800)
    prim = pg.evaluate("[...document.querySelectorAll('#tab-home .homeL .btn.primary')].filter(b=>b.offsetParent).map(b=>b.textContent)")
    check("knows the rules: Find your strengths is the one ink button", prim == ["Find your strengths"], prim)
    check("knows the rules: the lesson button reads as a quiet link", pg.evaluate("document.querySelector('#goBtn').classList.contains('cl-link') && /^Or /.test(document.querySelector('#goBtn').textContent)"))
    # Dec 28: the starting level follows the 20-level scale, and cards show real positions
    for hr, tier in ((250, "Trailhead"), (891, "Base Camp"), (1500, "High Camp")):
        pg.evaluate(setup("beginner") + ";localStorage.setItem('ot_hr','%d')" % hr); pg.reload(); pg.wait_for_timeout(1500)
        nm = pg.evaluate("(document.querySelector('.tier-nm')||{}).textContent||''")
        check("rated %d with no saved level starts in %s" % (hr, tier), tier in nm, nm)
    for ans, tier in (("new", "Trailhead"), ("some", "Base Camp"), ("lots", "The Ridge")):
        pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1200)
        pg.click("[data-ob=next]"); pg.click("[data-ob='site:none']"); pg.wait_for_timeout(300); pg.click("[data-ob='lv:%s']" % ans); pg.wait_for_timeout(300)
        pg.click("[data-ob='diag:no']"); pg.wait_for_timeout(200); pg.click("[data-ob='goal:win']"); pg.wait_for_timeout(300); pg.click("[data-ob='time:10']"); pg.wait_for_timeout(300)
        pg.click("[data-ob=next]"); pg.wait_for_timeout(200); pg.click("[data-ob=next]"); pg.wait_for_timeout(300)
        start = pg.inner_text(".ob-plan .ob-row b")
        pg.click("[data-ob=finish]"); pg.wait_for_timeout(600)
        lv = pg.evaluate("__p.levels()[__p.curLv()-1].name")
        check("answer '%s' starts in %s, and the plan says so" % (ans, tier), tier in start and lv == start, (start, lv))
    box = pg.inner_text("#setup")
    check("trial screen shows today's puzzle as a board and promises the reminder email", pg.evaluate("document.querySelectorAll('#setup .ti-show .mb i').length") >= 5 and "email you 3 days before your trial ends" in box, box[:200])
    pg.evaluate(setup("beginner")); pg.reload(); pg.wait_for_timeout(1200); pg.click('#tbar [data-nav="openings"]'); pg.wait_for_timeout(900)
    # the first White and first Black card: 10 half-moves in, the reader's own king on the bottom rank
    sides = pg.evaluate("""[...document.querySelectorAll('#starter .op-card')].slice(0,4).map(c=>{const me=c.querySelector('.op-you').classList.contains('w')?'w':'k',
      k=[...c.querySelectorAll('.mb i')].filter(i=>i.querySelector('.tk.'+me))[0];return [c.dataset.id,c.querySelectorAll('.mb i').length,k?parseFloat(k.style.top):-1]})""")
    check("opening cards draw the position from your side", len(sides) == 4 and all(n > 20 and top == 87.5 for _, n, top in sides), sides)
    # Dec 28: the "White to move" label kept the last lesson's side in the mini-games. Open each one after a lesson with the other side to move.
    lb = br.new_page(viewport={"width": 390, "height": 844}); lb.route("https://yjrdzbxigktpqspdiqzm.supabase.co/**", lambda r: r.abort()); lerr = []; lb.on("pageerror", lambda e: lerr.append(str(e)))
    lb.goto(URL); lb.evaluate(setup("beginner") + ";localStorage.setItem('ot_hr','891')"); lb.reload(); lb.wait_for_timeout(500)
    wrong = lb.evaluate("""async()=>{var out=[],n=0,L=[];__p.levels().forEach(l=>l.ch[0].lessons.forEach((s,i)=>L.push([l.lv,i,s.kind,s.id])));
      var el=()=>document.getElementById('bboard-tm'),txt=()=>{var e=el();return !e||e.hidden?'':e.textContent};
      for(const [lv,i,k,id] of L.filter(x=>['hunt','checks','drill','quiz','squares'].includes(x[2]))){for(const other of ['White to move','Black to move']){
        __p.openNode(lv,i);await new Promise(r=>setTimeout(r,40));if(el()){el().hidden=false;el().dataset.t=other;el().textContent=other}
        __p.openNode(lv,i);await new Promise(r=>setTimeout(r,40));var B=__t.BZ(),g=B.game,want=g&&g.turn?(g.turn()==='w'?'White':'Black')+' to move':'';n++;if(B.l.id===id&&txt()!==want)out.push([id,k,txt(),want])}}
      return {n:n,out:out}}""")
    check("every mini-game says the right side to move", wrong["n"] >= 20 and not wrong["out"] and not lerr, [wrong, lerr[:2]])
    lb.close()
    # Dec 28: on a slow phone the page waits behind a plain splash instead of showing half-styled and jumping
    sp = br.new_page(viewport={"width": 390, "height": 844}); sp.route("https://yjrdzbxigktpqspdiqzm.supabase.co/**", lambda r: r.abort())
    sp.add_init_script("""window.__cls=0;window.__early=[];new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true});
      (function f(){const b=document.body;if(b&&!document.querySelector('#climb'))window.__early.push(+getComputedStyle(b).opacity);requestAnimationFrame(f)})()""")
    sp.goto(URL); sp.evaluate(setup("beginner") + ";localStorage.setItem('ot_hr','891')"); sp.context.new_cdp_session(sp).send("Emulation.setCPUThrottlingRate", {"rate": 4})
    sp.reload(); sp.wait_for_function("!document.documentElement.classList.contains('boot')", timeout=9000); sp.wait_for_timeout(900)
    r = sp.evaluate("({cls:window.__cls,early:window.__early.filter(o=>o>0).length,op:getComputedStyle(document.body).opacity,home:document.querySelector('#homeSplits').offsetHeight>100})")
    check("slow phone: Home appears once, finished, and nothing jumps", r["cls"] < 0.1 and r["early"] == 0 and r["op"] == "1" and r["home"], r)
    sp.close()
    br.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
