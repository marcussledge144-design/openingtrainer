// The app's fast line reader (bookPlay in src/template.html) must match chess.js on every opening line we ship:
// the built-in openings, openings/catalog.json and openings-db.json. Run: node tests/book.mjs   (about 20 seconds)
import fs from "node:fs";
import vm from "node:vm";
const R = new URL("../", import.meta.url), rd = f => fs.readFileSync(new URL(f, R), "utf8").replace(/\r\n/g, "\n");
const page = rd("src/template.html"), a = page.indexOf("function bookPlay("), b = page.indexOf("function bookLoad(");
if (a < 0 || b < a) throw new Error("bookPlay not found in src/template.html");
const box = {}; vm.createContext(box);
vm.runInContext(rd("src/vendor/chess.js") + "\n" + rd("src/openings.js") + "\n" + page.slice(a, b) + "\nthis.X={Chess,OPENINGS,bookPlay};", box);
const { Chess, OPENINGS, bookPlay } = box.X, cat = JSON.parse(rd("openings/catalog.json")), db = JSON.parse(rd("openings-db.json"));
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
process.exit(bad.length ? 1 : 0);
