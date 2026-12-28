"""The simple opening lesson: follow the arrow, play it from memory, hints, wrong moves, review days, saved progress.
  py tests/lesson.py [port]"""
import sys, json
from playwright.sync_api import sync_playwright
PORT = next((a for a in sys.argv[1:] if a.isdigit()), "8765"); fails = []
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + str(extra)[:400]) if extra != "" and not ok else ""))
    if not ok: fails.append(name)
BASE = {"ot_setup": json.dumps({"style": "classic", "level": "beginner", "sound": False, "theme": "light"}), "ot_pro": "true", "ot_trialseen": "1", "ot_tour": "1", "ot_hr": "891"}

with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    def page(w, h, **more):
        c = b.new_context(viewport={"width": w, "height": h}); pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://*.supabase.co/**", lambda r: r.abort())
        pg.goto("http://127.0.0.1:%s/test.html" % PORT); pg.evaluate("d=>{localStorage.clear();for(const k in d)localStorage.setItem(k,d[k])}", dict(BASE, **more)); pg.reload(); pg.wait_for_timeout(900)
        pg.evaluate("()=>__p.opCatalog()"); return pg
    def opn(pg, cid):
        pg.evaluate("id=>__t.openTrainer(id)", cid); pg.wait_for_function("id=>__ol.st().on&&__ot.T.o.id===id", arg=cid); idle(pg)
    st = lambda pg: pg.evaluate("__ol.st()")
    idle = lambda pg: pg.wait_for_function("()=>{const s=__ol.st();return !s.busy||/ask|end|page/.test(s.ph)}")
    msg = lambda pg: pg.inner_text("#trMsg")
    get = lambda pg, k: pg.evaluate("k=>JSON.parse(localStorage.getItem(k)||'null')", k)
    act = lambda pg, a: pg.click('#trBtns [data-ol="%s"]' % a)
    def play_out(pg, ph):
        for _ in range(60):
            idle(pg); s = st(pg)
            if s["ph"] != ph: return s
            pg.evaluate("__ol.play()")
        return st(pg)

    # first visit on a phone
    pg = page(390, 844); opn(pg, "italian"); s = st(pg)
    check("opens straight into the first line, your move, arrow showing", s["ph"] == "see" and s["mine"] and s["i"] == 0 and pg.locator("#board svg.bd-ov polygon").count() == 1, s)
    check("first message has the idea and the move", "Play e4." in msg(pg) and "Develop fast" in msg(pg), msg(pg))
    check("no second turn label, no app header, no old panels", not pg.is_visible("#board-tm") and not pg.is_visible("header.top") and not pg.is_visible("#trMoves"))
    ys = []
    for _ in range(4):
        idle(pg); ys.append(round(pg.locator('#trBtns [data-ol="next"]').bounding_box()["y"])); act(pg, "next")
    check("Next stays in the same place", len(set(ys)) == 1, ys)
    idle(pg); n = st(pg)["ply"]; check("each Next plays your move and the reply", n == 8, n)
    act(pg, "back"); check("Back goes to your last move", st(pg)["ply"] == 6, st(pg))
    pg.click('#board .sq[data-sq="a2"]'); pg.click('#board .sq[data-sq="a3"]'); pg.wait_for_timeout(100)
    check("a different move: points back at the arrow", "Follow the arrow" in msg(pg) and st(pg)["ply"] == 6, msg(pg))
    pg.wait_for_timeout(700)
    check("opening someone just looked at isn't started; one with a move played is", (get(pg, "ot_course") or {}).get("italian", {}).get("i") == 1, get(pg, "ot_course"))
    s = play_out(pg, "see"); check("the end of the arrows asks for memory", s["ph"] == "ask", s)
    act(pg, "mem"); idle(pg); s = st(pg)
    check("from memory: back to the start, no arrow", s["ph"] == "mem" and s["ply"] == 0 and pg.locator("#board svg.bd-ov polygon").count() == 0, s)
    pg.click('#board .sq[data-sq="h2"]'); pg.click('#board .sq[data-sq="h4"]'); pg.wait_for_timeout(800)
    check("wrong move goes back and says so", "h4 isn't the move here" in msg(pg) and st(pg)["ply"] == 0 and st(pg)["mist"] == 1, msg(pg))
    pg.click("#trMsg [data-ol=why]"); check("Why not? explains", pg.locator("#trMsg .explain").count() == 1)
    act(pg, "hint"); check("first hint names the piece", "move the pawn on e2" in msg(pg), msg(pg))
    act(pg, "hint"); pg.wait_for_timeout(100); check("second hint shows the move", "Play e4" in msg(pg) and pg.locator("#board svg.bd-ov polygon").count() == 1, msg(pg))
    check("one move needs help only once", st(pg)["mist"] == 1, st(pg))
    s = play_out(pg, "mem"); day = pg.evaluate("__p.rpState().day"); pr = get(pg, "ot_prog")["italian:0"]
    check("finished with help: offered again, due tomorrow", s["ph"] == "end" and "help once" in msg(pg) and pr["best"] == 1 and pr["b"] == 1 and pr["d"] == day + 1, (msg(pg), pr))
    act(pg, "mem"); idle(pg); play_out(pg, "mem")
    check("clean run says so and keeps the review date", "Clean run" in msg(pg) and get(pg, "ot_prog")["italian:0"] == {"best": 0, "b": 1, "d": day + 1}, (msg(pg), get(pg, "ot_prog")))
    act(pg, "go"); idle(pg); s = st(pg)
    check("next lesson starts where the new line leaves the one you know", s["i"] == 1 and s["start"] >= 4 and s["ply"] >= s["start"] and "starts" in msg(pg), (s, msg(pg)))
    pg.click("#olPick"); pg.wait_for_timeout(100)
    check("the lesson list opens from the name", pg.is_visible("#olList") and pg.locator("#olList details").count() == 5 and pg.locator("#olList details[open]").count() == 1)
    pg.click("#olList [data-olgo='2']"); pg.wait_for_timeout(200)
    check("picking a lesson opens it and closes the list", st(pg)["i"] == 2 and not pg.is_visible("#olList"), st(pg))
    pg.click("#trBack"); pg.wait_for_timeout(300)
    check("leaving brings the app header back", pg.is_visible("header.top") and not st(pg)["on"] and pg.is_visible("#tab-openings"))
    # days later: a short review first
    pg.evaluate("__p.rpDayOff(9)"); opn(pg, "italian"); s = st(pg)
    check("a due line comes back first, from memory", s["rev"] and s["ph"] == "mem" and s["i"] == 0 and "Quick review" in msg(pg), (s, msg(pg)))
    play_out(pg, "mem"); pr = get(pg, "ot_prog")["italian:0"]
    check("remembered: next review is later", "still know it" in msg(pg) and pr["b"] == 2 and pr["d"] == day + 9 + 3, (msg(pg), pr))
    act(pg, "go"); pg.wait_for_timeout(200); check("then on to the next new lesson", st(pg)["i"] == 1 and not st(pg)["rev"], st(pg))
    # common mistakes
    L = pg.evaluate("__ol.list()"); k = next(i for i, x in enumerate(L) if x["k"] == "slip" and x["who"] == "them")
    pg.evaluate("i=>__ol.go(i)", k); pg.wait_for_function("!__ol.st().busy"); s = st(pg)
    check("a common mistake asks you for the reply", s["mine"] and "Find the best reply" in msg(pg) and "%" in msg(pg), (s, msg(pg)))
    pg.evaluate("__ol.play()"); pg.wait_for_timeout(200)
    check("the best reply finishes it and is saved", st(pg)["ph"] == "end" and pg.evaluate("i=>__ol.list()[i].done", k) and len(get(pg, "ot_course")["italian"]["x"]) == 1, msg(pg))

    # older progress, a stronger player, a Black opening, and desktop
    pg = page(1280, 800, ot_hr="1750", ot_prog=json.dumps({"caroclassical:0": {"best": 0}, "caroclassical:1": {"best": 2}}), ot_course=json.dumps({"caroclassical": {"i": 9}, "italian": {"i": 3}}))
    check("Home continues the opening saved last", pg.evaluate("__ol.last()") == "italian", pg.evaluate("__ol.last()"))
    opn(pg, "caroclassical"); s = st(pg)
    check("old learned lines count and come up for review", s["rev"] and s["due"] == 2 and pg.is_visible("#olList"), s)
    act(pg, "go"); idle(pg); act(pg, "go"); idle(pg); s = st(pg)
    check("1600 and up start from memory; White moves first when you play Black", s["ph"] == "mem" and s["mine"] and s["fen"].split()[1] == "b" and s["i"] == 2, s)
    pg.evaluate("__ol.play()"); idle(pg); c = get(pg, "ot_course")["caroclassical"]
    check("old step number never goes down", c["i"] >= 9 and c["at"] > 0, c)
    check("Home now continues this one", pg.evaluate("__ol.last()") == "caroclassical")
    act(pg, "see"); idle(pg); a = st(pg)["ply"]; pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(50); idle(pg); check("right arrow key plays the next move", st(pg)["ply"] == a + 2, (a, st(pg)))
    pg.keyboard.press("ArrowLeft"); pg.wait_for_timeout(50); check("left arrow key goes back", st(pg)["ply"] == a, st(pg))
    check("Practice is lit in the menu", pg.inner_text("#tbar .tb-i.on") == "Practice", pg.inner_text("#tbar .tb-i.on"))
    check("no page errors", not errs, errs[:4])
    b.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
