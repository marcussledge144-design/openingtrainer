"""One account on two devices: whichever you come back to, nobody's progress is lost.
Both devices talk to one pretend server that behaves like the real table; nothing leaves the machine.
  py tests/sync.py [port] [page]"""
import sys, json, random
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
A = [a for a in sys.argv[1:] if not a.startswith("-")]; PORT = next((a for a in A if a.isdigit()), "8765"); URL = "http://127.0.0.1:%s/%s" % (PORT, next((a for a in A if not a.isdigit()), "test.html")); fails = []
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + str(extra)[:500]) if extra != "" and not ok else ""), flush=True)
    if not ok: fails.append(name)
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}
BASE = {"ot_setup": json.dumps({"style": "classic", "level": "beginner", "sound": False, "theme": "light"}), "ot_tour": "1", "ot_trialseen": "1", "ot_hr": "800", "ot_basics": '{"p1":1}', "ot_seen": '["s1"]', "ot_mins": "10"}
IN = {"ot_sess": json.dumps({"access_token": "t", "refresh_token": "r", "exp": 9e15, "uid": "u1", "email": "a@example.test"}), "ot_pro": "true", "ot_owner": "u1"}

with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    class Server:
        def __init__(s, data): s.data, s.at, s.writes, s.gets, s.stale = dict(data), "2026-12-28T00:00:00+00:00", 0, 0, 0
        def __call__(s, r):
            q = r.request; u = q.url
            def say(o): r.fulfill(status=200, content_type="application/json", body=json.dumps(o), headers=CORS)
            if q.method == "OPTIONS": return r.fulfill(status=200, headers=CORS)
            if "/profiles" in u: return say([{"pro": True, "plan": "year", "pro_until": None, "stripe_subscription": "s"}])
            if "/progress" not in u: return say({})
            if q.method == "GET": s.gets += 1; return say([{"data": s.data, "updated_at": s.at}])
            body = json.loads(q.post_data); was = (parse_qs(urlparse(u).query).get("updated_at") or [""])[0].replace("eq.", "", 1)
            if q.method == "PATCH" and was != s.at: s.stale += 1; return say([])
            if q.method == "POST" and "ignore-duplicates" in (q.headers.get("prefer") or ""): return say([])
            s.data, s.at, s.writes = body["data"], body["updated_at"].replace("Z", "+00:00"), s.writes + 1; say([{"updated_at": s.at}])
        def val(s, k): return json.loads(s.data.get(k, "null"))
    def device(srv, seed, w=390):
        c = b.new_context(viewport={"width": w, "height": 844}, service_workers="block"); pg = c.new_page(); pg.set_default_timeout(9000); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://*.supabase.co/**", srv); pg.goto(URL); pg.evaluate("d=>{localStorage.clear();for(const k in d)localStorage.setItem(k,d[k])}", seed); pg.reload(); pg.wait_for_function("window.__t&&window.__p"); pg.wait_for_timeout(900); return pg
    def pair(extra={}):
        d = dict(BASE, **extra); srv = Server(d); s = dict(d, ot_synced="1798416000000", **IN); return srv, device(srv, s), device(srv, s, 1280)
    get = lambda pg, k: pg.evaluate("k=>JSON.parse(localStorage.getItem(k)||'null')", k)
    put = lambda pg, k, v: pg.evaluate("([k,v])=>{localStorage.setItem(k,JSON.stringify(v));return __t.syncPush()}", [k, v])
    back = lambda pg: (pg.wait_for_timeout(4100), pg.evaluate("()=>{window.dispatchEvent(new Event('focus'))}"), pg.wait_for_timeout(700))
    shut = lambda *ps: [x.context.close() for x in ps]

    # the reported problem: work on one device, go back to the other, which was left open with older progress
    srv, phone, pc = pair(); pc.evaluate("window.same=1")
    put(phone, "ot_hr", 905); put(phone, "ot_basics", {"p1": 1, "p2": 1}); put(phone, "ot_seen", ["s1", "s2"]); back(pc)
    check("coming back shows what the other device did", get(pc, "ot_hr") == 905 and get(pc, "ot_basics") == {"p1": 1, "p2": 1}, (get(pc, "ot_hr"), get(pc, "ot_basics")))
    check("... on screen too, without reloading the page", pc.evaluate("window.same") == 1 and "905" in pc.inner_text("#runPanel"), pc.inner_text("#runPanel")[:90])
    put(pc, "ot_mins", 20); check("... and saving from there keeps the other device's work", srv.val("ot_hr") == 905 and srv.val("ot_mins") == 20 and srv.val("ot_seen") == ["s1", "s2"], srv.data)
    n = srv.writes; g = srv.gets; back(pc); check("coming back with nothing new asks once and saves nothing", srv.writes == n and srv.gets == g + 1, (srv.writes - n, srv.gets - g)); shut(phone, pc)

    # the old device saves before it has looked (a lesson left open on a second screen)
    srv, phone, pc = pair(); put(phone, "ot_hr", 905); put(phone, "ot_stars", {"p2": 3}); ok = put(pc, "ot_mins", 25)
    check("a save from a device that is behind is combined, not put on top", ok is True and srv.stale == 1 and srv.val("ot_hr") == 905 and srv.val("ot_stars") == {"p2": 3} and srv.val("ot_mins") == 25, (ok, srv.stale, srv.data))
    check("... and that device now has both", get(pc, "ot_hr") == 905 and get(pc, "ot_mins") == 25); shut(phone, pc)

    # both changed the same thing
    now = pc_t = 1800000000000; DAY = 86400000; card = lambda box, due: {"id": "c1", "fen": "x", "played": "a3", "accept": ["a4"], "box": box, "due": due}
    srv, phone, pc = pair({"ot_blunders": json.dumps([card(0, 0)]), "ot_rhist": "[[100,800]]", "ot_daily": '{"last":"2026-12-30","streak":3}', "ot_prog": '{"italian:0":{"best":2,"b":1,"d":10}}'})
    one = {"ot_basics": {"p1": 1, "a": 1}, "ot_seen": ["s1", "a"], "ot_blunders": [card(1, now + DAY)], "ot_rhist": [[100, 800], [101, 820]], "ot_daily": {"last": "2027-1-2", "streak": 5}, "ot_pb": {"daily": 60000}, "ot_prog": {"italian:0": {"best": 0, "b": 2, "d": 14}}, "ot_rep": {"w": {"lines": [{"id": "r1", "n": "one", "m": "e4"}]}, "b": {"lines": []}}}
    two = {"ot_basics": {"p1": 1, "b": 1}, "ot_seen": ["s1", "b"], "ot_blunders": [card(0, now - 5 * DAY), dict(card(0, 0), id="c2")], "ot_rhist": [[100, 800], [99, 790]], "ot_daily": {"last": "2026-12-31", "streak": 4}, "ot_pb": {"daily": 75000}, "ot_prog": {"italian:0": {"best": 1, "b": 1, "d": 11}, "italian:1": {"best": 0}}, "ot_rep": {"w": {"lines": [{"id": "r2", "n": "two", "m": "d4"}]}, "b": {"lines": []}}}
    setall = "o=>{for(const k in o)localStorage.setItem(k,JSON.stringify(o[k]));return __t.syncPush()}"
    phone.evaluate(setall, one); pc.evaluate(setall, two); v = srv.val
    check("both finished lessons: all of them count", v("ot_basics") == {"p1": 1, "a": 1, "b": 1}, v("ot_basics")); check("both solved puzzles: both lists are kept", sorted(v("ot_seen")) == ["a", "b", "s1"], v("ot_seen"))
    bl = {x["id"]: x for x in v("ot_blunders")}; check("the same mistake answered on both: the latest answer stands, new ones stay", bl["c1"]["box"] == 1 and "c2" in bl, bl)
    check("rating history is joined in order", v("ot_rhist") == [[99, 790], [100, 800], [101, 820]], v("ot_rhist")); check("the longer, later streak stands", v("ot_daily")["streak"] == 5, v("ot_daily"))
    check("best time, best run and both repertoire lines are kept", v("ot_pb")["daily"] == 60000 and v("ot_prog") == {"italian:0": {"best": 0, "b": 2, "d": 14}, "italian:1": {"best": 0}} and sorted(x["id"] for x in v("ot_rep")["w"]["lines"]) == ["r1", "r2"], (v("ot_pb"), v("ot_prog"), v("ot_rep")))
    back(phone); ks = list(one); check("afterwards both devices hold the same", all(get(phone, k) == get(pc, k) == v(k) for k in ks), [k for k in ks if get(phone, k) != get(pc, k)]); shut(phone, pc)

    # in the middle of a puzzle: the puzzle stays, and what was done elsewhere survives finishing it
    srv, phone, pc = pair(); phone.click('#tbar [data-nav="puzzles"]'); phone.click("#pStartRated"); phone.wait_for_function("()=>{try{return !!__ot.bsol()}catch(e){return false}}"); pid = phone.evaluate("__ot.bz().cur.id")
    put(pc, "ot_seen", ["s1", "far"]); put(pc, "ot_stars", {"z": 2}); back(phone)
    check("coming back in the middle of a puzzle leaves it on the board", phone.evaluate("__ot.bz().cur.id") == pid and phone.is_visible("#bboard") and get(phone, "ot_stars") == {"z": 2})
    for _ in range(12):
        m = phone.evaluate("()=>{try{const s=__ot.bsol();return __ot.bz().done?null:[s.from,s.to,s.promotion]}catch(e){return null}}")
        if not m: break
        for sq in m[:2]: phone.click('#bboard [data-sq="%s"]' % sq); phone.wait_for_timeout(100)
        if m[2]: phone.click('#promo [data-pp="%s"]' % m[2])
        phone.wait_for_timeout(1200)
    phone.evaluate("__t.syncPush()"); phone.wait_for_timeout(300); check("... and solving it keeps the other device's solved puzzles", set(["s1", "far", pid]) <= set(v2 := srv.val("ot_seen")), (pid, v2)); shut(phone, pc)

    # devices last used with an older version, which kept no record of the copy it saw
    for name, synced, want in (("this device saved last: its rating stays", "1798416000000", 777), ("another device saved since: that one's rating comes in", "1000", 800)):
        srv = Server(BASE); pg = device(srv, dict(BASE, ot_synced=synced, ot_hr="777", **IN)); pg.evaluate("__t.syncPush()"); check("first visit after the update, " + name, get(pg, "ot_hr") == want == srv.val("ot_hr"), (get(pg, "ot_hr"), srv.val("ot_hr"))); shut(pg)

    # leaving the page with a lot of saved games: browsers refuse a parting request over 64 KB
    srv, phone, pc = pair(); phone.evaluate("()=>{const o={};for(let i=0;i<100;i++)o['g'+i]={d:'2026-12-01',x:'y'.repeat(900)};localStorage.ot_gstats=JSON.stringify(o);Object.defineProperty(document,'visibilityState',{value:'hidden',configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"); phone.wait_for_timeout(600)
    check("putting the phone away saves, however much there is", len(srv.val("ot_gstats") or {}) == 100, len(srv.data.get("ot_gstats", ""))); shut(pc)
    # signing out on a device that is behind
    pc2 = device(srv, dict(BASE, ot_synced="1798416000000", **IN)); phone.evaluate("()=>{delete document.visibilityState}"); put(phone, "ot_stars", {"q": 3}); pc2.evaluate("localStorage.ot_mins='30'"); pc2.click("#acctBtn"); pc2.click('#acct [data-acct="out"]'); pc2.wait_for_function("()=>!localStorage.ot_sess"); pc2.wait_for_timeout(500)
    check("signing out on a device that is behind keeps the other one's work", srv.val("ot_stars") == {"q": 3} and srv.val("ot_mins") == 30 and len(srv.val("ot_gstats")) == 100, {k: str(x)[:40] for k, x in srv.data.items()}); shut(phone, pc2)

    # 24 random steps on two devices: nothing finished anywhere ever goes missing
    random.seed(7); srv, phone, pc = pair(); done = {"p1"}
    for i in range(24):
        pg = random.choice((phone, pc)); k = "n%d" % i; done.add(k); pg.evaluate("k=>{const o=JSON.parse(localStorage.ot_basics);o[k]=1;localStorage.ot_basics=JSON.stringify(o)}", k)
        if random.random() < .6: pg.evaluate("__t.syncPush()")
    for pg in (phone, pc, phone): pg.evaluate("__t.syncPush()"); pg.wait_for_timeout(100)
    back(pc); check("24 random lessons across two devices: none is lost", set(get(phone, "ot_basics")) == set(get(pc, "ot_basics")) == set(srv.val("ot_basics")) == done, (len(done), len(srv.val("ot_basics")))); shut(phone, pc)
    check("no page errors", not errs, errs[:3]); b.close()
print("FAILS:", fails); sys.exit(1 if fails else 0)
