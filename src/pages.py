"""Builds the static pages around the app: privacy, terms, cookies, refunds, contact,
accessibility and 404, plus sitemap.xml. Run: py src/pages.py (build.py runs it too).

Each page body lives in src/pages/<name>.html (plain HTML for inside <main>). This script
adds the same head (title, description, canonical, Open Graph, icons), header with a
"Start free trial" button, and footer links to every page, so they never drift apart.
"""
import os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "pages")
SITE = "https://chesssplits.com/"

# name -> (file, title, description, in sitemap)
PAGES = {
    "privacy": ("privacy.html", "Privacy Policy", "What ChessSplits collects, why, who it is shared with, and how to delete your data.", True),
    "terms": ("terms.html", "Terms of Service", "The agreement for using ChessSplits: subscription, free trial, cancellation, refunds and fair use.", True),
    "cookies": ("cookies.html", "Cookies and Storage", "ChessSplits uses no advertising or tracking cookies. This page lists the browser storage the app needs to work.", True),
    "refunds": ("refunds.html", "Refunds and Cancellation", "How to cancel your ChessSplits subscription and get a full refund within 7 days of any charge.", True),
    "contact": ("contact.html", "Contact", "How to reach ChessSplits for support, billing, privacy requests and business enquiries.", True),
    "accessibility": ("accessibility.html", "Accessibility", "How ChessSplits works toward WCAG 2.2 AA, what already works, known limits, and how to report a problem.", True),
    "chess-skills-test": ("chess-skills-test.html", "Free chess skills test", "Find your chess strengths and weak spots: 24 positions across 8 skills, about 8 minutes, no account and no card.", True),
    "404": ("404.html", "Page not found", "This page does not exist. Go back to ChessSplits.", False),
}
FOOT = [("./", "Home"), ("privacy.html", "Privacy"), ("terms.html", "Terms"), ("cookies.html", "Cookies"),
        ("refunds.html", "Refunds"), ("accessibility.html", "Accessibility"), ("contact.html", "Contact")]


def page(name, body):
    f, title, desc, _ = PAGES[name]
    full = title + " · ChessSplits"
    url = SITE + (f if name != "404" else "")
    robots = '<meta name="robots" content="noindex">\n' if name == "404" else ""
    # 404 is served at any path, so its links must be absolute
    base = '<base href="/">\n' if name == "404" else ""
    canon = "" if name == "404" else '<link rel="canonical" href="%s">' % url
    foot = " ".join('<a href="%s">%s</a>' % l for l in FOOT)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{base}<title>{full}</title>
<meta name="description" content="{desc}">
{robots}{canon}
<meta property="og:type" content="website">
<meta property="og:site_name" content="ChessSplits">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}og-image.png?v=42">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="theme-color" content="#eef1ee">
<link rel="stylesheet" href="site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
<a class="logo" href="./"><img src="favicon.svg" alt="" width="28" height="28">ChessSplits</a>
<a class="cta" href="./">Start free trial</a>
</header>
<main id="main">
<div class="card">
{body.strip()}
</div>
</main>
<footer>
<nav aria-label="Site pages">{foot}</nav>
<div>ChessSplits is run by Marcus Sledge, Washington State, USA.</div>
</footer>
</body>
</html>
"""


def main():
    for name, (f, *_rest) in PAGES.items():
        body = open(os.path.join(SRC, name + ".html"), encoding="utf-8").read()
        open(os.path.join(ROOT, f), "w", encoding="utf-8", newline="\n").write(page(name, body))
    today = datetime.date.today().isoformat()
    urls = [SITE] + [SITE + v[0] for v in PAGES.values() if v[3]]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += ["  <url><loc>%s</loc><lastmod>%s</lastmod></url>" % (u, today) for u in urls]
    xml.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write("\n".join(xml) + "\n")
    print("pages:", len(PAGES), "sitemap urls:", len(urls))


if __name__ == "__main__":
    main()
