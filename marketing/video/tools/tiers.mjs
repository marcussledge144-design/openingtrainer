// Build a "tiers" ChessSplits short (rating-tier comparison, 15-25 s, not voiced) as a HyperFrames project.
//
//   node marketing/video/tools/tiers.mjs <video-id> --puzzle <file.json|json> [--tiers 1000,1500,2000] [--hook "A|B"] [--out dir]
//   node marketing/video/tools/tiers.mjs <video-id> --moves <file.json> [--hook "A|B"] [--out dir]
//
// Two data modes. Both only put on screen what the data says.
//
// 1. --puzzle (default; the app's own data). One real Lichess puzzle from pick.py (puzzles/r2, CC0).
//    Each tier row shows the chance that a solver with that PUZZLE rating solves it, from the Elo
//    expected score 1 / (1 + 10^((puzzle - player) / 400)) (the same formula src/tools/build_diag.py
//    uses for missed-by-band.json). Lichess rates a puzzle by playing it against solvers (Glicko-2),
//    so a solver rated the same as the puzzle gets it about half the time. This is an estimate from
//    the rating, not a count of who solved it; puzzle ratings are not game ratings. Nothing in the
//    repo records which wrong moves players at each rating chose, so this mode shows no tier moves.
//
// 2. --moves (real per-rating move counts you already have on disk, e.g. copied from the Lichess
//    opening explorer while signed in). The builder never fetches anything. File shape:
//    { "fen": "...", "source": "Lichess opening explorer, rated blitz+rapid, 2025",
//      "url": "https://lichess.org/analysis/...", "best": "Nf3", "line": ["Nf3", "Nc6", ...]?, "idea": "Develops and defends"?,
//      "tiers": [ { "rating": "1000", "move": "Bc4", "share": 0.41, "games": 12345 }, ... ] }
//    Each tier shows its move as an arrow plus "Most played at 1000 · 41%". The best move (from the
//    file, e.g. the engine's pick) plays last in green.
//
// Every move is replayed with the app's chess.js (0.x API); an illegal move stops the build.
// Output: index.html, assets/ (fonts, sfx.wav), video.json (new.mjs fields + format + data).
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync, readFileSync, copyFileSync, existsSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "../../..");
const SHARED = join(ROOT, "marketing/video/templates/_shared");
const { Chess } = require(join(ROOT, "src/vendor/chess.js"));
const format = "tiers";

// ---------- args ----------
const argv = process.argv.slice(2);
const vid = argv[0];
const opt = {};
for (let i = 1; i < argv.length; i += 2) opt[argv[i].replace(/^--/, "")] = argv[i + 1];
if (!vid || vid.startsWith("--") || (!opt.puzzle && !opt.moves)) {
  console.error("usage: tiers.mjs <video-id> (--puzzle <file|json> [--tiers 1000,1500,2000] | --moves <file>) [--hook text] [--out dir]");
  process.exit(2);
}
const readJson = (v) => (existsSync(v) ? JSON.parse(readFileSync(v, "utf8")) : JSON.parse(v));
const MODE = opt.moves ? "moves" : "puzzle";
let P = MODE === "puzzle" ? readJson(opt.puzzle) : null;
if (Array.isArray(P)) P = P[0];
const M = MODE === "moves" ? readJson(opt.moves) : null;
const today = new Date().toISOString().slice(0, 10);
const OUT = resolve(opt.out || join(ROOT, "marketing/video/out", today, vid));

// ---------- seeded randomness (layout variety + sound noise) ----------
function rng(seed) {
  let h = 2166136261;
  for (const c of String(seed)) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => {
    h += 0x6d2b79f5;
    let t = h;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const R = rng(vid + (P ? P.id : M.fen));
const pick = (a) => a[Math.floor(R() * a.length)];

// ---------- words ----------
const LABEL = {
  fork: "fork", mateIn1: "mate in 1", mateIn2: "mate in 2", mateIn3: "mate in 3", pin: "pin",
  skewer: "skewer", discoveredAttack: "discovered attack", hangingPiece: "free piece",
  backRankMate: "back-rank mate", doubleCheck: "double check", trappedPiece: "trapped piece",
  deflection: "deflection", attraction: "attraction", sacrifice: "sacrifice", promotion: "promotion",
  smotheredMate: "smothered mate", capturingDefender: "capture of the defender", xRayAttack: "x-ray",
};
const PNAME = { p: "pawn", n: "knight", b: "bishop", r: "rook", q: "queen", k: "king" };
const cap = (s) => s[0].toUpperCase() + s.slice(1);
const pct = (x) => `${Math.round(x * 100)}%`;

// ---------- replay with chess.js ----------
const g = new Chess();
const uci = (m) => ({ from: m.slice(0, 2), to: m.slice(2, 4), promotion: m[4] });
let setup = null, startFen, lineIn, tiers, theme = null, data;

if (MODE === "puzzle") {
  if (!g.load(P.fen)) throw new Error(`bad FEN ${P.fen}`);
  setup = g.move(uci(P.setup));
  if (!setup) throw new Error(`setup move ${P.setup} is illegal in ${P.fen}`);
  startFen = g.fen();
  lineIn = P.line.map(uci);
  theme = Object.keys(LABEL).find((t) => P.themes.includes(t)) || null;
  const r0 = Math.round(P.rating / 100) * 100;
  const tr = opt.tiers ? opt.tiers.split(",").map(Number) : [r0 - 500, r0, r0 + 500].map((x) => Math.max(400, x));
  tiers = tr.map((r) => {
    const p = 1 / (1 + 10 ** ((P.rating - r) / 400));
    return { rating: r, frac: p, right: `~${pct(p)}`, move: null };
  });
  data = {
    mode: "puzzle-rating",
    source: `Lichess puzzle database (CC0), puzzle ${P.id} rated ${P.rating}, from the app's bank puzzles/r2/`,
    url: P.url,
    method: "Chance to solve = Elo expected score 1/(1+10^((puzzleRating - playerRating)/400)), the formula src/tools/build_diag.py uses for missed-by-band.json.",
    caveats: [
      "An estimate from the puzzle's rating, not a count of who solved it. Lichess rates puzzles with Glicko-2 against solver attempts, so a solver at the puzzle's rating gets it about half the time; the rating deviation is not in our bank, so the estimate ignores uncertainty.",
      "These are Lichess PUZZLE ratings, which run higher than most players' game ratings. Do not say '1000-rated players' without 'puzzle rating'.",
      "No data in the repo says which moves players at each rating chose here, so no tier moves are shown.",
      "The Lichess opening explorer API (explorer.lichess.ovh) returned 401 without a token on 2026-12-18; per the brief no token was used.",
    ],
    tiers: tiers.map((t) => ({ rating: t.rating, solve_chance: +t.frac.toFixed(3) })),
  };
} else {
  if (!g.load(M.fen)) throw new Error(`bad FEN ${M.fen}`);
  startFen = g.fen();
  const line = M.line && M.line.length ? M.line : [M.best];
  if (line[0] !== M.best) throw new Error("line must start with best");
  lineIn = line;
  tiers = M.tiers.map((t) => {
    const mv = new Chess(startFen).move(t.move);
    if (!mv) throw new Error(`tier ${t.rating}: ${t.move} is illegal in ${startFen}`);
    return { rating: t.rating, frac: t.share, right: pct(t.share), move: mv, games: t.games };
  });
  data = {
    mode: "move-shares",
    source: M.source, url: M.url || null,
    method: "Share of games at each rating band that played the move, as given in the input file. Best move as given in the file.",
    caveats: M.caveats || [],
    tiers: M.tiers,
  };
}
const side = g.turn();
const sideName = side === "w" ? "White" : "Black";
const plies = lineIn.map((m, i) => {
  const mv = g.move(m);
  if (!mv) throw new Error(`answer move ${i + 1} (${JSON.stringify(m)}) is illegal`);
  return { ...mv, mine: i % 2 === 0, check: g.in_check(), mate: g.in_checkmate() };
});
const first = plies[0];
const label = theme ? LABEL[theme] : "best move";
const won = plies.filter((p) => p.mine && p.captured).map((p) => p.captured);
const bestCap = ["q", "r", "b", "n", "p"].find((t) => won.includes(t));
const result = plies.at(-1).mate ? "Checkmate." : bestCap ? `Wins the ${PNAME[bestCap]}.` : (M && M.idea) || "The idea wins.";
const title1 = MODE === "puzzle"
  ? (theme === "fork" ? `${cap(PNAME[first.piece])} fork: ${first.san}` : `${cap(label)}: ${first.san}`)
  : `Best: ${first.san}`;
const lo = tiers[0].rating, hi = tiers.at(-1).rating;
const hook = opt.hook || (MODE === "puzzle"
  ? `${lo} vs ${hi}:|who finds this ${label}?`
  : `${lo} vs ${hi}:|what they play here`);
const note = MODE === "puzzle"
  ? `${sideName} to move. Lichess puzzle rated ${P.rating}.`
  : `${sideName} to move. ${data.source}`;

// ---------- layout (1080x1920 safe zone: 288-1248 down, 120-888 across, <=780 right below 840) ----------
const SQ = 72, B = SQ * 8;                       // 576
const BX = pick([140, 150, 160]);                // right edge <= 736
const BY = pick([478, 482]);
const GREEN = pick(["#1f9d63", "#177a4c"]);
const flip = side === "b";
const sqXY = (s) => {
  let f = s.charCodeAt(0) - 97, r = 8 - Number(s[1]);
  if (flip) { f = 7 - f; r = 7 - r; }
  return [f * SQ, r * SQ];
};
const RY = BY + B + 52, RH = 44;                 // lead line, then tier rows: last bottom = BY+B+52+3*44 <= 1250

const GL = { p: "♟︎", n: "♞", b: "♝", r: "♜", q: "♛", k: "♚" };
const pieces = [], at = {};
new Chess(startFen).board().forEach((row, r) => row.forEach((pc, f) => {
  if (!pc) return;
  const s = "abcdefgh"[f] + (8 - r), id = "pc" + pieces.length;
  pieces.push({ id, s, pc }); at[s] = id;
}));
if (tiers.length < 2 || tiers.length > 4) throw new Error("use 2 to 4 tiers");
if (RY + tiers.length * RH > 1248) throw new Error("tier rows leave the safe zone");

function arrowSVG(id, from, to, cls) {
  const [fx, fy] = sqXY(from), [tx, ty] = sqXY(to);
  const x1 = fx + SQ / 2, y1 = fy + SQ / 2, x2 = tx + SQ / 2, y2 = ty + SQ / 2;
  const L = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L, uy = (y2 - y1) / L, e = 24;
  const ex = x2 - ux * e, ey = y2 - uy * e;
  return `<svg id="${id}" class="arrow ${cls}" viewBox="0 0 ${B} ${B}"><path d="M${x1} ${y1} L${ex.toFixed(1)} ${ey.toFixed(1)}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/><polygon points="${x2},${y2} ${(ex - uy * 20).toFixed(1)},${(ey + ux * 20).toFixed(1)} ${(ex + uy * 20).toFixed(1)},${(ey - ux * 20).toFixed(1)}"/></svg>`;
}

// ---------- timeline ----------
const T = { tier0: 1.8, tierGap: 2.1, ply: 1.25 };
const ev = [], sfx = [], rows = [];
const tTier = tiers.map((_, i) => T.tier0 + i * T.tierGap);
tiers.forEach((tr, i) => {
  const t0 = tTier[i];
  ev.push(`tl.fromTo("#row${i}", {opacity: 0, x: -24}, {opacity: 1, x: 0, duration: 0.3, ease: "power3.out"}, ${t0.toFixed(2)});`);
  ev.push(`tl.fromTo("#fill${i}", {scaleX: 0}, {scaleX: ${Math.max(0.01, tr.frac).toFixed(3)}, duration: 0.8, ease: "power2.out"}, ${(t0 + 0.2).toFixed(2)});`);
  ev.push(`tl.fromTo("#pct${i}", {opacity: 0}, {opacity: 1, duration: 0.25}, ${(t0 + 0.75).toFixed(2)});`);
  sfx.push([t0, "tick"]);
  if (tr.move) {
    ev.push(`tl.set("#tarr${i}", {opacity: 1}, ${t0.toFixed(2)});`);
    ev.push(`tl.fromTo("#tarr${i} path", {strokeDashoffset: 1}, {strokeDashoffset: 0, duration: 0.35, ease: "power2.out"}, ${t0.toFixed(2)});`);
    ev.push(`tl.to("#tarr${i}", {opacity: 0, duration: 0.2}, ${(t0 + T.tierGap - 0.25).toFixed(2)});`);
  }
});
const tAns = tTier.at(-1) + T.tierGap + 0.6;
ev.push(`tl.to(["#rows", "#meta"], {opacity: 0, duration: 0.25}, ${(tAns - 0.8).toFixed(2)});`);
let t = tAns;
const [sx0, sy0] = setup ? sqXY(setup.from) : [0, 0], [sx1, sy1] = setup ? sqXY(setup.to) : [0, 0];
plies.forEach((m, i) => {
  const [fx, fy] = sqXY(m.from), [tx, ty] = sqXY(m.to);
  const id = at[m.from];
  if (m.mine) {
    ev.push(`tl.set("#arrow${i}", {opacity: 1}, ${(t - 0.55).toFixed(2)});`);
    ev.push(`tl.fromTo("#arrow${i} path", {strokeDashoffset: 1}, {strokeDashoffset: 0, duration: 0.35, ease: "power2.out"}, ${(t - 0.55).toFixed(2)});`);
    ev.push(`tl.to("#arrow${i}", {opacity: 0, duration: 0.2}, ${(t + 0.6).toFixed(2)});`);
  }
  ev.push(`tl.set(["#tintA", "#tintB"], {opacity: 0}, ${(t - 0.01).toFixed(2)});`);
  ev.push(`tl.to("#${id}", {x: ${tx}, y: ${ty}, duration: 0.28, ease: "power3.out"}, ${(t - 0.28).toFixed(2)});`);
  ev.push(`tl.set("#tintA", {x: ${fx}, y: ${fy}, opacity: 1}, ${t.toFixed(2)});`);
  ev.push(`tl.set("#tintB", {x: ${tx}, y: ${ty}, opacity: 1}, ${t.toFixed(2)});`);
  if (m.captured) {
    let cs = m.to;
    if (m.flags.includes("e")) cs = m.to[0] + m.from[1];
    ev.push(`tl.to("#${at[cs]}", {autoAlpha: 0, duration: 0.08}, ${(t - 0.04).toFixed(2)});`);
    delete at[cs];
  }
  if (m.flags.includes("k") || m.flags.includes("q")) {
    const rank = m.from[1], [rf, rt] = m.flags.includes("k") ? ["h", "f"] : ["a", "d"];
    const [rx, ry] = sqXY(rt + rank), rid = at[rf + rank];
    ev.push(`tl.to("#${rid}", {x: ${rx}, y: ${ry}, duration: 0.28, ease: "power3.out"}, ${(t - 0.2).toFixed(2)});`);
    at[rt + rank] = rid; delete at[rf + rank];
  }
  if (m.promotion) ev.push(`tl.set("#${id} .g", {textContent: "${GL[m.promotion]}"}, ${t.toFixed(2)});`);
  delete at[m.from]; at[m.to] = id;
  sfx.push([t, m.mate ? "mate" : m.check ? "check" : m.flags.includes("k") || m.flags.includes("q") ? "castle" : m.captured ? "capture" : "move"]);
  rows.push(m.san);
  t += T.ply;
});
const tResult = t - T.ply + 0.45;
const tEnd = Math.max(tResult + 2.2, 12.0);       // keeps the video >= 15 s
const DUR = +(tEnd + 3.2).toFixed(2);
if (DUR > 25) throw new Error(`video would be ${DUR}s; use a shorter line (max 25 s)`);
sfx.push([tAns - 0.55, "good"]);

// ---------- sound: the app's sfx() ported to offline synthesis (same as new.mjs) ----------
function renderSfx(events, dur) {
  const SR = 44100, n = Math.ceil(dur * SR), buf = new Float32Array(n);
  const noise = rng("sfx" + vid);
  const add = (t0, arr) => { const o = Math.round(t0 * SR); for (let i = 0; i < arr.length && o + i < n; i++) buf[o + i] += arr[i]; };
  function bandpass(x, f, Q) {
    const w = (2 * Math.PI * f) / SR, al = Math.sin(w) / (2 * Q), a0 = 1 + al;
    const b0 = al / a0, b2 = -al / a0, a1 = (-2 * Math.cos(w)) / a0, a2 = (1 - al) / a0;
    const y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    for (let i = 0; i < x.length; i++) { const v = b0 * x[i] + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; }
    return y;
  }
  function knock(t0, f, vol, len) {
    const k = Math.floor(SR * len), x = new Float32Array(k);
    for (let i = 0; i < k; i++) x[i] = (noise() * 2 - 1) * Math.pow(1 - i / k, 6);
    add(t0, bandpass(x, f, 1.4).map((v) => v * vol));
    const m = Math.floor(SR * 0.1), o = new Float32Array(m); let ph = 0;
    for (let i = 0; i < m; i++) {
      const tt = i / SR, fr = (f / 6) * Math.pow(0.5, Math.min(tt, 0.08) / 0.08);
      ph += (2 * Math.PI * fr) / SR;
      o[i] = Math.sin(ph) * vol * 0.5 * Math.pow(0.002, Math.min(tt, 0.09) / 0.09);
    }
    add(t0, o);
  }
  function tone(t0, f1, f2, vol, len) {
    const m = Math.floor(SR * (len + 0.02)), o = new Float32Array(m); let ph = 0;
    for (let i = 0; i < m; i++) {
      const tt = i / SR, fr = f2 ? f1 * Math.pow(f2 / f1, Math.min(tt, len) / len) : f1;
      ph += (2 * Math.PI * fr) / SR;
      const env = tt < 0.01 ? 0.0001 * Math.pow(vol / 0.0001, tt / 0.01) : vol * Math.pow(0.0001 / vol, Math.min((tt - 0.01) / (len - 0.01), 1));
      o[i] = Math.sin(ph) * env;
    }
    add(t0, o);
  }
  const K = {
    move: (s) => knock(s, 1500, 1.1, 0.06),
    capture: (s) => { knock(s, 1100, 1.6, 0.08); knock(s + 0.035, 2200, 0.7, 0.04); },
    castle: (s) => { knock(s, 1500, 1.0, 0.06); knock(s + 0.11, 1300, 1.0, 0.06); },
    check: (s) => { knock(s, 1400, 1.2, 0.06); tone(s + 0.03, 880, 0, 0.12, 0.16); },
    mate: (s) => { knock(s, 1200, 1.4, 0.07); tone(s + 0.05, 523, 0, 0.14, 0.18); tone(s + 0.2, 659, 0, 0.14, 0.18); tone(s + 0.35, 784, 0, 0.16, 0.35); },
    good: (s) => { tone(s, 784, 0, 0.1, 0.12); tone(s + 0.09, 1175, 0, 0.1, 0.22); },
    tick: (s) => knock(s, 2600, 0.45, 0.03),
  };
  events.forEach(([s, k]) => K[k](s));
  let peak = 0; for (const v of buf) peak = Math.max(peak, Math.abs(v));
  const gain = peak > 0 ? 0.8 / peak : 1, pcm = Buffer.alloc(44 + n * 2);
  pcm.write("RIFF", 0); pcm.writeUInt32LE(36 + n * 2, 4); pcm.write("WAVEfmt ", 8);
  pcm.writeUInt32LE(16, 16); pcm.writeUInt16LE(1, 20); pcm.writeUInt16LE(1, 22); pcm.writeUInt32LE(SR, 24);
  pcm.writeUInt32LE(SR * 2, 28); pcm.writeUInt16LE(2, 32); pcm.writeUInt16LE(16, 34); pcm.write("data", 36); pcm.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) pcm.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(buf[i] * gain * 32767))), 44 + i * 2);
  return pcm;
}

// ---------- HTML ----------
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
let squares = "";
for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) squares += `<i class="${(r + f) % 2 ? "d" : "l"}" style="left:${f * SQ}px;top:${r * SQ}px"></i>`;
const pieceHTML = pieces.map(({ id, pc }) => `<span id="${id}" class="pc ${pc.color}" data-layout-ignore><span class="g">${GL[pc.type]}</span></span>`).join("\n          ");
const arrows = plies.map((m, i) => (m.mine ? arrowSVG(`arrow${i}`, m.from, m.to, "good") : "")).join("\n          ");
const tierArrows = tiers.map((tr, i) => (tr.move ? arrowSVG(`tarr${i}`, tr.move.from, tr.move.to, tr.move.san === first.san ? "good" : "tier") : "")).join("\n          ");
const rowHTML = tiers.map((tr, i) => {
  const left = MODE === "puzzle" ? `${tr.rating}` : `${tr.rating}: ${tr.move.san}`;
  return `<div id="row${i}" class="row" style="top:${i * RH}px"><span class="rl">${esc(left)}</span><span class="track"><span id="fill${i}" class="fill${i === tiers.length - 1 ? " top" : ""}"></span></span><span id="pct${i}" class="rp">${esc(tr.right)}</span></div>`;
}).join("\n          ");
const piecePos = pieces.map(({ id, s }) => { const [x, y] = sqXY(s); return `tl.set("#${id}", {x: ${x}, y: ${y}}, 0);`; }).join("\n      ");
const lockup = readFileSync(join(SHARED, "brand/lockup-on-light.svg"), "utf8").replace(/<\?xml[^>]*>/, "").replace("<svg ", '<svg id="lockupSvg" ');
const rowsLead = MODE === "puzzle" ? "Solve chance by puzzle rating (est.)" : "Most played move, by rating";

const html = `<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <!-- ChessSplits short: ${format} / ${vid} / ${esc(data.source)} / built ${today} by tools/tiers.mjs -->
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Rubik"; src: url("assets/fonts/rubik-latin-500-normal.woff2") format("woff2"); font-weight: 500; }
      @font-face { font-family: "Rubik"; src: url("assets/fonts/rubik-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
      @font-face { font-family: "NotoChess"; src: url("assets/fonts/noto-chess.woff2") format("woff2"); }
      :root { --ground: #eef1ee; --ink: #101418; --mute: #5d6670; --green: #177a4c; --arrow: ${GREEN}; --tier: #3b4a57; --lt: #f0ede4; --dk: #86a38f; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }
      #root { position: relative; width: 1080px; height: 1920px; font-family: "Rubik"; color: var(--ink); }
      #bg { position: absolute; inset: 0; background: var(--ground); }
      #hook { position: absolute; left: 120px; top: 296px; width: 768px; font-weight: 700; font-size: 62px; line-height: 1.06; letter-spacing: -0.02em; }
      #note { position: absolute; left: 120px; top: 436px; width: 768px; white-space: nowrap; font-weight: 500; font-size: 30px; color: var(--mute); }
      #board { position: absolute; left: ${BX}px; top: ${BY}px; width: ${B}px; height: ${B}px; }
      #boardIn { position: absolute; inset: 0; border-radius: 14px; overflow: hidden; box-shadow: 0 18px 40px rgba(16,40,28,.16); }
      #boardIn i { position: absolute; width: ${SQ}px; height: ${SQ}px; }
      #boardIn i.l { background: var(--lt); } #boardIn i.d { background: var(--dk); }
      .tint { position: absolute; left: 0; top: 0; width: ${SQ}px; height: ${SQ}px; background: rgba(255,230,90,.42); opacity: 0; }
      .pc { position: absolute; left: 0; top: 0; width: ${SQ}px; height: ${SQ}px; display: flex; align-items: center; justify-content: center; font-family: "NotoChess"; font-size: 59px; line-height: 1; }
      .pc.w { color: #fff; text-shadow: 0 0 2px #000, 0 0 2px #000, 0 1px 1px #000; }
      .pc.b { color: #141414; text-shadow: 0 0 1px #888; }
      .arrow { position: absolute; inset: 0; width: ${B}px; height: ${B}px; opacity: 0; overflow: visible; }
      .arrow path { stroke-width: 16; stroke-linecap: round; fill: none; opacity: .9; }
      .arrow.good path { stroke: var(--arrow); } .arrow.good polygon { fill: var(--arrow); opacity: .9; }
      .arrow.tier path { stroke: var(--tier); } .arrow.tier polygon { fill: var(--tier); opacity: .9; }
      #meta { position: absolute; left: ${BX}px; top: ${RY - 40}px; width: ${B}px; white-space: nowrap; font-weight: 500; font-size: 29px; color: var(--mute); }
      #rows { position: absolute; left: ${BX}px; top: ${RY}px; width: ${B}px; height: ${tiers.length * RH}px; }
      .row { position: absolute; left: 0; width: ${B}px; height: ${RH}px; display: flex; align-items: center; gap: 18px; opacity: 0; }
      .rl { width: ${MODE === "puzzle" ? 100 : 200}px; font-weight: 700; font-size: 34px; }
      .track { position: relative; flex: 1; height: 22px; border-radius: 11px; background: #dde3df; overflow: hidden; }
      .track span { position: absolute; inset: 0; background: var(--ink); transform-origin: 0 50%; transform: scaleX(0); }
      .track span.top { background: var(--green); }
      .rp { width: 96px; text-align: right; font-weight: 700; font-size: 34px; opacity: 0; }
      #t1, #t2 { position: absolute; left: ${BX}px; width: ${B}px; font-weight: 700; opacity: 0; }
      #t1 { top: ${BY + B + 18}px; font-size: ${Math.min(52, Math.floor(B / (0.6 * title1.length)))}px; white-space: nowrap; color: var(--green); }
      #t2 { top: ${BY + B + 86}px; font-size: 40px; }
      #end { position: absolute; inset: 0; background: #fff; opacity: 0; }
      #lockup { position: absolute; left: 160px; top: 560px; width: 760px; opacity: 0; }
      #lockup svg { width: 100%; height: auto; display: block; }
      #slogan { position: absolute; left: 290px; top: 830px; width: 500px; text-align: center; font-weight: 500; font-size: 42px; opacity: 0; }
      #cta { position: absolute; left: 300px; top: 950px; width: 480px; padding: 26px 0; text-align: center; border-radius: 22px; background: var(--ink); color: #fff; font-weight: 700; font-size: 42px; opacity: 0; }
      #fine { position: absolute; left: 300px; top: 1090px; width: 480px; text-align: center; font-weight: 500; font-size: 30px; color: var(--mute); opacity: 0; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${DUR}" data-width="1080" data-height="1920">
      <div id="scene" class="clip" data-start="0" data-duration="${DUR}" data-track-index="0" data-track-kind="graphics">
        <div id="bg"></div>
        <h1 id="hook">${hook.split("|").map(esc).join("<br>")}</h1>
        <div id="note">${esc(note)}</div>
        <div id="board">
          <div id="boardIn">
          ${squares}
          <div id="tintA" class="tint"></div><div id="tintB" class="tint"></div>
          ${pieceHTML}
          ${tierArrows}
          ${arrows}
          </div>
        </div>
        <div id="meta">${esc(rowsLead)}</div>
        <div id="rows">
          ${rowHTML}
        </div>
        <div id="t1">${esc(title1)}</div>
        <div id="t2">${esc(result)}</div>
        <div id="end" data-layout-allow-occlusion></div>
        <div id="lockup">${lockup}</div>
        <div id="slogan">Anyone can learn chess</div>
        <div id="cta">Free 7-day trial</div>
        <div id="fine">Link in bio. Cancel anytime.</div>
      </div>
      <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-track-index="1" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      ${piecePos}
      ${setup ? `tl.set(["#tintA"], {x: ${sx0}, y: ${sy0}, opacity: 1}, 0);\n      tl.set(["#tintB"], {x: ${sx1}, y: ${sy1}, opacity: 1}, 0);` : ""}
      // pattern interrupt: the board snaps in a little at 1.5 s
      tl.to("#boardIn", {scale: 1.035, duration: 0.12, ease: "power2.out"}, 1.5);
      tl.to("#boardIn", {scale: 1, duration: 0.25, ease: "power2.inOut"}, 1.62);
      // tiers, then the answer
      ${ev.join("\n      ")}
      tl.fromTo("#t1", {opacity: 0, y: 16}, {opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}, ${tAns.toFixed(2)});
      tl.fromTo("#t2", {opacity: 0, y: 16}, {opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}, ${tResult.toFixed(2)});
      // end card
      tl.to("#end", {opacity: 1, duration: 0.35, ease: "power2.inOut"}, ${tEnd.toFixed(2)});
      tl.set(["#hook", "#note", "#board", "#t1", "#t2"], {autoAlpha: 0}, ${(tEnd + 0.36).toFixed(2)});
      tl.fromTo("#lockup", {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: 0.5, ease: "power3.out"}, ${(tEnd + 0.25).toFixed(2)});
      tl.fromTo("#slogan", {opacity: 0}, {opacity: 1, duration: 0.4}, ${(tEnd + 0.6).toFixed(2)});
      tl.fromTo("#cta", {opacity: 0, scale: 0.94}, {opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)"}, ${(tEnd + 0.9).toFixed(2)});
      tl.fromTo("#fine", {opacity: 0}, {opacity: 1, duration: 0.4}, ${(tEnd + 1.1).toFixed(2)});
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
`;

// ---------- write ----------
mkdirSync(join(OUT, "assets/fonts"), { recursive: true });
for (const f of ["rubik-latin-500-normal.woff2", "rubik-latin-700-normal.woff2", "noto-chess.woff2"])
  copyFileSync(join(SHARED, "fonts", f), join(OUT, "assets/fonts", f));
writeFileSync(join(OUT, "index.html"), html);
writeFileSync(join(OUT, "assets/sfx.wav"), renderSfx(sfx, DUR));
const info = {
  format, id: vid, built: today, duration: DUR,
  puzzle: P ? P.id : null, url: P ? P.url : data.url, rating: P ? P.rating : null, theme,
  side: sideName, hook: hook.replace("|", " "), note, title1, result, line: rows,
  log_tag: P ? P.log_tag : null, data,
};
writeFileSync(join(OUT, "video.json"), JSON.stringify(info, null, 1));
console.log(JSON.stringify({ ok: true, out: OUT, duration: DUR, hook, tiers: tiers.map((x) => `${x.rating} ${x.right}${x.move ? " " + x.move.san : ""}`), line: rows.join(" "), result }));
