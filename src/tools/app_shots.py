"""App Store screenshots: captures real app screens from test.html, then frames each with a caption.
Output: brand/appstore/raw/*.png (the bare screens) and brand/appstore/shot-N.png at 1320x2868 (Apple's 6.9" size).
Needs: python tests/mktest2.py and the test server (python -m http.server 8765).
Run: python src/tools/app_shots.py [port]
"""
import os, sys, json, base64, time
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else "8765"
URL = "http://127.0.0.1:%s/test.html" % PORT
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "brand", "appstore")
RAW = os.path.join(OUT, "raw")
DAY = int(time.time() // 86400)
BASE = {"ot_setup": {"style": "classic", "level": "beginner", "sound": False, "theme": "light"},
        "ot_pro": True, "ot_trialseen": "1", "ot_tour": "1",
        "ot_hr": 891, "ot_rhist": [[DAY-21, 700], [DAY-14, 780], [DAY-7, 840], [DAY, 891]], "ot_goal": 1200}
# yesterday's game for the Home screen (Today's plan): White puts the queen where Black can take it. Lichess is faked, nothing leaves the machine
def lichess(r):
    d = time.strftime("%Y.%m.%d", time.gmtime(time.time() - 86400))
    g = ('[Event "Rated game"]\n[Site "https://lichess.org/shot0001"]\n[White "you"]\n[Black "knightowl"]\n[Result "0-1"]\n[UTCDate "%s"]\n[UTCTime "19:00:00"]\n[WhiteElo "880"]\n[BlackElo "884"]\n[TimeControl "600"]\n\n'
         '1. e4 e5 2. Qh5 Nc6 3. Nc3 d6 4. Qg5 Qxg5 5. Nf3 Qg6 6. d3 Nf6 7. Be2 Be7 8. O-O O-O 9. h3 Bd7 10. a3 a6 0-1') % d
    r.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*"}, body=g if "/games/" in r.request.url else json.dumps({"perfs": {"rapid": {"rating": 891, "games": 60}}}))
def setst(pg, extra=None):
    st = dict(BASE); st.update(extra or {})
    pg.evaluate("s=>{localStorage.clear();for(const k in s)if(s[k]!=null)localStorage.setItem(k,typeof s[k]==='string'?s[k]:JSON.stringify(s[k]))}", st)
    pg.reload(); pg.wait_for_timeout(1500)
FIND = "(()=>{for(const l of __p.levels()){const i=l.ch[0].lessons.findIndex(s=>/fork/.test([s.theme,s.set,s.id,s.ref].join(' ')));if(i>=0)return [l.lv,i]}return null})()"
def shots(pg):
    out = {}
    def snap(name): pg.wait_for_timeout(500); pg.screenshot(path=os.path.join(RAW, name + ".png")); out[name] = 1
    setst(pg, {"ot_accts": {"lichess": "you", "last": "lichess"}, "ot_lv": 9, "ot_mins": 10, "ot_setup": dict(BASE["ot_setup"], level="intermediate")}); pg.evaluate("__t.unlockApp()"); pg.evaluate("__t.showTab('home')")
    pg.wait_for_selector("#weekPlan .dp-top", timeout=30000); pg.wait_for_timeout(1500); pg.evaluate("window.scrollTo(0,0)"); snap("home")
    pg.evaluate("__t.showTab('basics')"); pg.wait_for_timeout(600); snap("learn")
    setst(pg, {"ot_intro": None}); node = pg.evaluate(FIND)
    if node:
        pg.evaluate("__p.openNode(%d,%d)" % tuple(node)); pg.wait_for_timeout(1200)
        for i in range(2):
            b = pg.query_selector("#tutNext, [data-tut=next], .tut-next")
            if b: b.click(); pg.wait_for_timeout(1800)
        snap("fork")
    setst(pg); pg.evaluate("__t.showTab('puzzles')"); pg.wait_for_timeout(800); snap("puzzles")
    setst(pg); pg.evaluate("__t.openDaily()"); pg.wait_for_timeout(2500); snap("daily")
    setst(pg); pg.evaluate("__t.openTrainer('italian')"); pg.wait_for_timeout(900)
    for i in range(5):
        pg.evaluate("(()=>{const b=[...document.querySelectorAll('button')].find(x=>/^Next/.test(x.textContent.trim())&&x.offsetParent);if(b)b.click()})()"); pg.wait_for_timeout(900)
    pg.wait_for_timeout(800)
    snap("opening")
    setst(pg, {"ot_hr": None, "ot_rhist": None, "ot_goal": None}); pg.evaluate("__t.showTab('basics')"); pg.wait_for_timeout(700)
    pg.evaluate("window.scrollTo(0,0);document.querySelectorAll('.scroller,[class*=scroll]').forEach(e=>e.scrollTop=0)"); snap("learn0")
    setst(pg); pg.evaluate("__t.showTab('more')"); pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const b=document.querySelector('[data-more=safe]');if(b)b.click()})()"); pg.wait_for_timeout(1500); snap("safe")
    pg.evaluate("__t.showTab('more')"); pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const b=document.querySelector('[data-more=ladder]');if(b)b.click()})()"); pg.wait_for_timeout(1500); snap("ladder")
    return out
if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={"width": 390, "height": 760}, device_scale_factor=3, has_touch=True, is_mobile=True)
        ctx.add_init_script("window.__INTRO_TEST=true;window.__AI_AUTO=1;window.__DP_AUTO=1"); ctx.route("https://lichess.org/**", lichess); ctx.route("https://*.supabase.co/**", lambda r: r.abort())
        pg = ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(800)
        print(shots(pg))
        br.close()

# ---------- frame each screen with a caption (Apple 6.9": 1320x2868) ----------
SHOTS = [("fork", "See the trick.", "Then find it yourself."),
         ("learn0", "Learn chess", "from your very first move."),
         ("daily", "Ten positions a day,", "picked for your level."),
         ("safe", "Stop giving", "pieces away."),
         ("ladder", "Checkmates,", "easiest first."),
         ("home", "Today's plan starts", "with yesterday's games.")]
FRAME = """<!doctype html><html><head><style>
@font-face{font-family:R;font-weight:500;src:url(data:font/woff2;base64,%(f5)s)}
@font-face{font-family:R;font-weight:700;src:url(data:font/woff2;base64,%(f7)s)}
html,body{margin:0;width:440px;height:956px;overflow:hidden;background:#dde8e0;font-family:R,sans-serif}
.cap{position:absolute;left:0;right:0;top:58px;text-align:center;color:#101418;font-weight:700;font-size:32px;line-height:1.14;letter-spacing:-.01em}
.cap span{display:block;color:#1f7a4d}
.ph{position:absolute;left:30px;top:188px;width:380px;height:741px;border-radius:34px;overflow:hidden;background:#eef1ee;
  box-shadow:0 18px 48px rgba(16,20,24,.16),0 0 0 6px #101418}
.ph img{width:100%%;display:block}
</style></head><body><div class="cap">%(a)s<span>%(b)s</span></div><div class="ph"><img src="data:image/png;base64,%(img)s"></div></body></html>"""
def font(w):  # inlined: a page made with set_content may not load fonts from the test server
    return base64.b64encode(open(os.path.join(ROOT, "fonts", "rubik-latin-%d-normal.woff2" % w), "rb").read()).decode()
def frame_all(pw):
    br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 440, "height": 956}, device_scale_factor=3)
    for i, (name, a, b) in enumerate(SHOTS, 1):
        img = base64.b64encode(open(os.path.join(RAW, name + ".png"), "rb").read()).decode()
        pg.set_content(FRAME % {"f5": font(500), "f7": font(700), "a": a, "b": b, "img": img}); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, "shot-%d.png" % i))
    br.close()
if __name__ == "__main__":
    with sync_playwright() as pw:
        frame_all(pw)
    print("framed", len(SHOTS))
