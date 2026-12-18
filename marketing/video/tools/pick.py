"""Pick real Lichess puzzles (CC0) from the app's rated bank for a short video.

Run with:  py -I marketing/video/tools/pick.py --band 8 --theme fork --count 3
Prints JSON. Skips any puzzle ID that already appears in marketing/video/LOG.md.

Puzzle format in puzzles/r2/<band>_<chunk>.json: [fen, "uci moves", rating, id, [theme idx]].
As on Lichess, the first move is the opponent's; the viewer solves from the position after it.
"""
import argparse
import datetime
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R2 = ROOT / "puzzles" / "r2"
LOG = ROOT / "marketing" / "video" / "LOG.md"


def used_ids():
    if not LOG.exists():
        return set()
    return set(re.findall(r"lichess:([A-Za-z0-9]{5})", LOG.read_text(encoding="utf-8")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--band", type=int, required=True, help="rating band in hundreds, e.g. 8 = 800-899")
    ap.add_argument("--theme", action="append", default=[], help="Lichess theme name, e.g. fork, mateIn1 (repeatable: all must match)")
    ap.add_argument("--max-moves", type=int, default=4, help="most solution moves the viewer plays (default 4)")
    ap.add_argument("--min-moves", type=int, default=1)
    ap.add_argument("--count", type=int, default=1)
    ap.add_argument("--seed", default=None, help="default: today's date, so a day's picks repeat if rerun")
    ap.add_argument("--themes", action="store_true", help="list theme names and exit")
    a = ap.parse_args()

    index = json.loads((R2 / "index.json").read_text(encoding="utf-8"))
    names = index["themes"]
    if a.themes:
        print("\n".join(names))
        return
    for t in a.theme:
        if t not in names:
            sys.exit(f"unknown theme {t!r}; run with --themes")
    want = {names.index(t) for t in a.theme}
    chunks = index["bands"].get(str(a.band))
    if not chunks:
        sys.exit(f"no band {a.band}; bands: {', '.join(sorted(index['bands'], key=int))}")

    rng = random.Random(a.seed or datetime.date.today().isoformat() + f"-{a.band}-{'+'.join(a.theme)}")
    order = list(range(chunks))
    rng.shuffle(order)
    skip = used_ids()
    out = []
    for k in order:
        rows = json.loads((R2 / f"{a.band}_{k}.json").read_text(encoding="utf-8"))
        rng.shuffle(rows)
        for fen, moves, rating, pid, th in rows:
            mv = moves.split()
            solve = mv[1::2]  # the viewer's moves
            if pid in skip or not want.issubset(th):
                continue
            if not (a.min_moves <= len(solve) <= a.max_moves):
                continue
            out.append({
                "id": pid,
                "fen": fen,
                "setup": mv[0],
                "line": mv[1:],
                "rating": rating,
                "themes": [names[i] for i in th],
                "url": f"https://lichess.org/training/{pid}",
                "log_tag": f"lichess:{pid}",
            })
            skip.add(pid)
            if len(out) >= a.count:
                break
        if len(out) >= a.count:
            break
    if not out:
        sys.exit("no puzzle matched; loosen --theme or --max-moves")
    json.dump(out, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
