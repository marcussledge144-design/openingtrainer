"""Find trap candidates for an opening course from real games.

  py src/tools/trapfind.py <course id> [--max 40]

Walks every position on the course's lines (and traps). Where the side NOT learning the course
is to move, lists replies people really play (Lichess popularity data) that throw away 150+ cp;
the engine's punishing line becomes a "you" trap candidate. Where the learner is to move,
popular learner moves that lose 150+ cp become "them" candidates (a mistake to avoid).
Writes src/tools/traps/<id>.json (candidates with the engine line and evals) and prints them.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import chess
from optools import Eng, load_src, parse_line, tree, ROOT

D_SCAN, D_PV = 11, 15
MINCNT, MINSHARE, GAIN, MAXPLY = 5, 0.01, 150, 16
BRANCH_SHARE, BRANCH_CNT = 0.10, 40  # also walk popular side branches off the course's lines
if '--wide' in sys.argv: BRANCH_SHARE, BRANCH_CNT, GAIN = 0.04, 12, 130  # for openings with little game data

def counts(prefix):
    lo = tree('low').get(prefix, {}); hi = tree('high').get(prefix, {})
    out = {}
    for m in set(lo) | set(hi): out[m] = (lo.get(m, 0), hi.get(m, 0))
    return out, sum(lo.values()), sum(hi.values())

def main():
    cid = sys.argv[1]
    mx = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 40
    c = load_src(cid); learner = chess.WHITE if c['side'] == 'white' else chess.BLACK
    covered = set(); nodes = []; seen = set(); grow = []
    all_sans = [s for s, err in (parse_line(l['m']) for l in c['lines'] + c['traps']) if not err]
    def root_len(sans):  # where this line's opening starts being itself (not just 1.e4 e5 2.Nf3)
        grp = [t for t in all_sans if t[:3] == sans[:3]]
        n = 3
        while all(len(t) > n and t[n] == grp[0][n] for t in grp) and n < 8: n += 1
        return n
    for sans in all_sans:
        r = root_len(sans)
        for k in range(len(sans) + 1):
            p = ' '.join(sans[:k]); covered.add(p)
            if r - 1 <= k < MAXPLY and p not in seen: seen.add(p); nodes.append((p, sans[:k])); (k >= r and grow.append((p, sans[:k])))
    # popular side branches, up to 4 plies off the lines
    frontier = list(grow)
    for _ in range(4):
        nxt = []
        for p, sans in frontier:
            if len(sans) >= MAXPLY: continue
            cnt, tl, th = counts(p)
            for mv, (cl, ch) in cnt.items():
                share = max(cl / tl if tl else 0, ch / th if th else 0)
                if cl + ch >= BRANCH_CNT and share >= BRANCH_SHARE:
                    q = (p + ' ' + mv).strip()
                    if q not in seen: seen.add(q); nxt.append((q, sans + [mv]))
        nodes += nxt; frontier = nxt
    e = Eng(); cands = []
    for p, sans in nodes:
        b = chess.Board()
        for s in sans: b.push_san(s)
        cnt, tl, th = counts(p)
        if not cnt: continue
        cp0, _, _ = e.an(b, D_SCAN)
        me = 1 if learner == chess.WHITE else -1
        for mv, (cl, ch) in sorted(cnt.items(), key=lambda x: -sum(x[1])):
            share = max(cl / tl if tl else 0, ch / th if th else 0)
            if cl + ch < MINCNT or share < MINSHARE: continue
            key = (p + ' ' + mv).strip()
            if key in covered: continue
            try: m = b.parse_san(mv)
            except Exception: continue
            b2 = b.copy(); b2.push(m)
            cp1, _, _ = e.an(b2, D_SCAN)
            swing = (cp1 - cp0) * me  # + = good for the learner
            opp_moved = b.turn != learner
            if opp_moved and swing >= GAIN and cp1 * me >= 120:
                who = 'you'
            elif not opp_moved and swing <= -GAIN and cp1 * me <= -120:
                who = 'them'
            else:
                continue
            cpv, best, pv = e.an(b2, D_PV)
            # play the punishment out until it is clear (keep up to 7 plies, cut at mate)
            line = pv[:7]
            b3 = b2.copy()
            for s in line: b3.push_san(s)
            end = (10000 if b3.is_checkmate() and b3.turn != learner else -10000 if b3.is_checkmate() else e.an(b3, D_PV)[0]) * me
            cands.append({'who': who, 'prefix': p, 'blunder': mv, 'games': cl + ch, 'share': round(100 * share, 1),
                          'eval_before': cp0 * me, 'eval_after': cp1 * me, 'punish': ' '.join(line), 'end_eval': end,
                          'moves': (key + ' ' + ' '.join(line)).strip()})
    e.close()
    cands = [x for x in cands if (x['end_eval'] >= 120 and x['eval_before'] >= -100 if x['who'] == 'you' else x['end_eval'] <= -120 and x['eval_before'] >= -60)]
    cands.sort(key=lambda x: (x['who'] != 'you', -x['games'] * min(abs(x['eval_after'] - x['eval_before']), 600)))
    cands = cands[:mx]
    os.makedirs(os.path.join(ROOT, 'src', 'tools', 'traps'), exist_ok=True)
    json.dump(cands, open(os.path.join(ROOT, 'src', 'tools', 'traps', cid + '.json'), 'w'), indent=1)
    for x in cands:
        print('%-4s %5d games %4.1f%%  %+5d -> %+5d  end %+6d | %s | %s | %s' % (x['who'], x['games'], x['share'], x['eval_before'], x['eval_after'], x['end_eval'], x['prefix'], x['blunder'], x['punish']))

if __name__ == '__main__':
    main()
