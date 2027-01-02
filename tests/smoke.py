"""ChessSplits smoke / regression suite.
Run:  python3 <webapp-testing>/scripts/with_server.py --server "python3 -m http.server 8765" --port 8765 -- python3 tests/smoke.py [--quick]
Needs test.html in the repo root (python3 tests/mktest2.py), which exposes window.__t / window.__p hooks.
Writes tests/out/report.json and screenshots to tests/out/<config>/.
"""
import json, os, sys, time, re, traceback
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright

URL = "http://localhost:8765/test.html"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SB = "https://yjrdzbxigktpqspdiqzm.supabase.co/**"
PGN = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_game.pgn")).read()
DAY = int(time.time() // 86400)
QUICK = "--quick" in sys.argv

STATES = {
    "none": {},
    "mid": {"ot_hr": 891, "ot_rhist": [[DAY-21, 700], [DAY-14, 780], [DAY-7, 840], [DAY, 891]], "ot_goal": 1200},
    "above": {"ot_hr": 1215, "ot_rhist": [[DAY-21, 1000], [DAY-14, 1100], [DAY-7, 1180], [DAY, 1215]], "ot_goal": 1200},
    "dropped": {"ot_hr": 830, "ot_rhist": [[DAY-20, 800], [DAY-10, 905], [DAY-3, 880], [DAY, 830]], "ot_goal": 1200},
    "one": {"ot_hr": 650, "ot_rhist": [[DAY, 650]]},
    "far": {"ot_hr": 600, "ot_rhist": [[DAY-30, 550], [DAY, 600]], "ot_goal": 2200},
    "near": {"ot_hr": 1150, "ot_rhist": [[DAY-30, 1000], [DAY, 1150]], "ot_goal": 1200},
}
BLUNDERS = [{"id": "b%d" % i, "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1", "played": "a6", "accept": ["e5"],
             "loss": 300, "move": 1, "habit": "hung", "box": 0, "due": 0} for i in range(2)]

AUDIT_JS = r"""(phone)=>{
 const out=[];const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);if(e.closest('details:not([open])')&&!e.closest('summary'))return false;return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'&&!e.closest('[hidden]')};
 const lbl=e=>(e.innerText||e.getAttribute('aria-label')||e.id||e.className||e.tagName).toString().trim().slice(0,40);
 const sw=document.scrollingElement.scrollWidth;if(sw>innerWidth+2)out.push(['major','page scrolls sideways ('+sw+'px wide at '+innerWidth+')']);
 document.querySelectorAll('button,a,h1,h2,h3,b,small,p,span,label').forEach(e=>{if(!vis(e)||e.closest('.sr-only'))return;const s=getComputedStyle(e);
   const pb=e.closest('[aria-label]');if(e.scrollWidth>e.clientWidth+2&&(s.overflowX==='hidden'||s.textOverflow==='ellipsis')&&e.clientWidth>0&&e.children.length===0&&!(pb&&pb.getAttribute('aria-label').trim()===e.innerText.trim()))out.push(['minor','text cut off: '+lbl(e)]);
   const r=e.getBoundingClientRect();if(r.right>innerWidth+2&&e.children.length===0&&e.innerText&&e.innerText.trim())out.push(['major','text runs off screen: '+lbl(e)])});
 const btns=[...document.querySelectorAll('button,a[href],input,select,[role=button]')].filter(vis).filter(e=>!e.closest('[inert],.blur,[aria-hidden=true]'));
 const fixedish=e=>{for(let p=e;p&&p!==document.body;p=p.parentElement){const ps=getComputedStyle(p).position;if(ps==='fixed'||ps==='sticky')return true}return false};
 if(phone)btns.forEach(e=>{const r=e.getBoundingClientRect();if(e.closest('.board,.sq,.gr-moves,.mvs'))return;if(e.type==='checkbox'||e.type==='radio'){const l=e.closest('label');if(l){const q=l.getBoundingClientRect();if(q.height>=44&&q.width>=44)return}}
   if(r.height<44&&r.width<44)out.push(['minor','tap target '+Math.round(r.width)+'x'+Math.round(r.height)+': '+lbl(e)]);
   else if(r.height<36)out.push(['minor','short tap target '+Math.round(r.width)+'x'+Math.round(r.height)+': '+lbl(e)])});
 const seen=new Set(),y0=scrollY,H=document.scrollingElement.scrollHeight;
 for(let y=0;y<H;y+=Math.round(innerHeight*0.7)){scrollTo(0,y);
   const live=btns.filter(e=>!fixedish(e)).filter(e=>{const r=e.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight)return false;const h=document.elementFromPoint(Math.min(innerWidth-1,r.left+r.width/2),r.top+r.height/2);return !!h&&(h===e||e.contains(h)||h.contains(e))});
   for(let i=0;i<live.length;i++)for(let j=i+1;j<live.length;j++){if(live[i].contains(live[j])||live[j].contains(live[i]))continue;const a=live[i].getBoundingClientRect(),c=live[j].getBoundingClientRect();
     const w=Math.min(a.right,c.right)-Math.max(a.left,c.left),h=Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top);const k=lbl(live[i])+' / '+lbl(live[j]);
     if(w>6&&h>6&&!seen.has(k)){seen.add(k);out.push(['major','buttons overlap: '+k])}}}
 scrollTo(0,y0);
 return out}"""

FOCUS_JS = r"""()=>{const out=[];const el=document.activeElement;if(!el||el===document.body)return null;const s=getComputedStyle(el);
 const ring=(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0)||(s.boxShadow&&s.boxShadow!=='none');
 return {ring:!!ring,label:(el.innerText||el.getAttribute('aria-label')||el.id||el.tagName).trim().slice(0,40)}}"""


class Run:
    def __init__(self, w, theme):
        self.w, self.theme = w, theme
        self.name = "%s-%s" % ("phone" if w < 600 else "desk", theme)
        self.dir = os.path.join(OUT, self.name); os.makedirs(self.dir, exist_ok=True)
        self.bugs, self.console, self.flows = [], [], {}
        self.shots = 0

    def bug(self, sev, flow, msg, shot=None, steps=None):
        key = (sev, flow, msg)
        if any((b["sev"], b["flow"], b["msg"]) == key for b in self.bugs): return
        self.bugs.append({"sev": sev, "flow": flow, "msg": msg, "shot": shot, "steps": steps, "config": self.name})

    def start(self, pw):
        self.b = pw.chromium.launch(headless=True)
        self.pg = self.b.new_page(viewport={"width": self.w, "height": 844 if self.w < 600 else 800})
        self.pg.on("pageerror", lambda e: self.console.append(("pageerror", (getattr(e, "stack", None) or str(e)).replace("\n", " | ")[:400])))
        self.pg.on("console", lambda m: self.console.append(("console", m.text)) if m.type == "error" else None)
        self.pg.on("requestfailed", lambda r: self.console.append(("requestfailed", r.url)) if "supabase.co" not in r.url and "speech" not in r.url else None)
        self.pg.route(SB, lambda r: r.abort())
        self.pg.add_init_script("""(()=>{let n=0;try{new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)n+=e.value;window.__cls=n}).observe({type:'layout-shift',buffered:true})}catch(e){}})()""")
        self.pg.goto(URL); self.pg.wait_for_load_state("networkidle")

    def setst(self, st=None, extra=None, setup=True):
        js = "localStorage.clear();"
        if setup:
            js += "localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'%s'}));localStorage.setItem('ot_pro','true');localStorage.setItem('ot_mins','15');localStorage.setItem('ot_trialseen','1');" % self.theme
        for k, v in {**(st or {}), **(extra or {})}.items():
            js += "localStorage.setItem(%s,%s);" % (json.dumps(k), json.dumps(json.dumps(v)))
        self.pg.evaluate(js); self.pg.reload(); self.pg.wait_for_load_state("networkidle"); self.pg.wait_for_timeout(500)
        self.pg.evaluate("document.documentElement.dataset.theme='%s'" % self.theme)

    def ev(self, js, arg=None):
        return self.pg.evaluate(js, arg) if arg is not None else self.pg.evaluate(js)

    def shot(self, flow, label):
        self.shots += 1; p = os.path.join(self.dir, "%02d_%s_%s.png" % (self.shots, flow, label))
        self.pg.screenshot(path=p, full_page=True); return p

    def audit(self, flow, label):
        p = self.shot(flow, label)
        for sev, msg in self.ev(AUDIT_JS, self.w < 600):
            self.bug(sev, flow, msg + " [" + label + "]", p)
        return p

    def tab_focus(self, flow, n=12):
        missing = []
        for _ in range(n):
            self.pg.keyboard.press("Tab"); r = self.ev(FOCUS_JS)
            if r and not r["ring"]: missing.append(r["label"])
        if missing: self.bug("minor", flow, "no visible focus ring on: " + ", ".join(sorted(set(missing))[:6]))

    def visible(self, sel):
        return self.ev("(s)=>{const e=document.querySelector(s);if(!e)return false;const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&!e.closest('[hidden]')}", sel)

    def tab_shown(self):
        return self.ev("()=>{const t=[...document.querySelectorAll('main section[id^=tab-],section[id^=tab-]')].filter(s=>!s.hidden).map(s=>s.id);return t[0]||null}")

    def flow(self, name, fn):
        want = os.environ.get("SMOKE_FLOWS")
        if want and name not in want.split(","): return
        t0 = time.time(); c0 = len(self.console)
        try:
            fn(); ok = True
        except Exception as e:
            ok = False; p = None
            try: p = self.shot(name, "error")
            except Exception: pass
            self.bug("blocker", name, "flow failed: %s" % str(e).split("\n")[0][:200], p, traceback.format_exc().splitlines()[-3:])
        for kind, txt in self.console[c0:]:
            if "supabase" in txt.lower() or txt.startswith("Failed to load resource"): continue   # failed requests are logged with their URL below
            self.bug("major" if kind != "requestfailed" else "minor", name, "%s: %s" % (kind, txt[:200]))
        self.flows[name] = {"ok": ok, "s": round(time.time() - t0, 1)}


# ---------------------------------------------------------------- flows
def f_onboarding(r, yes):
    def run():
        r.setst(setup=False)
        if not r.visible("#onb"): r.ev("__t.openOnboard()"); r.pg.wait_for_timeout(300)
        seen = []
        for step in range(16):
            if not r.visible("#onb"): break
            k = r.ev("(document.querySelector('#onb .ob-body')||{dataset:{}}).dataset.k")
            seen.append(k)
            if step < 9: r.audit("onboarding", "step_%s" % k)
            if k == "diag": r.pg.click('[data-ob="diag:%s"]' % ("yes" if yes else "no"))
            elif k == "site": r.pg.click('[data-ob="site:none"]')
            elif k == "hi": r.pg.click('[data-ob="next"]')   # the welcome's main button now starts the free test; the quiz is the second button
            elif r.visible('[data-ob="lv:rules"]'): r.pg.click('[data-ob="lv:rules"]')   # "New to chess" isn't offered the 24-question test (tests/fixes.py checks that)
            elif r.ev("!!document.querySelector('#onb .ob-go')"): r.pg.click("#onb .ob-go")
            else: r.pg.click("#onb .ob-opt")
            r.pg.wait_for_timeout(250)
        if "diag" not in seen: r.bug("major", "onboarding", "the Find your strengths step never appeared", steps=seen)
        if r.visible("#onb"): r.bug("blocker", "onboarding", "onboarding never finished", steps=seen)
        r.pg.wait_for_timeout(600); r.audit("onboarding", "after_" + ("yes" if yes else "skip"))
        if r.visible("#setup"):
            r.audit("paywall", "trial_intro")
            r.ev("__p.onbAfter()"); r.pg.wait_for_timeout(1500)   # stands in for a finished Stripe test checkout
        if yes:
            r.pg.wait_for_timeout(1500)
            if not r.ev("!!(__p.BZ()&&__p.BZ().diag)"): r.bug("major", "onboarding", "chose Yes to the skills test but it did not start after setup", r.shot("onboarding", "no_test"))
    return run


def f_home_states(r):
    for name, st in STATES.items():
        r.setst(st); r.ev("__t.showTab('home')"); r.pg.wait_for_timeout(400)
        r.audit("home", name)
        if name != "none":
            prim = r.ev("[...document.querySelectorAll('.climb2 .rg.you .btn.primary')].length")
            reached = name == "above"
            if not reached and prim != 1: r.bug("major", "home", "current rung has %d primary buttons in state %s" % (prim, name))
            n = r.ev("document.querySelectorAll('.climb2 .rg:not(.you)').length")
            if n > 6: r.bug("major", "home", "%d named rungs in state %s (max 6)" % (n, name))
        cls = r.ev("window.__cls||0")
        if cls > 0.1: r.bug("minor", "home", "layout shift %.2f on Home (%s)" % (cls, name))
    r.tab_focus("home")


def f_learn(r):
    r.setst(STATES["mid"]); r.ev("__t.showTab('basics')"); r.pg.wait_for_timeout(400); r.audit("learn", "list")
    r.ev("(()=>{const b=document.querySelector('#bList .bls button, #bList button[data-l], .bls button');if(b)b.click()})()"); r.pg.wait_for_timeout(900)
    if r.visible("#lintro"):
        r.audit("learn", "intro"); r.pg.click("#lintro [data-li=go]"); r.pg.wait_for_timeout(600)
    if not r.visible("#bLesson"): raise Exception("could not open a lesson from the Learn list")
    r.audit("learn", "lesson")
    if r.visible("#bHintL"): r.pg.click("#bHintL"); r.pg.wait_for_timeout(300); r.audit("learn", "hint")
    for _ in range(20):
        if r.ev("!!__p.BZ().doneAll"): break
        r.ev("(()=>{const B=__p.BZ();B.missed=false;__t.got('<b>Right.</b>');const n=document.querySelector('#bNextItem');if(n&&!B.doneAll)n.click()})()"); r.pg.wait_for_timeout(150)
    if not r.ev("!!__p.BZ().doneAll"): r.bug("major", "learn", "could not finish a lesson")
    r.audit("learn", "done")
    r.pg.click("#bBack"); r.pg.wait_for_timeout(400)
    if not r.visible("#bList"): r.bug("major", "learn", "Back from a finished lesson did not return to the lesson list")


def f_endgame(r):
    """Prompt 16: Play it out after an endgame puzzle, Back to lesson, and the Endgame practice list"""
    r.setst(STATES["mid"]); r.ev("__t.showTab('basics')"); r.pg.wait_for_timeout(400)
    ok = r.ev("""(()=>{const ls=__p.levels();for(let v=0;v<ls.length;v++)for(let c=0;c<ls[v].ch.length;c++)for(let l=0;l<ls[v].ch[c].lessons.length;l++){
        if(ls[v].ch[c].lessons[l].id==='t_pawn1'){const b=document.createElement('button');b.dataset.learn=(v+1)+','+c+','+l;document.body.appendChild(b);b.click();b.remove();return true}}return false})()""")
    if not ok: r.bug("major", "endgame", "could not find the pawn endgame lesson t_pawn1"); return
    for _ in range(40):
        if r.ev("!!(__p.BZ().cur&&__p.BZ().cur.puz&&__p.BZ().game)"): break
        r.pg.wait_for_timeout(250)
    if r.visible("#lintro"): r.pg.click("#lintro [data-li=go]"); r.pg.wait_for_timeout(800)
    if not r.ev("!!(__p.BZ().l&&__p.BZ().l.id==='t_pawn1'&&__p.BZ().cur&&__p.BZ().cur.puz)"): r.bug("major", "endgame", "endgame lesson did not load a puzzle"); return
    right0 = r.ev("__p.BZ().right")
    r.ev("(()=>{const B=__p.BZ();B.missed=false;__t.got('<b>Right.</b>')})()"); r.pg.wait_for_timeout(400)
    if not r.ev("__p.playItOutAvailable()"): r.bug("major", "endgame", "no Play it out button after a solved endgame puzzle"); return
    r.audit("endgame", "lesson-solved")
    r.pg.click("#bPlayOut")
    for _ in range(40):
        if r.ev("!!(__p.endgState()&&__p.endgState().endg)"): break
        r.pg.wait_for_timeout(250)
    if not r.visible("#tab-play"): r.bug("major", "endgame", "Play it out did not open the play screen"); return
    r.audit("endgame", "play-it-out")
    r.ev("__p.endgForce('win')"); r.pg.wait_for_timeout(300)
    if not r.visible("[data-pl=endgback]"): r.bug("major", "endgame", "no Back to lesson button after the play-out ended"); return
    r.pg.click("[data-pl=endgback]"); r.pg.wait_for_timeout(500)
    if not r.visible("#bLesson"): r.bug("major", "endgame", "Back to lesson did not return to the lesson")
    elif not r.ev("__p.BZ().l.id==='t_pawn1'&&__p.BZ().right===%d" % (right0 + 1)): r.bug("major", "endgame", "lesson state changed after playing it out")
    elif "Played it out" not in r.ev("document.querySelector('#bMsg').innerText"): r.bug("minor", "endgame", "lesson message does not show the play-out result")
    # practice list
    lst = r.ev("__p.endgList()")
    if not lst or len(lst) < 20: r.bug("major", "endgame", "Endgame practice list has %s positions" % (len(lst) if lst else 0)); return
    r.pg.wait_for_timeout(300); r.audit("endgame", "practice-list")
    hold = [x for x in lst if x["goal"] == "hold"][0]
    r.ev("__p.endgOpen('%s')" % hold["id"]); r.pg.wait_for_timeout(500)
    if not r.visible("#tab-play"): r.bug("major", "endgame", "a practice position did not open"); return
    r.ev("__p.endgForce('hold')"); r.pg.wait_for_timeout(300)
    r.pg.click("#yBack"); r.pg.wait_for_timeout(400)
    if not r.visible("#tab-endg"): r.bug("major", "endgame", "Back from a practice position did not return to the list")
    best = r.ev("(__t.store?null:null)||JSON.parse(localStorage.getItem('ot_endg')||'{}')['%s']" % hold["id"])
    if not best or best.get("best") != "hold": r.bug("major", "endgame", "practice result was not saved: %s" % best)


def f_stats(r):
    """Prompt 17 screen: Your stats (empty state, full render, work button, Back)"""
    r.setst(STATES["mid"]); r.ev("__t.showTab('leaks')"); r.pg.wait_for_timeout(300)
    if not r.visible("#bStatsGo"): r.bug("major", "stats", "no Your stats button on the Review tab"); return
    r.ev("__p.statsSeed(0)"); r.pg.click("#bStatsGo"); r.pg.wait_for_timeout(300)
    if not r.visible("#tab-stats"): r.bug("major", "stats", "Your stats did not open"); return
    if "Not enough games" not in r.ev("document.querySelector('#statsBody').innerText"): r.bug("major", "stats", "empty state missing with 0 games")
    r.audit("stats", "empty")
    r.ev("__p.statsSeed(40)"); r.pg.wait_for_timeout(300)
    st = r.ev("__p.statsState()")
    if not st or st["games"] != 40 or not st["hasTime"] or st["openings"] < 3 or st["work"] is None: r.bug("major", "stats", "stats state wrong: %s" % st); return
    txt = r.ev("document.querySelector('#statsBody').innerText")
    for t in ["Based on 40 games", "Accuracy by phase", "Results by opening", "Time trouble", "Trend", "What to work on"]:
        if t not in txt: r.bug("major", "stats", "section missing: " + t)
    if r.ev("document.documentElement.scrollWidth>document.documentElement.clientWidth+1"): r.bug("major", "stats", "stats screen scrolls sideways")
    r.pg.wait_for_timeout(200); r.audit("stats", "full")
    r.ev("document.querySelector('[data-stc=b]').click()"); r.pg.wait_for_timeout(200)
    if not r.visible("#tab-stats"): r.bug("major", "stats", "Black toggle left the screen")
    if not r.ev("!!document.querySelector('[data-stw]')"): r.bug("major", "stats", "no work button"); return
    r.ev("document.querySelector('[data-stw]').click()"); r.pg.wait_for_timeout(500)
    if r.visible("#tab-stats"): r.bug("major", "stats", "the work button did not navigate")
    r.ev("__p.statsOpen()"); r.pg.wait_for_timeout(200)
    r.pg.click("#tab-stats .back"); r.pg.wait_for_timeout(300)
    if not r.visible("#tab-leaks"): r.bug("major", "stats", "Back did not return to Review")
    r.ev("__p.statsSeed(0)")


def f_drills(r):
    r.setst(STATES["mid"], {"ot_blunders": BLUNDERS})
    def started(sel_js, flow, label, wait=3000):
        r.ev("__t.showTab('home')"); r.pg.wait_for_timeout(200); r.ev(sel_js); r.pg.wait_for_timeout(wait)
        if not r.visible("#bLesson"): r.bug("blocker", flow, label + " did not open"); return False
        r.audit(flow, label)
        if not r.visible("#bPlay [data-bplay]"): r.bug("major", flow, "no Play from here in " + label)
        return True
    started("__t.openDaily()", "drills", "todays10")
    r.pg.click("#bBack"); r.pg.wait_for_timeout(400)
    if r.tab_shown() != "tab-home": r.bug("major", "drills", "Back from Today's 10 did not go Home")
    r.ev("__t.showTab('puzzles')"); r.pg.wait_for_timeout(600); r.audit("puzzles", "tab")
    r.pg.click("#pStartRated"); r.pg.wait_for_timeout(3000)
    if not r.ev("!!__p.BZ().rated"): r.bug("blocker", "drills", "rated puzzles did not start")
    else: r.audit("drills", "rated")
    r.pg.click("#bBack"); r.pg.wait_for_timeout(400)
    if r.tab_shown() != "tab-puzzles": r.bug("major", "drills", "Back from rated puzzles did not return to Puzzles")
    r.ev("__t.showTab('home')"); r.pg.wait_for_timeout(300)
    r.pg.locator(".chip[data-thm], .lnk[data-thm]").first.click(); r.pg.wait_for_timeout(3500)
    if not (r.visible("#bLesson") and r.ev("__p.BZ().crumb") == "Practice set"): r.bug("blocker", "drills", "tapping a rung theme did not start a practice set")
    else: r.audit("drills", "practice_set")
    r.pg.click("#bBack"); r.pg.wait_for_timeout(400)
    if r.tab_shown() != "tab-home": r.bug("major", "drills", "Back from a practice set opened from Home did not go Home")
    r.ev("__t.showTab('basics')"); r.pg.wait_for_timeout(400)
    if r.visible("#bMist"):
        r.pg.click("#bMist"); r.pg.wait_for_timeout(2500); r.audit("drills", "most_missed")
    else: r.bug("minor", "drills", "Most-missed ideas button not visible on Learn")


def f_skills(r):
    r.setst(STATES["mid"]); r.ev("__t.showTab('home')"); r.pg.wait_for_timeout(300)
    r.pg.click("[data-diag], [data-skills]"); r.pg.wait_for_function("__p.BZ().diag&&__p.BZ().cur", timeout=20000); r.pg.wait_for_timeout(800)
    r.audit("skills", "question")
    for i in range(24):
        a = r.ev("__p.BZ().cur.area")
        r.ev("__p.diagResult(%s)" % ("false" if a in ("end", "calc", "def") else "true")); r.pg.wait_for_timeout(40)
        if i < 23: r.ev("__p.diagNext()")
    r.pg.click("#bDiagNext"); r.pg.wait_for_timeout(1500)
    if not r.visible("#tab-skills"): raise Exception("results screen did not open after 24 positions")
    if not r.ev("document.querySelectorAll('.radar polygon.typ').length"): r.bug("major", "skills", "results radar has no typical shape")
    r.audit("skills", "results")
    n = r.ev("document.querySelectorAll('.sk-go').length")
    if n < 1: r.bug("major", "skills", "no Start training buttons on results")
    r.pg.locator(".sk-go").first.click(); r.pg.wait_for_timeout(3500)
    if not r.visible("#bLesson"): r.bug("blocker", "skills", "Start training did not open a set")
    else: r.audit("skills", "training")
    r.ev("__p.openSkills('home')"); r.pg.wait_for_timeout(800); r.pg.click("#skRetest"); r.pg.wait_for_timeout(3000)
    if not r.ev("!!__p.BZ().diag"): r.bug("major", "skills", "Retake did not start the test")


def f_skillgames(r):
    """the skill shape starts from the skills test, then moves with game tallies (ot_gstats .sk)"""
    import time
    A = {"free": 900, "fork": 850, "pin": 880, "mate": 920, "def": 860, "calc": 870, "end": 840, "open": 900}
    diag = {"hist": [{"t": int(time.time() * 1000), "pn": 0, "overall": 880, "a": A, "s": {k: [2, 3] for k in A}, "solved": 16, "n": 24, "set": False}]}
    def games(n, sk):
        return {"2026.12.%02d|opp%d" % (n - i, i): {"d": "2026-12-%02d" % (n - i), "s": "lichess", "c": "w", "r": "W", "tc": "10+0", "base": 600, "inc": 0, "eco": None, "op": None,
                "myElo": 880, "oppElo": 880, "acc": {"o": 96, "m": 83, "e": 80}, "n": 60, "tt": False, "ta30": None, "at": 1, "sk": sk} for i in range(n)}
    # test only: the shape is exactly the test result
    r.setst(STATES["mid"], {"ot_diag": diag, "ot_gstats": {}}); r.ev("__p.openSkills('home')"); r.pg.wait_for_timeout(900)
    if not r.visible("#tab-skills"): raise Exception("skills screen did not open with a saved test")
    if r.ev("document.querySelectorAll('.radar polygon.prev').length"): r.bug("major", "skillgames", "dashed shape shown with no games and one test")
    t0 = r.ev("document.querySelector('.radar polygon.you').getAttribute('points')")
    # 12 games: finds every fork, misses most quiet only-moves, weaker endgame accuracy than typical
    r.setst(STATES["mid"], {"ot_diag": diag, "ot_gstats": games(12, {"fork": [2, 0], "calc": [0, 3], "free": [2, 0], "def": [1, 1]})}); r.ev("__p.openSkills('home')"); r.pg.wait_for_timeout(900)
    t1 = r.ev("document.querySelector('.radar polygon.you').getAttribute('points')")
    tp = r.ev("(document.querySelector('.radar polygon.prev')||{getAttribute:()=>null}).getAttribute('points')")
    if t1 == t0: r.bug("major", "skillgames", "games did not change the skill shape")
    if tp != t0: r.bug("major", "skillgames", "dashed shape is not the skills test")
    rows = r.ev("[...document.querySelectorAll('.sk-row')].map(e=>e.innerText)")
    fork = [x for x in rows if x.startswith("Forks")][0] if any(x.startswith("Forks") for x in rows) else ""
    calc = [x for x in rows if x.startswith("Calculation")][0] if any(x.startswith("Calculation") for x in rows) else ""
    endg = [x for x in rows if x.startswith("Endgames")][0] if any(x.startswith("Endgames") for x in rows) else ""
    if "+" not in fork or "from your games" not in fork: r.bug("major", "skillgames", "found forks did not raise Forks: " + fork[:120])
    if "from your games" not in calc or "-" not in calc.split("from your games")[0][-12:]: r.bug("major", "skillgames", "missed only-moves did not lower Calculation: " + calc[:120])
    if "accuracy here" not in endg: r.bug("minor", "skillgames", "Endgames row has no game accuracy line: " + endg[:120])
    if rows and not rows[0].startswith(("Calculation", "Endgames")): r.bug("major", "skillgames", "weakest skill should come from the games, got: " + rows[0][:40])
    r.audit("skillgames", "skills-with-games")
    r.ev("__t.showTab('home')"); r.ev("__p.homeRender()"); r.pg.wait_for_timeout(400)


def f_blunders(r):
    r.setst(STATES["mid"], {"ot_blunders": BLUNDERS, "ot_habits": {"a": {"t": 1, "h": [["hung", "x", "a6", "e5", 300, 1]], "opp": "", "date": ""}, "b": {"t": 2, "h": [["hung", "y", "a6", "e5", 300, 4]], "opp": "", "date": ""}}})
    r.ev("__t.showTab('home')"); r.pg.wait_for_timeout(300)
    if not r.visible("[data-blnow]"): r.bug("major", "blunders", "due blunders not shown on the current rung")
    r.pg.click("[data-blnow]"); r.pg.wait_for_timeout(600); r.audit("blunders", "drill")
    for i in range(3):
        if r.ev("!!__p.BZ().doneAll"): break
        r.ev("(()=>{__p.BZ().missed=false;__t.got('<b>Right.</b>');const n=document.querySelector('#bNextItem');if(n&&!__p.BZ().doneAll)n.click()})()"); r.pg.wait_for_timeout(250)
    if not r.ev("!!document.querySelector('.hab-week')"): r.bug("major", "blunders", "no weekly habit summary after the drill")
    r.audit("blunders", "summary")
    # play from here and back
    fen = r.ev("__p.BZ().game.fen()")
    r.pg.click("#bPlay [data-bplay]"); r.pg.wait_for_timeout(700)
    if r.tab_shown() != "tab-play": r.bug("blocker", "playfromhere", "Play from here in a drill did not open the game")
    r.audit("playfromhere", "from_drill")
    r.pg.click("#yBack"); r.pg.wait_for_timeout(500)
    if not (r.visible("#bLesson") and r.ev("__p.BZ().game.fen()") == fen): r.bug("major", "playfromhere", "Back from Play did not return to the same drill position")


def f_review(r):
    r.setst(STATES["mid"], {"ot_setup": {"style": "classic", "level": "beginner", "sound": False, "theme": r.theme, "retry": True}})
    r.ev("__t.showTab('leaks')"); r.pg.wait_for_timeout(500); r.audit("review", "setup")
    r.ev("(p)=>{__t.GR().games=__t.grParse(p,'marcuddi');__t.ogr(0)}", PGN); r.pg.wait_for_timeout(1500)
    if not r.visible("#grNow [data-play]"): r.bug("major", "review", "no Play from here while analysis is running")
    r.pg.wait_for_function("__t.GR().cur&&__t.GR().cur.an.done", timeout=180000); r.pg.wait_for_timeout(500)
    r.audit("review", "summary_free")
    if not r.visible("#grBar"): r.bug("minor", "review", "eval bar not visible")
    for i in range(3): r.pg.keyboard.press("ArrowRight"); r.pg.wait_for_timeout(200)
    if r.ev("__t.GR().i") < 1: r.bug("major", "review", "arrow keys do not step through the game")
    r.audit("review", "free_browse")
    r.pg.click("[data-gc=start]"); r.pg.wait_for_timeout(500); r.audit("review", "guided_intro")
    r.pg.click("[data-gc=next]"); r.pg.wait_for_timeout(1500); r.audit("review", "guided_book")
    if r.visible("[data-gc=key]"):
        r.pg.click("[data-gc=key]"); r.pg.wait_for_timeout(2500); r.audit("review", "key_moment")
    else: r.bug("major", "review", "no Key moment button in guided review")
    if r.ev("!!document.querySelector('[data-voice]')"): r.pg.click("[data-voice]"); r.pg.wait_for_timeout(200)
    if not r.visible("#grNow [data-play]:not([disabled])"): r.bug("major", "review", "no Play from here at a key moment")
    i0 = r.ev("__t.GR().i")
    r.pg.click("#grNow [data-play]"); r.pg.wait_for_timeout(700)
    if r.tab_shown() != "tab-play": r.bug("blocker", "review", "Play from here did not open")
    r.audit("review", "play"); r.pg.click("#yBack"); r.pg.wait_for_timeout(700)
    if r.tab_shown() != "tab-leaks": r.bug("major", "review", "Back from Play did not return to the review")
    elif r.ev("__t.GR().i") != i0: r.bug("minor", "review", "review position changed after coming back from Play")
    r.pg.click("[data-gc=end]") if r.visible("[data-gc=end]") else None
    r.pg.wait_for_timeout(400); r.audit("review", "after_end")


def f_misc(r):
    r.setst(STATES["mid"], {"ot_conv": {"items": []}})
    r.ev("__t.showTab('openings')"); r.pg.wait_for_timeout(500); r.audit("practice", "list")
    if not r.visible("[data-tact=daily]"): r.bug("major", "practice", "Tactics-first buttons missing on Practice")
    else:
        r.pg.click("[data-tact=daily]"); r.pg.wait_for_timeout(2500)
        if not r.visible("#bLesson"): r.bug("major", "practice", "Start Today's 10 from Practice did nothing")
    r.ev("__t.showTab('openings')"); r.pg.wait_for_timeout(400)
    r.ev("(()=>{const b=document.querySelector('#tab-openings [data-id], #tab-openings .ol button, #tab-openings .card');if(b)b.click()})()"); r.pg.wait_for_timeout(1200)
    r.audit("practice", "opening_open")
    r.ev("__t.showTab('goal')"); r.pg.wait_for_timeout(400)
    r.ev("document.querySelector('#gGoal').value=1200;document.querySelector('#gRun').click()"); r.pg.wait_for_timeout(500)
    if "Weekly split" not in (r.ev("(document.querySelector('#goalOut')||{}).innerText") or ""): r.bug("major", "goal", "goal planner produced no plan")
    r.audit("goal", "plan")
    r.ev("__t.showTab('leaks')"); r.pg.wait_for_timeout(500)
    if r.visible("#convCard"): r.audit("convert", "card")


def f_paywall(r):
    r.setst(STATES["mid"]); r.ev("localStorage.removeItem('ot_pro');localStorage.removeItem('ot_trialseen')"); r.pg.reload(); r.pg.wait_for_timeout(900)
    r.ev("document.documentElement.dataset.theme='%s'" % r.theme)
    r.ev("__t.showTab('goal')"); r.pg.wait_for_timeout(500); r.audit("paywall", "goal_locked")
    r.ev("__t.openTrialIntro()"); r.pg.wait_for_timeout(500); r.audit("paywall", "trial")
    r.tab_focus("paywall", 8)
    r.ev("__t.unlockApp()"); r.pg.wait_for_timeout(300)   # the trial screen is a hard paywall by design; close it the way a paid user would
    r.pg.click("#gearBtn"); r.pg.wait_for_timeout(500); r.audit("settings", "open")
    r.pg.keyboard.press("Escape"); r.pg.wait_for_timeout(300)
    if r.visible("#setup"): r.bug("minor", "settings", "Escape does not close Settings")
    r.ev("(()=>{const c=document.querySelector('#setup [data-close],#setup .x,#setup [aria-label*=lose]');if(c)c.click()})()"); r.pg.wait_for_timeout(300)
    r.pg.click("#acctBtn"); r.pg.wait_for_timeout(800); r.audit("account", "open")


def f_dead_buttons(r):
    """click every visible button on the main tabs; each one should change something"""
    dead = []
    for tab in ["home", "basics", "puzzles", "openings", "leaks", "goal"]:
        r.setst(STATES["mid"], {"ot_blunders": BLUNDERS}); r.ev("__t.showTab('%s')" % tab); r.pg.wait_for_timeout(500)
        n = r.ev("[...document.querySelectorAll('#tab-%s button')].filter(b=>b.offsetParent&&!b.disabled&&!b.closest('.board,.sq')).length" % tab)
        for i in range(min(n, 40)):
            r.ev("__t.showTab('%s')" % tab); r.pg.wait_for_timeout(150)
            info = r.ev("""(i)=>{const bs=[...document.querySelectorAll('#tab-%s button')].filter(b=>b.offsetParent&&!b.disabled&&!b.closest('.board,.sq')&&b.getAttribute('aria-pressed')!=='true'&&b.getAttribute('aria-selected')!=='true'&&!b.classList.contains('on')&&!b.classList.contains('sel'));const b=bs[i];if(!b)return null;
              window.__h=document.body.innerHTML.replace(/pk\\d+/g,'pk').length+'|'+document.body.innerText.length+'|'+scrollY+'|'+[...document.querySelectorAll('section[id^=tab-]')].filter(s=>!s.hidden).map(s=>s.id).join();
              window.__lbl=(b.innerText||b.getAttribute('aria-label')||b.id).trim().slice(0,40);window.__pe=null;b.click();return window.__lbl}""" % tab, i)
            c0 = len(r.console)
            if info is None: continue
            r.pg.wait_for_timeout(450)
            same = r.ev("""()=>{const h=document.body.innerHTML.replace(/pk\\d+/g,'pk').length+'|'+document.body.innerText.length+'|'+scrollY+'|'+[...document.querySelectorAll('section[id^=tab-]')].filter(s=>!s.hidden).map(s=>s.id).join();
              const dlg=[...document.querySelectorAll('#setup,#acct,#onb')].some(d=>!d.hidden);return h===window.__h&&!dlg}""")
            if same: dead.append("%s: %s" % (tab, info))
            for kind, txt in r.console[c0:]:
                if kind == "pageerror": r.bug("major", "dead_buttons", "clicking '%s' on %s throws: %s" % (info, tab, txt[:120]))
            r.ev("(()=>{['#setup','#acct'].forEach(s=>{const d=document.querySelector(s);if(d)d.hidden=true})})()")
    for d in dead: r.bug("major", "dead_buttons", "button does nothing: " + d)


def run_config(args):
    w, theme, full = args
    r = Run(w, theme)
    with sync_playwright() as pw:
        r.start(pw)
        r.flow("onboarding_yes", f_onboarding(r, True))
        r.flow("onboarding_skip", f_onboarding(r, False))
        r.flow("home", lambda: f_home_states(r))
        r.flow("learn", lambda: f_learn(r))
        r.flow("endgame", lambda: f_endgame(r))
        r.flow("stats", lambda: f_stats(r))
        r.flow("drills", lambda: f_drills(r))
        r.flow("skills", lambda: f_skills(r))
        r.flow("skillgames", lambda: f_skillgames(r))
        r.flow("blunders", lambda: f_blunders(r))
        if not QUICK: r.flow("review", lambda: f_review(r))
        r.flow("misc", lambda: f_misc(r))
        r.flow("paywall", lambda: f_paywall(r))
        if full: r.flow("dead_buttons", lambda: f_dead_buttons(r))
        r.b.close()
    return {"config": r.name, "flows": r.flows, "bugs": r.bugs}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cfgs = [(390, "light", True), (390, "dark", False), (1280, "light", False), (1280, "dark", False)]
    only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
    if only: cfgs = [c for c in cfgs if ("phone" if c[0] < 600 else "desk") + "-" + c[1] in only[0].split(",")]
    flows = [a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--flows=")]
    if flows: os.environ["SMOKE_FLOWS"] = ",".join(flows[0])
    with ProcessPoolExecutor(2) as ex:
        res = list(ex.map(run_config, cfgs))
    bugs = [b for x in res for b in x["bugs"]]
    order = {"blocker": 0, "major": 1, "minor": 2}
    bugs.sort(key=lambda b: (order[b["sev"]], b["flow"], b["msg"]))
    json.dump({"results": res, "bugs": bugs}, open(os.path.join(OUT, "report.json"), "w"), indent=1)
    cnt = {k: sum(1 for b in bugs if b["sev"] == k) for k in order}
    for x in res: print(x["config"], {k: v["ok"] for k, v in x["flows"].items()})
    print("BUGS", cnt)
    for b in bugs: print(b["sev"].upper(), b["config"], b["flow"], "-", b["msg"])
    if os.environ.get("GITHUB_ACTIONS"):   # show the first few on the run page, readable without opening the log
        for b in bugs[:9]: print("::error title=%s %s %s::%s" % (b["sev"], b["config"], b["flow"], str(b["msg"]).replace("%", "%25").replace("\r", " ").replace("\n", "%0A")[:900]))
    sys.exit(1 if cnt["blocker"] or cnt["major"] or ("--strict" in sys.argv and cnt["minor"]) else 0)  # --strict: deploy rule is 0/0/0
