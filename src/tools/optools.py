"""Opening course tools (Prompt 19). Python 3 + python-chess. Engine = engine/stockfish-19-lite-single.js run by node.

  py src/tools/optools.py tree "e4 e5 Nf3"            most played replies (Lichess, Nov 2026 sample)
  py src/tools/optools.py facts "d4 Nf6 c4 g6" [--depth 14]
                                                      per-move facts: captures, checks, threats, loose pieces,
                                                      engine eval and best move, popularity, opening name
  py src/tools/optools.py check kid [more ids] [--engine 18] [--all]
                                                      validate src/openings/<id>.json (see docs/OPENINGS-AUTHORING.md)
  py src/tools/optools.py build                       compile src/openings/*.json -> openings/catalog.json + openings/<id>.json
  py src/tools/optools.py inline                      print the inline OPENINGS (37 courses) as JSON

Popularity data: src/tools/optree_low.json (games averaging 600-2000, blitz/rapid/classical) and
optree_high.json (1800-2400), built from the first 645k games of the Lichess November 2026 database (CC0).
Counts below 5 are dropped, so deep or rare positions may show no data.
"""
import sys, os, json, re, subprocess, sqlite3, hashlib, glob
import chess, chess.engine

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TOOLS = os.path.join(ROOT, 'src', 'tools')
SRC = os.environ.get('OPSRC') or os.path.join(ROOT, 'src', 'openings')
OUT = os.path.join(ROOT, 'openings')
ENGINE = ['node', os.path.join(ROOT, 'engine', 'stockfish-19-lite-single.js')]
CACHE = os.environ.get('OPCACHE') or os.path.join(os.environ.get('TEMP', TOOLS), 'chesssplits_opcache.sqlite')

_tree = {}
def tree(which):
    if which not in _tree:
        _tree[which] = json.load(open(os.path.join(TOOLS, 'optree_%s.json' % which), encoding='utf-8'))
    return _tree[which]

_db = None
def opdb():
    """[(eco, name, san_string)] from openings-db.json (Lichess chess-openings, CC0)."""
    global _db
    if _db is None:
        _db = [(r[0], r[1], r[2]) for r in json.load(open(os.path.join(ROOT, 'openings-db.json'), encoding='utf-8'))]
    return _db

def name_for(sans):
    """Longest openings-db.json entry that the move list starts with."""
    best = None; bl = -1
    for eco, name, m in opdb():
        mt = m.split()
        if len(mt) <= len(sans) and sans[:len(mt)] == mt and len(mt) > bl:
            best, bl = (eco, name), len(mt)
    return best

def inline_openings():
    js = open(os.path.join(ROOT, 'src', 'openings.js'), encoding='utf-8').read()
    out = subprocess.run(['node', '-'], input=js + '\nprocess.stdout.write(JSON.stringify(OPENINGS))',
                         capture_output=True, text=True, encoding='utf-8')
    return json.loads(out.stdout)

# ---------------- engine with a shared sqlite cache ----------------
class Eng:
    def __init__(self):
        self.e = None
        self.db = sqlite3.connect(CACHE, timeout=60)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('CREATE TABLE IF NOT EXISTS ev (fen TEXT, depth INT, cp INT, best TEXT, pv TEXT, PRIMARY KEY(fen, depth))')
        self.db.commit()
    def start(self):
        if not self.e:
            self.e = chess.engine.SimpleEngine.popen_uci(ENGINE)
            try: self.e.configure({'Hash': 64})
            except Exception: pass
    def an(self, board, depth):
        """(cp from White's view, best move SAN, pv SAN list). Mate = +-10000."""
        fen = ' '.join(board.fen().split()[:4])
        row = self.db.execute('SELECT cp,best,pv FROM ev WHERE fen=? AND depth>=? ORDER BY depth DESC', (fen, depth)).fetchone()
        if row:
            return row[0], row[1], row[2].split() if row[2] else []
        if board.is_game_over():
            cp = 0
            if board.is_checkmate(): cp = -10000 if board.turn == chess.WHITE else 10000
            return cp, '', []
        self.start()
        info = self.e.analyse(board, chess.engine.Limit(depth=depth))
        sc = info['score'].white().score(mate_score=10000)
        pv = info.get('pv', [])[:8]
        b = board.copy(); pvs = []
        for mv in pv:
            pvs.append(b.san(mv)); b.push(mv)
        best = pvs[0] if pvs else ''
        self.db.execute('INSERT OR REPLACE INTO ev VALUES (?,?,?,?,?)', (fen, depth, sc, best, ' '.join(pvs)))
        self.db.commit()
        return sc, best, pvs
    def close(self):
        if self.e:
            try: self.e.quit()
            except Exception: pass

# ---------------- popularity ----------------
def pop(prefix_tokens, move):
    out = {}
    for w in ('low', 'high'):
        node = tree(w).get(' '.join(prefix_tokens), {})
        tot = sum(node.values())
        out[w] = (node.get(move, 0), tot)
    return out

def fmt_pop(p):
    s = []
    for w, lab in (('low', '600-2000'), ('high', '1800-2400')):
        c, t = p[w]
        s.append('%s: %s' % (lab, ('%d%% of %d' % (round(100 * c / t), t)) if t else 'no data'))
    return '; '.join(s)

# ---------------- board facts ----------------
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 100}
PN = {chess.PAWN: 'pawn', chess.KNIGHT: 'knight', chess.BISHOP: 'bishop', chess.ROOK: 'rook', chess.QUEEN: 'queen', chess.KING: 'king'}
def cname(c): return 'White' if c == chess.WHITE else 'Black'

def loose(board, color):
    """Pieces of `color` that are attacked and either undefended or attacked by a cheaper piece."""
    out = []
    for sq, pc in board.piece_map().items():
        if pc.color != color or pc.piece_type == chess.KING: continue
        att = board.attackers(not color, sq)
        if not att: continue
        dfd = board.attackers(color, sq)
        cheapest = min(VAL[board.piece_at(a).piece_type] for a in att)
        if not dfd or cheapest < VAL[pc.piece_type]:
            out.append('%s %s on %s (%s)' % (cname(color), PN[pc.piece_type], chess.square_name(sq),
                                             'undefended' if not dfd else 'attacked by a cheaper piece'))
    return out

def move_facts(board, mv):
    f = []
    pc = board.piece_at(mv.from_square)
    if board.is_castling(mv): f.append('castles ' + ('kingside' if chess.square_file(mv.to_square) > 4 else 'queenside'))
    if board.is_capture(mv):
        cap = board.piece_at(mv.to_square)
        f.append('captures a %s' % (PN[cap.piece_type] if cap else 'pawn (en passant)'))
    after = board.copy(); after.push(mv)
    if after.is_checkmate(): f.append('CHECKMATE')
    elif after.is_check(): f.append('gives check')
    # what the moved piece now attacks
    tgt = []
    for sq in after.attacks(mv.to_square):
        p2 = after.piece_at(sq)
        if p2 and p2.color != pc.color:
            tgt.append('%s on %s%s' % (PN[p2.piece_type], chess.square_name(sq), '' if after.attackers(p2.color, sq) else ' (undefended)'))
    if tgt: f.append('the %s on %s now attacks: %s' % (PN[pc.piece_type], chess.square_name(mv.to_square), ', '.join(tgt)))
    # discovered attacks / pins on the opponent are left to the engine line
    lo = loose(after, not pc.color)
    if lo: f.append('loose after the move: ' + '; '.join(lo))
    lo2 = loose(after, pc.color)
    if lo2: f.append('mover\'s own loose pieces: ' + '; '.join(lo2))
    return f

def parse_line(m):
    """Return (sans, error). Normalises SAN through python-chess."""
    b = chess.Board(); out = []
    for i, t in enumerate(m.split()):
        try:
            mv = b.parse_san(t)
        except Exception:
            return out, 'illegal or ambiguous move %r at ply %d' % (t, i + 1)
        s = b.san(mv)
        if s != t:
            return out, 'move %r at ply %d should be written %r' % (t, i + 1, s)
        out.append(s); b.push(mv)
    return out, None

# ---------------- commands ----------------
def cmd_tree(args):
    pre = ' '.join(args[0].split()) if args else ''
    for w, lab in (('low', 'Players 600-2000'), ('high', 'Players 1800-2400')):
        node = tree(w).get(pre, {})
        tot = sum(node.values())
        print('%s after "%s": %d games' % (lab, pre or 'start', tot))
        for mv, c in sorted(node.items(), key=lambda x: -x[1])[:10]:
            print('   %-6s %5.1f%%  (%d)' % (mv, 100 * c / tot, c))
    nm = name_for(pre.split()) if pre else None
    if nm: print('Opening name:', nm[0], nm[1])

def cmd_facts(args):
    depth = 14
    if '--depth' in args:
        i = args.index('--depth'); depth = int(args[i + 1]); args = args[:i] + args[i + 2:]
    toks = args[0].split()
    e = Eng(); b = chess.Board(); hist = []
    try:
        for i, t in enumerate(toks):
            mv = b.parse_san(t); san = b.san(mv)
            before_cp, best, pv = e.an(b, depth)
            mover = b.turn
            facts = move_facts(b, mv)
            p = pop(hist, san)
            b.push(mv); hist.append(san)
            cp, nbest, npv = e.an(b, depth)
            loss = (before_cp - cp) if mover == chess.WHITE else (cp - before_cp)
            nm = name_for(hist)
            print('%d. %s %s | eval after %+d (White view) | best was %s, loss %d | %s' % (
                i + 1, cname(mover), san, cp, best, loss, fmt_pop(p)))
            for x in facts: print('     - ' + x)
            if npv: print('     - engine expects next: ' + ' '.join(npv[:6]))
            if nm and i == len(toks) - 1: print('     - name: %s %s' % nm)
    finally:
        e.close()

BANNED = [r'\bstandard move\b', r'^develops\.?$', r'\bA normal move\b', r'!{1,}', r'\bpwn', r'\bnoob', r'\bOP\b', r'\bGG\b',
          r'chessable', r'lichess\.org/study', r'chess\.com/lessons', r'\u2014', r'\u2013']
LEVELS = ('Beginner', 'Intermediate', 'Advanced')

def load_src(cid):
    p = os.path.join(SRC, cid + '.json')
    return json.load(open(p, encoding='utf-8'))

def all_ids():
    return sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(SRC, '*.json')))

def wrong_numbers(text, sans):
    """Move numbers like 9...e4 in a text about these moves that don't match where the move is really played."""
    ms = [x.rstrip('+#') for x in sans]; out = []
    for q in re.finditer(r"\b(\d+)(\.\.\.|\.)([NBRQK]?[a-h]?[1-8]?x?[a-h][1-8]|O-O(?:-O)?)", text):
        black = q.group(2) == '...'
        at = [i for i, x in enumerate(ms) if x == q.group(3) and (i % 2 == 1) == black]
        if at and 2 * (int(q.group(1)) - 1) + black not in at: out.append('%s is played as %d%s%s' % (q.group(0), at[0] // 2 + 1, q.group(2), q.group(3)))
    return out

def check_course(c, inline, names, line_ids, eng_depth=None, eng=None, quiet=False):
    errs, warns = [], []
    E = errs.append; W = warns.append
    cid = c.get('id')
    for k in ('id', 'name', 'side', 'level', 'style', 'idea', 'family', 'eco', 'lichess', 'lines', 'notes', 'plans', 'traps'):
        if k not in c: E('missing field %r' % k)
    if errs: return errs, warns
    if c['side'] not in ('white', 'black'): E('side must be white or black')
    if c['level'] not in LEVELS: E('level must be one of %s' % (LEVELS,))
    if not isinstance(c['eco'], list) or not c['eco']: E('eco must be a non-empty list like ["E60-E99"]')
    for ln in c['lichess']:
        if ln not in names: E('lichess name %r is not in openings-db.json (use the exact family or "Family: Variation" name)' % ln)
    ex = inline.get(cid)
    if ex:
        if c.get('existing') is not True: E('this id is an existing course; set "existing": true')
        if c['side'] != ex['side']: E('side differs from the existing course')
        for i, ol in enumerate(ex['lines']):
            if i >= len(c['lines']): E('existing line %d (%s) is missing: existing lines must all stay, in order' % (i, ol['n'])); continue
            nl = c['lines'][i]
            if nl['n'] != ol['n']: E('line %d name changed: was %r, now %r (keep existing names)' % (i, ol['n'], nl['n']))
            if not (nl['m'] == ol['m'] or nl['m'].startswith(ol['m'] + ' ')):
                E('line %d (%s) must start with the existing moves exactly: %s' % (i, ol['n'], ol['m']))
    elif c.get('existing'):
        E('"existing": true but there is no inline course with id %r' % cid)
    seen_n = set(); prefixes = set(); learner = 'w' if c['side'] == 'white' else 'b'
    parsed = {}
    for i, l in enumerate(c['lines']):
        lid = l.get('id', '')
        if not re.match(r'^[a-z0-9]+(-[a-z0-9]+)+$', lid) or not lid.startswith(cid + '-'):
            E('line %d id %r must look like "%s-short-name" (lowercase, hyphens)' % (i, lid, cid))
        if lid in line_ids and line_ids[lid] != cid: E('line id %r is also used by %s' % (lid, line_ids[lid]))
        line_ids[lid] = cid
        if l.get('n') in seen_n: E('duplicate line name %r' % l.get('n'))
        seen_n.add(l.get('n'))
        if not l.get('end') or len(l['end']) < 40: E('line %s needs "end": 1-3 sentences on the plan from the final position' % lid)
        sans, err = parse_line(l.get('m', ''))
        if err: E('line %s: %s' % (lid, err)); continue
        parsed[lid] = sans
        for bad in wrong_numbers(l['n'], sans): E('line name %r: %s' % (l['n'], bad))
        if len(sans) < 16 and not l.get('short'): W('line %s is only %d plies; aim for 24-36 (move 12-18)' % (lid, len(sans)))
        if (len(sans) % 2 == 0) != (c['side'] == 'black') and len(sans) > 0:
            E('line %s must end on the learner\'s move (%s), it has %d plies' % (lid, c['side'], len(sans)))
        for k in range(1, len(sans) + 1): prefixes.add(' '.join(sans[:k]))
    tparsed = []
    for t in c['traps']:
        sans, err = parse_line(t.get('m', ''))
        if err: E('trap %r: %s' % (t.get('n'), err)); continue
        tparsed.append((t, sans))
        if not t.get('lesson') or len(t['lesson']) < 40: E('trap %r needs a "lesson" sentence' % t.get('n'))
        if t.get('who') not in ('you', 'them'): E('trap %r: who must be "you" (you spring it) or "them" (avoid it)' % t.get('n'))
        for k in range(1, len(sans) + 1): prefixes.add(' '.join(sans[:k]))
    for t, sans in tparsed:
        for bad in wrong_numbers(t['n'], sans): E('trap title %r: %s' % (t['n'], bad))
        for bad in wrong_numbers(t['lesson'], sans): W('trap %r, lesson text: %s (fine only if it means another move)' % (t['n'], bad))
    if not (1 <= len(c['traps']) <= 30): E('give 1-30 traps')
    notes = c['notes']
    missing = sorted((p for p in prefixes if p not in notes), key=lambda x: (len(x.split()), x))
    if missing:
        E('%d positions have no note, e.g. %s' % (len(missing), ' | '.join(missing[:6])))
    for k, v in notes.items():
        if k not in prefixes: E('note key is not a prefix of any line or trap: %r' % k)
        if not isinstance(v, str) or len(v) < 25: E('note too short at %r' % k)
        elif len(v) > 360: W('note long (%d chars) at %r' % (len(v), k))
        for bp in BANNED:
            if re.search(bp, v, re.I): E('note at %r uses banned wording /%s/' % (k, bp))
    for f in ('idea',):
        for bp in BANNED[-2:]:
            if re.search(bp, c[f]): E('%s uses a dash character; use plain commas or periods' % f)
    pl = c['plans']
    if not isinstance(pl, dict) or not pl.get('summary') or not (3 <= len(pl.get('bullets', [])) <= 7):
        E('plans needs "summary" and 3-7 "bullets"')
    else:
        for s in pl.get('structures', []):
            _, err = parse_line(s.get('m', ''))
            if err: E('structure %r: %s' % (s.get('name'), err))
            if not s.get('text'): E('structure %r needs text' % s.get('name'))
        if not pl.get('structures'): E('plans needs at least one structure {name, m, text}')
    # popularity of opponent replies
    for lid, sans in parsed.items():
        for k, s in enumerate(sans[:18]):
            mover = 'w' if k % 2 == 0 else 'b'
            if mover == learner: continue
            p = pop(sans[:k], s)
            (cl, tl), (ch, th) = p['low'], p['high']
            if tl >= 300 and th >= 100 and cl / tl < 0.03 and ch / th < 0.03 and not c['lines'][[x['id'] for x in c['lines']].index(lid)].get('rare'):
                W('%s ply %d %s is a rare reply (%s); mark the line "rare": true or pick a common reply' % (lid, k + 1, s, fmt_pop(p)))
    # engine
    if eng_depth and eng and not errs:
        done = {}
        orig = {}
        if ex:
            for i, ol in enumerate(ex['lines']):
                if i < len(c['lines']): orig[c['lines'][i]['id']] = len(parse_line(ol['m'])[0] or [])
        for l in c['lines']:
            sans = parsed.get(l['id']); b = chess.Board()
            if not sans: continue
            for k, s in enumerate(sans):
                mover = 'w' if k % 2 == 0 else 'b'
                key = ' '.join(sans[:k + 1])
                if mover == learner and key not in done:
                    cp0, best, _ = eng.an(b, eng_depth)
                    mv = b.parse_san(s); b2 = b.copy(); b2.push(mv)
                    cp1, _, _ = eng.an(b2, eng_depth)
                    loss = (cp0 - cp1) if learner == 'w' else (cp1 - cp0)
                    if best == s: loss = min(loss, 0)  # the engine's own best move never counts as a loss
                    done[key] = loss
                    if loss > 70 and k < orig.get(l['id'], 0):
                        W('%s ply %d %s loses %d cp but is an original move that cannot change; the note should name the better move (%s)' % (l['id'], k + 1, s, loss, best))
                    elif loss > 70 and not l.get('gambit'):
                        E('%s ply %d %s loses %d centipawns at depth %d (best %s). Fix it, or mark the line "gambit": true and say so in the note.' % (l['id'], k + 1, s, loss, eng_depth, best))
                    elif loss > 70:
                        W('%s ply %d %s loses %d cp (gambit line, allowed)' % (l['id'], k + 1, s, loss))
                b.push(b.parse_san(s))
            cpe, _, _ = eng.an(b, eng_depth)
            mine = cpe if learner == 'w' else -cpe
            if mine < -120 and not l.get('gambit'):
                E('%s ends at %+d for the learner (depth %d); the learner should not be clearly worse at the end' % (l['id'], mine, eng_depth))
            if not quiet: print('   %-28s %2d plies, end eval %+d for %s' % (l['id'], len(sans), mine, c['side']))
        for t, sans in tparsed:
            b = chess.Board()
            for s in sans: b.push(b.parse_san(s))
            if b.is_checkmate(): cpe = -100000 if b.turn == chess.WHITE else 100000
            else: cpe, _, _ = eng.an(b, eng_depth)
            mine = cpe if learner == 'w' else -cpe
            if t.get('who') == 'you' and mine < 120:
                E('trap %r ends at %+d for you; a trap you spring must win material or the game (at least +120, a clean pawn or more). Extend it to the win, or drop it' % (t.get('n'), mine))
            if t.get('who') == 'them' and mine > -120:
                E('trap %r ends at %+d for you; a trap to avoid must show you really losing (-120 or worse). Extend it to the punishment, or drop it' % (t.get('n'), mine))
            if not quiet: print('   trap %-23s ends %+d for you (%s)' % (t.get('n', '')[:23], mine, t.get('who')))
    return errs, warns

def cmd_check(args):
    depth = None
    if '--engine' in args:
        i = args.index('--engine'); depth = int(args[i + 1]); args = args[:i] + args[i + 2:]
    ids = all_ids() if '--all' in args or not args else [a for a in args if not a.startswith('--')]
    inline = {o['id']: o for o in inline_openings()}
    names = set(r[1] for r in opdb()) | set(r[1].split(':')[0] for r in opdb())
    line_ids = {}
    # register ids from all other files first so duplicates across courses are caught
    for oid in all_ids():
        if oid in ids: continue
        try:
            for l in load_src(oid).get('lines', []): line_ids[l.get('id')] = oid
        except Exception: pass
    eng = Eng() if depth else None
    bad = 0
    try:
        for cid in ids:
            try:
                c = load_src(cid)
            except Exception as ex:
                print('FAIL %s: cannot read JSON: %s' % (cid, ex)); bad += 1; continue
            if c.get('id') != cid: print('FAIL %s: "id" must equal the file name' % cid); bad += 1; continue
            print('== %s (%s, %d lines, %d notes, %d traps)' % (cid, c.get('name'), len(c.get('lines', [])), len(c.get('notes', {})), len(c.get('traps', []))))
            errs, warns = check_course(c, inline, names, line_ids, depth, eng)
            for w in warns: print('   warn:', w)
            for e in errs: print('   ERROR:', e)
            if errs: bad += 1
            print('   %s' % ('OK' if not errs else 'FAILED (%d errors)' % len(errs)))
    finally:
        if eng: eng.close()
    sys.exit(1 if bad else 0)

def popularity(aliases):
    """Share (percent) of 600-2000 games whose Lichess opening name falls under any alias."""
    cnt = json.load(open(os.path.join(TOOLS, 'opcounts.json'), encoding='utf-8'))
    fam = dict(cnt['family']); var = dict(cnt['variation']); full = dict(cnt['full'])
    al = [a for a in aliases if not any(b != a and (a.startswith(b + ':') or a.startswith(b + ',')) for b in aliases)]
    tot = 0
    for a in al:
        if ':' not in a and ',' not in a: tot += fam.get(a, 0)
        elif ',' not in a: tot += var.get(a, 0)
        else: tot += full.get(a, 0)
    return round(100.0 * tot / cnt['kept'], 2)

def common_mistakes():
    """{course id: [mistakes]} from src/openings-slips.json (made by slips.py), only those inside the course's own opening."""
    f = os.path.join(ROOT, 'src', 'openings-slips.json')
    if not os.path.exists(f): return {}
    out = {}
    for cid, L in json.load(open(f, encoding='utf-8')).items():
        seqs = [l['m'].split() for l in load_src(cid)['lines']]; n = 0
        while all(len(x) > n and x[n] == seqs[0][n] for x in seqs): n += 1
        out[cid] = [{k: s[k] for k in ('m', 'x', 'p', 'who', 'a', 'b', 'l', 'e')} for s in L if s['m'].split()[:n] == seqs[0][:n]]
    return out

def cmd_build(args):
    inline = {o['id']: o for o in inline_openings()}
    os.makedirs(OUT, exist_ok=True)
    slips = common_mistakes()
    cat = {'v': 1, 'courses': [], 'ext': {}}
    for cid in all_ids():
        c = load_src(cid)
        meta = {k: c[k] for k in ('family', 'eco', 'lichess')}
        meta['pop'] = popularity(c['lichess'])
        lines = [dict({'id': l['id'], 'n': l['n'], 'm': l['m']}, **({'gambit': True} if l.get('gambit') else {})) for l in c['lines']]
        if cid in inline:
            cat['ext'][cid] = dict(meta, lines=lines)
        else:
            cat['courses'].append(dict({k: c[k] for k in ('id', 'name', 'side', 'level', 'style', 'idea')}, **meta, lines=lines))
        content = {'notes': c['notes'], 'plans': c['plans'], 'traps': c['traps'],
                   'ends': {l['id']: l['end'] for l in c['lines']}}
        if slips.get(cid): content['slips'] = slips[cid]
        json.dump(content, open(os.path.join(OUT, cid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    order = {'Beginner': 0, 'Intermediate': 1, 'Advanced': 2}
    s = json.dumps(cat, ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(OUT, 'catalog.json'), 'w', encoding='utf-8').write(s)
    print('catalog: %d new courses, %d extended, %d bytes' % (len(cat['courses']), len(cat['ext']), len(s.encode('utf-8'))))

def cmd_inline(args):
    print(json.dumps(inline_openings(), ensure_ascii=False, indent=1))

def old_why():
    js = open(os.path.join(ROOT, 'src', 'explain.final.js'), encoding='utf-8').read()
    out = subprocess.run(['node', '-'], input=js + '\nprocess.stdout.write(JSON.stringify(WHY))', capture_output=True, text=True, encoding='utf-8')
    return json.loads(out.stdout)

def cmd_skeleton(args):
    """Write src/openings/<id>.json as a starting point (never overwrites). Existing courses get their lines and old notes."""
    cid = args[0]
    p = os.path.join(SRC, cid + '.json')
    if os.path.exists(p):
        print('exists, not overwriting:', p); return
    os.makedirs(SRC, exist_ok=True)
    inline = {o['id']: o for o in inline_openings()}
    if cid in inline:
        o = inline[cid]; why = old_why(); notes = {}
        for i, l in enumerate(o['lines']):
            toks = l['m'].split(); w = why.get('%s:%d' % (cid, i), {})
            for ply, txt in w.items():
                k = ' '.join(toks[:int(ply)])
                notes.setdefault(k, txt)
        c = {'id': cid, 'existing': True, 'name': o['name'], 'side': o['side'], 'level': o['level'], 'style': o['style'],
             'idea': o['idea'], 'family': '', 'eco': [], 'lichess': [],
             'lines': [{'id': '', 'n': l['n'], 'm': l['m'], 'end': ''} for l in o['lines']],
             'notes': notes, 'plans': {'summary': '', 'bullets': [], 'structures': []}, 'traps': []}
    else:
        c = {'id': cid, 'name': '', 'side': '', 'level': '', 'style': '', 'idea': '', 'family': '', 'eco': [], 'lichess': [],
             'lines': [], 'notes': {}, 'plans': {'summary': '', 'bullets': [], 'structures': []}, 'traps': []}
    json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', p, '(%d old notes carried over; rewrite any that are weak)' % len(c['notes']))

def side_cover(side, skip):
    cov = {}
    for cid in all_ids():
        if cid == skip: continue
        try: c = load_src(cid)
        except Exception: continue
        if c.get('side') != side: continue
        for l in c['lines']:
            t = l['m'].split()
            for i in range(1, len(t) + 1): cov.setdefault(' '.join(t[:i]), cid)
    return cov

def gap_rows(cid, minpct=5.0, mingames=40, maxply=20):
    c = load_src(cid); learner = chess.WHITE if c['side'] == 'white' else chess.BLACK
    seqs = [l['m'].split() for l in c['lines']]
    root = 0
    while all(len(x) > root and x[root] == seqs[0][root] for x in seqs): root += 1
    covered = set(' '.join(x[:i]) for x in seqs for i in range(len(x) + 1))
    other = side_cover(c['side'], cid); out = {}
    for x in seqs:
        b = chess.Board()
        for i in range(min(len(x), maxply)):
            pre = ' '.join(x[:i])
            if b.turn != learner and i >= max(1, root - 1):
                for w in ('low', 'high'):
                    node = tree(w).get(pre, {}); tot = sum(node.values())
                    for mv, n in node.items():
                        k = (pre + ' ' + mv).strip()
                        if k in covered or n < 8 or 100 * n / tot < minpct: continue
                        o = out.setdefault(k, [0, 0]); o[0] = max(o[0], round(100 * n / tot)); o[1] += n
            b.push_san(x[i])
    rows = [(k, v[0], v[1], other.get(k)) for k, v in out.items() if v[1] >= mingames]
    return sorted(rows, key=lambda r: -r[2]), len(seqs)

def cmd_gaps(args):
    """Realistic opponent replies (>=5% share) along a course's lines that no line covers yet."""
    cid = args[0]; rows, n = gap_rows(cid)
    print('%s: %d lines now. Uncovered realistic replies (share, games):' % (cid, n))
    for k, pct, g, oc in rows[:40]:
        nm = name_for(k.split())
        print('  %3d%% %6d  %s%s%s' % (pct, g, k, ('   [' + nm[1] + ']') if nm else '', ('   (taught in course ' + oc + ')') if oc else ''))
    c = load_src(cid); fams = set(x.split(':')[0] for x in c.get('lichess', []))
    seqs = [l['m'].split() for l in c['lines']]; cov = set(' '.join(x[:i]) for x in seqs for i in range(len(x) + 1))
    learner = 0 if c['side'] == 'white' else 1
    named = [(nm, m) for eco, nm, m in opdb() if nm.split(':')[0] in fams and m not in cov and len(m.split()) % 2 == learner
             and any(' '.join(m.split()[:-1]) in cov for _ in [0])]
    if named:
        print('Named variations one opponent move off your lines (Lichess list):')
        for nm, m in named[:25]: print('  %s   [%s]' % (m, nm))

def cmd_todo(args):
    """Compact facts for every line/trap ply that still has no note. Run after adding new lines."""
    cid = args[0]; depth = 12
    c = load_src(cid); notes = c.get('notes', {})
    seqs = [l['m'].split() for l in c['lines']] + [t['m'].split() for t in c.get('traps', []) if t.get('m')]
    seen = set(); e = Eng()
    try:
        for s in seqs:
            b = chess.Board(); hdr = False
            for i, t in enumerate(s):
                k = ' '.join(s[:i + 1])
                mv = b.parse_san(t)
                if k in notes or k in seen:
                    b.push(mv); continue
                seen.add(k)
                if not hdr: print('== ' + ' '.join(s)); hdr = True
                before_cp, best, pv = e.an(b, depth); mover = b.turn
                f = move_facts(b, mv); b.push(mv)
                cp, nb, npv = e.an(b, depth)
                loss = (before_cp - cp) if mover == chess.WHITE else (cp - before_cp)
                print('%d %s | %+d | best %s loss %d | next %s%s' % (i + 1, t, cp, best, loss, ' '.join(npv[:3]),
                      (' | ' + '; '.join(f)) if f else ''))
    finally:
        e.close()

if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 2: print(__doc__); sys.exit(0)
    {'tree': cmd_tree, 'facts': cmd_facts, 'check': cmd_check, 'build': cmd_build, 'inline': cmd_inline,
     'skeleton': cmd_skeleton, 'gaps': cmd_gaps, 'todo': cmd_todo}[sys.argv[1]](sys.argv[2:])
