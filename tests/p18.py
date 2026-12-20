"""Prompt 18 test: My repertoire. Build lines on the board, branch, rename, delete/undo, drill a new line to 3 clean runs,
spaced-review due dates, a miss, practice-all branching, PGN import/export round trip, 200-line cap and synced size,
lines from games, the Explorer and courses, the Home row, and an existing course still drilling untouched.
Needs test.html (py tests/mktest2.py) and a server on PORT serving the repo root.
  py tests/p18.py [port]"""
import sys
from playwright.sync_api import sync_playwright
PORT = next((a for a in sys.argv[1:] if a.isdigit()), "8765")
fails = []
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + str(extra)[:500]) if extra != "" else ""))
    if not ok: fails.append(name)

# play the current repertoire drill through the board: clean, or with one wrong move first
PLAY = r"""async (wrong)=>{
  const sleep=t=>new Promise(r=>setTimeout(r,t)),T=__ot.T;let bad=wrong;
  const tap=s=>document.querySelector('#board .sq[data-sq="'+s+'"]').click();
  for(let k=0;k<200;k++){
    if(/Line learned|Clean run|Remembered|slipped|Line finished|count starts over|isn't due yet/.test(document.querySelector('#trMsg').textContent)&&T.busy)return __p.rpDrillInfo();
    if(T.mode==='drill'&&!T.busy&&T.ply<T.toks.length&&T.game.turn()===T.userColor){
      const all=T.game.moves({verbose:true});let m=all.find(x=>x.san===T.toks[T.ply]);
      if(bad){const w=all.find(x=>x.san!==T.toks[T.ply]);if(w){m=w;bad=false}}
      tap(m.from);await sleep(0);tap(m.to);await sleep(60);
      if(m.san!==T.toks[T.ply-1]&&T.ply<T.toks.length&&T.toks[T.ply]!==undefined){await sleep(50)}
    }else await sleep(120)}
  return {timeout:true,info:__p.rpDrillInfo()}}"""

GAMES = "\n\n".join('[Event "Rated"]\n[White "tester"]\n[Black "opp%d"]\n[Result "1-0"]\n[UTCDate "2026.12.%02d"]\n[UTCTime "10:00:00"]\n\n1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. c3 Nf6 5. d4 exd4 6. cxd4 Bb4+ %s 1-0' % (i, 10 + i, "7. Bd2 Bxd2+ 8. Nbxd2 d5" if i < 3 else "7. Nc3 Nxe4 8. O-O Bxc3") for i in range(4))

PGN = """[Event "Study: Caro"]
[Result "*"]

1. e4 c6 2. d4 d5 3. e5 (3. Nc3 dxe4 4. Nxe4 Bf5 5. Ng3 Bg6 {main}) (3. exd5 cxd5 4. Bd3 Nc6) 3... Bf5 4. Nf3 e6 *

[Event "Study: d4"]
[Result "*"]

1. d4 Nf6 2. c4 g6 3. Nc3 Bg7 4. e4 d6 5. Nf3 O-O 6. Be2 e5 7. O-O Nc6 8. d5 Ne7 *
"""

OPEN_IT = """async()=>{__t.showTab('openings');document.querySelector('#allOpen').open=true;await new Promise(r=>setTimeout(r,50));document.querySelector('#openGrid .card[data-id="italian"]').click()}"""

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:%s/test.html" % PORT); pg.wait_for_timeout(800)
    pg.evaluate("()=>{localStorage.setItem('ot_prog',JSON.stringify({'italian:0':{best:0}}));localStorage.setItem('ot_course',JSON.stringify({italian:{i:2}}))}")
    pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{try{__p.onbAfter&&__p.onbAfter();__t.unlockApp&&__t.unlockApp()}catch(e){}document.querySelectorAll('main,header.top').forEach(e=>e.inert=false);const o=document.querySelector('#onb');if(o)o.hidden=true}")
    pg.evaluate("async()=>{await __p.opCatalog()}")

    # 1. build lines on the board
    pg.evaluate("()=>__p.rpShow('w')"); pg.wait_for_timeout(600)
    check("repertoire screen opens", pg.evaluate("()=>!document.querySelector('#tab-rep').hidden&&!!document.querySelector('#rpboard .sq')"))
    pg.click('#rpboard .sq[data-sq="e2"]'); pg.click('#rpboard .sq[data-sq="e4"]')
    pg.click('#rpboard .sq[data-sq="e7"]'); pg.click('#rpboard .sq[data-sq="e5"]')
    seq = pg.evaluate("()=>__ot&&document.querySelectorAll('#rpMoves .rp-ply').length")
    check("moves played by tapping the board", seq == 3, seq)
    info = pg.inner_text("#rpInfo")
    check("opening name and book popularity shown", "book move" in info.lower() or "Open" in info or "King" in info, info)
    pg.evaluate("()=>__p.rpPlay(['e4','e5','Nf3','Nc6','Bc4','Bc5','c3','Nf6'])")
    note = pg.evaluate("()=>__p.rpSaveBoard()")
    st = pg.evaluate("__p.rpState()")
    check("save line from the board", len(st["rep"]["w"]["lines"]) == 1 and "Saved" in note, note)
    L1 = st["rep"]["w"]["lines"][0]
    check("line has a stable id, name and src", len(L1["id"]) == 6 and L1["n"] and L1["src"] == "user", L1)
    # branch from move 3...: go back to after 3.Bc4 and play 3...Nf6
    pg.evaluate("()=>document.querySelector('#rpMoves [data-rpply=\"5\"]').click()")
    pg.wait_for_timeout(100)
    kids = pg.inner_text("#rpKids")
    check("your existing continuation shown at a branch point", "Bc5" in kids, kids)
    pg.evaluate("()=>{__p.rpPlay(['e4','e5','Nf3','Nc6','Bc4','Nf6','Ng5','d5','exd5'])}")
    pg.evaluate("()=>__p.rpSaveBoard()")
    st = pg.evaluate("__p.rpState()")
    check("branch saved as a second line", len(st["rep"]["w"]["lines"]) == 2, [l["m"] for l in st["rep"]["w"]["lines"]])
    r = pg.evaluate("()=>__p.rpAdd('w','e4 e5 Nf3 Nc6 Bc4')")
    check("prefix of an existing line is not saved twice", not r["ok"] and r.get("dup"), r)
    r = pg.evaluate("()=>__p.rpAdd('w','1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.c3 Nf6 5.d4 exd4')")
    check("longer version extends the line and keeps its id", r["ok"] and r.get("ext") and r["id"] == L1["id"], r)
    r = pg.evaluate("()=>__p.rpAdd('w','e4 e5 Ke2 Kxe2')")
    check("illegal moves are refused or cut", ((not r["ok"]) or (r.get("cut") and "Kxe2" not in str(pg.evaluate("__p.rpState()")["rep"]))), r)
    if r.get("ok"): pg.evaluate("(id)=>__p.rpDelete('w',id)", r["id"])
    # rename, delete, undo
    ok = pg.evaluate("(id)=>__p.rpRename('w',id,'My Italian')", L1["id"])
    st = pg.evaluate("__p.rpState()")
    check("rename", ok and st["rep"]["w"]["lines"][0]["n"] == "My Italian")
    pg.evaluate("()=>__p.rpShow('w')"); pg.wait_for_timeout(200)
    pg.evaluate("()=>document.querySelector('#rpList .rp-row [data-rpact=\"ren\"]').click()")
    pg.fill("#rpList .rp-ren .in", "Italian main line"); pg.keyboard.press("Enter"); pg.wait_for_timeout(100)
    check("rename through the page", pg.evaluate("__p.rpState()")["rep"]["w"]["lines"][0]["n"] == "Italian main line")
    pg.evaluate("()=>document.querySelector('#rpList .rp-row:nth-child(2) [data-rpact=\"del\"]').click()")
    pg.wait_for_timeout(100)
    note = pg.inner_text("#rpNote")
    check("delete shows an undo toast, no dialog", len(pg.evaluate("__p.rpState()")["rep"]["w"]["lines"]) == 1 and "Undo" in note, note)
    pg.evaluate("()=>document.querySelector('#rpUndoDel').click()"); pg.wait_for_timeout(100)
    st = pg.evaluate("__p.rpState()")
    check("undo restores the line in place", [l["n"] for l in st["rep"]["w"]["lines"]][0] == "Italian main line" and len(st["rep"]["w"]["lines"]) == 2, st["rep"]["w"])
    L1 = st["rep"]["w"]["lines"][0]; L2 = st["rep"]["w"]["lines"][1]

    # 2. drill a new line: watch, then 3 clean runs
    pg.evaluate("(id)=>__p.rpOpen('w','one',id)", L1["id"]); pg.wait_for_timeout(300)
    d = pg.evaluate("__p.rpDrillInfo()")
    check("drill opens in watch mode for a new line", d["open"] and d["tmode"] == "learn" and d["item"]["k"] == "new", d)
    pg.evaluate("()=>{for(let i=0;i<30;i++){const n=document.querySelector('#bNext');if(!n||n.disabled)break;n.click()}}")
    why = pg.inner_text("#trMsg")
    check("watch mode explains moves", len(why) > 20 and "A standard move in this line" not in why, why[:200])
    pg.evaluate("()=>document.querySelector('#bTry').click()"); pg.wait_for_timeout(200)
    res = []
    for k in range(3):
        r = pg.evaluate(PLAY, False); res.append(r.get("msg", r))
        if k < 2: pg.evaluate("()=>document.querySelector('#rpAgain').click()"); pg.wait_for_timeout(300)
    st = pg.evaluate("__p.rpState()")
    p1 = st["prog"].get(L1["id"], {})
    check("3 clean runs learn the line (box 1, due tomorrow)", p1.get("b") == 1 and p1.get("d") == st["day"] + 1 and "Line learned" in res[-1], [p1, res])
    d = pg.evaluate("__p.rpDrillInfo()")
    check("course progress untouched by repertoire drills", d["prog"] == {"italian:0": {"best": 0}} and d["courseKey"] == {"italian": {"i": 2}}, d["prog"])
    # 3. spaced review: tomorrow it is due, a clean review moves it to box 2 (3 days)
    pg.evaluate("()=>__p.rpDayOff(1)")
    st = pg.evaluate("__p.rpState()")
    check("due tomorrow shows as due", L1["id"] in st["due"]["w"], st["due"])
    pg.evaluate("()=>__p.rpShow('w')"); pg.wait_for_timeout(200)
    pg.evaluate("()=>__t.showTab('home')"); pg.wait_for_timeout(300)
    hv = pg.evaluate("()=>{const r=document.querySelector('#repRow');return r?r.textContent:null}")
    check("Home shows the due count", hv is not None and "1" in hv and "due" in hv, hv)
    pg.evaluate("()=>__p.rpOpen('w','auto')"); pg.wait_for_timeout(300)
    d = pg.evaluate("__p.rpDrillInfo()")
    check("auto session starts with the due review", d["item"] and d["item"]["k"] == "due" and d["line"] == L1["id"], d)
    r = pg.evaluate(PLAY, False)
    st = pg.evaluate("__p.rpState()")
    p1 = st["prog"][L1["id"]]
    check("clean review: box 2, next review in 3 days", p1["b"] == 2 and p1["d"] == st["day"] + 3 and "Remembered" in r.get("msg", ""), [p1, r.get("msg")])
    # a miss sends it back to box 1
    pg.evaluate("()=>__p.rpDayOff(4)")
    pg.evaluate("()=>__p.rpOpen('w','auto')"); pg.wait_for_timeout(300)
    r = pg.evaluate(PLAY, True)
    st = pg.evaluate("__p.rpState()")
    p1 = st["prog"][L1["id"]]
    check("a miss: back to box 1, due tomorrow", p1["b"] == 1 and p1["d"] == st["day"] + 1 and p1["miss"] >= 1 and "slipped" in r.get("msg", ""), [p1, r.get("msg")])
    pg.evaluate("()=>__p.rpDayOff(0)")

    # 4. practice all: the opponent picks among your branches (Black lines that split on White's 3rd move)
    for m in ["e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6", "e4 c5 Nf3 d6 Bb5+ Bd7 Bxd7+ Qxd7", "e4 c5 Nc3 Nc6 g3 g6 Bg2 Bg7", "d4 Nf6 c4 e6 Nc3 Bb4"]:
        pg.evaluate("(m)=>__p.rpAdd('b',m)", m)
    seen = set(); first = set()
    for k in range(10):
        pg.evaluate("()=>__p.rpOpen('b','all')"); pg.wait_for_timeout(250)
        r = pg.evaluate(PLAY, False)
        seen.add(r.get("line")); first.add((r.get("toks") or [""])[0])
    check("practice all covers several of your branches", len(seen) >= 3, seen)
    check("opponent's first move varies between your lines", len(first) >= 2, first)

    # 5. PGN import / export round trip
    s = pg.evaluate("(t)=>__p.rpImport(t,'b')", PGN)
    st = pg.evaluate("__p.rpState()")
    bl = [l["m"] for l in st["rep"]["b"]["lines"]]
    check("PGN import: every variation becomes a line", s["added"] >= 3 and any(m.startswith("e4 c6 d4 d5 Nc3") for m in bl) and any(m.startswith("e4 c6 d4 d5 exd5") for m in bl) and any(m.startswith("e4 c6 d4 d5 e5 Bf5") for m in bl), [s, bl])
    exp = pg.evaluate("()=>__p.rpExport('b')")
    before = sorted(bl)
    pg.evaluate("()=>{const s=__p.rpState();localStorage.setItem('ot_rep',JSON.stringify({w:s.rep.w,b:{lines:[]}}))}")
    s2 = pg.evaluate("(t)=>__p.rpImport(t,'b')", exp)
    after = sorted(l["m"] for l in pg.evaluate("__p.rpState()")["rep"]["b"]["lines"])
    check("export then import gives the same lines", before == after, [len(before), len(after), s2])
    bad = pg.evaluate("()=>__p.rpImport('<img src=x onerror=alert(1)> 1. e4 e5 2. Qh5 <b>Nc6</b> {x} 3. Bc4 Nf6 4. Qxf7#','w')")
    check("hostile PGN text is parsed safely, never rendered", "img" not in pg.inner_html("#rpList") and not errs, bad)

    # 6. lines from games
    n = pg.evaluate("(g)=>__p.gstImport(g,'tester')", GAMES)
    sg = pg.evaluate("()=>__p.rpSugs('w')")
    check("games: a line you keep playing is offered", len(sg) >= 1 and sg[0]["n"] >= 2, sg)
    pg.evaluate("(s)=>__p.rpAdd('w',s)", sg[0]["s"] if sg else [])
    lf = pg.evaluate("()=>__p.rpLeft('w')")
    check("games: where you left your repertoire", any(x["k"] == "you" and x["san"] == "Nc3" for x in lf) and sum(1 for x in lf if x["k"] == "done") == 3, lf)
    pg.evaluate("()=>__p.rpShow('w')"); pg.wait_for_timeout(200)
    gtxt = pg.inner_text("#rpGames")
    check("games section rendered with a one-tap drill", "Where you left your repertoire" in gtxt and "Drill this line" in gtxt and "Nc3" in gtxt, gtxt[:300])
    pg.evaluate("()=>document.querySelector('#rpGames [data-rpleft]').click()"); pg.wait_for_timeout(300)
    d = pg.evaluate("__p.rpDrillInfo()")
    check("one tap opens a drill of that line", d["open"] and d["mode"] == "one", d)

    # 7. add from a course and from the Explorer
    pg.evaluate(OPEN_IT); pg.wait_for_timeout(800)
    has = pg.evaluate("()=>!!document.querySelector('#rpAddC')")
    check("course trainer offers Add to my repertoire", has)
    if has:
        pg.evaluate("()=>document.querySelector('#rpAddC').click()"); pg.wait_for_timeout(400)
        t = pg.evaluate("()=>document.querySelector('#rpAddC')?document.querySelector('#rpAddC').textContent:''")
        check("course line saved", "Saved" in t or "already" in t, t)
    pg.evaluate("()=>__t.showTab('explorer')"); pg.wait_for_timeout(1500)
    ok = pg.evaluate("""async()=>{const sleep=t=>new Promise(r=>setTimeout(r,t));for(let k=0;k<40&&!document.querySelector('#xStart button[data-fam="Italian Game"]');k++)await sleep(100);
      document.querySelector('#xStart button[data-fam="Italian Game"]').click();await sleep(400);document.querySelector('#xMode [data-m="browse"]').click();await sleep(200);for(let k=0;k<3;k++){const c=document.querySelector('#xChips button[data-san]');if(!c)return 'nochips';c.click();await sleep(150)}
      const b=document.querySelector('#rpAddX');if(!b)return 'nobtn';b.click();await sleep(100);return document.querySelector('#xMsg').textContent}""")
    check("Explorer: Add to my repertoire", "Saved" in ok or "already" in ok or "Extended" in ok, ok)

    # 8. an existing course still drills and saves course progress
    r = pg.evaluate("""async()=>{const sleep=t=>new Promise(r=>setTimeout(r,t));__t.showTab('openings');document.querySelector('#allOpen').open=true;await sleep(50);document.querySelector('#openGrid .card[data-id="italian"]').click();await sleep(700);const T=__ot.T;
      const sel=document.querySelector('#trLineSel');sel.value='0';sel.dispatchEvent(new Event('change',{bubbles:true}));await sleep(50);
      document.querySelector('#trMode [data-m="drill"]').click();await sleep(400);
      const tap=s=>document.querySelector('#board .sq[data-sq="'+s+'"]').click();
      for(let k=0;k<200&&T.ply<T.toks.length;k++){if(!T.busy&&T.game.turn()===T.userColor){const m=T.game.moves({verbose:true}).find(x=>x.san===T.toks[T.ply]);tap(m.from);await sleep(0);tap(m.to);await sleep(50)}else await sleep(120)}
      await sleep(300);return {o:T.o.id,done:T.ply>=T.toks.length,msg:document.querySelector('#trMsg').textContent,prog:JSON.parse(localStorage.getItem('ot_prog'))}}""")
    check("existing course still drills to the end", r["o"] == "italian" and r["done"] and "Perfect" in r["msg"], r)

    # 9. cap and synced size: 200 lines per color
    r = pg.evaluate("""()=>{localStorage.setItem('ot_rep',JSON.stringify({w:{lines:[]},b:{lines:[]}}));localStorage.setItem('ot_repp','{}');
      let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};let added={w:0,b:0},tries=0;
      for(const c of ['w','b'])while(added[c]<200&&tries<5000){tries++;const g=new Chess();const s=[];for(let i=0;i<22;i++){const ms=g.moves();if(!ms.length)break;const m=ms[Math.floor(rnd()*ms.length)];g.move(m);s.push(m)}
        const r=__p.rpAdd(c,s.join(' '),'Random line '+tries);if(r.ok&&!r.ext)added[c]++}
      const over=__p.rpAdd('w','a3 h6 a4 h5 a5 h4','x');
      const st=__p.rpState();return {added,over,snap:st.snap,n:[st.rep.w.lines.length,st.rep.b.lines.length]}}""")
    check("200 lines per color fit", r["n"] == [200, 200], r)
    check("the 201st line gets a kind cap message", (not r["over"]["ok"]) and r["over"].get("cap"), r["over"])
    check("synced blob stays under 150 KB with 400 lines", r["snap"] < 150000, r["snap"])
    pg.evaluate("()=>__p.rpShow('w')"); pg.wait_for_timeout(500)
    check("400-line screen renders", pg.evaluate("()=>document.querySelectorAll('#rpList .rp-row').length") == 200)

    check("no page errors", not errs, errs)
    b.close()
print("FAILS:", fails)
