"""Build two small data files from the Lichess puzzle CSV (CC0):
  puzzles/r2/missed-by-band.json : most-missed skill themes per 100-point band
  puzzles/diag.json              : skills-test positions per area per band
"""
import csv, json, heapq, math, sys
from collections import defaultdict

SRC = sys.argv[1]
OUT = sys.argv[2]

SKILL = {"hangingPiece","fork","pin","skewer","discoveredAttack","doubleCheck","mateIn1","mateIn2","mateIn3",
         "backRankMate","smotheredMate","trappedPiece","capturingDefender","deflection","attraction","intermezzo",
         "clearance","interference","xRayAttack","quietMove","defensiveMove","promotion","advancedPawn",
         "exposedKing","sacrifice","zugzwang","pawnEndgame","rookEndgame","attackingF2F7","hookMate"}
MATES = {"mateIn1","mateIn2","mateIn3","mateIn4","mateIn5"}

def area_of(th):
    """Pick ONE area per puzzle so each area measures one thing."""
    short = "long" not in th and "veryLong" not in th
    if "opening" in th and short and not (th & MATES): return "open"
    if th & {"pawnEndgame","rookEndgame","endgame"} and not (th & MATES): return "end"
    if "defensiveMove" in th and not (th & MATES): return "def"
    if th & {"mateIn1","mateIn2","backRankMate"} and short: return "mate"
    if "hangingPiece" in th and short and not (th & MATES): return "free"
    if "fork" in th and short and not (th & MATES): return "fork"
    if th & {"pin","skewer"} and short and not (th & MATES): return "pin"
    if th & {"long","veryLong"} and not (th & MATES): return "calc"
    return None

BANDS = range(3, 29)
K = 10
heaps = defaultdict(list)          # (area, band) -> min-heap of (score, row)
miss = {b: defaultdict(float) for b in BANDS}
tot = {b: 0.0 for b in BANDS}
n = 0
with open(SRC, newline="") as f:
    rd = csv.reader(f); next(rd)
    for row in rd:
        try:
            r = int(row[3]); dev = int(row[4]); pop = int(row[5]); plays = int(row[6])
        except ValueError:
            continue
        if dev > 100 or pop < 50 or plays < 50: continue
        n += 1
        th = set(row[7].split())
        sk = th & SKILL
        # expected misses for a player at the centre of each nearby band
        for b in range(max(3, r // 100 - 3), min(28, r // 100 + 3) + 1):
            c = b * 100 + 50
            if abs(r - c) > 300: continue
            w = 1 / (1 + 10 ** ((c - r) / 400))
            tot[b] += w
            for t in sk: miss[b][t] += w
        a = area_of(th)
        b = r // 100
        if a and 3 <= b <= 28 and dev <= 85 and pop >= 75:
            score = pop + 10 * math.log10(plays)
            key = (a, b); item = (score, row[0], [row[1], row[2], r, row[0]])
            if len(heaps[key]) < K: heapq.heappush(heaps[key], item)
            elif score > heaps[key][0][0]: heapq.heapreplace(heaps[key], item)

mb = {}
for b in BANDS:
    if not tot[b]: continue
    top = sorted(miss[b].items(), key=lambda x: -x[1])[:6]
    mb[b] = [[t, round(v / tot[b], 4)] for t, v in top]
json.dump({"source": "Lichess puzzle database (CC0)", "puzzles": n, "bands": mb},
          open(OUT + "/r2/missed-by-band.json", "w"), separators=(",", ":"))

diag = defaultdict(dict)
for (a, b), h in heaps.items():
    diag[a][b] = [x[2] for x in sorted(h, reverse=True)]
json.dump(diag, open(OUT + "/diag.json", "w"), separators=(",", ":"))
print(n, {a: sum(len(v) for v in d.values()) for a, d in diag.items()})
