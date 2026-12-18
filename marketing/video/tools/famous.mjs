// Build a "famous" short (a famous-game moment, public-domain games before 1930) as a HyperFrames project.
//
//   node marketing/video/tools/famous.mjs --list
//   node marketing/video/tools/famous.mjs <video-id> --game <key> [--hook "a|b"] [--out dir]
//
// Game data lives in famous-games.json (players, event, year, full SAN moves, the key moment and
// captions). The whole game is replayed with the app's chess.js: an illegal move stops the build, and
// the last move must match the game's known ending ("ends", e.g. "17.Rd8#", mate checked too).
// The opening plays fast, then the key moment goes move by move with arrows and short captions,
// then the lesson and the end card. Writes index.html, assets/, video.json and script.txt (for Marcus
// to record; the on-screen text carries the story when silent).
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync, readFileSync, copyFileSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "../../..");
const SHARED = join(ROOT, "marketing/video/templates/_shared");
const { Chess } = require(join(ROOT, "src/vendor/chess.js"));
const GAMES = JSON.parse(readFileSync(join(HERE, "famous-games.json"), "utf8"));
const FORMAT = "famous";
const DATE = "2026-12-18"; // fixed so builds are reproducible; pass --out for other days

const argv = process.argv.slice(2);
if (argv.includes("--list")) {
  for (const [k, g] of Object.entries(GAMES)) if (k[0] !== "_") console.log(`${k.padEnd(11)} ${g.name}: ${g.white} vs ${g.black}, ${g.site} ${g.year} (${g.ends})`);
  process.exit(0);
}
const vid = argv[0];
const opt = {};
for (let i = 1; i < argv.length; i += 2) opt[argv[i].replace(/^--/, "")] = argv[i + 1];
if (!vid || vid.startsWith("--") || !opt.game || !GAMES[opt.game] || opt.game[0] === "_") {
  console.error("usage: famous.mjs <video-id> --game <key> [--hook \"a|b\"] [--out dir]   (keys: --list)");
  process.exit(2);
}
const KEY = opt.game, G = GAMES[KEY];
if (!(G.year < 1930)) throw new Error(`${KEY}: only games played before 1930 (public domain)`);
const OUT = resolve(opt.out || join(ROOT, "marketing/video/out", DATE, vid));

// ---------- replay with chess.js and check the known ending ----------
const chk = new Chess();
const all = G.moves.trim().split(/\s+/).map((s, i) => {
  const mv = chk.move(s);
  if (!mv) throw new Error(`${KEY}: move ${Math.floor(i / 2) + 1}${i % 2 ? "..." : "."} ${s} is illegal`);
  return { ...mv, check: chk.in_check(), mate: chk.in_checkmate() };
});
const mvNo = (i) => `${Math.floor(i / 2) + 1}.${i % 2 ? ".." : ""} `;
const keyOf = (i) => `${Math.floor(i / 2) + 1}${i % 2 ? "..." : ""}`;
const endsGot = `${Math.floor((all.length - 1) / 2) + 1}.${all.length % 2 ? "" : ".."}${all.at(-1).san}`;
if (G.ends && G.ends !== endsGot) throw new Error(`${KEY}: game ends ${endsGot}, expected ${G.ends}`);
if (G.ends && G.ends.endsWith("#") && !chk.in_checkmate()) throw new Error(`${KEY}: final position is not checkmate`);
const flip = G.hero === "b";
const FROM = (G.moment.from - 1) * 2 + (G.moment.fromBlack ? 1 : 0);
if (!(FROM > 0 && FROM < all.length)) throw new Error(`${KEY}: moment.from is outside the game`);
const hook = opt.hook || G.hook || `Famous chess game.|${G.name}.`;

// ================= scene engine (same look as new.mjs) =================
function rng(seed) {
  let h = 2166136261;
  for (const c of String(seed)) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => { h += 0x6d2b79f5; let t = h; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const R = rng(vid + KEY);
const pick = (a) => a[Math.floor(R() * a.length)];
const SQ = 72, B = SQ * 8, BX = 140, BY = pick([424, 432, 440]);
const COL = { g: pick(["#1f9d63", "#177a4c"]), r: "#c0392b", k: "#101418", y: "#d4a017" };
const sqXY = (s) => { let f = s.charCodeAt(0) - 97, r = 8 - Number(s[1]); if (flip) { f = 7 - f; r = 7 - r; } return [f * SQ, r * SQ]; };
const GL = { p: "♟︎", n: "♞", b: "♝", r: "♜", q: "♛", k: "♚" };
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
const js = (s) => JSON.stringify(String(s));
const f2 = (x) => x.toFixed(2);

const ev = [], sfx = [], say = [], arrowsHTML = [], marksHTML = [];
const pieces = [], at = {};
new Chess().board().forEach((row, r) => row.forEach((pc, f) => {
  if (!pc) return;
  const s = "abcdefgh"[f] + (8 - r), id = "pc" + pieces.length;
  pieces.push({ id, s, pc }); at[s] = id;
}));
function playMove(t, m, slide = 0.28) {
  const [fx, fy] = sqXY(m.from), [tx, ty] = sqXY(m.to), id = at[m.from];
  ev.push(`tl.set(["#tintA", "#tintB"], {opacity: 0}, ${f2(t - 0.01)});`);
  ev.push(`tl.to("#${id}", {x: ${tx}, y: ${ty}, duration: ${slide}, ease: "power3.out"}, ${f2(t - slide)});`);
  ev.push(`tl.set("#tintA", {x: ${fx}, y: ${fy}, opacity: 1}, ${f2(t)});`);
  ev.push(`tl.set("#tintB", {x: ${tx}, y: ${ty}, opacity: 1}, ${f2(t)});`);
  if (m.captured) {
    const cs = m.flags.includes("e") ? m.to[0] + m.from[1] : m.to;
    ev.push(`tl.to("#${at[cs]}", {autoAlpha: 0, duration: 0.08}, ${f2(t - 0.04)});`);
    delete at[cs];
  }
  const castle = m.flags.includes("k") || m.flags.includes("q");
  if (castle) {
    const rank = m.from[1], [rf, rt] = m.flags.includes("k") ? ["h", "f"] : ["a", "d"];
    const [rx, ry] = sqXY(rt + rank), rid = at[rf + rank];
    ev.push(`tl.to("#${rid}", {x: ${rx}, y: ${ry}, duration: ${slide}, ease: "power3.out"}, ${f2(t - slide * 0.7)});`);
    at[rt + rank] = rid; delete at[rf + rank];
  }
  if (m.promotion) ev.push(`tl.set("#${id} .g", {textContent: "${GL[m.promotion]}"}, ${f2(t)});`);
  delete at[m.from]; at[m.to] = id;
  sfx.push([t, m.mate ? "mate" : m.check ? "check" : castle ? "castle" : m.captured ? "capture" : "move"]);
}
let nA = 0;
function arrow(t0, t1, from, to, c = "g") {
  const id = "ar" + nA++;
  const [fx, fy] = sqXY(from), [tx, ty] = sqXY(to);
  const x1 = fx + SQ / 2, y1 = fy + SQ / 2, x2 = tx + SQ / 2, y2 = ty + SQ / 2;
  const L = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L, uy = (y2 - y1) / L, e = 26;
  const ex = x2 - ux * e, ey = y2 - uy * e;
  arrowsHTML.push(`<svg id="${id}" class="arrow" viewBox="0 0 ${B} ${B}" style="--c:${COL[c]}"><path d="M${x1} ${y1} L${ex.toFixed(1)} ${ey.toFixed(1)}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/><polygon points="${x2},${y2} ${(ex - uy * 22).toFixed(1)},${(ey + ux * 22).toFixed(1)} ${(ex + uy * 22).toFixed(1)},${(ey - ux * 22).toFixed(1)}"/></svg>`);
  ev.push(`tl.set("#${id}", {opacity: 1}, ${f2(t0)});`);
  ev.push(`tl.fromTo("#${id} path", {strokeDashoffset: 1}, {strokeDashoffset: 0, duration: 0.35, ease: "power2.out"}, ${f2(t0)});`);
  ev.push(`tl.to("#${id}", {opacity: 0, duration: 0.2}, ${f2(t1)});`);
}
let nM = 0;
function mark(t0, t1, sq, c = "r") {
  const id = "mk" + nM++, [x, y] = sqXY(sq);
  marksHTML.push(`<div id="${id}" class="mark" style="left:${x}px;top:${y}px;--c:${COL[c]}"></div>`);
  ev.push(`tl.fromTo("#${id}", {opacity: 0}, {opacity: 1, duration: 0.2, immediateRender: false}, ${f2(t0)});`);
  for (let p = t0 + 1.2; p < t1 - 0.8; p += 1.3) ev.push(`tl.to("#${id}", {opacity: 0.35, duration: 0.3, yoyo: true, repeat: 1, ease: "sine.inOut"}, ${f2(p)});`);
  ev.push(`tl.to("#${id}", {opacity: 0, duration: 0.2}, ${f2(t1)});`);
}
// text slots: swap text with a short fade so one element per slot (no overlapping layers)
function text(sel, t, s, color) {
  ev.push(`tl.to("${sel}", {opacity: 0, duration: 0.12}, ${f2(t - 0.12)});`);
  ev.push(`tl.set("${sel}", {textContent: ${js(s)}${color ? `, color: "${color}"` : ""}}, ${f2(t)});`);
  if (s) ev.push(`tl.fromTo("${sel}", {opacity: 0, y: 12}, {opacity: 1, y: 0, duration: 0.28, ease: "power3.out", immediateRender: false}, ${f2(t)});`);
}
const top = (t, s, c) => text("#top", t, s.replace(/\|/g, "\n"), c);
const label = (t, s, c) => text("#label", t, s, c);
const cap = (t, s, c) => text("#cap", t, s, c);
function flash(t, c = "r") {
  ev.push(`tl.fromTo("#flash", {opacity: 0}, {opacity: 0.28, duration: 0.08, background: "${COL[c]}", immediateRender: false}, ${f2(t)});`);
  ev.push(`tl.to("#flash", {opacity: 0, duration: 0.5}, ${f2(t + 0.1)});`);
  ev.push(`tl.to("#boardIn", {scale: 1.035, duration: 0.1, ease: "power2.out"}, ${f2(t)});`);
  ev.push(`tl.to("#boardIn", {scale: 1, duration: 0.25, ease: "power2.inOut"}, ${f2(t + 0.1)});`);
}
const fmt = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;

// ================= the story =================
const SAY = G.say || {};
const capOf = (i) => (G.captions || {})[keyOf(i)];
let t = 0;
say.push([0, SAY.intro || `A famous chess game: ${G.name}, ${G.site} ${G.year}.`]);
// pattern interrupt at 1.6 s: the board snaps
ev.push(`tl.to("#boardIn", {scale: 1.035, duration: 0.12, ease: "power2.out"}, 1.6);`);
ev.push(`tl.to("#boardIn", {scale: 1, duration: 0.25, ease: "power2.inOut"}, 1.72);`);
// 1) who and when, then the opening fast
t = 2.3;
top(t, `${G.name}|${G.site}, ${G.year}`, COL.k);
cap(t, G.intro || `${G.white} vs ${G.black}`, COL.k);
t += 1.0;
const fastStep = Math.min(0.5, 7.5 / FROM);
for (let i = 0; i < FROM; i++) {
  playMove(t, all[i], 0.18);
  ev.push(`tl.set("#label", {textContent: ${js(mvNo(i) + all[i].san)}, color: "#5d6670"}, ${f2(t)});`);
  if (i === 0) ev.push(`tl.fromTo("#label", {opacity: 0}, {opacity: 1, duration: 0.2, immediateRender: false}, ${f2(t)});`);
  if (i === Math.min(6, FROM - 1)) { cap(t, G.fastCaption || "The opening, fast.", "#5d6670"); say.push([t, SAY.fast || G.fastCaption || "The opening, fast."]); }
  t += fastStep;
}
// 2) the setup
t += 0.4;
const tSetup = t;
const kingOf = (fen, c) => { const b = new Chess(fen).board(); for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) { const p = b[r][f]; if (p && p.type === "k" && p.color === c) return "abcdefgh"[f] + (8 - r); } };
const replay = new Chess(); for (let i = 0; i < FROM; i++) replay.move(all[i].san);
const enemy = G.hero === "w" ? "b" : "w";
top(t, G.setupTop || "Here's the moment.", COL.k);
cap(t, G.setupCaption || "Watch what happens next.", COL.k);
label(t, `Move ${G.moment.from}`, COL.k);
mark(t + 0.3, t + 4.0, kingOf(replay.fen(), enemy), "y");
say.push([t, SAY.setup || (G.setupTop || "").replace("|", " ") + " " + (G.setupCaption || "")]);
t += 4.0;
// 3) the combination, move by move
top(t - 0.2, `${G.name}|${G.site}, ${G.year}`, COL.k);
for (let i = FROM; i < all.length; i++) {
  const m = all[i], hero = m.color === G.hero, k = keyOf(i);
  arrow(t - 0.75, t + (hero ? 1.6 : 0.8), m.from, m.to, hero ? "g" : "k");
  ((G.extra || {})[k] || []).forEach(([a, b]) => arrow(t + 0.2, t + 2.2, a, b, "y"));
  playMove(t, m, 0.3);
  label(t, mvNo(i) + m.san, hero ? COL.g : COL.k);
  cap(t, capOf(i) || "", COL.k);
  if (hero && (SAY[k] || capOf(i))) say.push([t, SAY[k] || capOf(i).replace(/\n/g, " ")]);
  if (i < all.length - 1) t += hero ? 3.3 : 2.3;
}
// 4) the finish
const last = all.at(-1);
if (last.mate) { mark(t + 0.05, t + 3.6, kingOf(chk.fen(), enemy), "r"); flash(t + 0.05, "g"); sfx.push([t + 0.6, "good"]); }
top(t + 0.1, last.mate ? "Checkmate." : `${G.result}`, last.mate ? COL.g : COL.k);
t += 3.4;
// 5) the lesson
const lesson = G.lesson || "Develop, then attack.";
top(t, "The lesson", COL.g);
cap(t, lesson, COL.k);
label(t, `${G.white.split(" ").at(-1)} won, ${G.year}`, "#5d6670");
ev.push(`tl.to("#cap", {scale: 1.04, duration: 0.15, ease: "power2.out", transformOrigin: "0 50%"}, ${f2(t + 0.3)});`);
ev.push(`tl.to("#cap", {scale: 1, duration: 0.25}, ${f2(t + 0.45)});`);
sfx.push([t, "good"]);
say.push([t, SAY.lesson || lesson.replace(/\n/g, " ")]);
t += 3.2;
const tEnd = t;
const DUR = +(tEnd + 3.4).toFixed(2);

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
  function tone(t0, f1, f2_, vol, len) {
    const m = Math.floor(SR * (len + 0.02)), o = new Float32Array(m); let ph = 0;
    for (let i = 0; i < m; i++) {
      const tt = i / SR, fr = f2_ ? f1 * Math.pow(f2_ / f1, Math.min(tt, len) / len) : f1;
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
    bad: (s) => { tone(s, 330, 220, 0.12, 0.3); },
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
function page({ title, comment, initLabel = "", initCap = "" }) {
  let squares = "";
  for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) squares += `<i class="${(r + f) % 2 ? "d" : "l"}" style="left:${f * SQ}px;top:${r * SQ}px"></i>`;
  const pieceHTML = pieces.map(({ id, pc }) => `<span id="${id}" class="pc ${pc.color}" data-layout-ignore><span class="g">${GL[pc.type]}</span></span>`).join("\n          ");
  const piecePos = pieces.map(({ id, s }) => { const [x, y] = sqXY(s); return `tl.set("#${id}", {x: ${x}, y: ${y}}, 0);`; }).join("\n      ");
  const lockup = readFileSync(join(SHARED, "brand/lockup-on-light.svg"), "utf8").replace(/<\?xml[^>]*>/, "").replace("<svg ", '<svg id="lockupSvg" ');
  const BOT = BY + B;
  return `<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <!-- ChessSplits short: ${comment} -->
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Rubik"; src: url("assets/fonts/rubik-latin-500-normal.woff2") format("woff2"); font-weight: 500; }
      @font-face { font-family: "Rubik"; src: url("assets/fonts/rubik-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
      @font-face { font-family: "NotoChess"; src: url("assets/fonts/noto-chess.woff2") format("woff2"); }
      :root { --ground: #eef1ee; --ink: #101418; --mute: #5d6670; --green: #177a4c; --lt: #f0ede4; --dk: #86a38f; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }
      #root { position: relative; width: 1080px; height: 1920px; font-family: "Rubik"; color: var(--ink); }
      #bg { position: absolute; inset: 0; background: var(--ground); }
      #top { position: absolute; left: 120px; top: 292px; width: 768px; height: ${BY - 300}px; font-weight: 700; font-size: 60px; line-height: 1.08; letter-spacing: -0.02em; white-space: pre-line; }
      #board { position: absolute; left: ${BX}px; top: ${BY}px; width: ${B}px; height: ${B}px; }
      #boardIn { position: absolute; inset: 0; border-radius: 14px; overflow: hidden; box-shadow: 0 18px 40px rgba(16,40,28,.16); }
      #boardIn i { position: absolute; width: ${SQ}px; height: ${SQ}px; }
      #boardIn i.l { background: var(--lt); } #boardIn i.d { background: var(--dk); }
      .tint { position: absolute; left: 0; top: 0; width: ${SQ}px; height: ${SQ}px; background: rgba(255,230,90,.42); opacity: 0; }
      .mark { position: absolute; width: ${SQ}px; height: ${SQ}px; box-shadow: inset 0 0 0 6px var(--c); background: color-mix(in srgb, var(--c) 28%, transparent); opacity: 0; }
      .pc { position: absolute; left: 0; top: 0; width: ${SQ}px; height: ${SQ}px; display: flex; align-items: center; justify-content: center; font-family: "NotoChess"; font-size: 62px; line-height: 1; }
      .pc.w { color: #fff; text-shadow: 0 0 2px #000, 0 0 2px #000, 0 1px 1px #000; }
      .pc.b { color: #141414; text-shadow: 0 0 1px #888; }
      .arrow { position: absolute; inset: 0; width: ${B}px; height: ${B}px; opacity: 0; overflow: visible; }
      .arrow path { stroke: var(--c); stroke-width: 18; stroke-linecap: round; fill: none; opacity: .88; }
      .arrow polygon { fill: var(--c); opacity: .88; }
      #label { position: absolute; left: ${BX}px; top: ${BOT + 22}px; width: ${B}px; height: 56px; font-weight: 700; font-size: 46px; line-height: 56px; white-space: nowrap; }
      #cap { position: absolute; left: ${BX}px; top: ${BOT + 86}px; width: ${B}px; font-weight: 500; font-size: 40px; line-height: 1.2; white-space: pre-line; }
      #flash { position: absolute; inset: 0; background: #c0392b; opacity: 0; pointer-events: none; }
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
        <h1 id="top">${title.split("|").map(esc).join("\n")}</h1>
        <div id="board">
          <div id="boardIn">
          ${squares}
          <div id="tintA" class="tint"></div><div id="tintB" class="tint"></div>
          ${marksHTML.join("\n          ")}
          ${pieceHTML}
          ${arrowsHTML.join("\n          ")}
          </div>
        </div>
        <div id="label">${esc(initLabel)}</div>
        <div id="cap">${esc(initCap)}</div>
        <div id="flash" data-layout-allow-occlusion></div>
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
      ${ev.join("\n      ")}
      // end card
      tl.to("#end", {opacity: 1, duration: 0.35, ease: "power2.inOut"}, ${f2(tEnd)});
      tl.set(["#top", "#board", "#label", "#cap"], {autoAlpha: 0}, ${f2(tEnd + 0.36)});
      tl.fromTo("#lockup", {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: 0.5, ease: "power3.out"}, ${f2(tEnd + 0.25)});
      tl.fromTo("#slogan", {opacity: 0}, {opacity: 1, duration: 0.4}, ${f2(tEnd + 0.6)});
      tl.fromTo("#cta", {opacity: 0, scale: 0.94}, {opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)"}, ${f2(tEnd + 0.9)});
      tl.fromTo("#fine", {opacity: 0}, {opacity: 1, duration: 0.4}, ${f2(tEnd + 1.1)});
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
`;
}


// ---------- write ----------
mkdirSync(join(OUT, "assets/fonts"), { recursive: true });
for (const f of ["rubik-latin-500-normal.woff2", "rubik-latin-700-normal.woff2", "noto-chess.woff2"])
  copyFileSync(join(SHARED, "fonts", f), join(OUT, "assets/fonts", f));
writeFileSync(join(OUT, "index.html"), page({ title: hook, initLabel: G.name, initCap: G.players || `${G.white}\nvs ${G.black}`,
  comment: `${FORMAT} / ${vid} / ${G.name}: ${G.white} vs ${G.black}, ${G.site} ${G.year} (public domain) / built by tools/famous.mjs` }));
writeFileSync(join(OUT, "assets/sfx.wav"), renderSfx(sfx, DUR));
say.push([tEnd, "ChessSplits. Anyone can learn chess. Free 7-day trial, link in bio."]);
const script = [
  `# ${vid} - ${FORMAT}: ${G.name}, ${G.white} vs ${G.black}, ${G.site} ${G.year}`,
  `# Read at an easy pace. Times are where each line starts in the video (loose). ${say.reduce((n, [, s]) => n + s.split(/\s+/).length, 0)} words.`,
  "",
  ...say.map(([tt, s]) => `[${fmt(tt)}] ${s.trim()}`),
  "",
].join("\n");
writeFileSync(join(OUT, "script.txt"), script);
const info = {
  format: FORMAT, id: vid, built: DATE, duration: DUR, game: KEY, name: G.name, white: G.white, black: G.black,
  event: G.event, site: G.site, year: G.year, result: G.result, ends: endsGot, final_fen: chk.fen(),
  moment_from: G.moment.from, hook: hook.replace(/\|/g, " "), lesson: lesson.replace(/\n/g, " "),
  line: all.map((m) => m.san), voiced: "optional", script: "script.txt", log_tag: `famous:${KEY}`,
};
writeFileSync(join(OUT, "video.json"), JSON.stringify(info, null, 1));
console.log(JSON.stringify({ ok: true, out: OUT, duration: DUR, hook, ends: endsGot, words: say.length }));
