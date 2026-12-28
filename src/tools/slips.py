"""Common mistakes in each opening, from real games, checked by the engine.

  py src/tools/slips.py [ids...] [--jobs 8]      no ids = every course
  --loose = lower bar, for openings where the normal one finds nothing

Walks each course's lines and the popular side roads up to 3 moves off them. Wherever at least 30 games by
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
from optools import Eng, load_src, all_ids, tree, ROOT

OUTF = os.path.join(ROOT, 'src', 'openings-slips.json')
MING, PCT, LOSS, MAXPLY, D1, D2, KEEP = 30, 5.0, 110, 20, 10, 16, 5
LEFT = 90
if '--loose' in sys.argv: MING, PCT, LOSS, LEFT = 15, 4.0, 75, 60      # quieter openings: fewer games, smaller mistakes
SIDE, OFF = 0.08, 3                                   # side roads: replies with this share, this many plies off a line

def side_cp(cp, white): return cp if white else -cp

def course(cid):
    c = load_src(cid); learner = c['side'] == 'white'; low = tree('low')
    seqs = [l['m'].split() for l in c['lines']]
    root = 0
    while all(len(x) > root and x[root] == seqs[0][root] for x in seqs): root += 1
    lines = set(' '.join(x[:i]) for x in seqs for i in range(len(x) + 1))
    traps = set(' '.join(t['m'].split()[:i]) for t in c.get('traps', []) for i in range(len(t['m'].split()) + 1))
    pos = {}
    for x in seqs:
        for i in range(max(1, root - 1), min(len(x), MAXPLY)): pos[' '.join(x[:i])] = 1
    front = [k for k in pos if len(k.split()) >= root]
    for _ in range(OFF):
        nxt = []
        for p in front:
            node = low.get(p, {}); tot = sum(node.values())
            if len(p.split()) + 1 >= MAXPLY: continue
            for mv, n in node.items():
                k = p + ' ' + mv
                if n >= MING and n / tot >= SIDE and k not in pos: pos[k] = 1; nxt.append(k)
        front = nxt
    e = Eng(); out = []
    try:
        for p in pos:
            node = low.get(p, {}); tot = sum(node.values())
            if tot < MING: continue
            b = chess.Board()
            for s in p.split(): b.push_san(s)
            white = b.turn == chess.WHITE; base = None
            for mv, n in node.items():
                pct = 100 * n / tot
                k = p + ' ' + mv
                if pct < PCT or n < 6 or k in lines: continue
                if base is None: base = side_cp(e.an(b, D1)[0], white)
                b2 = b.copy(); b2.push_san(mv)
                if base - side_cp(e.an(b2, D1)[0], white) < LOSS * 0.8: continue
                good, best, _ = e.an(b, D2); after, ans, pv = e.an(b2, D2)
                loss = side_cp(good, white) - side_cp(after, white); left = -side_cp(after, white)
                if loss < LOSS or left < LEFT or not pv: continue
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
