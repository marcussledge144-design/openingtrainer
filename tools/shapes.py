"""Typical skill shape per 100-point band from analyzed Lichess games (CC0, Hugging Face Lichess/standard-chess-games).
Every move with a win-chance drop of 20+ points (Lichess's 'mistake' line) is sorted into one of the 8 test areas.
Output: per band, mistakes per 100 moves in each area."""
import sys, re, json, math, random, collections
import pyarrow.parquet as pq, pyarrow.compute as pc
import chess
from multiprocessing import Pool

CAP = 3000                       # player-games per band
TOK = re.compile(r'(\d+\.(?:\.\.)?\s*)?([NBRQKa-hO][^\s{}]*)\s*\{([^}]*)\}')
EV = re.compile(r'\[%eval ([#\-\d.]+)\]')
V = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}

def cp_of(s):
    if s.startswith('#'):
        n = int(s[1:]); return (10000 - abs(n)) * (1 if n > 0 else -1), True
    return float(s) * 100, False

def wp(cp):
    cp = max(-1000, min(1000, cp)); return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)

def en_prise(b, sq):
    """piece on sq can be taken with profit by the side to move"""
    p = b.piece_at(sq)
    if not p or V[p.piece_type] < 3: return False
    att = b.attackers(not p.color, sq)
    if not att: return False
    if not b.attackers(p.color, sq): return True
    return min(V[b.piece_at(a).piece_type] or 99 for a in att) < V[p.piece_type]

def hanging_of(b, color):
    return [sq for sq in chess.SquareSet(b.occupied_co[color]) if en_prise(b, sq)]

def is_endgame(b):
    return sum(1 for sq in chess.SquareSet(b.occupied) if b.piece_type_at(sq) not in (chess.PAWN, chess.KING)) <= 6

def classify(b0, mv, b1, rep, E0m, E1m, ply):
    """b0: before mover's move (mover to move); b1: after; rep: opponent's actual reply or None"""
    me = b0.turn
    if E0m and not E1m: return "mate"                      # had a forced mate, let it go
    if E1m: return "def"                                    # walked into a forced mate
    if is_endgame(b0): return "end"
    if hanging_of(b1, me): return "def"                    # left something to be taken
    tgt = [sq for sq in hanging_of(b0, not me)]             # their pieces I could win
    took = b0.is_capture(mv) and mv.to_square in tgt
    if tgt and not took and not b0.is_check(): return "free"
    pinned = False
    for r2 in list(b1.legal_moves):                         # what did the move allow, whether or not they saw it
        cap = b1.is_capture(r2)
        b2 = b1.copy(stack=False); b2.push(r2)
        if (not cap or b2.is_check()) and V[b2.piece_type_at(r2.to_square)] <= 5:
            hit = [sq for sq in b2.attacks(r2.to_square) if b2.color_at(sq) == me and (V[b2.piece_type_at(sq)] >= 3 or b2.piece_type_at(sq) == chess.KING)]
            if len(hit) >= 2 and not b2.is_attacked_by(me, r2.to_square): return "fork"
        if not pinned:
            for sq in chess.SquareSet(b2.occupied_co[me]):
                if V[b2.piece_type_at(sq)] >= 3 and b2.is_pinned(me, sq) and r2.to_square in b2.pin(me, sq) and not b1.is_pinned(me, sq): pinned = True; break
    if pinned: return "pin"
    if ply <= 20: return "open"
    return "calc"

def run(args):
    f, rg, want = args
    t = pq.ParquetFile(f).read_row_group(rg, columns=['WhiteElo', 'BlackElo', 'movetext', 'TimeControl'])
    t = t.filter(pc.match_substring(t['movetext'], '%eval'))
    out = collections.defaultdict(lambda: collections.Counter())
    for w, bl, tc, mt in zip(t['WhiteElo'].to_pylist(), t['BlackElo'].to_pylist(), t['TimeControl'].to_pylist(), t['movetext'].to_pylist()):
        try:
            if int(tc.split('+')[0]) < 180: continue
        except Exception: continue
        sides = [s for s, r in ((chess.WHITE, w), (chess.BLACK, bl)) if want.get(r // 100, 0) > 0]
        if not sides: continue
        toks = TOK.findall(mt)
        b = chess.Board(); prev = (20.0, False); moves = []
        try:
            for _, san, com in toks:
                mv = b.parse_san(san.rstrip("?!")); m = EV.search(com)
                moves.append((mv, cp_of(m.group(1)) if m else None)); b.push(mv)
        except Exception:
            continue
        if len(moves) < 10 or sum(1 for x in moves if x[1] is None) > 1: continue
        b = chess.Board()
        for i, (mv, ev) in enumerate(moves):
            me = b.turn
            if ev is None: break
            if me in sides:
                r = w if me == chess.WHITE else bl; band = r // 100
                sgn = 1 if me == chess.WHITE else -1
                e0, m0 = prev[0] * sgn, prev[1] and prev[0] * sgn > 0
                e1, m1 = ev[0] * sgn, ev[1]
                c = out[band]; c["moves"] += 1
                eg = is_endgame(b)
                if eg: c["x_end"] += 1
                else:
                    c["x_mid"] += 1
                    if i + 1 <= 20: c["x_open"] += 1
                    if not b.is_check() and hanging_of(b, not me): c["x_free"] += 1
                if m0 and abs(prev[0]) >= 9997: c["x_mate"] += 1
                short = m0 and abs(prev[0]) >= 9997 and not (m1 and e1 > 0)
                if wp(e0) - wp(e1) >= 20 or short:
                    b1 = b.copy(stack=False); b1.push(mv)
                    rep = moves[i + 1][0] if i + 1 < len(moves) else None
                    k = classify(b, mv, b1, rep, m0, m1 and e1 < 0, i + 1)
                    c[k] += 1; c["mist"] += 1
            prev = ev; b.push(mv)
        for s in sides:
            out[(w if s == chess.WHITE else bl) // 100]["games"] += 1
    return {k: dict(v) for k, v in out.items()}

if __name__ == "__main__":
    files = sys.argv[1:]
    jobs = [(f, rg) for f in files for rg in range(pq.ParquetFile(f).num_row_groups)]
    random.seed(7); random.shuffle(jobs)
    tot = collections.defaultdict(collections.Counter)
    want = {b: CAP for b in range(3, 32)}
    with Pool(2) as pool:
        i = 0
        while i < len(jobs) and any(v > 0 for v in want.values()):
            batch = [(f, rg, dict(want)) for f, rg in jobs[i:i + 4]]; i += 4
            for res in pool.map(run, batch):
                for k, v in res.items():
                    tot[int(k)].update(v)
            for k in want: want[k] = CAP - tot[k]["games"]
            print(i, "of", len(jobs), {k: tot[k]["games"] for k in sorted(tot)}, file=sys.stderr, flush=True)
    json.dump({k: dict(v) for k, v in sorted(tot.items())}, open("/home/claude/work/shapes_raw4.json", "w"))
