"""Common mistakes in each opening, from real games, checked by the engine.

  py src/tools/slips.py [ids...] [--jobs 8]      no ids = every course
  --loose = lower bar, for openings where the normal one finds nothing

Looks only where someone following the course can end up: positions on its lines, and the popular replies the
opponent has against them (a reply that starts a differently named opening is left out, since that is another
course), then one sound move by the learner. Wherever at least 30 games by
600-2000 players reached a position, any reply played in 5% or more of them that throws away 1.1 pawns or more
becomes a "slip":
who "them" = an opponent mistake to punish, who "you" = a mistake the learner should avoid.
Writes src/openings-slips.json: {id: [{m, x, p, n, who, a, l, e}]}
  m moves before the mistake, x the mistake, p percent who play it, n games in that position,
  a the engine's answer (up to 5 moves), l what it costs in centipawns, e eval after it for the side punishing.
optools.py build copies them into openings/<id>.json as "slips".
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import chess
from concurrent.futures import ProcessPoolExecutor
from optools import Eng, load_src, all_ids, tree, opdb, ROOT

OUTF = os.path.join(ROOT, 'src', 'openings-slips.json')
MING, PCT, LOSS, MAXPLY, D1, D2, KEEP = 30, 5.0, 110, 20, 10, 16, 5
LEFT = 90
if '--loose' in sys.argv: MING, PCT, LOSS, LEFT = 15, 4.0, 90, 70      # quieter openings: fewer games, smaller mistakes
SIDE, SOUND = 0.08, 50      # popular = this share of games; a learner's reply off the course may cost at most this

def side_cp(cp, white): return cp if white else -cp

def fen4(b): return ' '.join(b.fen().split()[:4])

NAMES = {}
def kind(sans):
    """Opening name down to the variation, without the sub-variation."""
    if not NAMES: NAMES.update((m, n) for _, n, m in opdb())
    for i in range(len(sans), 0, -1):
        n = NAMES.get(' '.join(sans[:i]))
        if n: return n.split(',')[0]
    return ''

TAUGHT = set()
def taught():
    """Positions right after a move some course teaches its own side: never call one of those a mistake."""
    if not TAUGHT:
        for i in all_ids():
            c = load_src(i); w = c['side'] == 'white'
            for l in c['lines']:
                b = chess.Board()
                for mv in l['m'].split():
                    b.push_san(mv)
                    if (b.turn == chess.BLACK) == w: TAUGHT.add(fen4(b))
    return TAUGHT

def places(c, low, e):
    """{moves: board} for every position worth looking at (see the top of the file)."""
    white = c['side'] == 'white'; on = {}; kinds = set(); pos = {}; seen = set()
    for l in c['lines']:
        b = chess.Board(); m = l['m'].split()
        for i, mv in enumerate(m):
            on.setdefault(fen4(b), set()).add(mv); kinds.add(kind(m[:i + 1])); b.push_san(mv)
    def add(p, b):
        f = fen4(b)
        if f in seen or not p or len(p) >= MAXPLY: return False
        seen.add(f); pos[' '.join(p)] = b.copy(); return True
    def popular(p):
        node = low.get(' '.join(p), {}); tot = sum(node.values())
        return [mv for mv, n in node.items() if n >= MING and n / tot >= SIDE]
    roads = []
    for l in c['lines']:
        b = chess.Board(); p = []
        for mv in l['m'].split():
            if add(p, b) and (b.turn == chess.WHITE) != white:
                for y in popular(p):
                    q = p + [y]; b2 = b.copy(); b2.push_san(y)
                    if y in on[fen4(b)] or fen4(b2) in on: continue
                    if kind(q) != kind(p) and kind(q) not in kinds: continue
                    roads.append((q, b2))
            b.push_san(mv); p.append(mv)
    for p, b in roads:
        if not add(p, b): continue
        good = side_cp(e.an(b, D1)[0], white)
        for y in popular(p):
            b2 = b.copy(); b2.push_san(y)
            if good - side_cp(e.an(b2, D1)[0], white) <= SOUND: add(p + [y], b2)
    return pos, on, kinds

def course(cid):
    c = load_src(cid); learner = c['side'] == 'white'; low = tree('low')
    traps = set(' '.join(t['m'].split()[:i]) for t in c.get('traps', []) for i in range(len(t['m'].split()) + 1))
    e = Eng(); out = []
    try:
        pos, on, kinds = places(c, low, e)
        for p, b in pos.items():
            node = low.get(p, {}); tot = sum(node.values())
            if tot < MING: continue
            white = b.turn == chess.WHITE; base = None
            for mv, n in node.items():
                pct = 100 * n / tot
                k = p + ' ' + mv
                if pct < PCT or n < 6 or mv in on.get(fen4(b), ()): continue
                if base is None: base = side_cp(e.an(b, D1)[0], white)
                b2 = b.copy(); b2.push_san(mv)
                if fen4(b2) in taught(): continue
                if base - side_cp(e.an(b2, D1)[0], white) < LOSS * 0.8: continue
                good, best, _ = e.an(b, D2); after, ans, pv = e.an(b2, D2)
                loss = side_cp(good, white) - side_cp(after, white); left = -side_cp(after, white)
                if loss < LOSS or left < LEFT or not pv: continue
                new = kind((p + ' ' + mv).split())        # a named opening of its own is a choice, unless it's plainly bad
                if loss < 200 and new != kind(p.split()) and new not in kinds: continue
                out.append({'m': p, 'x': mv, 'p': round(pct), 'n': tot, 'who': 'you' if white == learner else 'them',
                            'a': pv[:5], 'b': best, 'l': min(loss, 9999), 'e': min(left, 9999), 't': 1 if k in traps else 0})
    finally: e.close()
    keep = []
    for who in ('them', 'you'):
        r = sorted([o for o in out if o['who'] == who], key=lambda o: -(o['p'] / 100 * o['n'] ** .5 * min(o['l'], 500)))
        seen = set(); pick = []
        for o in r:                                   # one per idea: same mistake and same answer count once
            k = (o['x'], o['a'][0])
            if k in seen: continue
            seen.add(k); pick.append(o)
        keep += pick[:KEEP]
    return cid, keep

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--loose']; jobs = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 8
    if '--jobs' in a: i = a.index('--jobs'); a = a[:i] + a[i + 2:]
    ids = a or all_ids(); data = json.load(open(OUTF, encoding='utf-8')) if os.path.exists(OUTF) else {}
    Eng().close()                                     # switch the shared cache to WAL once, before the workers open it
    with ProcessPoolExecutor(jobs) as ex:
        for cid, k in ex.map(course, ids): data[cid] = k; print(cid, len([o for o in k if o['who'] == 'them']), len([o for o in k if o['who'] == 'you']), flush=True)
    json.dump({k: data[k] for k in sorted(data)}, open(OUTF, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    print('courses', len(data), 'slips', sum(len(v) for v in data.values()))
