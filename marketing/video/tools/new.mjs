// Build one ChessSplits short as a HyperFrames project from a real Lichess puzzle.
//
//   node marketing/video/tools/new.mjs find-move <video-id> --puzzle <file.json|json> [--hook "..."] [--out dir]
//   node marketing/video/tools/new.mjs find-move sample --puzzle p.json --out marketing/video/templates/find-move
//
// The puzzle is one object from pick.py. Every move is replayed with the app's own chess.js,
// so an illegal or mismatched line stops the build. Output: index.html, assets/ (fonts, logo,
// sfx.wav made from the app's synthesized sounds) and video.json (what the post sheet needs).
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync, readFileSync, copyFileSync, existsSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "../../..");
const SHARED = join(ROOT, "marketing/video/templates/_shared");
const { Chess } = require(join(ROOT, "src/vendor/chess.js"));

// ---------- args ----------
const argv = process.argv.slice(2);
const format = argv[0], vid = argv[1];
const opt = {};
for (let i = 2; i < argv.length; i += 2) opt[argv[i].replace(/^--/, "")] = argv[i + 1];
if (format !== "find-move" || !vid || !opt.puzzle) {
  console.error("usage: new.mjs find-move <video-id> --puzzle <file|json> [--hook text] [--out dir]");
  process.exit(2);
}
let P = existsSync(opt.puzzle) ? JSON.parse(readFileSync(opt.puzzle, "utf8")) : JSON.parse(opt.puzzle);
if (Array.isArray(P)) P = P[0];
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
const R = rng(vid + P.id);
const pick = (a) => a[Math.floor(R() * a.length)];

// ---------- replay the line with chess.js ----------
const g = new Chess(P.fen);
const uci = (m) => ({ from: m.slice(0, 2), to: m.slice(2, 4), promotion: m[4] });
const setup = g.move(uci(P.setup));
if (!setup) throw new Error(`setup move ${P.setup} is illegal in ${P.fen}`);
const startFen = g.fen();
const side = g.turn(); // the viewer's side
const plies = P.line.map((m, i) => {
  const mv = g.move(uci(m));
  if (!mv) throw new Error(`move ${i + 1} (${m}) is illegal`);
  return { ...mv, mine: i % 2 === 0, check: g.in_check(), mate: g.in_checkmate() };
});

// ---------- words ----------
const LABEL = {
  fork: "fork", mateIn1: "mate in 1", mateIn2: "mate in 2", mateIn3: "mate in 3", pin: "pin",
  skewer: "skewer", discoveredAttack: "discovered attack", hangingPiece: "free piece",
  backRankMate: "back-rank mate", doubleCheck: "double check", trappedPiece: "trapped piece",
  deflection: "deflection", attraction: "attraction", sacrifice: "sacrifice", promotion: "promotion",
  smotheredMate: "smothered mate", capturingDefender: "capture of the defender", xRayAttack: "x-ray",
};
const ORDER = Object.keys(LABEL);
const theme = ORDER.find((t) => P.themes.includes(t)) || "fork";
const label = LABEL[theme];
const PNAME = { p: "pawn", n: "knight", b: "bishop", r: "rook", q: "queen", k: "king" };
const first = plies[0];
const sideName = side === "w" ? "White" : "Black";
const hook = opt.hook || `Rated ${P.rating}.|Find the ${label}.`; // | = line break
const title1 = theme === "fork" ? `${PNAME[first.piece][0].toUpperCase() + PNAME[first.piece].slice(1)} fork` :
  label[0].toUpperCase() + label.slice(1);
const lastMine = [...plies].reverse().find((p) => p.mine);
const won = plies.filter((p) => p.mine && p.captured).map((p) => p.captured);
const best = ["q", "r", "b", "n", "p"].find((t) => won.includes(t));
const result = plies.at(-1).mate ? "Checkmate." : best ? `Wins the ${PNAME[best]}.` : "The idea wins.";

// ---------- layout (1080x1920, inside the TikTok/Reels/Shorts safe zone) ----------
const SQ = 78, B = SQ * 8;                     // board 624 px
const BX = 140;                                 // right edge 764 < 780 (narrow band below 840)
const BY = pick([450, 460, 470]);               // vertical variety
const GREEN = pick(["#1f9d63", "#177a4c"]);
const flip = side === "b";
const sqXY = (s) => {
  let f = s.charCodeAt(0) - 97, r = 8 - Number(s[1]);
  if (flip) { f = 7 - f; r = 7 - r; }
  return [f * SQ, r * SQ];
};

// pieces as positioned glyphs; ids follow the piece through the line
const GL = { p: "♟︎", n: "♞", b: "♝", r: "♜", q: "♛", k: "♚" };
const pieces = [];
const at = {};
const b0 = new Chess(startFen).board();
b0.forEach((row, r) => row.forEach((pc, f) => {
  if (!pc) return;
  const s = "abcdefgh"[f] + (8 - r), id = "pc" + pieces.length;
  pieces.push({ id, s, pc });
  at[s] = id;
}));

// ---------- timeline ----------
const T = { count: 3.0, firstMove: 3.6, ply: 1.25 };
const ev = [];   // GSAP lines
const sfx = [];  // [time, kind]
const rows = [];
let t = T.firstMove;
const [sx0, sy0] = sqXY(setup.from), [sx1, sy1] = sqXY(setup.to);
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
  if (m.promotion) {
    ev.push(`tl.set("#${id} .g", {textContent: "${GL[m.promotion]}"}, ${t.toFixed(2)});`);
  }
  delete at[m.from]; at[m.to] = id;
  sfx.push([t, m.mate ? "mate" : m.check ? "check" : m.flags.includes("k") || m.flags.includes("q") ? "castle" : m.captured ? "capture" : "move"]);
  rows.push(m.san);
  t += T.ply;
});
const tResult = t - T.ply + 0.45;
const tEnd = tResult + 2.2;
const DUR = +(tEnd + 3.2).toFixed(2);
sfx.push([T.firstMove - 0.55, "good"]);
[0.05, 1.05, 2.05].forEach((x) => sfx.push([x, "tick"]));

// ---------- sound: the app's sfx() ported to offline synthesis ----------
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
const pieceHTML = pieces.map(({ id, s, pc }) => {
  const [x, y] = sqXY(s);
  return `<span id="${id}" class="pc ${pc.color}" data-layout-ignore><span class="g">${GL[pc.type]}</span></span>`;
}).join("\n          ");
const arrows = plies.map((m, i) => {
  if (!m.mine) return "";
  const [fx, fy] = sqXY(m.from), [tx, ty] = sqXY(m.to);
  const x1 = fx + SQ / 2, y1 = fy + SQ / 2, x2 = tx + SQ / 2, y2 = ty + SQ / 2;
  const L = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L, uy = (y2 - y1) / L, e = 26;
  const ex = x2 - ux * e, ey = y2 - uy * e;
  return `<svg id="arrow${i}" class="arrow" viewBox="0 0 ${B} ${B}"><path d="M${x1} ${y1} L${ex.toFixed(1)} ${ey.toFixed(1)}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/><polygon points="${x2},${y2} ${(ex - uy * 22).toFixed(1)},${(ey + ux * 22).toFixed(1)} ${(ex + uy * 22).toFixed(1)},${(ey - ux * 22).toFixed(1)}"/></svg>`;
}).join("\n          ");
const piecePos = pieces.map(({ id, s }) => { const [x, y] = sqXY(s); return `tl.set("#${id}", {x: ${x}, y: ${y}}, 0);`; }).join("\n      ");
const lockup = readFileSync(join(SHARED, "brand/lockup-on-light.svg"), "utf8").replace(/<\?xml[^>]*>/, "").replace("<svg ", '<svg id="lockupSvg" ');

const html = `<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <!-- ChessSplits short: ${format} / ${vid} / Lichess puzzle ${P.id} (CC0) / built ${today} by tools/new.mjs -->
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Rubik"; src: url("assets/fonts/rubik-latin-500-normal.woff2") format("woff2"); font-weight: 500; }
      @font-face { font-family: "Rubik"; src: url("assets/fonts/rubik-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
      @font-face { font-family: "NotoChess"; src: url("assets/fonts/noto-chess.woff2") format("woff2"); }
      :root { --ground: #eef1ee; --ink: #101418; --mute: #5d6670; --green: #177a4c; --arrow: ${GREEN}; --red: #c0392b; --lt: #f0ede4; --dk: #86a38f; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }
      #root { position: relative; width: 1080px; height: 1920px; font-family: "Rubik"; color: var(--ink); }
      #bg { position: absolute; inset: 0; background: var(--ground); }
      #hook { position: absolute; left: 120px; top: 296px; width: 768px; font-weight: 700; font-size: 66px; line-height: 1.08; letter-spacing: -0.02em; }
      #board { position: absolute; left: ${BX}px; top: ${BY}px; width: ${B}px; height: ${B}px; }
      #boardIn { position: absolute; inset: 0; border-radius: 14px; overflow: hidden; box-shadow: 0 18px 40px rgba(16,40,28,.16); }
      #boardIn i { position: absolute; width: ${SQ}px; height: ${SQ}px; }
      #boardIn i.l { background: var(--lt); } #boardIn i.d { background: var(--dk); }
      .tint { position: absolute; left: 0; top: 0; width: ${SQ}px; height: ${SQ}px; background: rgba(255,230,90,.42); opacity: 0; }
      .pc { position: absolute; left: 0; top: 0; width: ${SQ}px; height: ${SQ}px; display: flex; align-items: center; justify-content: center; font-family: "NotoChess"; font-size: 64px; line-height: 1; }
      .pc.w { color: #fff; text-shadow: 0 0 2px #000, 0 0 2px #000, 0 1px 1px #000; }
      .pc.b { color: #141414; text-shadow: 0 0 1px #888; }
      .arrow { position: absolute; inset: 0; width: ${B}px; height: ${B}px; opacity: 0; overflow: visible; }
      .arrow path { stroke: var(--arrow); stroke-width: 18; stroke-linecap: round; fill: none; opacity: .9; }
      .arrow polygon { fill: var(--arrow); opacity: .9; }
      #meta { position: absolute; left: ${BX}px; top: ${BY + B + 26}px; width: ${B}px; display: flex; justify-content: space-between; font-weight: 500; font-size: 34px; color: var(--mute); }
      #bar { position: absolute; left: ${BX}px; top: ${BY + B + 78}px; width: ${B}px; height: 12px; border-radius: 6px; background: #dde3df; overflow: hidden; }
      #barFill { position: absolute; inset: 0; background: var(--ink); transform-origin: 0 50%; }
      .count { visibility: hidden; position: absolute; left: ${BX + B - 90}px; top: ${BY + B + 8}px; width: 90px; text-align: right; font-weight: 700; font-size: 56px; opacity: 0; }
      #t1, #t2 { position: absolute; left: ${BX}px; width: ${B}px; font-weight: 700; opacity: 0; }
      #t1 { top: ${BY + B + 18}px; font-size: 56px; color: var(--green); }
      #t2 { top: ${BY + B + 86}px; font-size: 42px; }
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
        <div id="board">
          <div id="boardIn">
          ${squares}
          <div id="tintA" class="tint"></div><div id="tintB" class="tint"></div>
          ${pieceHTML}
          ${arrows}
          </div>
        </div>
        <div id="meta"><span id="toMove">${sideName} to move</span></div>
        <div id="bar"><div id="barFill"></div></div>
        <div id="c3" class="count">3</div><div id="c2" class="count">2</div><div id="c1" class="count">1</div>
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
      tl.set(["#tintA"], {x: ${sx0}, y: ${sy0}, opacity: 1}, 0);
      tl.set(["#tintB"], {x: ${sx1}, y: ${sy1}, opacity: 1}, 0);
      // countdown
      tl.fromTo("#barFill", {scaleX: 1}, {scaleX: 0, duration: ${T.count}, ease: "none"}, 0);
      ["#c3", "#c2", "#c1"].forEach((id, i) => { tl.set(id, {autoAlpha: 1}, i); tl.set(id, {autoAlpha: 0}, i + 0.98); });
      // pattern interrupt: the board snaps in a little at 1.5 s
      tl.to("#boardIn", {scale: 1.035, duration: 0.12, ease: "power2.out"}, 1.5);
      tl.to("#boardIn", {scale: 1, duration: 0.25, ease: "power2.inOut"}, 1.62);
      tl.to(["#bar", "#meta"], {autoAlpha: 0, duration: 0.2}, ${T.count});
      // answer
      ${ev.join("\n      ")}
      tl.fromTo("#t1", {opacity: 0, y: 16}, {opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}, ${T.firstMove.toFixed(2)});
      tl.fromTo("#t2", {opacity: 0, y: 16}, {opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}, ${tResult.toFixed(2)});
      // end card
      tl.to("#end", {opacity: 1, duration: 0.35, ease: "power2.inOut"}, ${tEnd.toFixed(2)});
      tl.set(["#hook", "#board", "#t1", "#t2"], {autoAlpha: 0}, ${(tEnd + 0.36).toFixed(2)});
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
  format, id: vid, built: today, duration: DUR, puzzle: P.id, url: P.url, rating: P.rating, theme,
  side: sideName, hook: hook.replace("|", " "), title1, result, line: rows, log_tag: P.log_tag,
};
writeFileSync(join(OUT, "video.json"), JSON.stringify(info, null, 1));
console.log(JSON.stringify({ ok: true, out: OUT, duration: DUR, hook, line: rows.join(" "), result }));
