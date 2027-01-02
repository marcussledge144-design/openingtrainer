// The app's fast line reader (bookPlay in src/template.html) must match chess.js on every opening line we ship:
// the built-in openings, openings/catalog.json and openings-db.json. gameRead, which reads imported games with it, must give the
// same tags and moves as chess.js on whole games. Run: node tests/book.mjs [file.pgn]   (about 25 seconds)
import fs from "node:fs";
import vm from "node:vm";
const R = new URL("../", import.meta.url), rd = f => fs.readFileSync(new URL(f, R), "utf8").replace(/\r\n/g, "\n");
const page = rd("src/template.html"), a = page.indexOf("function bookPlay("), b = page.indexOf("function bookLoad(");
if (a < 0 || b < a) throw new Error("bookPlay not found in src/template.html");
const box = {}; vm.createContext(box);
vm.runInContext(rd("src/vendor/chess.js") + "\n" + rd("src/openings.js") + "\n" + page.slice(a, b) + "\nthis.X={Chess,OPENINGS,bookPlay,gameRead};", box);
const { Chess, OPENINGS, bookPlay, gameRead } = box.X, cat = JSON.parse(rd("openings/catalog.json")), db = JSON.parse(rd("openings-db.json"));
const all = [];
const add = o => o.lines.forEach(l => all.push(l.m.split(/\s+/)));
OPENINGS.forEach(add); Object.values(cat.ext || {}).forEach(add); cat.courses.forEach(add); db.forEach(x => all.push(x[2].split(" ")));
all.sort((p, q) => (p.join(" ") < q.join(" ") ? -1 : 1));
const key = c => c.fen().split(" ").slice(0, 3).join(" "), c = new Chess(), keys = [key(c)], done = [], bad = [];
let moves = 0;
for (const line of all) { // neighbours share most of their moves, so chess.js only replays what's new
  let same = 0; while (same < done.length && same < line.length && done[same] === line[same]) same++;
  while (done.length > same) { c.undo(); done.pop(); keys.pop(); }
  for (let i = same; i < line.length; i++) { const m = c.move(line[i]); if (!m || m.san !== line[i]) { bad.push(["chess.js reads this move differently", line.slice(0, i + 1).join(" "), m && m.san]); break; } done.push(line[i]); keys.push(key(c)); }
  const got = [], end = bookPlay(line, k => got.push(k)); got.push(end); moves += line.length;
  if (got.join("|") !== keys.join("|")) bad.push([line.join(" "), got.at(-1), keys.at(-1)]);
}
console.log(`${all.length} lines, ${moves} moves, ${bad.length} different`); bad.slice(0, 5).forEach(x => console.log("FAIL", x));
if (bookPlay(["e4", "e5", "Ke4"], () => {}) !== null) { console.log("FAIL an impossible move must be refused"); process.exit(1); }

// whole games: random legal ones (castling, en passant, promotions), written the way Lichess and Chess.com write them
let seed = 7; const rnd = n => (seed = (seed * 48271) % 2147483647) % n;
const tags = (a, x = "") => `[Event "rated blitz game"]\n[White "${a}"]\n[Black "Rival 2"]\n[Result "1-0"]\n[UTCDate "2026.12.31"]\n${x}[TimeControl "300+3"]\n\n`;
const texts = [], seen = { castle: 0, ep: 0, promo: 0 };
for (let n = 0; n < 45; n++) {
  const q = new Chess(); let t = "";
  for (let i = 0; i < 130; i++) { const ms = q.moves({ verbose: true }); if (!ms.length) break;
    const sp = ms.filter(m => /[kqep]/.test(m.flags)), m = sp.length && rnd(3) ? sp[rnd(sp.length)] : ms[rnd(ms.length)]; q.move(m);
    if (/[kq]/.test(m.flags)) seen.castle++; if (m.flags.includes("e")) seen.ep++; if (m.flags.includes("p")) seen.promo++;
    t += `${(i >> 1) + 1}.${i % 2 ? ".." : ""} ${m.san} ${n % 3 ? `{${n % 3 === 1 ? " [%clk 0:05:00] " : "[%clk 0:02:58.8]"}} ` : ""}`; }
  texts.push(tags("tester") + t + "1-0"); }
if (process.argv[2]) texts.push(...fs.readFileSync(process.argv[2], "utf8").replace(/\r/g, "").trim().split(/\n\s*\n(?=\[Event )/).map(x => x.trim()));
// unusual ones must still be read (through chess.js), and broken ones refused
const odd = [tags("tester") + "1. e4! e5?! 2. Nf3 $1 (2. f4 exf4) Nc6 *", "1. e4 e5 2. Nf3 Nc6", tags("tester", '[SetUp "1"]\n[FEN "4k3/P7/8/8/8/8/8/4K3 w - - 0 1"]\n') + "1. a8=Q+ Kd7 1-0",
  tags("tester") + "1. e4 e5 2. Ke3 Nc6 1-0", tags("tester") + "1-0", "hello"];
let fast = 0, slow = 0;
const wrong = [...texts, ...odd].filter(x => { let t0 = performance.now(); const g = gameRead(x); fast += performance.now() - t0; t0 = performance.now();
  const q = new Chess(), ok = q.load_pgn(x), want = ok ? { h: q.header(), sans: q.history() } : null; slow += performance.now() - t0;
  return JSON.stringify(g && [Object.entries(g.h).sort(), g.sans]) !== JSON.stringify(want && [Object.entries(want.h).sort(), want.sans]); });
console.log(`${texts.length} whole games + ${odd.length} odd ones, ${wrong.length} different (${Math.round(fast)} ms, chess.js ${Math.round(slow)} ms)`, JSON.stringify(seen));
wrong.slice(0, 3).forEach(x => console.log("FAIL", x.slice(0, 400)));
if (!seen.castle || !seen.ep || !seen.promo) { console.log("FAIL the random games must include castling, en passant and promotions"); process.exit(1); }
if (gameRead(odd[0])?.sans.join(" ") !== "e4 e5 Nf3 Nc6") { console.log("FAIL a game with notes must still be read"); process.exit(1); }
process.exit(bad.length || wrong.length ? 1 : 0);
