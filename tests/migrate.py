"""Old saved progress still loads (Prompt 14, Phase 5: deprecation-and-migration).
Run: python3 tests/migrate.py [port]   (needs test.html and a server on the port, default 8765)

Seeds localStorage with saves in older shapes, loads the app, and checks that progress survives:
  1. A save from before Prompt 13 (old 5-level Learn) is moved to the 20-level mountain, once.
  2. Opening course progress, finished lessons, rating history, blunder cards and personal bests are kept.
  3. A broken save (bad JSON, wrong types) does not crash the page.
"""
import json, sys, time
from playwright.sync_api import sync_playwright

PORT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].isdigit() else "8765"
URL = "http://127.0.0.1:%s/test.html" % PORT
DAY = int(time.time() // 86400)
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info)
    if not ok:
        fails.append(name)


OLD = {
    "ot_setup": {"style": "classic", "level": "beginner", "sound": False, "theme": "light"},
    "ot_trialseen": 1,
    "ot_lv": 3,
    "ot_lvpass": {"1": 1, "2": 1},
    "ot_basics": {"b-pawn": 1, "b-knight": 1},
    "ot_course": {"italian": {"i": 5}},
    "ot_prog": {"italian": {"0": 1}},
    "ot_hr": 812,
    "ot_rhist": [[DAY - 10, 760], [DAY, 812]],
    "ot_blunders": [{"id": "b1", "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1", "played": "a6",
                     "accept": ["e5"], "loss": 300, "move": 1, "habit": "hung", "box": 0, "due": 0}],
    "ot_pb": {"t10": 95},
}

BROKEN_RAW = {
    "ot_course": "{not json",
    "ot_basics": "[1,2,3]",
    "ot_rhist": "\"oops\"",
    "ot_lv": "\"seven\"",
    "ot_stars": "null",
    "ot_camp": "42",
}


def load(b, seed_json=None, seed_raw=None):
    pg = b.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL)
    pg.evaluate("()=>localStorage.clear()")
    if seed_json:
        pg.evaluate("(s)=>{for(const k in s)localStorage.setItem(k,JSON.stringify(s[k]))}", seed_json)
    if seed_raw:
        pg.evaluate("(s)=>{for(const k in s)localStorage.setItem(k,s[k])}", seed_raw)
    pg.reload()
    pg.wait_for_timeout(1500)
    return pg, errs


def get(pg, k):
    return pg.evaluate("(k)=>{try{return JSON.parse(localStorage.getItem(k))}catch(e){return '__bad__'}}", k)


with sync_playwright() as p:
    b = p.chromium.launch()

    pg, errs = load(b, OLD)
    check("old save: page loads without errors", not errs, errs)
    check("old Learn level 3 moves to mountain level 11", get(pg, "ot_lv") == 11, get(pg, "ot_lv"))
    camp = get(pg, "ot_camp") or {}
    check("old level checks 1 and 2 become passed camps 0, 1, 2", all(camp.get(k) for k in ("0", "1", "2")), camp)
    check("migration marked done", get(pg, "ot_lvmap") == 1, get(pg, "ot_lvmap"))
    check("course progress kept", (get(pg, "ot_course") or {}).get("italian", {}).get("i") == 5, get(pg, "ot_course"))
    check("finished lessons kept", (get(pg, "ot_basics") or {}).get("b-knight") == 1, get(pg, "ot_basics"))
    check("rating history kept", (get(pg, "ot_rhist") or [[0, 0]])[0][1] == 760, get(pg, "ot_rhist"))
    check("blunder cards kept", len(get(pg, "ot_blunders") or []) == 1, get(pg, "ot_blunders"))
    check("personal bests kept", (get(pg, "ot_pb") or {}).get("t10") == 95, get(pg, "ot_pb"))

    # second load: migration must not run again (a level picked after migrating stays)
    pg.evaluate("()=>localStorage.setItem('ot_lv','4')")
    pg.reload()
    pg.wait_for_timeout(1200)
    check("migration runs only once", get(pg, "ot_lv") == 4, get(pg, "ot_lv"))
    pg.close()

    pg, errs = load(b, {"ot_setup": OLD["ot_setup"], "ot_trialseen": 1}, BROKEN_RAW)
    check("broken save: page loads without errors", not errs, errs)
    ok = pg.evaluate("()=>{try{__p.onbAfter&&__p.onbAfter();__t.unlockApp&&__t.unlockApp();"
                     "['home','basics','openings','puzzles'].forEach(t=>__t.showTab(t));return true}catch(e){return String(e)}}")
    pg.wait_for_timeout(600)
    check("broken save: main tabs open", ok is True and not errs, [ok, errs])
    pg.close()
    b.close()

print("FAILS:", fails)
sys.exit(1 if fails else 0)
