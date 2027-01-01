#!/usr/bin/env python3
"""Inventory legal pages and spot-check required disclosures on the branch."""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEED = [
    ("about", ["Joshua Israel Ventures LLC", "nominatively"]),
    ("privacy", ["Google Analytics 4", "Cloudflare Web Analytics", "LEGAL_HOLD_ADSENSE", "Global Privacy Control", "page_location"]),
    ("terms", ["Joshua Israel Ventures LLC", "not a promise"]),
    ("disclaimer", ["No guarantee of fit", "nominative"]),
    ("ad-disclosure", ["no affiliate links", "LEGAL_HOLD_ADSENSE"]),
    ("copyright", ["DMCA", "joshuaofisrael@gmail.com"]),
    ("image-policy", ["AI-generated", "do not display HP, Canon, Epson, or Brother logos"]),
    ("methodology", ["Finder search", "No guarantee of fit"]),
    ("contact", ["joshuaofisrael@gmail.com"]),
]

bad = 0
print("legal_pages_present")
for name, needles in NEED:
    path = os.path.join(ROOT, name, "index.html")
    if not os.path.isfile(path):
        print("MISSING", name)
        bad += 1
        continue
    h = open(path, encoding="utf-8").read()
    for n in needles:
        if n not in h:
            print("missing-text", name, n)
            bad += 1
    print("ok", name)

# Affiliate / adsense network scripts
for f in glob.glob(ROOT + "/**/*.html", recursive=True):
    if "/_build/" in f:
        continue
    h = open(f, encoding="utf-8").read()
    if re.search(r"amazon\.com|amzn\.to|[?&]tag=|ascsubtag", h, re.I):
        print("affiliate", os.path.relpath(f, ROOT))
        bad += 1
    if "pagead2.googlesyndication.com" in h or "adsbygoogle" in h:
        print("adsense-script", os.path.relpath(f, ROOT))
        bad += 1

# Brand logo images should not exist as OEM marks
for name in ("hp-logo", "canon-logo", "epson-logo", "brother-logo"):
    hits = glob.glob(ROOT + f"/**/*{name}*", recursive=True)
    if hits:
        print("oem-logo-file", hits)
        bad += 1

ads = open(os.path.join(ROOT, "ads.txt"), encoding="utf-8").read().strip()
if ads:
    print("ads-txt-not-empty")
    bad += 1
else:
    print("ads-txt-empty ok")

print("issues", bad)
sys.exit(1 if bad else 0)
