"""Fact-check opening notes against the board (high-precision rules only).
Usage: py src/tools/notecheck.py [course ids...]   (default: all)  -> prints flags, writes src/tools/notecheck.json
Each note belongs to a move prefix; the note describes the LAST move of the prefix.
Rules: side named matches the mover; 'castles' only on castling; 'takes/captures' only on captures (and the named square);
'develops the knight/bishop' matches the piece moved; 'check' claims only on checking moves;
'the e4 pawn' / 'pawn on e4' after attack verbs needs an enemy pawn there; 'the f1 bishop' needs that piece on that square.
Line endings are shown with the final position on the board, so claims() also checks them for: moves already made, castling twice,
material, two bishops, passed/isolated pawns, open files, and advice that is really the other side's move. Some flags are false alarms
("take back with fxe3, then use the open f-file"); read each one."""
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

VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9}
def mat(b, c): return sum(v * len(b.pieces(t, c)) for t, v in VAL.items())

def claims(b, text, learner):
    """Claims about the whole position (line endings, trap lessons, notes): material, two bishops, castling, moves already made."""
    out = []; low = text.lower(); you = learner; me, op = mat(b, you), mat(b, not you)
    # the last move may have left a piece hanging, so accept the balance after the best simple recapture too
    bal = {me - op}
    for m in b.legal_moves:
        if b.is_capture(m):
            c = b.copy(); c.push(m); bal.add(mat(c, you) - mat(c, not you))
    two = lambda c: len(b.pieces(chess.BISHOP, c)) == 2
    if re.search(r"\byour (two bishops|bishop pair)\b|\byou (have|get|keep) the (two bishops|bishop pair)\b", low) and not two(you): out.append('you do not have two bishops')
    elif re.search(r"\b(the two bishops|bishop pair)\b", low) and not two(True) and not two(False): out.append('nobody has two bishops')
    if re.search(r"\bmaterial is (level|even|equal)\b|\blevel material\b", low) and 0 not in bal: out.append('material is not level: %s' % sorted(bal))
    if re.search(r"\byou(?: are|'re|r) (?:a |one )?(?:clean |solid |healthy |full )?pawn (?:up|ahead)\b|\bwith (?:a |one )?(?:clean |solid )?pawn extra\b|\byour extra pawn\b", low) and not any(0 < x < 3 for x in bal): out.append('you are not a pawn up: %s' % sorted(bal))
    if re.search(r"\byou(?: are|'re) (?:a |one )(?:clean |full )?(?:piece|knight|bishop) (?:up|ahead)\b", low) and not any(2 <= x <= 5 for x in bal): out.append('you are not a piece up: %s' % sorted(bal))
    k = b.king(you); home = chess.E1 if you else chess.E8
    if re.search(r"(?:^|[.;,] |\bthen |\band )castle\b(?! (?:long|queenside|kingside|short)? ?(?:was|is|gives))", low) and k != home: out.append('told to castle, king already moved')
    P = {'N': chess.KNIGHT, 'B': chess.BISHOP, 'R': chess.ROOK, 'Q': chess.QUEEN, 'K': chess.KING, '': chess.PAWN}
    LEAD = r"(?:\b(?:play|develop|try|use|consider|or|then|next|and|for|prepare|push|add|with|get|settle with|finish with|setup|strike with|break with|hit \w+ \w+ with|answer with|toward|ideas?|by|aim for|center with|after)|[,:]|^)\s*$"
    for m in re.finditer(r"(\.\.\.)?\b([NBRQK]?)([a-h][1-8])\b(?![- ](?:pawn|knight|bishop|rook|queen|square|break|push|is|are|gives?|under|protected|supported|defended|safe|covered|point|control))", text):
        mine = bool(m.group(1)) != bool(you)  # "...Nc6" is Black's move, "Nc3" White's
        if not mine or re.search(r"\d\.$", text[:m.start()]): continue
        if not m.group(2) and not m.group(1) and not re.search(r"\b(?:play|push|then|add|with|prepare|get)\s*$", text[:m.start()], re.I): continue
        if not re.search(LEAD, text[:m.start()], re.I): continue
        if b.piece_at(chess.parse_square(m.group(3))) == chess.Piece(P[m.group(2)], you): out.append('%s is already on the board' % m.group(0))
    for m in re.finditer(r"\bthe ([a-h][1-8])[- ](pawn|bishop|knight|rook|queen)\b|\b(pawn|bishop|knight|rook|queen) (?:on|at) ([a-h][1-8])\b", low):
        sq, t = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3)); pc = b.piece_at(chess.parse_square(sq))
        if re.search(r"\b(put|bring|place|get|reroute|plant|land|swing|slide|want|aim|double|reach|move|jump|trade[ds]?|won|win|wins|drop|invade|post|route|head|send|a|if|when)\b[^.;]*$", low[:m.start()]): continue
        if not pc or pc.piece_type != NAMES[t]: out.append('no %s on %s' % (t, sq))
    if re.search(r"\b(?:trade|swap|exchange) (?:the )?queens\b", low) and not (b.pieces(chess.QUEEN, True) and b.pieces(chess.QUEEN, False)): out.append('queens are already off')
    hs = (chess.B1, chess.G1, chess.C1, chess.F1) if you else (chess.B8, chess.G8, chess.C8, chess.F8)
    if re.search(r"\bdevelop\b|\bfinish development\b|\bcomplete development\b", low) and not any(b.piece_at(q) and b.piece_at(q).color == you and b.piece_at(q).piece_type in (chess.KNIGHT, chess.BISHOP) for q in hs): out.append('told to develop, every minor piece is out')
    # advice must be about the learner's own moves and pieces
    IMP = r"(?:^|(?<=[.;] )|(?<=, )|(?<=\bthen )|(?<=\band )|(?<=\bcan )|(?<=\bto )|(?<=\bnext, ))(?:then |and |next |also )*(play|bring|develop|push|move|put|try|use|castle|recapture|take|aim|break|answer|meet|follow|finish|retreat|pull|drop|jump|step|swing|slide|send|get|keep|double|trade|swap|look at|chase|chip|build|prepare)\b"
    for q in re.finditer(IMP, text, re.I):
        cl = re.split(r"[.;:](?!\.)(?<!\.\.)(?=\s|$)|, (?:and |then |so |but |while |when |if |before |after )|\b(?:if|when|because|so|while|before|after|against|to stop|stops?|to meet|meets?|with check|unless|once|where|which|that|from|answer|against)\b", text[q.end():])[0]
        if q.group(1).lower() in ('answer', 'meet', 'trade', 'swap', 'take', 'keep', 'prepare', 'chase', 'aim', 'look at', 'get', 'use', 'break'): cl = cl if re.match(r"\s+(?:with|at|for)?\s*(?:\.\.\.)?[NBRQKO]", cl) and q.group(1).lower() not in ('answer', 'meet') else ''
        for m in re.finditer(r"(\.\.\.)?\b([NBRQK][a-h]?[1-8]?x?[a-h][1-8]|O-O(?:-O)?)\b", cl):
            if bool(m.group(1)) == bool(you): out.append("tells you to play the other side's move %s" % m.group(0))
        m = re.match(r"\s+(?:out )?(?:the |your )([a-h][1-8]) (knight|bishop|rook|queen|pawn)\b", cl)
        if m:
            pc = b.piece_at(chess.parse_square(m.group(1)))
            if pc and pc.color != you: out.append("the %s %s isn't yours" % m.groups())
    def passed(c, sq):
        f, r = chess.square_file(sq), chess.square_rank(sq)
        return not any(abs(chess.square_file(x) - f) <= 1 and ((chess.square_rank(x) > r) if c else (chess.square_rank(x) < r)) for x in b.pieces(chess.PAWN, not c))
    for m in re.finditer(r"\bpassed (?:pawn on )?([a-h][1-8])\b|\b([a-h][1-8])[- ]pawn is (?:a )?passed\b", low):
        sq = chess.parse_square(m.group(1) or m.group(2)); pc = b.piece_at(sq)
        if not pc or pc.piece_type != chess.PAWN or not passed(pc.color, sq): out.append('%s is not a passed pawn' % chess.square_name(sq))
    if re.search(r"\bpassed pawn\b", low) and not any(passed(c, x) for c in (True, False) for x in b.pieces(chess.PAWN, c)) and not re.search(r"\b(make|create|get|making|creating|into) (?:a |yourself a )?passed", low): out.append('there is no passed pawn')
    def files(c): return {chess.square_file(x) for x in b.pieces(chess.PAWN, c)}
    for m in re.finditer(r"\b(half-)?open ([a-h])-file\b|\b([a-h])-file is (half-)?open\b", low):
        f = ord(m.group(2) or m.group(3)) - 97; half = m.group(1) or m.group(4); w, k2 = f in files(True), f in files(False)
        if not half and (w or k2) and not re.search(r"(?:to|will|would|then)\s*$", low[:m.start()]): out.append('the %s-file is not open' % chr(97 + f))
        if half and w and k2: out.append('the %s-file is not half-open' % chr(97 + f))
    for m in re.finditer(r"\b([a-h][1-8])[- ]pawn (?:has no neighbou?rs|is isolated|is backward)|\bisolated ([a-h][1-8])\b", low):
        sq = chess.parse_square(m.group(1) or m.group(2)); pc = b.piece_at(sq)
        if 'backward' not in m.group(0) and pc and any(f in files(pc.color) for f in (chess.square_file(sq) - 1, chess.square_file(sq) + 1)): out.append('the %s pawn is not isolated' % chess.square_name(sq))
    return out

def ends(c):
    learner = chess.WHITE if c['side'] == 'white' else chess.BLACK; fl = []
    def pos(m):
        b = chess.Board()
        for s in m.split(): b.push_san(s)
        return b
    for l in c['lines']:
        if l.get('end'): fl += [(l['m'], l['end'], x) for x in claims(pos(l['m']), l['end'], learner)]
    for t in c.get('traps', []): fl += [(t['m'], t['lesson'], x) for x in claims(pos(t['m']), t['lesson'], learner) if 'already on' not in x and 'castle' not in x and 'develop' not in x and not x.startswith('no ')]
    # move numbers in the plans must match the course: "2...Nf6" when Black plays Nf6 on move 1 is a slip
    seen = set()
    for l in c['lines'] + c.get('traps', []):
        for i, s in enumerate(l['m'].split()): seen.add('%d%s%s' % (i // 2 + 1, '.' if i % 2 == 0 else '...', s.rstrip('+#')))
    for t in [c['plans'].get('summary', '')] + c['plans'].get('bullets', []) + [l.get('end') or '' for l in c['lines']] + [t['lesson'] for t in c.get('traps', [])]:
        for m in re.finditer(r"\b(\d+)(\.\.\.|\.)([NBRQK]?[a-h]?[1-8]?x?[a-h][1-8]|O-O-O|O-O)", t):
            if '%s%s%s' % m.groups() not in seen: fl.append(('', t, 'move number not in the course: %s' % m.group(0)))
    return fl

def main(ids):
    flags = []
    files = [os.path.join(R, 'src', 'openings', i + '.json') for i in ids] if ids else sorted(glob.glob(os.path.join(R, 'src', 'openings', '*.json')))
    for p in files:
        c = json.load(open(p, encoding='utf-8')); cid = os.path.basename(p)[:-5]
        for k, v in c.get('notes', {}).items():
            try: f = check(k, v)
            except Exception as e: f = ['could not play: %s' % e]
            for x in f: flags.append({'c': cid, 'k': k, 'note': v, 'why': x})
        for k, v, x in ends(c): flags.append({'c': cid, 'k': k, 'note': v, 'why': x, 'end': 1})
    json.dump(flags, open(os.path.join(R, 'src', 'tools', 'notecheck.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    if ids:
        for f in flags[:80]: print('%s | %s | %s | %s' % (f['c'], ' '.join(f['k'].split()[-4:]) or 'plan', f['why'], f['note'][:160]))
    import collections
    print(len(flags), 'flags', collections.Counter(re.sub(r'[a-h][1-8]', 'SQ', f['why']) for f in flags).most_common())
    return flags

if __name__ == '__main__':
    main(sys.argv[1:])
