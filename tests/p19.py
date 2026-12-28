"""Prompt 19 test: the opening catalog, notes on every move, plans, traps, play-it-out, and old progress.
Needs openings/ built (py src/tools/optools.py build), test.html (py tests/mktest2.py) and a server on PORT serving the repo root.
  py tests/p19.py [port]            every course: open it, step every line, check a note on every move
  py tests/p19.py [port] --quick    a sample of courses"""
import json, os, sys, subprocess
from playwright.sync_api import sync_playwright
PORT = next((a for a in sys.argv[1:] if a.isdigit()), "8765")
QUICK = "--quick" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cat = json.load(open(os.path.join(ROOT, "openings", "catalog.json"), encoding="utf-8"))
js = open(os.path.join(ROOT, "src", "openings.js"), encoding="utf-8").read()
INL = json.loads(subprocess.run(["node", "-"], input=js + "\nprocess.stdout.write(JSON.stringify(OPENINGS))", capture_output=True, text=True, encoding="utf-8").stdout)
fails = []
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + str(extra)[:600]) if extra != "" else ""))
    if not ok: fails.append(name)

# saved progress from before Prompt 19: every original line learned, every course part-way
PROG = {"%s:%d" % (o["id"], i): {"best": 0} for o in INL for i in range(len(o["lines"]))}
COURSE = {o["id"]: {"i": 2 * len(o["lines"]) - 1} for o in INL}

STEP_JS = r"""async (id)=>{
  const sleep=t=>new Promise(r=>setTimeout(r,t));
  __t.showTab('openings');document.querySelector('#allOpen').open=true;await sleep(50);
  const card=document.querySelector('#openGrid .card[data-id="'+id+'"]');if(!card)return {err:'no card'};
  card.click();for(let k=0;k<60&&!(__p.opState().open===id&&__p.opState().loaded.includes(id));k++)await sleep(50);
  const st=__p.opState();if(st.open!==id)return {err:'not opened',st};
  const ex=__p.opExtras(),T=__ot.T,res={lines:T.o.lines.length,ex,missing:[],noplay:[],plies:0};
  const sel=document.querySelector('#trLineSel');
  for(let li=0;li<T.o.lines.length;li++){
    sel.value=String(li);sel.dispatchEvent(new Event('change',{bubbles:true}));await sleep(0);
    const n=T.toks.length;
    for(let p=0;p<n;p++){document.querySelector('#bNext').click();res.plies++;
      const w=document.querySelector('#trMsg .why');const t=w?w.textContent:'';
      if(!w||/A standard move in this line/.test(t))res.missing.push(T.o.lines[li].n+' @'+(p+1))}
    if(!__p.opPlayable())res.noplay.push(T.o.lines[li].n)}
  const c=ex||{};
  for(let i=0;i<(c.traps||0);i++){__p.opShow('t'+i);await sleep(0);if(!/Trap/.test(document.querySelector('#trCourse').textContent))res.missing.push('trap view '+i);document.querySelector('#bCourse').click();await sleep(0)}
  for(let i=0;i<(c.structures||0);i++){__p.opShow('s'+i);await sleep(0);if(__ot.T.ply!==__ot.T.toks.length)res.missing.push('structure '+i);document.querySelector('#bCourse').click();await sleep(0)}
  res.back=__ot.T.o.id;return res}"""

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:%s/test.html" % PORT); pg.wait_for_timeout(800)
    pg.evaluate("(a)=>{localStorage.setItem('ot_prog',JSON.stringify(a[0]));localStorage.setItem('ot_course',JSON.stringify(a[1]))}", [PROG, COURSE])
    pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{try{__p.onbAfter&&__p.onbAfter();__t.unlockApp&&__t.unlockApp()}catch(e){}}")
    ok = pg.evaluate("async()=>await __p.opCatalog()")
    check("catalog loads", ok is True)
    st = pg.evaluate("__p.opState()")
    want = len(INL) + len(cat["courses"])
    check("all courses present (%d)" % want, st["n"] == want, st)
    # old progress keeps working: same lines, same order, still learned
    info = pg.evaluate("()=>__ot.OPENINGS.map(o=>({id:o.id,lines:o.lines.map(l=>({n:l.n,m:l.m,id:l.id}))}))")
    byid = {o["id"]: o for o in info}; bad = []
    for o in INL:
        now = byid[o["id"]]["lines"]
        for i, l in enumerate(o["lines"]):
            if i >= len(now) or now[i]["n"] != l["n"] or not (now[i]["m"] == l["m"] or now[i]["m"].startswith(l["m"] + " ")): bad.append("%s:%d" % (o["id"], i))
    check("existing lines keep their index, name and start", not bad, bad)
    prog = pg.evaluate("()=>JSON.parse(localStorage.getItem('ot_prog')||'{}')")
    check("saved progress untouched after the merge", all(k in prog for k in PROG), len(prog))
    counts = pg.evaluate("""()=>{__t.showTab('openings');document.querySelector('#allOpen').open=true;
      return [...document.querySelectorAll('#openGrid .card')].map(c=>[c.dataset.id,(c.querySelector('.done')||{}).textContent||''])}""")
    cm = dict(counts); badc = [o["id"] for o in INL if not cm.get(o["id"], "").startswith("%d of " % len(o["lines"]))]
    check("every existing course still shows its learned lines", not badc, badc)
    heads = pg.evaluate("()=>[...document.querySelectorAll('#openGrid .op-side')].map(h=>h.textContent)")
    check("list grouped into White and Black", len(heads) == 2 and heads[0].startswith("Openings as White"), heads)
    n_eco = pg.evaluate("()=>{const q=document.querySelector('#q');q.value='E9';q.dispatchEvent(new Event('input'));const n=document.querySelectorAll('#openGrid .card').length;q.value='';q.dispatchEvent(new Event('input'));return n}")
    check("search by ECO code finds courses", n_eco >= 1, n_eco)
    # every course: notes on every move, extras, play-it-out
    ids = [o["id"] for o in INL] + [c["id"] for c in cat["courses"]]
    has = set(cat["ext"].keys()) | set(c["id"] for c in cat["courses"])
    if QUICK: ids = [i for i in ids if i in ("kid", "italian", "london")] + [c["id"] for c in cat["courses"][:3]]
    for cid in ids:
        r = pg.evaluate(STEP_JS, cid)
        if r.get("err"): check("open " + cid, False, r); continue
        full = cid in has
        if full:
            check("%s: %d lines, %d moves stepped, a note on every move" % (cid, r["lines"], r["plies"]), not r["missing"], r["missing"][:8])
            check("%s: plans and traps" % cid, r["ex"] and r["ex"]["plans"] and r["ex"]["traps"] >= 1, r["ex"])
            check("%s: play it out offered at the end of every line" % cid, not r["noplay"], r["noplay"][:5])
        else:
            print("skip  %s (no course file yet)" % cid)
    # drill one King's Indian line to the end
    d = pg.evaluate(r"""async()=>{const sleep=t=>new Promise(r=>setTimeout(r,t));
      __t.showTab('openings');document.querySelector('#allOpen').open=true;document.querySelector('#openGrid .card[data-id="kid"]').click();
      for(let k=0;k<60&&__p.opState().open!=='kid';k++)await sleep(50);
      await sleep(800);const sel=document.querySelector('#trLineSel');sel.value='0';sel.dispatchEvent(new Event('change',{bubbles:true}));
      await sleep(300);document.querySelector('#trMode [data-m="drill"]').click();await sleep(50);const T=__ot.T;
      for(let k=0;k<800&&T.ply<T.toks.length;k++){if(T.game.turn()===T.userColor&&!T.busy){const san=T.toks[T.ply];
          const m=T.game.moves({verbose:true}).filter(x=>x.san===san)[0];__ot.tryMove(m)}await sleep(150)}
      await sleep(400);return {id:T.o.id,side:T.o.side,uc:T.userColor,ply:T.ply,n:T.toks.length,mode:T.mode,free:T.free,done:T.ply===T.toks.length,msg:document.querySelector('#trMsg').textContent.slice(0,200),play:__p.opPlayable()}}""")
    check("drill a King's Indian line to the end", d["done"] and "Perfect" in d["msg"] and d["play"], d)
    # play it out and come back
    back = pg.evaluate(r"""async()=>{const sleep=t=>new Promise(r=>setTimeout(r,t));document.querySelector('#bOpPlay').click();await sleep(400);
      const onPlay=!document.querySelector('#tab-play').hidden,lbl=document.querySelector('#yBack').textContent;
      document.querySelector('#yBack').click();await sleep(600);
      return {onPlay,lbl,trainer:document.querySelector('#trainer').classList.contains('on'),playHidden:document.querySelector('#tab-play').hidden}}""")
    check("play it out opens the game and comes back to the course", back["onPlay"] and "course" in back["lbl"] and back["trainer"] and back["playHidden"], back)
    check("no page errors", not errs, errs[:5])
    b.close()
print("FAILS:", fails)
sys.exit(1 if fails else 0)
