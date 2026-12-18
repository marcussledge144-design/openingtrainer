// Build a ChessSplits "app" short: real app screens in a phone frame, panned and zoomed, with short captions.
// Post with TikTok's "Disclose commercial content -> Your brand" switched on.
//
//   node marketing/video/tools/app.mjs <video-id> [--hook "Line one|Line two"] [--screens dir] [--out dir]
//
// Screens are real captures of index.html at 390 px wide (3x pixels), made by tools/app_capture.py into
// marketing/video/templates/app/screens/ (learn.png, puzzle.png, review.png). Re-capture after app changes.
// Output: index.html, assets/ (fonts, logo, screens, sfx.wav), video.json, script.txt (optional voiceover).
import { mkdirSync, writeFileSync, readFileSync, copyFileSync, existsSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "../../..");
const SHARED = join(ROOT, "marketing/video/templates/_shared");

const argv = process.argv.slice(2);
const vid = argv[0];
const opt = {};
for (let i = 1; i < argv.length; i += 2) opt[argv[i].replace(/^--/, "")] = argv[i + 1];
if (!vid || vid.startsWith("--")) {
  console.error('usage: app.mjs <video-id> [--hook "Line one|Line two"] [--screens dir] [--out dir]');
  process.exit(2);
}
const today = new Date().toISOString().slice(0, 10);
const OUT = resolve(opt.out || join(ROOT, "marketing/video/out", today, vid));
const SCREENS = resolve(opt.screens || join(ROOT, "marketing/video/templates/app/screens"));
const hook = opt.hook || "Learning chess?|Here's how the app works.";

// ---------- the story: one real screen per scene ----------
// focus = [x, y] in app CSS px (390 wide) to bring to the middle of the visible screen when zoomed.
const SCENES = [
  { file: "learn.png", cap: "Pick your level", sub: "20 levels, from your first move to 1700+", zoom: 1.2, focus: [195, 560] },
  { file: "puzzle.png", cap: "Puzzles at your rating", sub: "Your rating moves as you solve", zoom: 1.12, focus: [195, 330] },
  { file: "review.png", cap: "See your own mistakes", sub: "Import your games by username", zoom: 1.12, focus: [195, 580] },
];
for (const s of SCENES) if (!existsSync(join(SCREENS, s.file))) throw new Error(`missing screen ${s.file} in ${SCREENS}: run tools/app_capture.py`);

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
const R = rng(vid);
const pick = (a) => a[Math.floor(R() * a.length)];

// ---------- layout ----------
const SW = 600, K = SW / 390;              // screen width; px per app CSS px
const SH = Math.round(844 * K);            // full phone screen height (mostly below the fade)
const BEZ = 16;
const PX = pick([136, 142, 148]);          // phone left; right edge PX + SW + 2*BEZ <= 780
const PY = pick([478, 490]);               // phone top
const VIS = 1250 - (PY + BEZ);             // screen height that shows above the fade
const GREEN = "#177a4c";

// image transform for a zoom on focus (app CSS px), clamped so no empty edges show
function frameFor(z, [fx, fy]) {
  const cx = SW / 2, cy = VIS * 0.48;
  let x = cx - fx * K * z, y = cy - fy * K * z;
  x = Math.min(0, Math.max(SW - SW * z, x));
  y = Math.min(0, Math.max(VIS - SH * z, y));
  return { x: +x.toFixed(1), y: +y.toFixed(1), scale: z };
}

// ---------- timeline ----------
const ev = [], sfx = [[0.05, "tick"]];
const HOOK_OUT = 2.6, SCENE = 5.0, SLIDE = 0.5;
let t = HOOK_OUT;
SCENES.forEach((s, i) => {
  const z = frameFor(s.zoom, s.focus);
  if (i > 0) {
    ev.push(`tl.fromTo("#scr${i}", {x: ${SW + 40}}, {x: 0, duration: ${SLIDE}, ease: "power3.inOut"}, ${(t - SLIDE).toFixed(2)});`);
    ev.push(`tl.to("#scr${i - 1}", {x: ${-SW * 0.35}, opacity: 0.4, duration: ${SLIDE}, ease: "power3.inOut"}, ${(t - SLIDE).toFixed(2)});`);
    sfx.push([t - SLIDE + 0.25, "move"]);
  }
  ev.push(`tl.fromTo("#cap${i}", {opacity: 0, y: 18}, {opacity: 1, y: 0, duration: 0.35, ease: "power3.out"}, ${t.toFixed(2)});`);
  ev.push(`tl.fromTo("#sub${i}", {opacity: 0}, {opacity: 1, duration: 0.35}, ${(t + 0.25).toFixed(2)});`);
  // slow zoom onto the part that matters, then keep drifting so the frame never sits still
  ev.push(`tl.to("#img${i}", {x: ${z.x}, y: ${z.y}, scale: ${z.scale}, duration: 1.8, ease: "power2.inOut"}, ${(t + 0.4).toFixed(2)});`);
  ev.push(`tl.to("#img${i}", {y: ${(z.y - 40).toFixed(1)}, duration: ${(SCENE - 2.4).toFixed(2)}, ease: "sine.inOut"}, ${(t + 2.2).toFixed(2)});`);
  sfx.push([t + 0.4, "tick"]);
  if (i < SCENES.length - 1) {
    ev.push(`tl.to(["#cap${i}", "#sub${i}"], {opacity: 0, duration: 0.25}, ${(t + SCENE - 0.3).toFixed(2)});`);
  }
  t += SCENE;
});
const tEnd = t - 0.2;
const DUR = +(tEnd + 3.4).toFixed(2);
sfx.push([tEnd + 0.9, "good"]);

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
  const KS = {
    move: (s) => knock(s, 1500, 1.1, 0.06),
    good: (s) => { tone(s, 784, 0, 0.1, 0.12); tone(s + 0.09, 1175, 0, 0.1, 0.22); },
    tick: (s) => knock(s, 2600, 0.45, 0.03),
  };
  events.forEach(([s, k]) => KS[k](s));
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
const lockup = readFileSync(join(SHARED, "brand/lockup-on-light.svg"), "utf8").replace(/<\?xml[^>]*>/, "").replace("<svg ", '<svg id="lockupSvg" ');
const screensHTML = SCENES.map((s, i) => `<div id="scr${i}" class="scr"><img id="img${i}" src="assets/screens/${s.file}" alt="" /></div>`).join("\n            ");
const capsHTML = SCENES.map((s, i) => `<div id="cap${i}" class="cap">${esc(s.cap)}</div><div id="sub${i}" class="sub">${esc(s.sub)}</div>`).join("\n        ");

const html = `<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <!-- ChessSplits short: app / ${vid} / real screens of index.html at 390 px / built ${today} by tools/app.mjs -->
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Rubik"; src: url("assets/fonts/rubik-latin-500-normal.woff2") format("woff2"); font-weight: 500; }
      @font-face { font-family: "Rubik"; src: url("assets/fonts/rubik-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
      :root { --ground: #eef1ee; --ink: #101418; --mute: #5d6670; --green: ${GREEN}; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }
      #root { position: relative; width: 1080px; height: 1920px; font-family: "Rubik"; color: var(--ink); }
      #bg { position: absolute; inset: 0; background: var(--ground); }
      #hook { position: absolute; left: 120px; top: 300px; width: 768px; font-weight: 700; font-size: 58px; line-height: 1.06; letter-spacing: -0.02em; }
      .cap { position: absolute; left: 120px; top: 312px; width: 768px; font-weight: 700; font-size: 64px; line-height: 1.05; letter-spacing: -0.02em; opacity: 0; }
      .sub { position: absolute; left: 120px; top: 392px; width: 768px; font-weight: 500; font-size: 34px; color: var(--mute); opacity: 0; }
      #phone { position: absolute; left: ${PX}px; top: ${PY}px; width: ${SW + 2 * BEZ}px; height: ${SH + 2 * BEZ}px; border-radius: 70px; background: #15191d; box-shadow: 0 30px 60px rgba(16,40,28,.22); }
      #screen { position: absolute; left: ${BEZ}px; top: ${BEZ}px; width: ${SW}px; height: ${SH}px; border-radius: 54px; overflow: hidden; background: #eff1ee; }
      .scr { position: absolute; inset: 0; }
      .scr img { position: absolute; left: 0; top: 0; width: ${SW}px; height: ${SH}px; transform-origin: 0 0; }
      #fade { position: absolute; left: 0; top: 1150px; width: 1080px; height: 770px; background: linear-gradient(to bottom, rgba(238,241,238,0) 0px, var(--ground) 110px, var(--ground) 100%); }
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
        ${capsHTML}
        <div id="phone">
          <div id="screen">
            ${screensHTML}
          </div>
        </div>
        <div id="fade" data-layout-allow-occlusion></div>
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
      ${SCENES.map((_, i) => `tl.set("#img${i}", {x: 0, y: 0, scale: 1}, 0);` + (i ? `\n      tl.set("#scr${i}", {x: ${SW + 40}}, 0);` : "")).join("\n      ")}
      // hook, then a little pop on the phone at 1.5 s (pattern interrupt)
      tl.fromTo("#phone", {y: 40}, {y: 0, duration: 1.4, ease: "power2.out"}, 0);
      tl.to("#phone", {scale: 1.03, duration: 0.12, ease: "power2.out"}, 1.5);
      tl.to("#phone", {scale: 1, duration: 0.25, ease: "power2.inOut"}, 1.62);
      tl.to("#hook", {opacity: 0, duration: 0.25}, ${(HOOK_OUT - 0.3).toFixed(2)});
      ${ev.join("\n      ")}
      // end card
      tl.to("#end", {opacity: 1, duration: 0.35, ease: "power2.inOut"}, ${tEnd.toFixed(2)});
      tl.set(["#phone", ${SCENES.map((_, i) => `"#cap${i}", "#sub${i}"`).join(", ")}], {autoAlpha: 0}, ${(tEnd + 0.36).toFixed(2)});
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
mkdirSync(join(OUT, "assets/screens"), { recursive: true });
for (const f of ["rubik-latin-500-normal.woff2", "rubik-latin-700-normal.woff2"])
  copyFileSync(join(SHARED, "fonts", f), join(OUT, "assets/fonts", f));
for (const s of SCENES) copyFileSync(join(SCREENS, s.file), join(OUT, "assets/screens", s.file));
writeFileSync(join(OUT, "index.html"), html);
writeFileSync(join(OUT, "assets/sfx.wav"), renderSfx(sfx, DUR));
const script = [
  "Learning chess? Here's how the app works.",
  "First, pick your level. Twenty levels, from your very first move up to seventeen hundred and beyond.",
  "Then puzzles at your rating. Your rating moves as you solve.",
  "And the best part: bring in your own games and see your own mistakes.",
  "Anyone can learn chess.",
];
writeFileSync(join(OUT, "script.txt"),
  `ChessSplits app short (${vid}). Optional voiceover for Marcus to record; the video works silent.\n` +
  `About ${Math.round(DUR - 4)} seconds. File name: ${vid}.m4a\n\n` + script.join("\n") + "\n");
const info = {
  format: "app", id: vid, built: today, duration: DUR, hook: hook.replace("|", " "),
  captions: SCENES.map((s) => `${s.cap}: ${s.sub}`), screens: SCENES.map((s) => s.file),
  disclose: "TikTok: Disclose commercial content -> Your brand", voiced: "optional (script.txt)",
  hashtags: ["#chess", "#learnchess", "#chessforbeginners", "#chesstok"], log_tag: "app:learn-puzzle-review",
};
writeFileSync(join(OUT, "video.json"), JSON.stringify(info, null, 1));
console.log(JSON.stringify({ ok: true, out: OUT, duration: DUR, hook }));
