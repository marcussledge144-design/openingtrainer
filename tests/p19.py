"""Prompt 19 test: the opening catalog, notes on every move, plans, traps, play-it-out, and old progress.
Needs openings/ built (py src/tools/optools.py build), test.html (py tests/mktest2.py) and a server on PORT serving the repo root.
  py tests/p19.py [port]            every course: open it, step every line, check a note on every move
  py tests/p19.py [port] --quick    a sample of courses
  py tests/p19.py [port] --part=2/8  one eighth of the courses, so all of them can run side by side"""
import json, os, sys, subprocess
from playwright.sync_api import sync_playwright
PORT = next((a for a in sys.argv[1:] if a.isdigit()), "8765")
QUICK = "--quick" in sys.argv
PART = next((a[7:].split("/") for a in sys.argv if a.startswith("--part=")), None)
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
  const T=__ot.T,res={lines:T.o.lines.length,missing:[],noplay:[],plies:0,kinds:{}},me=T.o.side==='white'?'w':'b';
  __ol.speed(0);const wait=async f=>{for(let k=0;k<400;k++){if(f(__ol.st()))return true;await sleep(5)}return false};
  const ls=__ol.ls(),bad=(l,w)=>res.missing.push(l.n+': '+w);
  // every lesson: legal moves, a note on every move, and it's your turn whenever you're asked for a move
  for(const l of ls){res.kinds[l.k]=(res.kinds[l.k]||0)+1;const g=new Chess(),m=(l.m||'').split(' ');
    for(let i=0;i<m.length;i++){res.plies++;if(!g.move(m[i])){bad(l,'illegal '+m[i]);break}
      if(l.k==='line'||l.k==='trap'){T.toks=m;T.li=l.li||0;if(!__ol.note(i+1))bad(l,'no note @'+(i+1))}}
    if(l.k==='slip'){if(l.who==='them'&&!g.move(l.s.x))bad(l,'illegal mistake');if(g.turn()!==me)bad(l,'wrong side to move');
      if(l.who==='you'&&!new Chess(g.fen()).move(l.s.x))bad(l,'illegal mistake');if(!g.move(l.who==='them'?l.s.a[0]:l.s.b))bad(l,'illegal answer')}
    if(l.k==='plan')for(const pg of __ol.pages(l)){const h=new Chess();if(!pg.m.split(' ').every(x=>h.move(x)))bad(l,'illegal page');if(!pg.h||/undefined/.test(pg.t+pg.h))bad(l,'empty page')}}
  // play one lesson of each kind through the buttons and the board
  const seen={};for(let i=0;i<ls.length;i++){const key=ls[i].k+(ls[i].who||'');if(seen[key])continue;seen[key]=1;__ol.go(i);let ok=false;
    for(let k=0;k<200;k++){await wait(s=>!s.busy||/ask|end|page/.test(s.ph));const s=__ol.st();
      if(s.ph==='end'||(s.ph==='page'&&!document.querySelector('#trBtns [data-ol="next"]'))){ok=true;break}
      const b=document.querySelector('#trBtns [data-ol="next"],#trBtns .primary[data-ol="mem"]');if(b)b.click();else{if(!s.mine){bad(ls[i],'asked to move on the wrong turn');break}__ol.play()}}
    if(!ok)bad(ls[i],'did not finish');else if(!__ol.list()[i].done)bad(ls[i],'not marked done');
    if(ls[i].k==='line'&&!__p.opPlayable())res.noplay.push(ls[i].n);
    if(/undefined|NaN|null/.test(document.querySelector('#trMsg').textContent))bad(ls[i],'message: '+document.querySelector('#trMsg').textContent.slice(0,80))}
  __ol.speed(1);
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
    if PART: ids = ids[int(PART[0]) - 1::int(PART[1])]
    for cid in ids:
        r = pg.evaluate(STEP_JS, cid)
        if r.get("err"): check("open " + cid, False, r); continue
        full = cid in has
        if full:
            check("%s: %d lines, %d moves checked, a note on every move, every kind of lesson plays" % (cid, r["lines"], r["plies"]), not r["missing"], r["missing"][:8])
            check("%s: plans and traps" % cid, r["kinds"].get("plan") and r["kinds"].get("trap", 0) >= 1 and r["kinds"].get("line") == r["lines"], r["kinds"])
            check("%s: play it out offered at the end of a line" % cid, not r["noplay"], r["noplay"][:5])
        else:
            print("skip  %s (no course file yet)" % cid)
    # drill one King's Indian line to the end
    d = pg.evaluate(r"""async()=>{const sleep=t=>new Promise(r=>setTimeout(r,t));
      __t.showTab('openings');document.querySelector('#allOpen').open=true;document.querySelector('#openGrid .card[data-id="kid"]').click();
      for(let k=0;k<60&&__p.opState().open!=='kid';k++)await sleep(50);
      await sleep(800);const T=__ot.T;__ol.go(__ol.ls().findIndex(l=>l.li===0),'mem');await sleep(300);
      for(let k=0;k<800&&T.ply<T.toks.length;k++){if(T.game.turn()===T.userColor&&!T.busy){const san=T.toks[T.ply];
          __ol.play(san)}await sleep(150)}
      await sleep(900);return {id:T.o.id,side:T.o.side,uc:T.userColor,ply:T.ply,n:T.toks.length,mode:T.mode,free:T.free,done:T.ply===T.toks.length,msg:document.querySelector('#trMsg').textContent.slice(0,200),play:__p.opPlayable()}}""")
    check("drill a King's Indian line to the end", d["done"] and ("Line learned" in d["msg"] or "Clean run" in d["msg"]) and d["play"], d)
    # play it out and come back
    back = pg.evaluate(r"""async()=>{const sleep=t=>new Promise(r=>setTimeout(r,t));document.querySelector('#bOpPlay').click();await sleep(400);
      const onPlay=!document.querySelector('#tab-play').hidden,lbl=document.querySelector('#yBack').textContent;
      document.querySelector('#yBack').click();await sleep(600);
      return {onPlay,lbl,trainer:document.querySelector('#trainer').classList.contains('on'),playHidden:document.querySelector('#tab-play').hidden}}""")
    check("play it out opens the game and comes back to the course", back["onPlay"] and "lesson" in back["lbl"] and back["trainer"] and back["playHidden"], back)
    check("no page errors", not errs, errs[:5])
    b.close()
print("FAILS:", fails)
sys.exit(1 if fails else 0)
