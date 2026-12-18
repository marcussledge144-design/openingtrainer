"""Prompt 13: builds the Learn mountain.
Writes:
  curriculum.js           TIERS, LEVELS2 (lesson specs; existing lessons by ref so progress keeps working), GAMES (mini-game positions)
  puzzles/<id>.json       60 puzzles for every new themed lesson and top-up (Lichess puzzle database, CC0)
"""
import csv, json, random, heapq, sys, math
import chess

CSV = "/tmp/lichess/puz.csv"
random.seed(13)

TIERS = [
    {"id": "trailhead", "name": "Trailhead", "min": 0, "max": 400, "sub": "How the pieces move, check and checkmate."},
    {"id": "foothills", "name": "Foothills", "min": 400, "max": 700, "sub": "Free pieces, first tactics and a good start to the game."},
    {"id": "basecamp", "name": "Base Camp", "min": 700, "max": 1000, "sub": "Forks, pins, skewers, back-rank mates and a safe king."},
    {"id": "ridge", "name": "The Ridge", "min": 1000, "max": 1300, "sub": "Two-move combinations, defense and your first endgames."},
    {"id": "highcamp", "name": "High Camp", "min": 1300, "max": 1700, "sub": "Calculation, quiet moves, rook endgames and plans."},
    {"id": "summit", "name": "Summit", "min": 1700, "max": 3200, "sub": "Deep tactics, technique and master-level themes."},
]
ROMAN = ["I", "II", "III", "IV"]

# (lesson id, kind/ref, extras). "ref" keeps an existing lesson (its id = its saved progress).
def T(id, title, theme, lo, hi, text, **kw):
    d = {"id": id, "title": title, "theme": theme, "min": lo, "max": hi, "text": text}; d.update(kw); return d
def G(id, title, kind, text, **kw):
    d = {"id": id, "title": title, "kind": kind, "text": text}; d.update(kw); return d
R = lambda id, **kw: dict({"ref": id}, **kw)

LEVELS = [
 # ---------------- Trailhead ----------------
 (0, "How the pieces move", [R("rook"), R("bishop"), R("queen"), R("king"), R("knight"), R("pawn"),
   G("g_sq1", "Name the square", "squares", "Every square has a name: a letter for the column and a number for the row. Tap the square I ask for.", mode="find")]),
 (0, "Special moves and check", [R("castle", extra="x_castle"), R("promote"), R("enpassant", extra="x_ep"), R("check"),
   G("g_route1", "Knight route", "route", "Get the knight to the star in as few moves as you can. Knights jump in an L: two squares one way, one square to the side.", piece="n", lo=2, hi=3),
   G("g_sq2", "Square sprint", "squares", "Same game, faster. Find each square before the clock runs out.", mode="find", timed=60),
   G("g_checks1", "Find every check", "checks", "Play every move that gives check. When you've found them all, the next board appears.", set="checks1")]),
 (0, "Checkmate", [R("m1"), R("m2"), R("m3"), R("m4"), R("l1_m1"),
   G("g_kq", "Win with king and queen", "drill", "Checkmate the lone king. Push it to the edge with your queen, then bring your king up to help.", set="kq", limit=24, par=12),
   T("t_rush1", "Mate in 1 rush", "mateIn1", 300, 700, "Checkmate in one move, as many as you can. Look at every check first.", timed=90)]),
 # ---------------- Foothills ----------------
 (1, "Free pieces", [R("values", extra="x_values"), R("free1"), R("m5", extra="x_scholar"),
   G("g_hunt1", "Hanging piece hunt", "hunt", "Tap every enemy piece that nobody is guarding. Those are free to take.", set="hunt1"),
   G("g_guard1", "Guard it", "guard", "One of your pieces is under attack and unguarded. Save it: move it, guard it, or block.", set="guard1"),
   T("t_hang1", "Free pieces in real games", "hangingPiece", 400, 700, "Real game positions where a piece was left hanging. Find it and take it."),
   G("g_checks2", "Find every check II", "checks", "More checks hide in these positions. Find every one.", set="checks2")]),
 (1, "Your first tactics", [R("fork"), R("skewer"), R("pin", extra="x_pin"),
   T("t_fork1", "Forks in real games", "fork", 400, 750, "One piece attacks two things at once. Your opponent can only save one."),
   T("t_pin1", "Pins in real games", "pin", 450, 800, "A pinned piece can't move without exposing something bigger. Attack it again."),
   G("g_route2", "Knight route II", "route", "Longer trips. Plan the whole route before you move.", piece="n", lo=3, hi=5),
   G("g_hunt2", "Hanging piece hunt II", "hunt", "More pieces, more to check. Tap every unguarded enemy piece.", set="hunt2")]),
 (1, "Start a game well", [R("principles", extra="x_open1"), R("first", extra="x_open1"), R("develop", extra="x_open1"), R("castle2", extra="x_castle"),
   T("t_open1", "Opening traps", "opening", 450, 800, "Early mistakes cost games. Find the move that punishes them."),
   G("g_square1", "The square rule", "quiz", "Can the king catch the pawn? Draw a square from the pawn to its last row. If the king can step inside it on its move, it catches the pawn.", set="sq1"),
   T("t_m1b", "Mate in one, harder", "mateIn1", 600, 900, "The mates are better hidden now. Check every check, even the strange-looking ones.")]),
 # ---------------- Base Camp ----------------
 (2, "Free material", [R("l2_hang"), R("l2_m1"), R("l2_back"),
   G("g_guard2", "Guard it II", "guard", "Something of yours is hanging. Find a move that saves it without dropping something else.", set="guard2"),
   G("g_hunt3", "Hanging piece hunt III", "hunt", "Busy boards. Tap every enemy piece that nobody guards.", set="hunt3"),
   T("t_rush2", "Mate in 1 rush II", "mateIn1", 700, 1000, "Faster mates. Checks first, every time.", timed=90),
   T("t_back2", "Back rank, part two", "backRankMate", 800, 1050, "A king trapped behind its own pawns. Find the heavy piece that lands on the last row.")]),
 (2, "Forks, pins and skewers", [R("l2_fork"), R("l2_pin"), R("l2_skewer"),
   T("t_fork2", "Knight and queen forks", "fork", 800, 1050, "Look for squares where one piece hits two targets, especially with check."),
   T("t_skewer2", "Skewers in real games", "skewer", 800, 1100, "Line up the big piece in front and win the one behind it."),
   G("g_checks3", "Find every check III", "checks", "Lots of checks on these boards. Find all of them, including the ones that lose material.", set="checks3"),
   T("t_disc1", "Discovered attacks", "discoveredAttack", 700, 950, "Move one piece and uncover an attack from the piece behind it.")]),
 (2, "Attack the king", [R("l2_disc"), R("l2_trap"), R("l2_promo"),
   T("t_kside1", "Attacking the castled king", "kingsideAttack", 750, 1050, "The king has castled, but the pawns in front of it are weak. Break through."),
   T("t_f7", "The weak f7 and f2 squares", "attackingF2F7", 600, 1000, "Early in the game only the king guards f7. That makes it a target."),
   T("t_exposed", "Exposed kings", "exposedKing", 750, 1050, "A king with no pawns around it can be chased and caught."),
   G("g_kr", "Win with king and rook", "drill", "Checkmate with king and rook. Cut the king off with the rook, then walk your king up.", set="kr", limit=36, par=20)]),
 (2, "Endings and plans", [
   T("t_m2a", "Mate in two", "mateIn2", 750, 1050, "A forcing first move, usually a check, then mate."),
   T("t_def1", "Find the defense", "defensiveMove", 800, 1100, "Your opponent threatens something. Find the only move that holds."),
   T("t_pawn1", "Pawn endgames", "pawnEndgame", 700, 1050, "Kings and pawns only. Every tempo counts."),
   G("g_square2", "The square rule II", "quiz", "Now it matters who moves first. Count carefully.", set="sq2"),
   T("t_open2", "Opening traps II", "opening", 800, 1100, "Quick wins from the first ten moves."),
   T("t_adv1", "Passed pawns", "advancedPawn", 750, 1050, "A pawn with no enemy pawns in front of it. Push it, and clear the way."),
   T("t_hook", "Mating patterns", "hookMate", 800, 1250, "Rook, knight and pawn working together around the king.")]),
 # ---------------- The Ridge ----------------
 (3, "Combinations", [R("l3_m2"), R("l3_dc"), R("l3_remove"),
   T("t_dcheck", "Discovered checks", "discoveredCheck", 1000, 1300, "Move one piece, and the one behind it gives check. The first piece can go anywhere."),
   T("t_arab", "The Arabian mate", "arabianMate", 900, 1350, "Rook and knight trap the king in the corner."),
   T("t_rush3", "Mate in 2 rush", "mateIn2", 1000, 1300, "Two-move mates against the clock.", timed=150),
   T("t_smother", "Smothered mates", "smotheredMate", 1000, 1450, "The king is boxed in by its own pieces. A knight finishes it.")]),
 (3, "Forcing ideas", [R("l3_defl"), R("l3_attr"), R("l3_inter"), R("l3_sac"),
   T("t_trap2", "Trapped pieces", "trappedPiece", 1000, 1300, "A piece with no safe squares. Attack it and it falls."),
   T("t_short2", "Quick combinations", "short", 1050, 1300, "Two or three forcing moves that win material."),
   T("t_def2", "Defense II", "defensiveMove", 1050, 1350, "Spot the threat first, then find the move that stops it.")]),
 (3, "First endgames", [R("l3_pawnend"), R("l3_rookend"),
   T("t_rook1", "Rook endgame basics", "rookEndgame", 1000, 1300, "Active rook, active king. Cut off the enemy king."),
   T("t_pawn2", "Pawn endgames II", "pawnEndgame", 1100, 1400, "Opposition and outside passed pawns."),
   G("g_square3", "The square rule III", "quiz", "Pawns on different rows and the king to move or not. Count the squares.", set="sq3"),
   T("t_queenend1", "Queen endgames", "queenEndgame", 1000, 1400, "Queens make lots of checks. Find the one that wins."),
   T("t_promo2", "Promotion races", "promotion", 1000, 1350, "Get your pawn to the last row first.")]),
 # ---------------- High Camp ----------------
 (4, "Calculation", [R("l4_clear"), R("l4_xray"),
   T("t_long1", "Three-move combinations", "long", 1300, 1600, "See three moves ahead. Check every forcing reply."),
   T("t_m3a", "Mate in three", "mateIn3", 1300, 1650, "Forcing moves only: checks, captures, threats."),
   T("t_defl2", "Deflection", "deflection", 1300, 1600, "Pull a defender away from the square it guards."),
   T("t_attr2", "Attraction", "attraction", 1300, 1600, "Lure the king or a piece onto a bad square."),
   T("t_inter2", "In-between moves", "intermezzo", 1300, 1600, "Before you recapture, look for a stronger move first.")]),
 (4, "Quiet moves and defense", [R("l4_quiet"), R("l4_def"), R("l4_interf"),
   T("t_quiet1", "Quiet moves", "quietMove", 1300, 1600, "Not every winning move is a check or a capture."),
   T("t_def3", "Defense III", "defensiveMove", 1350, 1650, "Hold the position. Sometimes the best move is a calm one."),
   T("t_sac2", "Sacrifices", "sacrifice", 1300, 1650, "Give material to get something bigger back."),
   T("t_kside2", "Kingside attacks", "kingsideAttack", 1300, 1650, "Open lines toward the king and bring more pieces.")]),
 (4, "Endgame technique", [R("l4_m3"), R("l4_zug"), R("l4_minor"),
   T("t_zug1", "Zugzwang", "zugzwang", 1300, 1700, "Make a move that leaves your opponent with only bad moves."),
   T("t_rook2", "Rook endgames II", "rookEndgame", 1300, 1650, "Use your rook from behind and keep your king active."),
   T("t_bishop", "Bishop endgames", "bishopEndgame", 1300, 1700, "Good bishop, bad bishop, and the right pawn color."),
   T("t_knight", "Knight endgames", "knightEndgame", 1300, 1700, "Knights are slow. Count the jumps.")]),
 (4, "Plans", [R("l4_queenend"),
   T("t_qr", "Queen and rook endings", "queenRookEndgame", 1300, 1700, "Heavy pieces, open king. Look for mating nets."),
   T("t_long2", "Longer combinations", "long", 1450, 1750, "Three forcing moves deep. Don't stop calculating early."),
   T("t_clear2", "Clearance", "clearance", 1350, 1700, "Move a piece out of the way so another can use its square."),
   T("t_dcheck2", "Discovered checks II", "discoveredCheck", 1350, 1700, "The piece that moves wins something while the other gives check."),
   T("t_qside", "Queenside attacks", "queensideAttack", 1300, 1700, "Attack where the kings aren't."),
   T("t_under1", "Underpromotion", "underPromotion", 1300, 1900, "Sometimes a knight or rook beats a queen.")]),
 # ---------------- Summit ----------------
 (5, "Deep tactics", [
   T("t_vlong1", "Four moves deep", "veryLong", 1700, 2000, "Long forcing lines. Write the line down in your head before you move."),
   T("t_m4a", "Mate in four", "mateIn4", 1700, 2100, "Long mating attacks. Every move must force the reply."),
   T("t_defl3", "Deflection III", "deflection", 1700, 2100, "Overloaded defenders at master level."),
   T("t_attr3", "Attraction III", "attraction", 1700, 2100, "Bring the king out to where your pieces are."),
   T("t_quiet2", "Quiet moves II", "quietMove", 1700, 2100, "The quiet move that sets up an unstoppable threat."),
   T("t_xray2", "X-ray attacks", "xRayAttack", 1700, 2100, "Attack through a piece."),
   T("t_interf2", "Interference", "interference", 1700, 2100, "Block the line between a defender and what it guards.")]),
 (5, "Technique", [R("l5_long"), R("l5_mate4"), R("l5_under"),
   T("t_zug2", "Zugzwang II", "zugzwang", 1700, 2200, "Tempo moves and squeezes."),
   T("t_rook3", "Rook endgames III", "rookEndgame", 1700, 2200, "Precise rook endings, the most common endgame there is."),
   T("t_pawn3", "Pawn endgames III", "pawnEndgame", 1700, 2200, "Breakthroughs, triangulation and races."),
   T("t_def4", "Defense IV", "defensiveMove", 1700, 2200, "Only one move holds. Find it.")]),
 (5, "Master themes", [R("l5_master"), R("l5_super"), R("l5_crush"),
   T("t_sac3", "Sacrifices III", "sacrifice", 1800, 2300, "Material for an attack that can't be stopped."),
   T("t_m5", "Mate in five", "mateIn5", 1800, 2400, "The longest forced mates."),
   T("t_clear3", "Clearance III", "clearance", 1800, 2300, "Clear the line, then strike."),
   T("t_endgame", "Endgame technique", "endgame", 1900, 2400, "Convert the advantage. Accuracy over speed.")]),
]
EXTRAS = {  # top-ups so every lesson has at least 8 positions
    "x_castle": ("castling", 300, 1000), "x_ep": ("enPassant", 300, 1100), "x_values": ("hangingPiece", 300, 600),
    "x_scholar": ("attackingF2F7", 300, 800), "x_pin": ("pin", 300, 700), "x_open1": ("opening", 300, 700),
}

# ---------- collect puzzles for every themed lesson / extra ----------
specs = {}
for t, nm, ls in LEVELS:
    for L in ls:
        if "theme" in L: specs[L["id"]] = (L["theme"], L["min"], L["max"])
for k, v in EXTRAS.items(): specs[k] = v
by_theme = {}
for k, (th, lo, hi) in specs.items(): by_theme.setdefault(th, []).append(k)
heaps = {k: [] for k in specs}; wide = {k: [] for k in specs}
mini = []          # raw positions for the mini-games
n = 0
with open(CSV, newline="") as f:
    rd = csv.reader(f); next(rd)
    for row in rd:
        try: r = int(row[3]); dev = int(row[4]); pop = int(row[5]); plays = int(row[6])
        except ValueError: continue
        if dev > 95 or pop < 60 or plays < 60: continue
        n += 1
        th = row[7].split()
        for t in th:
            for k in by_theme.get(t, ()):
                _, lo, hi = specs[k]
                sc = pop + random.random() * 20
                item = (sc, row[0], [row[1], row[2], r, row[0]])
                tgt = heaps[k] if lo <= r <= hi else (wide[k] if lo - 250 <= r <= hi + 250 else None)
                if tgt is None: continue
                if len(tgt) < 60: heapq.heappush(tgt, item)
                elif sc > tgt[0][0]: heapq.heapreplace(tgt, item)
        if 300 <= r <= 1400 and len(mini) < 40000 and random.random() < 0.02: mini.append(row[1:3])
short = []
for k in specs:
    got = sorted(heaps[k], reverse=True)
    if len(got) < 40: got += sorted(wide[k], reverse=True)[:60 - len(got)]
    if len(got) < 20: short.append((k, len(got)))
    json.dump([x[2] for x in got], open("puzzles/%s.json" % k, "w"), separators=(",", ":"))
print("puzzles scanned", n, "lessons", len(specs), "thin:", short, file=sys.stderr)

# ---------- mini-game positions ----------
V = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
def start_pos(fen, moves):
    b = chess.Board(fen); b.push_uci(moves.split()[0]); return b
def hanging(b, color):
    out = []
    for sq in chess.SquareSet(b.occupied_co[color]):
        p = b.piece_at(sq)
        if p.piece_type == chess.KING: continue
        if b.attackers(not color, sq) and not b.attackers(color, sq): out.append(sq)
    return out
G_ = {"checks1": [], "checks2": [], "checks3": [], "hunt1": [], "hunt2": [], "hunt3": [], "guard1": [], "guard2": []}
random.shuffle(mini)
for fen, mv in mini:
    try: b = start_pos(fen, mv)
    except Exception: continue
    if b.is_check() or b.is_game_over(): continue
    me = b.turn
    checks = sorted({b.san(m) for m in b.legal_moves if b.gives_check(m)})
    if 2 <= len(checks) <= 3 and len(G_["checks1"]) < 40: G_["checks1"].append([b.fen(), checks])
    elif 3 <= len(checks) <= 5 and len(G_["checks2"]) < 40: G_["checks2"].append([b.fen(), checks])
    elif 5 <= len(checks) <= 8 and len(G_["checks3"]) < 40: G_["checks3"].append([b.fen(), checks])
    hv = [chess.square_name(s) for s in hanging(b, not me)]
    hv = [s for s in hv if V[b.piece_type_at(chess.parse_square(s))] >= 1]
    if len(hv) == 1 and len(G_["hunt1"]) < 40: G_["hunt1"].append([b.fen(), hv])
    elif len(hv) == 2 and len(G_["hunt2"]) < 40: G_["hunt2"].append([b.fen(), hv])
    elif len(hv) >= 3 and len(G_["hunt3"]) < 40: G_["hunt3"].append([b.fen(), hv])
    mine = [s for s in hanging(b, me) if V[b.piece_type_at(s)] >= 3]
    if len(mine) == 1 and not hanging(b, not me):
        target = mine[0]; ok = []
        for m in b.legal_moves:
            b2 = b.copy(stack=False); b2.push(m)
            moved_to = m.to_square if m.from_square == target else target
            if b2.is_checkmate(): ok.append(b.san(m)); continue
            left = [s for s in hanging(b2, me) if V[b2.piece_type_at(s)] >= 3]
            if moved_to not in left and not left and not b.is_capture(m) or (b.is_capture(m) and not left): ok.append(b.san(m))
        if 1 <= len(ok) <= len(list(b.legal_moves)) - 3:
            key = "guard1" if len(G_["guard1"]) < 40 and len(ok) >= 3 else "guard2"
            if len(G_[key]) < 40: G_[key].append([b.fen(), ok])
    if all(len(v) >= 40 for v in G_.values()): break

def rand_kxk(piece):
    while True:
        b = chess.Board(None)
        sq = random.sample(range(64), 3)
        b.set_piece_at(sq[0], chess.Piece(chess.KING, chess.WHITE)); b.set_piece_at(sq[1], chess.Piece(piece, chess.WHITE)); b.set_piece_at(sq[2], chess.Piece(chess.KING, chess.BLACK))
        b.turn = chess.WHITE
        if not b.is_valid() or b.is_game_over(): continue
        bk = sq[2]; f, r = chess.square_file(bk), chess.square_rank(bk)
        if f in (0, 7) or r in (0, 7): continue          # start the defending king away from the edge
        if b.attackers(chess.BLACK, sq[1]) and not b.attackers(chess.WHITE, sq[1]): continue
        return b.fen()
G_["kq"] = [[rand_kxk(chess.QUEEN)] for _ in range(14)]
G_["kr"] = [[rand_kxk(chess.ROOK)] for _ in range(14)]

def square_quiz(level):
    while True:
        pf = random.randint(1, 6); pr = random.randint(2, 5) if level < 3 else random.randint(2, 6)   # rank index 2..5 = ranks 3..6
        kf = random.randint(0, 7); kr = random.randint(0, 7)
        wk = (random.choice([0, 7]) if abs(pf - 0) > 2 else 7, 0)
        b = chess.Board(None)
        b.set_piece_at(chess.square(pf, pr), chess.Piece(chess.PAWN, chess.WHITE))
        b.set_piece_at(chess.square(kf, kr), chess.Piece(chess.KING, chess.BLACK))
        wks = chess.square(*wk)
        if wks in (chess.square(pf, pr), chess.square(kf, kr)): continue
        b.set_piece_at(wks, chess.Piece(chess.KING, chess.WHITE))
        turn = chess.BLACK if (level == 1 or random.random() < 0.5) else chess.WHITE
        b.turn = turn
        if not b.is_valid(): continue
        if kr <= pr and abs(kf - pf) <= 1: continue            # king already beside/behind: no real question
        if chess.square_distance(chess.square(kf, kr), chess.square(pf, pr)) <= 1: continue
        if abs(wk[0] - pf) < 3: continue
        n = 7 - pr; d = max(abs(kf - pf), 7 - kr)
        catch = d <= n if turn == chess.BLACK else d <= n - 1
        if level == 1 and abs(d - n) > 2: pass
        if level >= 2 and abs(d - n) > 1: continue          # close calls only
        return [b.fen(), bool(catch)]
G_["sq1"] = [square_quiz(1) for _ in range(20)]
G_["sq2"] = [square_quiz(2) for _ in range(20)]
G_["sq3"] = [square_quiz(3) for _ in range(20)]
print({k: len(v) for k, v in G_.items()}, file=sys.stderr)

# ---------- write curriculum.js ----------
need_by_tier = [8, 8, 9, 9, 10, 10]
out_levels = []
count_in_tier = {}
for t, nm, ls in LEVELS:
    count_in_tier[t] = count_in_tier.get(t, 0) + 1
    lessons = []
    for L in ls:
        L = dict(L); L["need"] = L.get("need", need_by_tier[t])
        lessons.append(L)
    out_levels.append({"lv": len(out_levels) + 1, "tier": t, "name": TIERS[t]["name"] + " " + ROMAN[count_in_tier[t] - 1], "topic": nm, "lessons": lessons})
js = "/* generated by build_learn2.py: the Learn mountain (Prompt 13) */\nvar TIERS=" + json.dumps(TIERS, separators=(",", ":")) + ";\nvar LEVELS2=" + json.dumps(out_levels, separators=(",", ":")) + ";\nvar GAMES=" + json.dumps(G_, separators=(",", ":")) + ";\n"
open("curriculum.js", "w").write(js)
print("levels", len(out_levels), "lessons", sum(len(l["lessons"]) for l in out_levels), "curriculum.js", len(js), file=sys.stderr)
