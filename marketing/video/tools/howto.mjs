// Build a ChessSplits "howto" short (one fundamental for search, shown step by step on the board).
//
//   node marketing/video/tools/howto.mjs <video-id> --topic <key> [--hook "Line one|Line two"] [--out dir]
//   node marketing/video/tools/howto.mjs list            # topic keys
//
// Topics live in tools/howto-topics.json. Every step is replayed with the app's own chess.js:
// an illegal move, a wrong check/mate claim, or an "illegal" move that chess.js accepts stops the build.
// Output: index.html, assets/ (fonts, sfx.wav from the app's synthesized sounds), video.json, script.txt
// (lines for Marcus to record; the video works silent with on-screen text).
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync, readFileSync, copyFileSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "../../..");
const SHARED = join(ROOT, "marketing/video/templates/_shared");
const { Chess } = require(join(ROOT, "src/vendor/chess.js"));
const TOPICS = JSON.parse(readFileSync(join(HERE, "howto-topics.json"), "utf8"));
delete TOPICS._about;

// ---------- args ----------
const argv = process.argv.slice(2);
if (argv[0] === "list") { console.log(Object.keys(TOPICS).join("\n")); process.exit(0); }
const vid = argv[0];
const opt = {};
for (let i = 1; i < argv.length; i += 2) opt[argv[i].replace(/^--/, "")] = argv[i + 1];
if (!vid || !opt.topic || !TOPICS[opt.topic]) {
  console.error("usage: howto.mjs <video-id> --topic <" + Object.keys(TOPICS).join("|") + "> [--hook text] [--out dir]");
  process.exit(2);
}
const TP = TOPICS[opt.topic];
const today = new Date().toISOString().slice(0, 10);
const OUT = resolve(opt.out || join(ROOT, "marketing/video/out", today, vid));
const hook = opt.hook || TP.hook;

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
const R = rng(vid + opt.topic);
const pick = (a) => a[Math.floor(R() * a.length)];

// ---------- layout (1080x1920, safe zone 288-1248 down, 120-888 across, <=780 below 840) ----------
const SQ = 66, B = SQ * 8;                 // 528 px board
const BX = pick([140, 150, 160]);          // right edge <= 688
const BY = pick([480, 488]);
const CAP_Y = BY + B + 50;                 // caption block, ends by 1248
const GREEN = pick(["#1f9d63", "#177a4c"]);
const HL = { y: "rgba(255,222,80,.55)", g: "rgba(31,157,99,.5)", r: "rgba(192,57,43,.5)" };
const flip = TP.orient === "b";
const sqXY = (s) => {
  let f = s.charCodeAt(0) - 97, r = 8 - Number(s[1]);
  if (flip) { f = 7 - f; r = 7 - r; }
  return [f * SQ, r * SQ];
};
const GL = { p: "♟︎", n: "♞", b: "♝", r: "♜", q: "♛", k: "♚" };

// ---------- timeline ----------
const T0 = 1.5;             // first caption (the 1.5 s pattern interrupt)
const MOVE = 0.95;          // seconds per animated move
const ev = [], sfx = [], layers = [], extras = [], line = [], captions = [];
let g = null, layer = null, t = T0, nl = 0, na = 0, nh = 0;

function newLayer(fen, pre, at) {
  g = new Chess();
  if (!g.load(fen)) throw new Error(`bad FEN ${fen}`);
  for (const m of pre || []) if (!g.move(m)) throw new Error(`pre move ${m} is illegal`);
  const L = { id: "L" + nl++, pieces: [], at: {} };
  g.board().forEach((row, r) => row.forEach((pc, f) => {
    if (!pc) return;
    const s = "abcdefgh"[f] + (8 - r), id = `${L.id}p${L.pieces.length}`;
    L.pieces.push({ id, s, pc }); L.at[s] = id;
  }));
  if (layer) {
    ev.push(`tl.to("#${layer.id}", {opacity: 0, duration: 0.25}, ${(at - 0.25).toFixed(2)});`);
    ev.push(`tl.fromTo("#${L.id}", {opacity: 0}, {opacity: 1, duration: 0.25}, ${(at - 0.05).toFixed(2)});`);
  }
  layers.push(L); layer = L;
}
function assertIllegal(list, where) {
  for (const m of list || []) {
    const r = g.move(m);
    if (r) throw new Error(`${where}: "${m}" is supposed to be illegal but chess.js plays it in ${g.fen()}`);
  }
}
function playMove(san, at) {
  const m = g.move(san);
  if (!m) throw new Error(`move ${san} is illegal in ${g.fen()}`);
  const L = layer, id = L.at[m.from];
  const [fx, fy] = sqXY(m.from), [tx, ty] = sqXY(m.to);
  ev.push(`tl.set(["#${L.id} .tA", "#${L.id} .tB"], {opacity: 0}, ${(at - 0.29).toFixed(2)});`);
  ev.push(`tl.to("#${id}", {x: ${tx}, y: ${ty}, duration: 0.28, ease: "power3.out"}, ${(at - 0.28).toFixed(2)});`);
  ev.push(`tl.set("#${L.id} .tA", {x: ${fx}, y: ${fy}, opacity: 1}, ${at.toFixed(2)});`);
  ev.push(`tl.set("#${L.id} .tB", {x: ${tx}, y: ${ty}, opacity: 1}, ${at.toFixed(2)});`);
  if (m.captured) {
    const cs = m.flags.includes("e") ? m.to[0] + m.from[1] : m.to;
    ev.push(`tl.to("#${L.at[cs]}", {autoAlpha: 0, duration: 0.1}, ${(at - 0.04).toFixed(2)});`);
    delete L.at[cs];
  }
  const castle = m.flags.includes("k") || m.flags.includes("q");
  if (castle) {
    const rank = m.from[1], [rf, rt] = m.flags.includes("k") ? ["h", "f"] : ["a", "d"];
    const [rx, ry] = sqXY(rt + rank), rid = L.at[rf + rank];
    ev.push(`tl.to("#${rid}", {x: ${rx}, y: ${ry}, duration: 0.3, ease: "power3.out"}, ${(at - 0.12).toFixed(2)});`);
    L.at[rt + rank] = rid; delete L.at[rf + rank];
  }
  if (m.promotion) ev.push(`tl.set("#${id} .g", {textContent: "${GL[m.promotion]}"}, ${at.toFixed(2)});`);
  delete L.at[m.from]; L.at[m.to] = id;
  const kind = g.in_checkmate() ? "mate" : g.in_check() ? "check" : castle ? "castle" : m.captured ? "capture" : "move";
  sfx.push([at, kind]);
  line.push(m.san);
  return m;
}
function arrowSVG(id, from, to, color) {
  const [fx, fy] = sqXY(from), [tx, ty] = sqXY(to);
  const x1 = fx + SQ / 2, y1 = fy + SQ / 2, x2 = tx + SQ / 2, y2 = ty + SQ / 2;
  const L = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L, uy = (y2 - y1) / L, e = 22;
  const ex = x2 - ux * e, ey = y2 - uy * e, c = color === "r" ? "var(--red)" : "var(--arrow)";
  return `<svg id="${id}" class="arrow" viewBox="0 0 ${B} ${B}"><path d="M${x1} ${y1} L${ex.toFixed(1)} ${ey.toFixed(1)}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" style="stroke:${c}"/><polygon style="fill:${c}" points="${x2},${y2} ${(ex - uy * 19).toFixed(1)},${(ey + ux * 19).toFixed(1)} ${(ex + uy * 19).toFixed(1)},${(ey - ux * 19).toFixed(1)}"/></svg>`;
}
const words = (s) => s.split(/\s+/).length;

TP.steps.forEach((st, i) => {
  const s = t;
  if (st.fen) newLayer(st.fen, st.pre, s);
  else if (!g) throw new Error("the first step needs a fen");
  assertIllegal(st.illegal, `step ${i + 1}`);
  // caption
  const cid = "cap" + i;
  captions.push(st.caption);
  extras.push(`<div id="${cid}" class="cap">${esc(st.caption)}</div>`);
  ev.push(`tl.fromTo("#${cid}", {opacity: 0, y: 14}, {opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}, ${s.toFixed(2)});`);
  const read = words(st.caption) / 3.0 + 0.8;
  // highlights and arrows
  const marks = [];
  for (const h of st.highlight || []) {
    const [sq, c] = Array.isArray(h) ? h : [h, "y"];
    const [x, y] = sqXY(sq), hid = "h" + nh++;
    extras.push(`<i id="${hid}" class="hl" style="left:${x}px;top:${y}px;background:${HL[c]}"></i>`);
    marks.push(hid);
    ev.push(`tl.fromTo("#${hid}", {opacity: 0, scale: 0.6}, {opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)"}, ${(s + 0.25).toFixed(2)});`);
  }
  for (const [from, to, c] of st.arrows || []) {
    const aid = "a" + na++;
    extras.push(arrowSVG(aid, from, to, c));
    marks.push(aid);
    ev.push(`tl.set("#${aid}", {opacity: 1}, ${(s + 0.35).toFixed(2)});`);
    ev.push(`tl.fromTo("#${aid} path", {strokeDashoffset: 1}, {strokeDashoffset: 0, duration: 0.35, ease: "power2.out"}, ${(s + 0.35).toFixed(2)});`);
  }
  // moves
  let mt = s + Math.max(1.3, read * 0.55);
  for (const san of st.moves || []) { playMove(san, mt); mt += MOVE; }
  if (st.expect === "mate" && !g.in_checkmate()) throw new Error(`step ${i + 1}: expected checkmate`);
  if (st.expect === "check" && !g.in_check()) throw new Error(`step ${i + 1}: expected check`);
  assertIllegal(st.illegal_after, `step ${i + 1} (after moves)`);
  const end = Math.max(s + read, mt + 0.6) + (st.hold || 0);
  // leave
  ev.push(`tl.to("#${cid}", {opacity: 0, duration: 0.2}, ${(end - 0.2).toFixed(2)});`);
  if (marks.length) ev.push(`tl.to([${marks.map((m) => `"#${m}"`).join(", ")}], {opacity: 0, duration: 0.2}, ${(end - 0.2).toFixed(2)});`);
  ev.push(`tl.fromTo("#sb${i}", {scaleX: 0}, {scaleX: 1, duration: ${(end - s).toFixed(2)}, ease: "none"}, ${s.toFixed(2)});`);
  t = end + 0.15;
});
const tEnd = t + 0.2;
const DUR = +(tEnd + 3.4).toFixed(2);
sfx.push([0.05, "tick"], [tEnd + 0.9, "good"]);
if (DUR < 25 || DUR > 65) console.error(`warning: ${opt.topic} runs ${DUR}s (target 30-60)`);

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
function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
let squares = "";
for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) {
  const file = "abcdefgh"[flip ? 7 - f : f], rank = flip ? r + 1 : 8 - r, light = (r + f) % 2 === 0;
  let lab = "";
  if (f === 0) lab += `<b class="rk">${rank}</b>`;
  if (r === 7) lab += `<b class="fl">${file}</b>`;
  squares += `<i class="${light ? "l" : "d"}" style="left:${f * SQ}px;top:${r * SQ}px">${lab}</i>`;
}
const layerHTML = layers.map((L, k) => `<div id="${L.id}" class="layer"${k ? ' style="opacity:0"' : ""}><div class="tint tA"></div><div class="tint tB"></div>
            ${L.pieces.map(({ id, pc }) => `<span id="${id}" class="pc ${pc.color}" data-layout-ignore><span class="g">${GL[pc.type]}</span></span>`).join("\n            ")}
          </div>`).join("\n          ");
const piecePos = layers.flatMap((L) => L.pieces.map(({ id, s }) => { const [x, y] = sqXY(s); return `tl.set("#${id}", {x: ${x}, y: ${y}}, 0);`; })).join("\n      ");
const hlHTML = extras.filter((x) => x.startsWith("<i ")).join("\n          ");
const arrowHTML = extras.filter((x) => x.startsWith("<svg")).join("\n          ");
const capHTML = extras.filter((x) => x.startsWith('<div id="cap')).join("\n        ");
const lockup = readFileSync(join(SHARED, "brand/lockup-on-light.svg"), "utf8").replace(/<\?xml[^>]*>/, "").replace("<svg ", '<svg id="lockupSvg" ');

const html = `<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <!-- ChessSplits short: howto / ${vid} / topic ${opt.topic} / built ${today} by tools/howto.mjs -->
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
      #kicker { position: absolute; left: 120px; top: 296px; font-weight: 700; font-size: 28px; letter-spacing: .08em; text-transform: uppercase; color: var(--green); }
      #hook { position: absolute; left: 120px; top: 336px; width: 768px; font-weight: 700; font-size: 54px; line-height: 1.06; letter-spacing: -0.02em; }
      #board { position: absolute; left: ${BX}px; top: ${BY}px; width: ${B}px; height: ${B}px; }
      #boardIn { position: absolute; inset: 0; border-radius: 12px; overflow: hidden; box-shadow: 0 16px 36px rgba(16,40,28,.16); }
      #boardIn > i { position: absolute; width: ${SQ}px; height: ${SQ}px; }
      #boardIn > i.l { background: var(--lt); } #boardIn > i.d { background: var(--dk); }
      #boardIn > i b { position: absolute; font-weight: 700; font-size: 17px; line-height: 1; color: #1d2a22; }
      #boardIn > i b.rk { left: 4px; top: 4px; } #boardIn > i b.fl { right: 5px; bottom: 4px; }
      .hl { position: absolute; width: ${SQ}px; height: ${SQ}px; opacity: 0; }
      .layer { position: absolute; inset: 0; }
      .tint { position: absolute; left: 0; top: 0; width: ${SQ}px; height: ${SQ}px; background: rgba(255,230,90,.38); opacity: 0; }
      .pc { position: absolute; left: 0; top: 0; width: ${SQ}px; height: ${SQ}px; display: flex; align-items: center; justify-content: center; font-family: "NotoChess"; font-size: 54px; line-height: 1; }
      .pc.w { color: #fff; text-shadow: 0 0 2px #000, 0 0 2px #000, 0 1px 1px #000; }
      .pc.b { color: #141414; text-shadow: 0 0 1px #888; }
      .arrow { position: absolute; inset: 0; width: ${B}px; height: ${B}px; opacity: 0; overflow: visible; }
      .arrow path { stroke-width: 15; stroke-linecap: round; fill: none; opacity: .9; }
      .arrow polygon { opacity: .9; }
      .cap { position: absolute; left: ${BX}px; top: ${CAP_Y}px; width: ${780 - BX}px; font-weight: 500; font-size: 38px; line-height: 1.2; opacity: 0; }
      #steps { position: absolute; left: ${BX}px; top: ${BY + B + 20}px; width: ${B}px; display: flex; gap: 8px; }
      #steps i { position: relative; flex: 1; height: 8px; border-radius: 4px; background: #d6ddd8; overflow: hidden; }
      #steps i b { position: absolute; inset: 0; background: var(--ink); transform-origin: 0 50%; transform: scaleX(0); }
      #end { position: absolute; inset: 0; background: #fff; opacity: 0; }
      #endline { position: absolute; left: 160px; top: 460px; width: 760px; text-align: center; font-weight: 700; font-size: 48px; color: var(--green); opacity: 0; }
      #lockup { position: absolute; left: 160px; top: 580px; width: 760px; opacity: 0; }
      #lockup svg { width: 100%; height: auto; display: block; }
      #slogan { position: absolute; left: 290px; top: 850px; width: 500px; text-align: center; font-weight: 500; font-size: 42px; opacity: 0; }
      #cta { position: absolute; left: 300px; top: 960px; width: 480px; padding: 26px 0; text-align: center; border-radius: 22px; background: var(--ink); color: #fff; font-weight: 700; font-size: 42px; opacity: 0; }
      #fine { position: absolute; left: 300px; top: 1100px; width: 480px; text-align: center; font-weight: 500; font-size: 30px; color: var(--mute); opacity: 0; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${DUR}" data-width="1080" data-height="1920">
      <div id="scene" class="clip" data-start="0" data-duration="${DUR}" data-track-index="0" data-track-kind="graphics">
        <div id="bg"></div>
        <div id="kicker">Chess basics</div>
        <h1 id="hook">${hook.split("|").map(esc).join("<br>")}</h1>
        <div id="board">
          <div id="boardIn">
          ${squares}
          ${hlHTML}
          ${layerHTML}
          ${arrowHTML}
          </div>
        </div>
        <div id="steps">${TP.steps.map((_, i) => `<i><b id="sb${i}"></b></i>`).join("")}</div>
        ${capHTML}
        <div id="end" data-layout-allow-occlusion></div>
        <div id="endline">${esc(TP.end)}</div>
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
      // pattern interrupt: the board snaps in a little as the first step starts
      tl.to("#boardIn", {scale: 1.035, duration: 0.12, ease: "power2.out"}, ${T0.toFixed(2)});
      tl.to("#boardIn", {scale: 1, duration: 0.25, ease: "power2.inOut"}, ${(T0 + 0.12).toFixed(2)});
      ${ev.join("\n      ")}
      // end card
      tl.to("#end", {opacity: 1, duration: 0.35, ease: "power2.inOut"}, ${tEnd.toFixed(2)});
      tl.set(["#hook", "#kicker", "#board", "#steps"], {autoAlpha: 0}, ${(tEnd + 0.36).toFixed(2)});
      tl.fromTo("#endline", {opacity: 0, y: 20}, {opacity: 1, y: 0, duration: 0.4, ease: "power3.out"}, ${(tEnd + 0.2).toFixed(2)});
      tl.fromTo("#lockup", {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: 0.5, ease: "power3.out"}, ${(tEnd + 0.4).toFixed(2)});
      tl.fromTo("#slogan", {opacity: 0}, {opacity: 1, duration: 0.4}, ${(tEnd + 0.75).toFixed(2)});
      tl.fromTo("#cta", {opacity: 0, scale: 0.94}, {opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)"}, ${(tEnd + 1.0).toFixed(2)});
      tl.fromTo("#fine", {opacity: 0}, {opacity: 1, duration: 0.4}, ${(tEnd + 1.2).toFixed(2)});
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
writeFileSync(join(OUT, "script.txt"),
  `ChessSplits howto: ${opt.topic} (${vid}). Optional voiceover for Marcus to record; the video works silent.\n` +
  `Say it at an easy pace, about ${Math.round(DUR - 4)} seconds. File name: ${vid}.m4a\n\n` + TP.script.join("\n") + "\n");
const info = {
  format: "howto", id: vid, built: today, duration: DUR, topic: opt.topic, keyword: TP.keyword,
  hook: hook.replace("|", " "), captions, end: TP.end, line, hashtags: TP.hashtags, voiced: "optional (script.txt)",
  log_tag: `howto:${opt.topic}`,
};
writeFileSync(join(OUT, "video.json"), JSON.stringify(info, null, 1));
console.log(JSON.stringify({ ok: true, out: OUT, duration: DUR, hook, line: line.join(" ") }));
