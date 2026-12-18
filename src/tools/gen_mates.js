// Builds varied, rule-checked mate-in-one sets for the Level 1 checkmate lessons.
// Every position: white to move, white not in check, black not already mated/stalemated,
// at least one mate in one, and every mate in one is the lesson's pattern.
const { Chess } = require('chess.js');
const fs = require('fs');
const F = 'abcdefgh';
const rnd = (n) => Math.floor(Math.random() * n);
const pick = (a) => a[rnd(a.length)];
const sq = (f, r) => F[f] + (r + 1);
const fr = (s) => [F.indexOf(s[0]), +s[1] - 1];
const inB = (f, r) => f >= 0 && f < 8 && r >= 0 && r < 8;
const nb = (s) => { const [f, r] = fr(s), o = []; for (let df = -1; df <= 1; df++) for (let dr = -1; dr <= 1; dr++) if ((df || dr) && inB(f + df, r + dr)) o.push(sq(f + df, r + dr)); return o; };
const KN = [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]];
const knFrom = (s) => { const [f, r] = fr(s); return KN.map(([a, b]) => [f + a, r + b]).filter(([a, b]) => inB(a, b)).map(([a, b]) => sq(a, b)); };

function toFen(board) { // board: {sq: 'K'|'q'...}
  let rows = [];
  for (let r = 7; r >= 0; r--) { let row = '', e = 0; for (let f = 0; f < 8; f++) { const p = board[sq(f, r)]; if (p) { if (e) row += e; e = 0; row += p } else e++ } if (e) row += e; rows.push(row) }
  return rows.join('/') + ' w - - 0 1';
}
function free(board, s) { return !board[s] }
function placeRandom(board, piece, avoid) {
  for (let t = 0; t < 60; t++) { const s = sq(rnd(8), rnd(8)); if (free(board, s) && !(avoid || []).includes(s)) { if (/p/i.test(piece) && (s[1] === '1' || s[1] === '8')) continue; board[s] = piece; return s } }
  return null;
}
function mates(fen) {
  const g = new Chess(fen); return g.moves({ verbose: true }).filter(m => { g.move(m); const ok = g.in_checkmate(); g.undo(); return ok });
}
function valid(fen, test) {
  let g; try { g = new Chess(fen) } catch (e) { return false }
  if (!g.validate_fen || !g.validate_fen(fen).valid) return false;
  if (g.in_check() || g.game_over()) return false;
  // a normal army on each side: at most 1 queen, 2 rooks, 2 bishops, 2 knights, 8 pawns
  const brd=fen.split(' ')[0], cnt=c=>(brd.match(new RegExp(c,'g'))||[]).length;
  for (const [c,mx] of [['q',1],['r',2],['b',2],['n',2],['p',8],['Q',1],['R',2],['B',2],['N',2],['P',8]]) if (cnt(c)>mx) return false;
  // black must not be in check either (white to move)
  const t = fen.replace(' w ', ' b '); const gb = new Chess(t); if (gb.in_check()) return false;
  // pawns only on ranks 2-7
  const m = mates(fen); if (!m.length || m.length > 2) return false;
  return m.every(test);
}
function shapeKey(fen) { return fen.split(' ')[0] }

/* smothered: black king boxed in by its own pieces, a knight check mates */
function genSmother() {
  const b = {};
  const k = pick(['h8', 'a8', 'h8', 'a8', 'g8', 'b8', 'h7', 'a7', 'h1', 'a1', 'e8', 'd8']);
  b[k] = 'k';
  const blockers = ['r', 'p', 'p', 'n', 'b', 'q', 'r', 'p'];
  for (const s of nb(k)) { let p = pick(blockers); if (p === 'p' && (s[1] === '1' || s[1] === '8')) p = pick(['r', 'n', 'b', 'q']); b[s] = p }
  // mating square: a knight square attacking the king, empty
  const ms = knFrom(k).filter(s => free(b, s)); if (!ms.length) return null; const mate = pick(ms);
  const starts = knFrom(mate).filter(s => free(b, s) && s !== k); if (!starts.length) return null;
  b[pick(starts)] = 'N';
  if (!placeRandom(b, 'K')) return null;
  for (let i = 0, n = rnd(4); i < n; i++) placeRandom(b, pick(['P', 'P', 'B', 'R', 'p', 'p', 'n', 'b']));
  const fen = toFen(b);
  return valid(fen, m => m.piece === 'n') ? fen : null;
}
/* back rank: king behind its own pawns on the edge, a rook or queen mates along that edge */
function genBack() {
  const b = {}; const top = Math.random() < 0.8; const kr = top ? 7 : 0, pr = top ? 6 : 1;
  const kf = pick([6, 7, 1, 0, 6, 2, 5, 7]); const k = sq(kf, kr); b[k] = 'k';
  for (let df = -1; df <= 1; df++) { const f = kf + df; if (f < 0 || f > 7) continue; if (Math.random() < 0.85) b[sq(f, pr)] = 'p'; else if (Math.random() < 0.5) b[sq(f, pr)] = pick(['b', 'n']) }
  // sometimes a pawn one step further (the king still can't use it)
  const heavy = pick(['R', 'R', 'Q']);
  const hf = rnd(8), hr = top ? rnd(5) : 3 + rnd(5); const hs = sq(hf, hr); if (!free(b, hs)) return null; b[hs] = heavy;
  if (!placeRandom(b, 'K', nb(k))) return null;
  for (let i = 0, n = rnd(5); i < n; i++) placeRandom(b, pick(['P', 'P', 'P', 'N', 'B', 'p', 'p', 'r', 'n', 'b']));
  const fen = toFen(b);
  const edge = top ? '8' : '1';
  return valid(fen, m => (m.piece === 'r' || m.piece === 'q') && m.to[1] === edge) ? fen : null;
}
/* the ladder: two heavy pieces mate a king on any edge */
function genLadder() {
  const b = {}; const edge = pick(['r8', 'r1', 'fa', 'fh']);
  const along = (i, j) => edge === 'r8' ? sq(i, 7 - j) : edge === 'r1' ? sq(i, j) : edge === 'fa' ? sq(j, i) : sq(7 - j, i); // i along the edge, j distance in
  const ki = rnd(8); const k = along(ki, 0); b[k] = 'k';
  const pieces = Math.random() < 0.7 ? ['R', 'R'] : ['R', 'Q'];
  // one heavy piece already cuts off row/col 1; the other gets ready to give check on row/col 0
  const i1 = (ki + 2 + rnd(5)) % 8, i2 = (ki + 2 + rnd(5)) % 8;
  const a = along(i1, 1); if (!free(b, a)) return null; b[a] = pieces[0];
  const j2 = 2 + rnd(5); const c = along(i2, j2); if (!free(b, c)) return null; b[c] = pieces[1];
  if (!placeRandom(b, 'K', nb(k))) return null;
  for (let i = 0, n = rnd(3); i < n; i++) placeRandom(b, pick(['P', 'p', 'N', 'b']));
  const fen = toFen(b);
  return valid(fen, m => (m.piece === 'r' || m.piece === 'q') && (edge[0] === 'r' ? m.to[1] === k[1] : m.to[0] === k[0])) ? fen : null;
}
/* king and queen: the queen mates a king on the edge with help from her king */
function genKQ() {
  const b = {}; const edge = pick(['r8', 'r1', 'fa', 'fh']);
  const along = (i, j) => edge === 'r8' ? sq(i, 7 - j) : edge === 'r1' ? sq(i, j) : edge === 'fa' ? sq(j, i) : sq(7 - j, i);
  const ki = rnd(8); const k = along(ki, 0); b[k] = 'k';
  const kw = along(Math.min(7, Math.max(0, ki + pick([-1, 0, 1]))), 2); if (!free(b, kw)) return null; b[kw] = 'K';
  const qs = sq(rnd(8), rnd(8)); if (!free(b, qs)) return null; b[qs] = 'Q';
  if (Math.random() < 0.3) placeRandom(b, pick(['P', 'p']));
  const fen = toFen(b);
  return valid(fen, m => m.piece === 'q') ? fen : null;
}

function build(gen, n, existing) {
  const out = [], seen = new Set(existing.map(x => shapeKey(x.fen)));
  let tries = 0;
  while (out.length < n && tries < 400000) {
    tries++; const f = gen(); if (!f) continue; const k = shapeKey(f); if (seen.has(k)) continue;
    seen.add(k); out.push({ fen: f, accept: ['*mate'] });
  }
  return { out, tries };
}
const sets = JSON.parse(fs.readFileSync('basics_sets.json', 'utf8'));
const plan = { m_smother: [genSmother, 22], m_back: [genBack, 16], m_rooks: [genLadder, 16], m_queen: [genKQ, 16] };
const report = {};
for (const [k, [gen, n]] of Object.entries(plan)) {
  const keep = sets[k].filter(x => valid(x.fen, () => true));
  const { out, tries } = build(gen, n, keep);
  sets[k] = keep.concat(out); report[k] = { kept: keep.length, added: out.length, total: sets[k].length, tries };
}
fs.writeFileSync(process.argv[2] || 'basics_sets.new.json', JSON.stringify(sets));
console.log(JSON.stringify(report));
