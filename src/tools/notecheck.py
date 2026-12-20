"""Fact-check opening notes against the board (high-precision rules only).
Usage: py src/tools/notecheck.py [course ids...]   (default: all)  -> prints flags, writes src/tools/notecheck.json
Each note belongs to a move prefix; the note describes the LAST move of the prefix.
Rules: side named matches the mover; 'castles' only on castling; 'takes/captures' only on captures (and the named square);
'develops the knight/bishop' matches the piece moved; 'check' claims only on checking moves;
'the e4 pawn' / 'pawn on e4' after attack verbs needs an enemy pawn there; 'the f1 bishop' needs that piece on that square."""
import json, glob, os, re, sys
import chess

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAMES = {'pawn': chess.PAWN, 'knight': chess.KNIGHT, 'bishop': chess.BISHOP, 'rook': chess.ROOK, 'queen': chess.QUEEN, 'king': chess.KING}

def check(prefix, note):
    b = chess.Board(); sans = prefix.split()
    for s in sans[:-1]: b.push_san(s)
    before = b.copy(); mv = b.parse_san(sans[-1]); mover = b.turn; piece = b.piece_at(mv.from_square)
    cap = b.is_capture(mv); castle = b.is_castling(mv); b.push(mv); after = b
    n = note.strip(); low = n.lower(); out = []
    side = 'White' if mover == chess.WHITE else 'Black'; other = 'Black' if side == 'White' else 'White'
    if re.match(r'^%s\b' % other, n) and not re.match(r'^%s\b[^.]*\b(can|could|would|may|might|wants|threatens|hopes|plans)\b' % other, n):
        out.append('names %s but %s moved' % (other, side))
    first = re.split(r'(?<=[.!?;:])\s', n)[0].lower()
    subj = r'^(?:(?:white|black)\s+)?'
    if re.match(subj + r'castles?\b', first) and not castle: out.append('says castles, move is not castling')
    m = re.match(subj + r'(?:takes|captures|take|capture|grabs|grab|wins)\b(.*)', first)
    if m and not cap and re.match(r'\s*(?:back\s+)?(?:the|a|an|your|black\'s|white\'s|on|with|it|that|this|everything|two|material)\b(?!\s+(?:\w+\s+)?(?:square|squares|space|center|file|diagonal|initiative|lead))', m.group(1)) and not re.match(r'\s*(?:more |extra )?(?:space|the center|control|time|a tempo|tempo|the initiative|over|the bishop pair|the long diagonal|the open file|the file|the diagonal|square|squares)', m.group(1)):
        out.append('says takes, move is not a capture')
    m = re.match(subj + r'(?:develops?|brings? out|puts?)\s+(?:the |a |its |your |his )?(?:queen\'?s? |king\'?s? )?(knight|bishop|queen|rook)\b', first)
    if m and piece and NAMES[m.group(1)] != piece.piece_type and not castle:
        out.append('says %s, moved a %s' % (m.group(1), chess.piece_name(piece.piece_type)))
    m = re.match(subj + r'(?:develops?|plays?|puts?|brings?|moves?|retreats?|jumps?|goes)\s+(?:the |its |your |a )?(?:queen\'?s |king\'?s )?(knight|bishop|queen|rook|king)\s+(?:out\s+)?(?:to|on)\s+([a-h][1-8])\b', first)
    if m and piece and not castle and (NAMES[m.group(1)] != piece.piece_type or m.group(2) != chess.square_name(mv.to_square)):
        out.append('says %s to %s, move is %s' % (m.group(1), m.group(2), sans[-1]))
    if re.search(r'\b(with check|gives check|checks the king|is check)\b', first) and not after.is_check(): out.append('claims check, no check')
    for m in re.finditer(r'\b(?:attacks?|hits?|pressur\w*|targets?|eyes?|pins?|win|wins)\s+(?:the |your |black\'s |white\'s |its )?([a-h][1-8])[- ]pawn\b', low):
        sq = chess.parse_square(m.group(1))
        if not any(bd.piece_at(sq) and bd.piece_at(sq).piece_type == chess.PAWN for bd in (before, after)): out.append('no pawn on %s' % m.group(1))
    for m in re.finditer(r'\b(?:attacks?|hits?|targets?)\s+the pawn on ([a-h][1-8])\b', low):
        sq = chess.parse_square(m.group(1))
        if not any(bd.piece_at(sq) and bd.piece_at(sq).piece_type == chess.PAWN for bd in (before, after)): out.append('no pawn on %s' % m.group(1))
    for m in re.finditer(r'\bthe ([a-h][1-8])[- ](bishop|knight|rook|queen)\b', low):
        sq = chess.parse_square(m.group(1)); t = NAMES[m.group(2)]
        ok = any((bd.piece_at(sq) and bd.piece_at(sq).piece_type == t) for bd in (before, after))
        if not ok: out.append('no %s on %s' % (m.group(2), m.group(1)))
    return out

def main(ids):
    flags = []
    files = [os.path.join(R, 'src', 'openings', i + '.json') for i in ids] if ids else sorted(glob.glob(os.path.join(R, 'src', 'openings', '*.json')))
    for p in files:
        c = json.load(open(p, encoding='utf-8')); cid = os.path.basename(p)[:-5]
        for k, v in c.get('notes', {}).items():
            try: f = check(k, v)
            except Exception as e: f = ['could not play: %s' % e]
            for x in f: flags.append({'c': cid, 'k': k, 'note': v, 'why': x})
    json.dump(flags, open(os.path.join(R, 'src', 'tools', 'notecheck.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    import collections
    print(len(flags), 'flags', collections.Counter(re.sub(r'[a-h][1-8]', 'SQ', f['why']) for f in flags).most_common())
    return flags

if __name__ == '__main__':
    main(sys.argv[1:])
