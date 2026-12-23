"""Copy the built web app into www/ for the iPhone app (Capacitor).

Run after src/build.py:  python src/build_app.py   (or: npm run www)
Then:                    npx cap sync ios          (copies www/ into the Xcode project)

What goes in: the app page, the legal pages, fonts, the engine, icons, opening data and every
puzzle file EXCEPT the big rated-puzzle archive puzzles/r2 (269 MB). The app fetches r2 from
https://chesssplits.com when a member gets that far (see NATIVE in src/template.html).
"""
import os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "www")
FILES = ["index.html", "privacy.html", "terms.html", "refunds.html", "cookies.html", "contact.html",
         "accessibility.html", "site.css", "favicon.svg", "favicon.ico", "apple-touch-icon.png",
         "icon-192.png", "icon-512.png", "openings-db.json"]
DIRS = ["fonts", "engine", "openings", "puzzles"]
SKIP = {os.path.join("puzzles", "r2")}

def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    total = 0
    for f in FILES:
        src = os.path.join(ROOT, f)
        if not os.path.exists(src):
            sys.exit("missing " + f + " (run src/build.py first)")
        shutil.copy2(src, os.path.join(OUT, f)); total += os.path.getsize(src)
    for d in DIRS:
        for base, dirs, files in os.walk(os.path.join(ROOT, d)):
            rel = os.path.relpath(base, ROOT)
            if any(rel == s or rel.startswith(s + os.sep) for s in SKIP):
                dirs[:] = []; continue
            os.makedirs(os.path.join(OUT, rel), exist_ok=True)
            for f in files:
                shutil.copy2(os.path.join(base, f), os.path.join(OUT, rel, f)); total += os.path.getsize(os.path.join(base, f))
    print("www/ ready: %.1f MB" % (total / 1e6))

if __name__ == "__main__":
    main()
