"""Prompt 20E: the fork intro tutorial before the first fork lesson.

Opens the first fork lesson as a new member: the tutorial covers the lesson's start card, walks 5 scenes
(every position legal, the forking piece can't be taken), Back/Next/Replay/Show the answer work, Skip
closes it and saves ot_intro; opening the lesson again goes straight to the start card, "Watch the fork
intro" replays it, Escape closes it, and the lesson still starts and counts the same.
Run: python tests/p20e.py [port]   (needs the test server and test.html from tests/mktest2.py)
"""
import os, sys
from playwright.sync_api import sync_playwright

PORT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "8765")
URL = "http://127.0.0.1:%s/test.html" % PORT
fails = []

def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok: fails.append(name)

SETUP = ("localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'light'}));"
         "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_tour','1')")
FIND = "(()=>{for(const l of __p.levels()){const i=l.ch[0].lessons.findIndex(s=>/fork/.test([s.theme,s.set,s.id,s.ref].join(' ')));if(i>=0)return [l.lv,i]}return null})()"
VERIFY = """(()=>{return __tut.all().flatMap(th=>__tut.scenes(th).map((sc,i)=>{i=th+' '+i;const g=new Chess(sc.fen);const mv=sc.moves||sc.answer||[];const upto=sc.arrowAt==null?mv.length:sc.arrowAt;
  for(let j=0;j<upto;j++){const u=mv[j];if(!g.move({from:u.slice(0,2),to:u.slice(2,4)}))return 'scene '+i+' illegal '+u}
  if(!sc.arrows||th!=='fork')return null;const f=sc.arrows[0][0];if(g.moves({verbose:true}).some(m=>m.to===f))return 'scene '+i+' forker can be taken';
  for(const a of sc.arrows){const p=g.get(a[1]);if(!p||p.color===g.get(f).color)return 'scene '+i+' target '+a[1]+' is not an enemy piece'}return null})).concat(__tut.all().map(th=>{const sc=__tut.scenes(th),l=sc[sc.length-1];if(sc.length<3||sc.length>5)return th+' needs 3-5 scenes';if(!l.last||!l.answer)return th+' must end with a find-one scene';
  const g=new Chess(l.fen);for(const u of l.answer)if(!g.move({from:u.slice(0,2),to:u.slice(2,4)}))return th+' answer illegal';
  return __p.levels().some(v=>v.ch[0].lessons.some(s=>__tut.theme(s)===th))?null:th+' is not used by any lesson'})).filter(Boolean)})()"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    ctx.add_init_script("window.__INTRO_TEST=true")
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(800); pg.evaluate(SETUP); pg.reload(); pg.wait_for_timeout(1500)
    check("every intro scene (all themes) is legal, attackers are safe, targets are enemy pieces, each ends with a find-one and is used by a lesson", pg.evaluate(VERIFY) == [], pg.evaluate(VERIFY))
    node = pg.evaluate(FIND)
    check("a fork lesson exists in the climb", node is not None)
    lv, li = node
    pg.evaluate("__p.openNode(%d,%d)" % (lv, li)); pg.wait_for_timeout(900)
    check("first fork lesson opens the tutorial over the start card", pg.is_visible("#tut .tut-board") and pg.is_visible("#lintro"))
    check("scene 1 says what a fork is", "fork" in pg.inner_text("#tutH1").lower(), pg.inner_text("#tutH1"))
    pg.tap('[data-tut="next"]'); pg.wait_for_timeout(300)
    check("Next goes to scene 2 with Back and Replay", "2 of 5" in pg.inner_text(".tut-n") and pg.is_visible('[data-tut="back"]') and pg.is_visible('[data-tut="replay"]'))
    pg.wait_for_timeout(4200)
    check("scene 2 plays Nc7+, Kd7, Nxa8", pg.evaluate("document.querySelector('#iboard .sq[data-sq=\"a8\"]').getAttribute('aria-label')").endswith("white knight"))
    pg.tap('[data-tut="back"]'); pg.wait_for_timeout(200)
    check("Back returns to scene 1", "1 of 5" in pg.inner_text(".tut-n"))
    for _ in range(4): pg.tap('[data-tut="next"]'); pg.wait_for_timeout(150)
    check("last scene asks you to find one", "5 of 5" in pg.inner_text(".tut-n") and pg.is_visible('[data-tut="answer"]'))
    pg.tap('[data-tut="answer"]'); pg.wait_for_timeout(1400)
    check("Show the answer plays Ne7+", pg.evaluate("document.querySelector('#iboard .sq[data-sq=\"e7\"]').getAttribute('aria-label')").endswith("white knight"))
    pg.tap('[data-tut="next"]'); pg.wait_for_timeout(300)
    check("Start lesson closes the tutorial onto the start card and saves it", not pg.is_visible("#tut .tut-board") and pg.is_visible("#lintro") and pg.evaluate("JSON.parse(localStorage.getItem('ot_intro'))") == ["fork"])
    check("the start card offers Watch the intro: Forks", pg.is_visible('[data-tutw="fork"]'))
    pg.tap('[data-tutw="fork"]'); pg.wait_for_timeout(300)
    check("Watch the fork intro replays it", pg.is_visible("#tut .tut-board"))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    check("Escape closes the replay and keeps the start card", not pg.is_visible("#tut .tut-board") and pg.is_visible("#lintro"))
    pg.tap('#lintro [data-li="go"]'); pg.wait_for_timeout(800)
    check("Start begins the lesson", pg.is_visible("#bLesson") and not pg.is_visible("#lintro"))
    # a returning member goes straight to the start card
    pg.reload(); pg.wait_for_timeout(1500); pg.evaluate("__p.openNode(%d,%d)" % (lv, li)); pg.wait_for_timeout(800)
    check("second time: no tutorial, just the start card", not pg.is_visible("#tut .tut-board") and pg.is_visible("#lintro"))
    # Skip on a fresh member
    pg.evaluate("localStorage.removeItem('ot_intro')"); pg.reload(); pg.wait_for_timeout(1500); pg.evaluate("__p.openNode(%d,%d)" % (lv, li)); pg.wait_for_timeout(800)
    pg.tap('[data-tut="skip"]'); pg.wait_for_timeout(200)
    check("Skip closes it and saves it", not pg.is_visible("#tut .tut-board") and pg.evaluate("localStorage.getItem('ot_intro')") is not None)
    check("no page errors", not errs, errs[:3])
    br.close()
print("FAILS:", fails)
sys.exit(1 if fails else 0)
