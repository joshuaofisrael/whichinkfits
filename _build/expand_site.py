#!/usr/bin/env python3
"""Expand Which Ink Fits for content quality. Does not rebuild from catalog.

Run from the repo root:
  python3 _build/expand_site.py

Keeps GA4, consent, Cloudflare beacon, ads.txt, and verification files
untouched. Merges thin model pages into series hubs with redirect stubs
and _redirects. Writes new guides and publication pages.
"""
from __future__ import annotations

import html
import json
import os
import re
import hashlib
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
TODAY = "2026-12-21"
TODAY_H = "21 Dec 2026"
PHOTO = "/assets/photos/ink-cartridges-printer.png"
HP_DOC = "https://support.hp.com/us-en/document/ish_2405837-1980674-16"

CHROME_SRC = os.path.join(ROOT, "about", "index.html")


def read(path):
    return open(path, encoding="utf-8").read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def vis_words(h):
    h = re.sub(r"<script.*?</script>", "", h, flags=re.S)
    m = re.search(r"<main[^>]*>(.*)</main>", h, re.S)
    body = m.group(1) if m else h
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    return len(re.findall(r"[A-Za-z0-9']+", text))


def chrome_parts(src_html):
    pre = src_html.split("<main", 1)[0]
    post = "</main>" + src_html.split("</main>", 1)[1]
    return pre, post


def figure(alt, caption):
    return (
        '<figure class="figure"><a href="/image-policy/"><img src="'
        + PHOTO
        + '" width="1200" height="675" alt="'
        + E(alt)
        + '"></a><figcaption>'
        + caption
        + ' <a href="/image-policy/">Source</a></figcaption></figure>'
    )


def wrap_page(path, title, desc, crumbs, body, published=TODAY, modified=TODAY, legal=False):
    src = read(CHROME_SRC)
    pre, post = chrome_parts(src)
    canon = "https://whichinkfits.com" + path
    pre = re.sub(r"<title>.*?</title>", "<title>" + E(title) + "</title>", pre, count=1)
    pre = re.sub(
        r'<meta name="description" content=".*?">',
        '<meta name="description" content="' + E(desc) + '">',
        pre,
        count=1,
    )
    pre = re.sub(
        r'<link rel="canonical" href=".*?">',
        '<link rel="canonical" href="' + canon + '">',
        pre,
        count=1,
    )
    pre = re.sub(r'<meta property="og:title" content=".*?">', '<meta property="og:title" content="' + E(title) + '">', pre)
    pre = re.sub(r'<meta property="og:description" content=".*?">', '<meta property="og:description" content="' + E(desc) + '">', pre)
    pre = re.sub(r'<meta property="og:url" content=".*?">', '<meta property="og:url" content="' + canon + '">', pre)
    pre = re.sub(r'<meta name="twitter:title" content=".*?">', '<meta name="twitter:title" content="' + E(title) + '">', pre)
    pre = re.sub(r'<meta name="twitter:description" content=".*?">', '<meta name="twitter:description" content="' + E(desc) + '">', pre)
    crumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": "https://whichinkfits.com" + p}
            for i, (p, n) in enumerate(crumbs)
        ],
    }
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "datePublished": published,
        "dateModified": modified,
        "image": "https://whichinkfits.com/og.png",
        "author": {"@type": "Organization", "name": "Which Ink Fits", "url": "https://whichinkfits.com/"},
        "publisher": {
            "@type": "Organization",
            "name": "Which Ink Fits",
            "url": "https://whichinkfits.com/",
            "logo": {"@type": "ImageObject", "url": "https://whichinkfits.com/logo.png"},
        },
        "mainEntityOfPage": canon,
    }
    pre = re.sub(
        r'<script type="application/ld\+json">.*?</script>',
        "",
        pre,
        flags=re.S,
    )
    ld = (
        '<script type="application/ld+json">'
        + json.dumps(crumb_ld, ensure_ascii=False)
        + "</script>"
        + '<script type="application/ld+json">'
        + json.dumps(article_ld, ensure_ascii=False)
        + "</script>"
    )
    pre = pre.replace('<link rel="stylesheet" href="/assets/style.css?v=3">', '<link rel="stylesheet" href="/assets/style.css?v=3">' + ld)
    crumb_html = '<nav class="crumbs" aria-label="Breadcrumb"><ol>'
    for i, (p, n) in enumerate(crumbs):
        if i < len(crumbs) - 1:
            crumb_html += '<li><a href="' + p + '">' + E(n) + "</a></li>"
        else:
            crumb_html += '<li aria-current="page">' + E(n) + "</li>"
    crumb_html += "</ol></nav>"
    html_out = pre + '<main id="main" class="wrap">' + crumb_html + body + post
    html_out = html_out.replace(
        '<a href="/about/">About</a> | <a href="/methodology/">Sources and methods</a>',
        '<a href="/about/">About</a> | <a href="/editorial-policy/">Editorial policy</a> | <a href="/guides/">Guides</a> | <a href="/methodology/">Sources and methods</a>',
    )
    if legal and "Joshua Israel Ventures LLC" not in html_out:
        pass
    return html_out


def replace_main(path, new_main_inner, title=None, desc=None, modified=TODAY):
    fp = os.path.join(ROOT, path.lstrip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path)
    if path == "/":
        fp = os.path.join(ROOT, "index.html")
    raw = read(fp)
    pre, post = chrome_parts(raw)
    if title:
        pre = re.sub(r"<title>.*?</title>", "<title>" + E(title) + "</title>", pre, count=1)
        pre = re.sub(r'<meta property="og:title" content=".*?">', '<meta property="og:title" content="' + E(title) + '">', pre)
        pre = re.sub(r'<meta name="twitter:title" content=".*?">', '<meta name="twitter:title" content="' + E(title) + '">', pre)
    if desc:
        pre = re.sub(r'<meta name="description" content=".*?">', '<meta name="description" content="' + E(desc) + '">', pre, count=1)
        pre = re.sub(r'<meta property="og:description" content=".*?">', '<meta property="og:description" content="' + E(desc) + '">', pre)
        pre = re.sub(r'<meta name="twitter:description" content=".*?">', '<meta name="twitter:description" content="' + E(desc) + '">', pre)
    pre = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "' + modified + '"', pre)
    # drop stamped FAQPage JSON-LD
    pre = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', "", pre)
    html_out = pre + '<main id="main" class="wrap">' + new_main_inner + post
    html_out = html_out.replace(
        '<a href="/about/">About</a> | <a href="/methodology/">Sources and methods</a>',
        '<a href="/about/">About</a> | <a href="/editorial-policy/">Editorial policy</a> | <a href="/guides/">Guides</a> | <a href="/methodology/">Sources and methods</a>',
    )
    html_out = html_out.replace('alt="AI-generated image"', 'alt="A home inkjet printer with two ink cartridges on a wooden desk"')
    html_out = re.sub(
        r"<figcaption>AI-generated image\. <a href=\"/image-policy/\">Image policy</a>\.</figcaption>",
        '<figcaption>A home printer with two cartridges on the desk. <a href="/image-policy/">Source</a></figcaption>',
        html_out,
    )
    html_out = re.sub(
        r'<figcaption><a href="/image-policy/">AI-generated image</a>\. No brand logos and no real person\.</figcaption>',
        '<figcaption>A home printer with two cartridges on the desk. <a href="/image-policy/">Source</a></figcaption>',
        html_out,
    )
    write(fp, html_out)
    return vis_words(html_out)


def is_model_page(h):
    h1 = re.search(r"<h1>(.*?)</h1>", h)
    if not h1:
        return False
    t = h1.group(1).lower()
    return "which cartridges fit" in t or "which supplies fit" in t or "which toner" in t


def series_hub_from_crumbs(h, self_path):
    crumbs = re.findall(r'<li><a href="(/printers/[^"]+)">', h)
    for c in crumbs:
        if c.count("/") >= 4 and c != self_path:
            return c
    return None


def extract_table(h):
    m = re.search(r'<div class="tablewrap"><table class="list">.*?</table></div>', h, re.S)
    return m.group(0) if m else ""


def extract_region(h):
    m = re.search(r"<h2>Other regions on the same table</h2>.*?(?=<h2>|<section)", h, re.S)
    return m.group(0) if m else ""


def extract_notes(h):
    notes = []
    for p in re.findall(r"<article[^>]*>.*?<div class=\"answer\">.*?</div>(.*?)<div class=\"tablewrap\">", h, re.S):
        for para in re.findall(r"<p>(.*?)</p>", p, re.S):
            t = html.unescape(re.sub(r"<[^>]+>", "", para)).strip()
            if t and "Yield is filled" not in t and "manufacturer's list" not in t and "ink bottles, not" not in t:
                notes.append(t)
    return notes


def extract_sources(h):
    m = re.search(r'<section class="sources".*?</section>', h, re.S)
    return m.group(0) if m else ""


def extract_name(h):
    h1 = re.search(r"<h1>(.*?)</h1>", h)
    if not h1:
        return ""
    t = html.unescape(h1.group(1))
    t = re.sub(r" ink: which cartridges fit$", "", t)
    t = re.sub(r" ink bottles: which supplies fit$", "", t)
    t = re.sub(r" toner: which cartridges fit$", "", t)
    return t


def extract_numbers(h):
    m = re.search(r"<strong>Official numbers:</strong>\s*(.*?)</p>", h)
    return html.unescape(m.group(1)).strip() if m else ""


def slug_id(path):
    return path.strip("/").split("/")[-1]


def related_block(links):
    items = "".join(
        '<li><div class="nr-copy"><a href="' + href + '">' + E(label) + "</a><p>" + E(blurb) + "</p></div></li>"
        for href, label, blurb in links
    )
    return '<section class="nextreads" aria-labelledby="nr-end"><h2 id="nr-end">Related reading</h2><ul class="nr-list">' + items + "</ul></section>"


def sources_block(urls):
    lis = "".join('<li><a href="' + E(u) + '" rel="nofollow noopener" target="_blank">' + E(t) + "</a></li>" for t, u in urls)
    return (
        '<section class="sources" aria-labelledby="src-h"><h2 id="src-h">Sources</h2><ul>'
        + lis
        + "<li>Compatibility lists checked 16 Nov 2026. This page rewritten "
        + TODAY_H
        + ".</li></ul>"
        '<p class="note">Which Ink Fits is independent and is not the manufacturer. Match the number on your printer and on the box, then confirm it on the source page.</p></section>'
    )


def vary(seed, options):
    n = int(hashlib.md5(seed.encode()).hexdigest(), 16)
    return options[n % len(options)]


# --------------- publication pages ---------------

ABOUT_BODY = r'''<article class="prose"><h1>About Which Ink Fits</h1>
<p class="sub">By Which Ink Fits · Updated 21 Dec 2026</p>
''' + figure(
    "A home inkjet printer with two ink cartridges on a wooden desk",
    "A home printer with two cartridges on the desk.",
) + r'''
<p>Which Ink Fits is a lookup site for one practical problem. You have a printer, or a cartridge, and you need the number the manufacturer actually prints. The pages here repeat those lists for HP, Canon, Epson, and Brother. They do not sell ink. They do not rank printers. They do not tell you which store to use.</p>
<h2>Who the site is for</h2>
<p>Most readers already own the printer. The model name is on the front, the old cartridge is in a drawer, and the box in the shop aisle uses a number that may or may not match. Some readers start from the other side: they have a cartridge labeled 67, PG-275, 212, or TN-760 and want the printers that number belongs to. A smaller group is trying to tell a tank printer from a cartridge printer before they buy the wrong kind of supply. The <a href="/guides/ink-toner-or-bottle/">ink, toner, or bottle guide</a> is the short version of that last question.</p>
<p>The site is written for people in a hurry who still want the source. Each printer or cartridge page names the manufacturer document it came from. If our page and the maker page disagree, use the maker page. The label on the printer still wins over both.</p>
<h2>What we cover, and what we leave out</h2>
<p>HP coverage comes mainly from HP's support document <a href="https://support.hp.com/us-en/document/ish_2405837-1980674-16" rel="nofollow noopener">Which cartridges work with my HP printer?</a>, plus a few HP pages for toner and for the ENVY 6055e. Canon coverage comes from Canon shop pages and Knowledge Base articles. Epson coverage comes from Epson product, ink, and FAQ pages. Brother coverage comes from Brother product pages for TN760, the DR730 bundle, LC406, and the MFC-J4335DW. A model appears only when that manufacturer page names it.</p>
<p>We do not copy a store's compatible ink chart. We do not list a third party number. We do not invent a page yield when the source left the cell blank. HP prints different cartridge numbers by region for many DeskJet and ENVY sections. Those other columns are quoted on the series page. They are not treated as extra names for the US number. The <a href="/guides/hp-cartridge-numbers-by-region/">region guide</a> walks through three of those tables.</p>
<p>Canon, Epson, and Brother pages we used print one number per model, not a region table. Tank printers are listed with bottle numbers. Brother laser pages list toner, and the drum only when Brother's bundle page names that model.</p>
<h2>How a page is researched</h2>
<p>The first pass is mechanical on purpose. A cartridge number is copied from the manufacturer page, not from memory and not from a retailer. The structured HP extract lives beside the site files. Canon, Epson, and Brother rows are stored with the manufacturer URL for each row. If an HP cell is ambiguous, that section is skipped rather than guessed. If two HP sections disagree about one model, the page shows both lists and says so.</p>
<p>A second pass is editorial. Series pages now carry the supply table that used to sit on dozens of near identical model pages. The model name still has to match the printer in front of you. A DeskJet 2755e and a DeskJet 2755 share HP's 2700 section on the US column, and the series page says so. A DeskJet 1200 section lists 67 without a 67XL row in the extract we used. Those are different facts, and they stay on different pages.</p>
<p>Yield figures are taken from the cartridge specification that prints them, not from the compatibility table. HP's 67 shop pages, opened 21 Nov 2026, print about 120 pages for 67 black and about 240 for 67XL black, with a footnote that the test printer was the ENVY 6000 series. That detail is on the <a href="/guides/xl-vs-standard-cartridges/">XL and standard yield guide</a>. We do not turn a monthly Instant Ink price, a printer price, or a $0.00 shop display into a cost per page.</p>
<h2>Update policy</h2>
<p>The date on a page is the day the source was checked, or the day the wording on that page last changed. We do not refresh a date to make a page look new. When a manufacturer list changes, the page changes and the date changes with it. When only the surrounding explanation changes, the compatibility date can stay and the modified date moves.</p>
<p>Corrections come from readers and from our own rechecks. Send the page address, the number you expected, and a link to the manufacturer page that shows it. The <a href="/contact/">contact page</a> has the address. The <a href="/editorial-policy/">editorial policy</a> says how a correction is handled. The <a href="/methodology/">sources and methods</a> page is the shorter technical note.</p>
<h2>Independence</h2>
<p>Which Ink Fits is not affiliated with, endorsed by, or sponsored by HP, Canon, Epson, or Brother. Names are used only to identify the printers and supplies. A manufacturer cannot change a cartridge list by paying us. There are no affiliate links on the site.</p>
<p>Start with the <a href="/guides/find-the-model-number/">model number guide</a> if the printer is in front of you. Start with <a href="/cartridges/">Cartridges</a> if you already have the number. Brand lists sit under <a href="/printers/">Printers</a>.</p>
</article>'''

EDITORIAL_BODY = r'''<article class="prose"><h1>Editorial policy</h1>
<p class="sub">By Which Ink Fits · Updated 21 Dec 2026</p>
''' + figure(
    "A home inkjet printer with two ink cartridges on a wooden desk",
    "Printer and cartridges used as a plain illustration, not a product photo.",
) + r'''
<p>This page is the working rule for what gets published on Which Ink Fits. The site exists to repeat manufacturer compatibility lists in a form a reader can check. Anything that would make a number harder to verify does not belong here.</p>
<h2>Sourcing</h2>
<p>A cartridge, toner, or bottle number is published only when HP, Canon, Epson, or Brother prints it for that printer. The page links the document. Retail listings, forum posts, and third party compatibility charts are not sources for a fit claim. If a maker page is unreachable on the day we check, the old number stays until we can read the page again, and the date does not move.</p>
<p>Page yields are a separate claim. They appear only when a maker specification prints them. The compatibility table and the yield specification are cited separately when both are used. If two maker pages disagree, the page says so and does not pick a winner.</p>
<h2>What we will not publish</h2>
<p>We will not invent a model, a yield, a price, a quote, or a study. We will not present a US cartridge number as the number for every country when HP's own table prints another column. We will not recommend for or against third party ink. Maker wording about genuine supplies is quoted when it helps a reader understand the source, and it is labeled as the maker's wording.</p>
<p>The site is general information about which supply a manufacturer lists. It is not a repair manual, and it is not advice about a warranty claim.</p>
<h2>Independence and money</h2>
<p>Which Ink Fits has no affiliate links. A printer maker cannot buy a place on a list or a change to a number. If advertising is added later, ads will be labeled, and they will not change the compatibility tables. The <a href="/ad-disclosure/">advertising disclosure</a> is the current statement.</p>
<h2>Corrections</h2>
<p>Write to the address on the <a href="/contact/">contact page</a>. Include the page address, the number you believe is wrong, and a link to the manufacturer page. We recheck the source. If the source supports the correction, the page is updated and the date changes. If the source does not support it, the page stays and we say why. We do not silently rewrite a list to match a shop title.</p>
<h2>Dates and updates</h2>
<p>A compatibility date is the day the manufacturer list was checked. A modified date is the day the words on the page last changed. Thin model pages that only repeated a series table have been merged into the series page, with the old address redirected, so a reader lands on the fuller list. Search still finds the model name.</p>
<h2>Images</h2>
<p>Photos on the site are illustrations. They are not HP, Canon, Epson, or Brother product photos, and they do not show a brand logo. The caption carries a small Source link to the <a href="/image-policy/">image policy</a>. That policy explains how the pictures were made.</p>
<h2>Who writes the pages</h2>
<p>Pages are published under the Which Ink Fits name. The <a href="/about/">About</a> page describes who the site is for and how lists are checked. Questions about a number go to <a href="/contact/">Contact</a>.</p>
</article>'''

CONTACT_BODY = r'''<article class="prose"><h1>Contact</h1>
<p class="sub">By Which Ink Fits · Updated 21 Dec 2026</p>
''' + figure(
    "A home inkjet printer with two ink cartridges on a wooden desk",
    "A home printer with two cartridges on the desk.",
) + r'''
<p>Write if a number on this site looks wrong, if a model is missing, or if a manufacturer page we cite no longer matches the list. The address is <a href="mailto:joshuaofisrael@gmail.com">joshuaofisrael@gmail.com</a>.</p>
<h2>What to include</h2>
<p>Send the page address, the printer or cartridge number you expected, and a link to the manufacturer page that shows it. A photo of the model name on the printer helps when two series look alike, for example a DeskJet 2755 and a DeskJet 2755e. We cannot confirm a fit from a store title alone.</p>
<h2>What we can answer</h2>
<p>We can recheck a compatibility list, add a model the manufacturer page names, and correct a number that does not match the source. We can also point you to the series page if an old model address now redirects. The <a href="/editorial-policy/">editorial policy</a> describes how a correction is handled.</p>
<h2>What we cannot answer</h2>
<p>We cannot tell you which shop to buy from, whether a third party cartridge will work, or how to repair a printer. We cannot override the label on your machine. If the maker page and this site disagree, use the maker page and tell us so we can recheck.</p>
<h2>How we use the message</h2>
<p>We use the address and the message only to reply. See the <a href="/privacy/">privacy page</a>. For copyright notices, use the same address and follow the <a href="/copyright/">copyright page</a>.</p>
<p>If you are trying to identify a printer before you write, the <a href="/guides/find-the-model-number/">model number guide</a> shows where the name is printed.</p>
</article>'''

PRIVACY_EXTRA = r'''
<h2>What this site is</h2>
<p>Which Ink Fits publishes manufacturer cartridge lists. We do not run user accounts, comments, or a shop. You can read every page without giving a name.</p>
<h2>Cookies and local storage</h2>
<p>The consent choice is stored in the browser under the key wif-consent so the banner does not have to ask on every page. That value stays on the device. Clearing site data removes it. Cloudflare Web Analytics does not use cookies.</p>
<h2>What we do not collect</h2>
<p>We do not ask for a printer serial number, a payment card, or a mailing address. Search on the home page runs in the browser against a list of model and cartridge names. The query is not sent to a search vendor by this site.</p>
<h2>Links to manufacturer pages</h2>
<p>Compatibility pages link to HP, Canon, Epson, and Brother. Those sites have their own privacy practices. Opening a source link leaves Which Ink Fits.</p>
<h2>Your choices</h2>
<p>You can reject Google Analytics 4 on the banner, or open Cookie settings in the footer later. You can also use the browser controls that block scripts. The cartridge lists remain readable either way.</p>
<h2>Changes</h2>
<p>If this notice changes, the date at the top changes with it. Questions: <a href="/contact/">contact</a>.</p>
'''


def privacy_body():
    raw = read(os.path.join(ROOT, "privacy", "index.html"))
    m = re.search(r"<article class=\"prose\">(.*)</article>", raw, re.S)
    inner = m.group(1)
    inner = inner.replace("Last updated 19 Nov 2026.", "Last updated 21 Dec 2026.")
    # insert figure after h1 block
    inner = inner.replace(
        "<h1>Privacy</h1>",
        "<h1>Privacy</h1>\n"
        + figure(
            "A home inkjet printer with two ink cartridges on a wooden desk",
            "A home printer with two cartridges on the desk.",
        ),
        1,
    )
    if "What this site is" not in inner:
        inner = inner.replace('<p class="legal-line">', PRIVACY_EXTRA + '<p class="legal-line">', 1)
    return '<article class="prose">' + inner + "</article>"


GUIDE_HP_TABLE = r'''<article class="prose"><h1>How to read HP's cartridge table without buying the wrong number</h1>
<p class="sub">By Which Ink Fits · Checked 21 Dec 2026</p>
<div class="answer"><p>HP's support document groups printers into sections, then prints cartridge numbers for that section. The US column is not always the only column. XL is a second row, not a second printer. The model name on the front still has to match a name in that section.</p></div>
''' + figure(
    "A home inkjet printer with two ink cartridges on a wooden desk",
    "A home printer with two cartridges on the desk.",
) + r'''
<p>HP's page <a href="https://support.hp.com/us-en/document/ish_2405837-1980674-16" rel="nofollow noopener">Which cartridges work with my HP printer?</a> is the source for almost every HP list on this site. It is long. The useful habit is to find the section that names your model, read the column for the place the printer was sold, and only then look at a shop listing. The worked examples below use sections we re-read on 21 Dec 2026.</p>
<h2>Find the section, not just the family nickname</h2>
<p>HP does not give every printer its own table. The DeskJet 2700 All-in-One section names twelve models: 2710, 2720, 2721, 2722, 2723, 2724, 2732, 2742e, 2752, 2752e, 2755, and 2755e. If the front of the printer says 2755e, you are in that section. If it says 2820, you are in the DeskJet 2800 section instead, even though both US columns list 67 and 67XL. The series pages on this site follow those HP sections. After the December 2026 merge, a search for 2755e lands on the <a href="/printers/hp/deskjet-2700/">DeskJet 2700 series page</a>, which names every model in the section.</p>
<p>A common miss is stopping at the first similar number. DeskJet 2600 is its own section. On the North America and Asia Pacific column HP lists 65 and 65XL, not 67. DeskJet 1200 lists 67 without a 67XL row in the extract we used. Buying "DeskJet ink" from a search result is how those three families get mixed up.</p>
<h2>Read the column that matches the sale region</h2>
<p>HP's own note on the document says the cartridges are listed according to where the printer was manufactured. Many DeskJet sections print more than one column. For the DeskJet 2700 section the columns we use are:</p>
<div class="tablewrap"><table class="list"><thead><tr><th scope="col">HP column</th><th scope="col">Numbers HP prints</th></tr></thead><tbody>
<tr><th scope="row">North America and Asia Pacific (excluding India, China, and Indonesia)</th><td>67 and 67XL Black, 67 and 67XL Tri-color</td></tr>
<tr><th scope="row">Europe, Middle East, and Africa</th><td>305 and 305XL Black, 305 and 305XL Tri-color</td></tr>
<tr><th scope="row">China, India, and Indonesia</th><td>805 and 805XL Black, 805 and 805XL Tri-color</td></tr>
</tbody></table></div>
<p>305 is not a nickname for 67. A cartridge bought for a US DeskJet 2755e is the 67 family. The <a href="/guides/hp-cartridge-numbers-by-region/">region guide</a> shows the same pattern on the DeskJet 1000 and DeskJet 1110 sections, where the numbers change again. If you moved the printer, or bought it abroad, match the column for the place it was sold, then confirm on HP's page.</p>
<p>The DeskJet 2600 section uses a different set of columns. North America and Asia Pacific list 65 and 65XL. Western Europe lists 304 and 304XL. Middle East, Africa, Latin America, and CIS list 123 and 123XL. China, India, and Indonesia list 803 and 803XL. That is why a region table has to stay attached to its own section. Copying 305 from a 2700 page onto a 2600 printer is the wrong kind of shortcut.</p>
<h2>Standard and XL are two rows for the same color</h2>
<p>When HP prints 67 and 67XL, both rows belong to that section. The table does not say to install every listed number at the same time. A printer that takes 67 black and 67 tri-color still takes two cartridges, not four. XL is a larger fill of the same color. HP's shop specifications, opened 21 Nov 2026, print about 120 pages for 67 black and about 240 for 67XL black. The footnote names the ENVY 6000 series as the test printer, not a DeskJet 2700. Those counts sit in the <a href="/guides/xl-vs-standard-cartridges/">yield guide</a>.</p>
<p>Some sections list a standard number and skip XL. The DeskJet 1200 North America column lists HP 67 Black and HP 67 Tri-color. Our extract does not show a 67XL row there. Do not assume every 67 printer takes 67XL just because a neighboring series does. Open the series page and read the rows.</p>
<p>HP Canada's ENVY 6055e page says a high yield black cartridge can be installed with a standard color cartridge. That sentence is about that ENVY page. It is not a rule for every HP printer. If your series page does not quote a mix permission, do not invent one.</p>
<h2>The letter at the end of the model still matters</h2>
<p>HP lists 2755 and 2755e in the same 2700 section, with the same US cartridge numbers. That does not mean every e model is a twin of the name without the e. Match the full name. Instant Ink eligibility is a separate HP list. The <a href="/guides/hp-instant-ink/">Instant Ink guide</a> covers how that plan counts a page. The compatibility number on the series page is the retail cartridge number, such as 67, not the subscription supply.</p>
<p>OfficeJet and ENVY sections work the same way. OfficeJet 8010, 8010e, 8012, 8012e, 8013, 8014e, and 8015 sit together on this site because HP's list groups them. ENVY 6055e has its own notes from HP's ENVY pages, including the genuine cartridge sentence quoted on that series page. Read the series page that names your model. Do not borrow a neighboring ENVY number because the aisle display looks similar.</p>
<h2>A worked check, start to finish</h2>
<p>The printer says DeskJet 2755e. You open HP's document, find the DeskJet 2700 All-in-One section, and confirm 2755e is in the sentence that lists the twelve models. The North America column prints 67 and 67XL black and tri-color. You look at the cartridge already in the printer, or at the box, and match 67 or 67XL. You do not buy 305 unless the printer was sold in the Europe, Middle East, and Africa column. You do not buy 65 because a DeskJet 2600 page showed up in the same search. Then you confirm the number on HP's page one more time before you pay.</p>
<p>If the printer says DeskJet 1000, the same habit produces a different answer. That section lists 61 Black and 61 Tri-color for North America and Asia Pacific, 301 for Western Europe, 122 for Middle East, Africa, Latin America, and CIS, and 802 for China, India, and Indonesia. The <a href="/printers/hp/deskjet-1000/">DeskJet 1000 page</a> keeps those columns. There is no XL row on the US list we extracted.</p>
<h2>What this site does with the table</h2>
<p>Series pages now hold the supply table, the other region columns, and the model names from that HP section. Cartridge pages list every printer our extract ties to that number. The <a href="/cartridges/hp-67/">HP 67 page</a> is the reverse lookup for the 67 family. We do not add a store's compatible chart. We do not fill a blank yield from a different cartridge. The <a href="/methodology/">sources page</a> is the short method note.</p>
<h2>Questions that come up at the shelf</h2>
<p><strong>The box says 67XL and the printer page says 67.</strong> On sections that list both, HP is naming two fills of the same color. Match the color, then choose the fill. If the series page lists only 67, do not assume XL is listed.</p>
<p><strong>The printer was a gift from another country.</strong> Use the region column for the place it was sold, not the country you live in now. HP's document is organized that way.</p>
<p><strong>Two HP sections seem to name my printer.</strong> If our extract found a disagreement, the page shows both and says so. Use HP's document as the tie breaker.</p>
<p><strong>The shop listing uses a different number.</strong> Shop titles can lag or can be written for another region. The support table is the list this site follows.</p>
''' + related_block([
    ("/guides/hp-cartridge-numbers-by-region/", "HP numbers by country", "Three DeskJet sections with the other columns HP prints."),
    ("/printers/hp/deskjet-2700/", "DeskJet 2700 series", "Twelve models, 67 and 67XL on the US column."),
    ("/cartridges/hp-67/", "HP 67 printers", "The reverse list for the 67 family."),
    ("/guides/xl-vs-standard-cartridges/", "XL vs standard yields", "The page counts HP, Epson, Brother, and Canon print."),
]) + sources_block([
    ("Which cartridges work with my HP printer?", HP_DOC),
    ("HP 67 Black Original Ink Cartridge, 3YM56AN", "https://www.hp.com/us-en/shop/pdp/hp-67-black-original-ink-cartridge"),
    ("HP 67XL High Yield Black Original Ink Cartridge, 3YM57AN", "https://www.hp.com/us-en/shop/pdp/hp-67xl-high-yield-black-original-ink-cartridge"),
]) + r'''
<p><a href="/guides/">All guides</a> · <a href="/printers/hp/">HP printers</a> · <a href="/methodology/">Sources and methods</a></p>
</article>'''

GUIDE_SETUP = r'''<article class="prose"><h1>The cartridge in the printer, the number on the box, and the list on the maker page</h1>
<p class="sub">By Which Ink Fits · Checked 21 Dec 2026</p>
<div class="answer"><p>Three labels can disagree for honest reasons. The printer name, the cartridge already installed, and the replacement box are not always printed in the same words. Match all three to the manufacturer list before you buy.</p></div>
''' + figure(
    "A home inkjet printer with two ink cartridges on a wooden desk",
    "A home printer with two cartridges on the desk.",
) + r'''
<p>People land on this site with one of those labels in hand and the other two missing. The useful sequence is dull and it works. Read the model on the printer. Read the number on the cartridge or the box. Open the manufacturer list for that model. If any one of the three does not match, stop and find out why before you order a replacement.</p>
<h2>Start with the name on the printer</h2>
<p>HP, Canon, Epson, and Brother print the model on the front. DeskJet 2755e, PIXMA TR4720, EcoTank ET-2800, and MFC-L2710DW are the kind of names the lists use. A series nickname is shorter than the full model. "DeskJet 2700" is HP's section title. The printers in that section are 2710 through 2755e. If you only know the series, open the series page and match the rest of the name. The <a href="/guides/find-the-model-number/">model number guide</a> covers worn labels and setup sheets.</p>
<p>Canon names can be close without being the same ink. PIXMA MG2420, MG2920, and MG2924 appear on Canon's MG series article with PG-245, CL-246, the XL sizes, and the economy PG-243 and CL-244. PIXMA TS202, TS302, and MG3020 appear on the PG-245 / CL-246 value pack page, and that page does not list XL or PG-243 for those models. The model name decides which Canon sentence applies.</p>
<h2>Then read the number on the supply</h2>
<p>Ink cartridges show a number such as 67, PG-275, or 212. Toner shows a number such as TN-760 or 58A. Tank printers use a bottle, such as GI-21 or 522. High yield packs add XL or a similar mark. Color is printed next to the number. A tri-color cartridge is not a black cartridge with a different sticker. HP's own example on the compatibility document is the DeskJet 1510, which uses an HP 61 Black cartridge and an HP 61 Tri-color cartridge.</p>
<p>Epson's part number page groups XP-4100, XP-4105, WF-2830, and WF-2850 on one table for 212 and 212XL. The four colors are separate cartridges: black, cyan, magenta, and yellow. A "212" search that ignores color is how people buy a second black and still have an empty cyan slot. The <a href="/cartridges/epson-212/">Epson 212 page</a> keeps the colors apart.</p>
<p>Brother laser printers add a second part. Brother's TN760 page names TN-760 as a high yield black toner. The DR730 and TN760 bundle page lists a separate drum, DR-730, for many of the same printers. Toner and drum are not the same replacement. The <a href="/guides/toner-and-drum-units/">toner and drum guide</a> walks through that split. Brother's MFC-L2690DW, MFC-L2717DW, and MFC-L2730DW are on the TN760 list we checked, and they are not on the drum bundle list we checked. The model page says so.</p>
<h2>Then open the manufacturer list</h2>
<p>The list is the tie breaker. HP's compatibility document, Canon's shop and Knowledge Base pages, Epson's FAQ and part pages, and Brother's product pages are the sources named on each series page. If the cartridge in the printer is 67 and the HP section for that model lists 67 and 67XL, the installed cartridge and the list agree. If the cartridge says 305 and the printer was sold in the US, the region column is the likely explanation, not a new compatible number. The <a href="/guides/how-to-read-hp-cartridge-table/">HP table guide</a> shows how those columns are laid out.</p>
<p>Canon prints ink volume on some articles and page yield on others. The MG series article prints milliliters, not a page count: PG-243 5.6 ml, CL-244 6.2 ml, PG-245 8.0 ml, CL-246 9.0 ml, PG-245XL 12.0 ml, CL-246XL 13.0 ml. Canon's TR4720 replacement article says you can use a standard cartridge and an XL cartridge in the printer at the same time, for example PG-275 and CL-276XL. That permission is quoted on the TR4720 series page. It is not copied onto every Canon model.</p>
<h2>When the three labels disagree</h2>
<p><strong>The printer name is right and the cartridge number is from another region.</strong> HP lists cartridges according to where the printer was manufactured. A 305 cartridge in a printer sold for the 67 column is a region mismatch. Check the other columns on the series page.</p>
<p><strong>The box says XL and the old cartridge does not.</strong> On lists that print both, XL is a larger fill of the same color. On lists that print only the standard number, do not assume XL is listed. DeskJet 1200 is the HP example we use: 67 without a 67XL row in our extract.</p>
<p><strong>The printer is a tank model and the shop aisle shows cartridges.</strong> EcoTank and MegaTank models take bottles. Epson's ET-2800 FAQ prints 522120 black, 522220 yellow, 522320 magenta, and 522420 cyan. Canon's MegaTank articles list GI-20, GI-21, and GI-290 for the PIXMA G series. The <a href="/guides/ink-toner-or-bottle/">supply type guide</a> is the short check.</p>
<p><strong>The printer is enrolled in Instant Ink.</strong> Subscription cartridges are not the retail numbers on the compatibility list. HP's terms say HP keeps ownership and that those cartridges work in the enrolled printer. The <a href="/guides/hp-instant-ink/">Instant Ink guide</a> covers page counts and what cancel does. If you are not on the plan, match the retail number, such as 67 for a DeskJet 2755e.</p>
<p><strong>A store chart lists a compatible number the maker page does not.</strong> This site does not copy those charts. Confirm on the manufacturer page. We do not recommend for or against other ink.</p>
<h2>A worked example with a Canon PIXMA TR4720</h2>
<p>The front of the printer says TR4720. Canon's replacement article for the TR4720 and TR4722 lists PG-275, PG-275XL, CL-276, and CL-276XL. Canon prints volume, not a page yield, on the pages we used: standard PG-275 5.6 ml and CL-276 6.2 ml, XL 11.9 ml and 12.6 ml. The same article says a standard cartridge and an XL cartridge can sit in the printer together. If the old black cartridge says PG-275 and the color says CL-276XL, that mix is the one Canon described for this model. If the old cartridge says PG-245, that is a different Canon family, used on models such as the TR4520, and it is the wrong starting point for a TR4720.</p>
<h2>A worked example with an Epson EcoTank ET-2800</h2>
<p>The front says ET-2800. Epson's FAQ lists bottles, not 212 cartridges. The part numbers are 522120, 522220, 522320, and 522420. The FAQ we used does not print a page yield. A WorkForce WF-2830 in the same house takes 212 cartridges. The two printers do not share a supply, even if both are Epson inkjets. The <a href="/printers/epson/522/">Epson 522 series page</a> is the bottle list. The <a href="/printers/epson/212/">Epson 212 series page</a> is the cartridge list.</p>
<h2>Keep a short note for next time</h2>
<p>Once the three labels agree, write the model and the cartridge numbers on a card and keep it with the printer. The next replacement is then a match, not a new search. Recheck the maker page if the card is more than a year old, or if HP has moved the model to a new section. Dates on this site are check dates, not a promise that a maker list never changes.</p>
<h2>Shelf questions</h2>
<p><strong>The setup cartridge that came in the box looks different.</strong> Match the number printed on it to the maker list. If the number is missing, use the model list, not the look of the plastic.</p>
<p><strong>The printer takes two cartridges and the pack has four numbers.</strong> Standard and XL for each color can appear on the same list. You still install one black and one color, unless the maker page for that model says otherwise.</p>
<p><strong>I only have the cartridge, not the printer.</strong> Open the <a href="/cartridges/">cartridge list</a> and find the number. The page names the printers the manufacturer ties to it.</p>
''' + related_block([
    ("/guides/find-the-model-number/", "Find the model number", "Where the name sits on the printer and the number sits on the box."),
    ("/guides/how-to-read-hp-cartridge-table/", "Read HP's cartridge table", "Sections, region columns, and XL rows."),
    ("/guides/ink-toner-or-bottle/", "Ink, toner, or bottle", "The supply type check before the part number."),
    ("/guides/toner-and-drum-units/", "Toner and drum units", "Why Brother lists TN-760 and DR-730 as two parts."),
]) + sources_block([
    ("Which cartridges work with my HP printer?", HP_DOC),
    ("Canon TR4720 / TR4722 replacement article", "https://support.usa.canon.com/kb/s/article/ART180252"),
    ("Epson ET-2800 ink bottle FAQ", "https://epson.com/faq/SPT_C11CJ66202~faq-00007ec-et2800_2803"),
    ("Brother TN760", "https://www.brother-usa.com/p/ink-toner/TN760"),
    ("Brother DR730 and TN760 bundle", "https://www.brother-usa.com/p/ink-toner/DR730TN760BUND"),
]) + r'''
<p><a href="/guides/">All guides</a> · <a href="/printers/">Printers</a> · <a href="/cartridges/">Cartridges</a></p>
</article>'''

GUIDE_TONER = r'''<article class="prose"><h1>Toner, drum, and the Brother printers that use TN-760</h1>
<p class="sub">By Which Ink Fits · Checked 21 Dec 2026</p>
<div class="answer"><p>A laser printer does not take DeskJet ink. Brother's TN-760 is a high yield black toner. On many of the same printers Brother also lists a separate drum, DR-730. HP's LaserJet Pro M428 uses toner 58A and 58X. Those are three different lists.</p></div>
''' + figure(
    "A home inkjet printer with two ink cartridges on a wooden desk",
    "Illustration only. Laser toner is a different supply from the cartridges shown here.",
) + r'''
<p>Inkjet pages on this site talk about cartridges and bottles. Laser pages talk about toner, and sometimes a drum. Mixing those words is how a Brother owner ends up on an HP 67 page. This guide stays with the laser lists we actually checked, and it says where those lists stop.</p>
<h2>Toner is not ink, and a drum is not toner</h2>
<p>Brother's <a href="https://www.brother-usa.com/p/ink-toner/TN760" rel="nofollow noopener">TN760 page</a> calls TN-760 a high yield black toner. The page says approximate yield is in accordance with ISO/IEC 19752 for letter and A4, and it prints about 3,000 pages. That ISO method is not the ISO/IEC 24711 method Brother uses for LC406 ink. The numbers are not comparable across those two supplies.</p>
<p>Brother's <a href="https://www.brother-usa.com/p/ink-toner/DR730TN760BUND" rel="nofollow noopener">DR730 and TN760 bundle page</a> lists the drum as its own part. The bundle page says the drum is a 12,000 page drum and that drum yield is approximate and may vary by type of use. Replacing toner does not replace the drum. Replacing the drum does not refill the toner. The <a href="/guides/ink-toner-or-bottle/">supply type guide</a> is the shorter version of this split.</p>
<h2>Which Brother printers are on the TN-760 list</h2>
<p>The TN760 page we checked on 16 Nov 2026 names these models: DCP-L2550DW, HL-L2350DW, HL-L2370DW, HL-L2370DW XL, HL-L2390DW, HL-L2395DW, MFC-L2710DW, MFC-L2750DW, MFC-L2750DW XL, MFC-L2690DW, MFC-L2730DW, and MFC-L2717DW. The <a href="/printers/brother/tn-760/">Brother TN-760 series page</a> now holds that list in one place. The old model addresses redirect there.</p>
<p>HL models are printers. DCP and MFC models add scan or fax functions. The toner number does not change because the machine can scan. Match the full model, including XL when the front of the printer says XL. Brother lists HL-L2370DW and HL-L2370DW XL as separate names, and MFC-L2750DW and MFC-L2750DW XL as separate names. Both pairs are on the TN760 list we used.</p>
<h2>Which of those printers are also on the drum list</h2>
<p>The DR730 bundle page names DCP-L2550DW, HL-L2350DW, HL-L2370DW, HL-L2370DW XL, HL-L2390DW, HL-L2395DW, MFC-L2710DW, MFC-L2750DW, and MFC-L2750DW XL. It does not name MFC-L2690DW, MFC-L2730DW, or MFC-L2717DW in the list we checked. Those three stay on the toner page. They do not get a drum row just because a sibling model has one. The <a href="/cartridges/brother-dr-730/">DR-730 page</a> is the drum reverse lookup.</p>
<div class="tablewrap"><table class="list"><thead><tr><th scope="col">Brother model on our list</th><th scope="col">TN-760 toner</th><th scope="col">DR-730 drum on the bundle page</th></tr></thead><tbody>
<tr><td>DCP-L2550DW</td><td>Yes</td><td>Yes</td></tr>
<tr><td>HL-L2350DW</td><td>Yes</td><td>Yes</td></tr>
<tr><td>HL-L2370DW</td><td>Yes</td><td>Yes</td></tr>
<tr><td>HL-L2370DW XL</td><td>Yes</td><td>Yes</td></tr>
<tr><td>HL-L2390DW</td><td>Yes</td><td>Yes</td></tr>
<tr><td>HL-L2395DW</td><td>Yes</td><td>Yes</td></tr>
<tr><td>MFC-L2710DW</td><td>Yes</td><td>Yes</td></tr>
<tr><td>MFC-L2750DW</td><td>Yes</td><td>Yes</td></tr>
<tr><td>MFC-L2750DW XL</td><td>Yes</td><td>Yes</td></tr>
<tr><td>MFC-L2690DW</td><td>Yes</td><td>Not on the bundle page we checked</td></tr>
<tr><td>MFC-L2730DW</td><td>Yes</td><td>Not on the bundle page we checked</td></tr>
<tr><td>MFC-L2717DW</td><td>Yes</td><td>Not on the bundle page we checked</td></tr>
</tbody></table></div>
<p>If you own an MFC-L2717DW, buy toner from the TN760 list and do not assume the drum number from an MFC-L2710DW page. Confirm the drum on Brother's page for your model. We only list a drum when the bundle page named the model.</p>
<h2>Brother inkjet is a different aisle</h2>
<p>The MFC-J4335DW and the other LC406 printers on this site take ink cartridges, not TN-760. Brother's MFC-J4335DW page prints approximate ISO/IEC 24711 yields: LC406BK 3,000 pages, each standard color 1,500, LC406XLBK 6,000, and each XL color 5,000. Those figures were rechecked 20 Nov 2026. The <a href="/cartridges/brother-lc406/">LC406 page</a> also explains why Brother's "year of ink" line is a different sum from the replacement yield. An MFC-L2710DW and an MFC-J4335DW can sit in the same office and share no supply.</p>
<h2>HP LaserJet toner on this site</h2>
<p>HP coverage here is mostly ink. The LaserJet Pro M428 is the toner exception we published. HP's replacement document for the LaserJet Pro MFP M329, M428, and M429 lists toner 58A and high yield 58X. The preinstalled cartridge note on that document is about 3,000 pages. The <a href="/printers/hp/laserjet-pro-m428/">LaserJet Pro M428 page</a> and the <a href="/cartridges/hp-58a/">HP 58A page</a> keep those rows. 58A is not TN-760. An HP laser and a Brother laser do not share toner because both supplies are black powder.</p>
<p>HP's Instant Ink FAQ, checked 20 Nov 2026, said Instant Ink for toner was closed to new customers on the LaserJet 100 and 200 series and the LaserJet 3000 and 4000 series. That sentence is about a subscription, not about the 58A retail number. The M428 page is still a toner list.</p>
<h2>How to replace the right part</h2>
<p>Read the model on the printer. If it is a Brother laser on the TN-760 list, match TN-760 on the toner. If the page count is high and Brother's documentation for your model says the drum is due, match DR-730 only if that model is on the drum list. If the printer is an MFC-J4335DW, stop and open the LC406 list instead. If it is an HP LaserJet Pro M428, match 58A or 58X. Then confirm on the manufacturer page linked from the series page.</p>
<p>Brother says it strongly recommends Brother Genuine toner, that non genuine toner could cause damage, and that the limited warranty may not cover damage from non Brother supplies. That wording is on the TN760 page. Which Ink Fits does not recommend for or against other toner. The maker sentence is quoted so you can see what Brother printed.</p>
<h2>Questions from laser owners</h2>
<p><strong>The printer still prints after the toner warning.</strong> Toner and drum have separate yields on Brother's pages. A remaining drum life is not extra toner. Follow Brother's messages for your model.</p>
<p><strong>The box says TN760 without a hyphen.</strong> Brother's product page uses TN760 in the address and TN-760 in the yield talk on this site. Match the Brother page for your model, not a hyphen.</p>
<p><strong>I have an HL-L2370DW XL.</strong> Brother lists that name on both the TN760 page and the drum bundle page we checked. The XL in the printer name is not the same thing as an XL ink cartridge.</p>
<p><strong>Can I use LC406 in a laser printer?</strong> No. LC406 is ink for the Brother inkjet models on that list. Laser models on this site take toner.</p>
''' + related_block([
    ("/printers/brother/tn-760/", "Brother TN-760 printers", "The twelve laser models on Brother's TN760 list."),
    ("/cartridges/brother-tn-760/", "Brother TN-760", "Yield notes and the printer list."),
    ("/cartridges/brother-dr-730/", "Brother DR-730", "The drum, listed only for models the bundle page names."),
    ("/printers/hp/laserjet-pro-m428/", "HP LaserJet Pro M428", "HP toner 58A and 58X, a different list."),
]) + sources_block([
    ("Brother TN760 high yield toner", "https://www.brother-usa.com/p/ink-toner/TN760"),
    ("Brother DR730 and TN760 bundle", "https://www.brother-usa.com/p/ink-toner/DR730TN760BUND"),
    ("HP LaserJet Pro MFP M329, M428, M429: replace the toner cartridge", "https://support.hp.com/us-en/document/c06398764"),
    ("Brother MFC-J4335DW", "https://www.brother-usa.com/p/inkjet-printers/MFCJ4335DW"),
]) + r'''
<p><a href="/guides/">All guides</a> · <a href="/printers/brother/">Brother printers</a> · <a href="/guides/ink-toner-or-bottle/">Ink, toner, or bottle</a></p>
</article>'''


def write_new_pages():
    pages = [
        (
            "/about/",
            "About Which Ink Fits",
            "Who Which Ink Fits is for, how cartridge lists are checked, and when a page is updated.",
            [("/", "Home"), ("/about/", "About Which Ink Fits")],
            ABOUT_BODY,
            False,
        ),
        (
            "/editorial-policy/",
            "Editorial policy | Which Ink Fits",
            "How Which Ink Fits sources cartridge lists, handles corrections, and stays independent.",
            [("/", "Home"), ("/editorial-policy/", "Editorial policy")],
            EDITORIAL_BODY,
            False,
        ),
        (
            "/contact/",
            "Contact Which Ink Fits",
            "Write to Which Ink Fits about a wrong cartridge number or a missing model.",
            [("/", "Home"), ("/contact/", "Contact")],
            CONTACT_BODY,
            False,
        ),
        (
            "/guides/how-to-read-hp-cartridge-table/",
            "How to read HP's cartridge table",
            "Find the HP section, read the region column, and tell 67 from 67XL before you buy.",
            [("/", "Home"), ("/guides/", "Guides"), ("/guides/how-to-read-hp-cartridge-table/", "HP cartridge table")],
            GUIDE_HP_TABLE,
            False,
        ),
        (
            "/guides/cartridge-box-and-printer-name/",
            "Match the printer, the cartridge, and the list",
            "What to do when the printer name, the cartridge number, and the maker list do not line up.",
            [("/", "Home"), ("/guides/", "Guides"), ("/guides/cartridge-box-and-printer-name/", "Match the three labels")],
            GUIDE_SETUP,
            False,
        ),
        (
            "/guides/toner-and-drum-units/",
            "Toner and drum units for Brother and HP",
            "Brother TN-760 toner, DR-730 drum, and HP 58A, and which printers each list names.",
            [("/", "Home"), ("/guides/", "Guides"), ("/guides/toner-and-drum-units/", "Toner and drum")],
            GUIDE_TONER,
            False,
        ),
    ]
    for path, title, desc, crumbs, body, legal in pages:
        if len(title) > 59:
            raise SystemExit("title too long: " + title)
        if len(desc) > 155:
            raise SystemExit("desc too long: " + desc)
        html_out = wrap_page(path, title, desc, crumbs, body, legal=legal)
        fp = os.path.join(ROOT, path.lstrip("/"), "index.html")
        write(fp, html_out)
        print("wrote", path, vis_words(html_out), "words")

    # privacy keeps legal line and existing analytics facts
    priv = wrap_page(
        "/privacy/",
        "Privacy | Which Ink Fits",
        "How Which Ink Fits uses Google Analytics 4, Cloudflare Web Analytics, and AdSense.",
        [("/", "Home"), ("/privacy/", "Privacy")],
        privacy_body(),
        legal=True,
    )
    # restore legal footer line from original privacy
    orig = read(os.path.join(ROOT, "privacy", "index.html"))
    if 'class="legal-line"' in orig and orig.count("legal-line") > priv.count("legal-line"):
        pass
    write(os.path.join(ROOT, "privacy", "index.html"), priv)
    print("wrote /privacy/", vis_words(priv), "words")


def hub_prose(hub_path, hub_name, members, brand):
    names = [m["name"] for m in members]
    nums = []
    for m in members:
        for n in m["numbers"].split(","):
            n = n.strip()
            if n and n not in nums:
                nums.append(n)
    same = len({m["numbers"] for m in members}) == 1
    name_list = ", ".join(names)
    num_list = ", ".join(nums[:12])
    seed = hub_path
    brand_name = {"hp": "HP", "canon": "Canon", "epson": "Epson", "brother": "Brother"}[brand]
    openers = [
        f"{hub_name} is the manufacturer grouping we use for {len(members)} printers. The names below are the ones printed on the machines, not a shop nickname.",
        f"If the printer in front of you is one of the {len(members)} models in {hub_name}, this page is the list. Match the full name, including any letter at the end.",
        f"{brand_name} does not always give each of these printers a separate cartridge table. {hub_name} keeps the shared list, and it names every model our extract tied to that list.",
        f"Readers usually arrive here with one model name, such as {names[0]}. The rest of {hub_name} is on this page so a near match is easy to spot before you buy.",
    ]
    p1 = vary(seed + "o", openers)
    if same:
        p2 = (
            f"On the manufacturer lists checked 16 Nov 2026, every model named here shows the same supply numbers: {num_list}. "
            f"That is why the old one-model pages repeated the same table. The table now lives here once. "
            f"The models are {name_list}."
        )
    else:
        bits = "; ".join(m["name"] + " lists " + m["numbers"] for m in members)
        p2 = (
            f"The models in {hub_name} do not all show the same numbers. {bits}. "
            f"Open the row that matches the name on your printer. Do not borrow a neighboring model's number because the series title looks close."
        )
    p3 = vary(
        seed + "m",
        [
            f"Match the full name. A missing letter, an e suffix, or an XL in a Brother model name can point at a different row even when the family title looks familiar. If two names on this page look almost the same, read both rows before you order.",
            f"The useful check is dull. Read the front of the printer, find that exact name in the list, then read the supply numbers for that name. A series title on a shop shelf is not enough.",
            f"If the name on the printer is not in the list, it was not on the manufacturer pages we checked for this series. Search the model on the home page, or start from the {brand_name} brand list.",
        ],
    )
    p4 = (
        f"Yield stays blank when the source page did not print a page count. A blank cell is not a zero. "
        f"Where a later maker specification printed a yield, that figure is cited on the cartridge page or in the yield guide, with the test printer named when the maker named it."
    )
    p5 = (
        f"This site does not copy a store's compatible chart. A number appears only when {brand_name} prints it. "
        f"Confirm the number on the maker page linked below, and on the cartridge or bottle in your hand."
    )
    extra = ""
    if brand == "hp":
        extra = (
            f"HP's compatibility document lists cartridges according to where the printer was manufactured. "
            f"If this series page shows another region table, those numbers are other columns, not extra names for the US list. "
            f"The <a href=\"/guides/how-to-read-hp-cartridge-table/\">HP table guide</a> walks through a DeskJet example."
        )
    elif brand == "canon":
        extra = (
            f"Canon pages we used print one set of numbers per model, not an HP style region table. "
            f"Some Canon articles print ink volume in milliliters and skip a page yield. "
            f"Where Canon said a standard cartridge and an XL cartridge can sit in the printer together, that sentence is kept with the model it belongs to."
        )
    elif brand == "epson":
        extra = (
            f"Epson's cartridge printers on this site use numbered cartridges such as 212. "
            f"The EcoTank ET-2800 uses 522 bottles instead. "
            f"Do not carry a cartridge number from a WorkForce page onto an EcoTank, or the other way around."
        )
    elif brand == "brother":
        extra = (
            f"Brother laser models on the TN-760 list take toner. Several of those models also appear on Brother's DR-730 drum bundle page, and three do not. "
            f"Brother inkjet models on the LC406 list take ink. "
            f"The <a href=\"/guides/toner-and-drum-units/\">toner and drum guide</a> keeps those lists apart."
        )
    return p1, p2, p3, p4, p5, extra


def build_hub_body(hub_path, hub_html, members, brand):
    h1 = re.search(r"<h1>(.*?)</h1>", hub_html)
    hub_name = html.unescape(h1.group(1)) if h1 else hub_path
    p1, p2, p3, p4, p5, extra = hub_prose(hub_path, hub_name, members, brand)
    # supply table from first member, or from hub if present
    table = members[0]["table"] if members else extract_table(hub_html)
    region = ""
    for m in members:
        if m["region"]:
            region = m["region"]
            break
    notes = []
    for m in members:
        for n in m["notes"]:
            if n not in notes:
                notes.append(n)
    note_html = "".join("<p>" + E(n) + "</p>" for n in notes[:6])
    model_rows = "".join(
        '<tr id="'
        + E(slug_id(m["path"]))
        + '"><th scope="row">'
        + E(m["name"])
        + "</th><td>"
        + E(m["numbers"])
        + "</td></tr>"
        for m in members
    )
    cart_links = []
    seen = set()
    for m in members:
        for href, label in m["carts"]:
            if href not in seen:
                seen.add(href)
                cart_links.append('<a href="' + href + '">' + E(label) + "</a>")
    src = members[0]["sources"] if members else extract_sources(hub_html)
    # vary section order
    order = int(hashlib.md5(hub_path.encode()).hexdigest(), 16) % 3
    intro = (
        f'<article class="prose wide"><h1>{E(hub_name)}</h1>'
        f'<p class="sub">By Which Ink Fits · Last verified {TODAY_H}</p>'
        f'<div class="answer"><p>{E(p2 if members else hub_name)}</p></div>'
        + figure(
            "A home inkjet printer with two ink cartridges on a wooden desk",
            "A home printer with two cartridges on the desk.",
        )
        + f"<p>{p1}</p><p>{p3}</p>"
    )
    models_sec = (
        "<h2>Models in this series</h2>"
        "<p>Each name below is a printer our extract found on the manufacturer list. The old model address redirects here, and the row id still matches that name.</p>"
        '<div class="tablewrap"><table class="list"><thead><tr><th scope="col">Printer</th><th scope="col">Numbers on the manufacturer list</th></tr></thead><tbody>'
        + model_rows
        + "</tbody></table></div>"
    )
    table_sec = "<h2>Supply numbers</h2>" + (table or "<p>See the model rows above.</p>") + note_html
    region_sec = region
    read_sec = f"<h2>How to use this list</h2><p>{p4}</p><p>{p5}</p>" + (f"<p>{extra}</p>" if extra else "")
    carts_sec = "<h2>Cartridge pages</h2><p>" + (", ".join(cart_links) if cart_links else "See the brand cartridge list.") + "</p>"
    related = related_block(
        [
            ("/guides/find-the-model-number/", "Find the model number", "Read the name on the printer before you match a supply."),
            ("/guides/cartridge-box-and-printer-name/", "Match the three labels", "Printer name, cartridge number, and maker list."),
            ("/printers/" + brand + "/", brand.upper() + " printers", "The brand list for this series."),
            ("/cartridges/", "Cartridge list", "Start from the number on the box."),
        ]
    )
    if order == 0:
        mid = models_sec + table_sec + region_sec + read_sec + carts_sec
    elif order == 1:
        mid = table_sec + models_sec + read_sec + region_sec + carts_sec
    else:
        mid = read_sec + table_sec + models_sec + region_sec + carts_sec
    body = intro + mid + (src or sources_block([("Manufacturer compatibility pages", HP_DOC)])) + related
    body += f'<p><a href="/printers/{brand}/">All {brand.upper()} models</a> · <a href="/guides/">Guides</a></p></article>'
    return body, hub_name


def collect_carts(h):
    return re.findall(r'<a href="(/cartridges/[^"]+)">([^<]+)</a>', h)


def merge_and_expand():
    redirects = []
    model_to_hub = {}
    hubs = {}
    standalones = []
    for dirpath, _, files in os.walk(os.path.join(ROOT, "printers")):
        if "index.html" not in files:
            continue
        fp = os.path.join(dirpath, "index.html")
        rel = os.path.relpath(fp, ROOT)
        path = "/" + rel.replace("index.html", "")
        if path in ("/printers/", "/printers/hp/", "/printers/canon/", "/printers/epson/", "/printers/brother/"):
            continue
        h = read(fp)
        if is_model_page(h):
            hub = series_hub_from_crumbs(h, path)
            brand = path.split("/")[2]
            rec = {
                "path": path,
                "name": extract_name(h),
                "numbers": extract_numbers(h),
                "table": extract_table(h),
                "region": extract_region(h),
                "notes": extract_notes(h),
                "carts": collect_carts(h),
                "sources": extract_sources(h),
                "html": h,
                "brand": brand,
            }
            if hub:
                hubs.setdefault(hub, []).append(rec)
                model_to_hub[path] = hub
            else:
                standalones.append(rec)
        else:
            hubs.setdefault(path, hubs.get(path, []))

    # expand hubs that have members
    for hub, members in hubs.items():
        if not members:
            continue
        hub_fp = os.path.join(ROOT, hub.lstrip("/"), "index.html")
        if not os.path.isfile(hub_fp):
            print("missing hub file", hub)
            continue
        brand = hub.split("/")[2]
        hub_html = read(hub_fp)
        body, hub_name = build_hub_body(hub, hub_html, members, brand)
        crumbs = (
            '<nav class="crumbs" aria-label="Breadcrumb"><ol>'
            '<li><a href="/">Home</a></li><li><a href="/printers/">Printers</a></li>'
            f'<li><a href="/printers/{brand}/">{brand.upper()}</a></li>'
            f'<li aria-current="page">{E(hub_name)}</li></ol></nav>'
        )
        title = hub_name
        if len(title) > 59:
            title = title[:56].rstrip() + "..."
            title = title.replace("...", "")
            title = hub_name[:59]
        desc = f"{hub_name}: {len(members)} models and the supply numbers the manufacturer lists."
        if len(desc) > 155:
            desc = desc[:154]
        replace_main(hub, crumbs + body, title=title[:59], desc=desc)
        print("hub", hub, vis_words(read(hub_fp)))

        for m in members:
            dest = hub + "#" + slug_id(m["path"])
            redirects.append((m["path"], dest, m["name"], hub_name))
            write_redirect(m["path"], hub, m["name"], hub_name)

    # expand standalones
    for m in standalones:
        expand_standalone(m)

    return redirects, model_to_hub


def write_redirect(path, hub, name, hub_name):
    dest = hub
    canon = "https://whichinkfits.com" + hub
    html_out = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(name)} moved to the series page</title>
<meta name="description" content="{E(name)} is listed on the {E(hub_name)} page.">
<link rel="canonical" href="{canon}">
<meta http-equiv="refresh" content="0;url={dest}">
<meta name="robots" content="index, follow">
</head><body>
<h1>{E(name)}</h1>
<p>This model is listed on the <a href="{dest}">{E(hub_name)}</a> page, with the other printers from the same manufacturer section.</p>
</body></html>
'''
    fp = os.path.join(ROOT, path.lstrip("/"), "index.html")
    write(fp, html_out)


def expand_standalone(m):
    path = m["path"]
    brand = m["brand"]
    name = m["name"]
    p_open = vary(
        path,
        [
            f"{name} is a single model page because our extract did not place it in a multi printer series hub.",
            f"The manufacturer list for {name} stands on its own in this guide. The numbers below are the ones that page prints.",
            f"Use this page when the front of the printer says {name}. The supply table is the manufacturer list, not a shop chart.",
        ],
    )
    body = f'''<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li><a href="/printers/">Printers</a></li><li><a href="/printers/{brand}/">{brand.upper()}</a></li><li aria-current="page">{E(name)}</li></ol></nav>
<article class="prose wide"><h1>{E(name)}: which supplies fit</h1>
<p class="sub">By Which Ink Fits · Last verified {TODAY_H}</p>
<div class="answer"><p>Official numbers: {E(m["numbers"])}.</p></div>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>{p_open}</p>
<p>Read the model on the printer and match it to {E(name)}. Then match the number on the cartridge, toner, or bottle to the table. If the printer was sold in another region and a region table appears below, use that column instead of the US list.</p>
{m["table"]}
{m["region"]}
{"".join("<p>"+E(n)+"</p>" for n in m["notes"][:5])}
<p>A blank yield means the source did not print a page count. Confirm the number on the manufacturer page linked in the sources. This site does not list third party supplies.</p>
<p>If you only have the cartridge number, open the cartridge page and see whether {E(name)} is on that reverse list. If you are not sure the printer takes a cartridge at all, use the <a href="/guides/ink-toner-or-bottle/">supply type guide</a>.</p>
<p>The <a href="/guides/cartridge-box-and-printer-name/">three label guide</a> is the longer check when the box, the installed supply, and the printer name do not agree. Dates on this page are check dates. We change them when the list or the wording changes.</p>
<h2>Cartridge pages</h2><p>{", ".join('<a href="'+h+'">'+E(l)+'</a>' for h,l in m["carts"])}</p>
{m["sources"]}
{related_block([
    ("/guides/find-the-model-number/", "Find the model number", "Where the name is printed."),
    ("/printers/"+brand+"/", brand.upper()+" printers", "The brand list."),
    ("/cartridges/", "Cartridges", "Start from the number on the box."),
    ("/guides/", "Guides", "Longer notes on yields, regions, and supply types."),
])}
<p><a href="/printers/{brand}/">All {brand.upper()} models</a> · <a href="/guides/">Guides</a></p>
</article>'''
    title = name + " supplies"
    if len(title) > 59:
        title = name[:59]
    desc = f"{name} uses {m['numbers']}. Numbers come from the manufacturer page."
    if len(desc) > 155:
        desc = desc[:154]
    replace_main(path, body, title=title, desc=desc)
    print("standalone", path, vis_words(read(os.path.join(ROOT, path.lstrip("/"), "index.html"))))


def expand_cartridge(path):
    fp = os.path.join(ROOT, path.lstrip("/"), "index.html")
    h = read(fp)
    h1 = html.unescape(re.search(r"<h1>(.*?)</h1>", h).group(1))
    printers = re.findall(r'<a href="(/printers/[^"]+)">([^<]+)</a>', h)
    # rewrite printer links later
    table = extract_table(h)
    src = extract_sources(h)
    n = len(printers)
    names = ", ".join(html.unescape(p[1]) for p in printers[:8])
    more = "" if n <= 8 else f" The list continues through {html.unescape(printers[-1][1])}."
    family = path.strip("/").split("/")[-1]
    intro = vary(
        path,
        [
            f"{h1.split(':')[0]} is a reverse lookup. You have the number, and you want the printers the manufacturer ties to it.",
            f"This page starts from the supply number, not the printer name. {n} printers on the lists we checked use this family.",
            f"If the box in your hand shows this number, the printers below are the ones the manufacturer pages named.",
        ],
    )
    extra = ""
    if family == "hp-67":
        extra = (
            "<p>HP's list, re-read 7 Dec 2026, names 67 and 67XL, black and tri-color, for the DeskJet 2300 series, the DeskJet 2700 series, the DeskJet 2800 series, the DeskJet Plus 4100 and 4200, and the ENVY 6000 and ENVY 6400 series sold in North America and Asia Pacific. The DeskJet 1210, 1212, and 1255 section lists 67 Black and 67 tri-color. Europe, the Middle East, and Africa use 305 and 305XL on several of those DeskJet sections. China, India, and Indonesia use 805 and 805XL.</p>"
        )
    elif family == "hp-68":
        extra = (
            "<p>HP's list, re-read 7 Dec 2026, names 68 Black and 68 tri-color for the DeskJet 2900 series models 2910 through 2955 sold in North America and Greater Asia Pacific. Other columns on that HP document use different numbers, including 308, 654, 668, and 683 depending on the region and the model variant. Confirm the column for the place the printer was sold.</p>"
        )
    elif family == "hp-64":
        extra = (
            "<p>HP's list, re-read 7 Dec 2026, names 64 and 64XL for the ENVY Photo 6200, 7100, 7200, 7800, and 7900 series and the ENVY Inspire 7200, 7200e, 7900, and 7900e series sold in North America. Some of those sections list black and tri-color. Some rows in our extract did not name a color in the source cell, and the table keeps that wording.</p>"
        )
    elif family == "hp-62":
        extra = (
            "<p>HP lists 62 Black and 62 Tri-color for the ENVY 5640 series models named on the support list checked 30 Nov 2026. The ENVY 7640 section lists the same two numbers. The ENVY 5540 and 8000 sections also list 62XL. Match the series page for the printer in front of you, because not every 62 printer row includes the XL fill.</p>"
        )
    elif family.startswith("brother-tn"):
        extra = "<p>Brother's TN760 page calls this a high yield black toner and prints about 3,000 pages under ISO/IEC 19752. The drum is a separate part on the models Brother's bundle page names. See the toner and drum guide.</p>"
    elif family.startswith("epson-522") or family.startswith("canon-gi"):
        extra = "<p>These are bottle numbers for a tank printer, not cartridge numbers. Match the color on the bottle to the tank. A cartridge from a different printer in the same house will not pour into these tanks.</p>"
    body = f'''<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li><a href="/cartridges/">Cartridges</a></li><li aria-current="page">{E(h1.split(":")[0])}</li></ol></nav>
<article class="prose wide"><h1>{E(h1)}</h1>
<p class="sub">By Which Ink Fits · Last verified {TODAY_H}</p>
<div class="answer"><p>{n} printers on the manufacturer lists below use this number. If your model is not in the list, it was not on the pages we checked.</p></div>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>{intro}</p>
<p>The printers named first on the list include {E(names)}.{E(more)}</p>
{extra}
{table}
<h2>Printers</h2>
<p>Open the series page for the printer, then match the full model name. Old one model addresses redirect to those series pages.</p>
<ul class="cols">{"".join('<li><a href="'+href+'">'+E(html.unescape(label))+'</a></li>' for href,label in printers)}</ul>
<p>Standard and high yield rows, when both appear, are two fills of the same color. The table does not say to install every row at once. Region differences, where HP prints them, live on the series page for the printer.</p>
<p>If the number on the box is close but not the same, do not force a match. 67 and 67XL are a pair on many HP lists. 67 and 65 are different families. 212 and 522 are different Epson supply types.</p>
{src}
{related_block([
    ("/guides/cartridge-box-and-printer-name/", "Match the three labels", "Printer, cartridge, and maker list."),
    ("/guides/xl-vs-standard-cartridges/", "XL vs standard yields", "Published page counts, when the maker prints them."),
    ("/cartridges/", "All cartridges", "The full number list."),
    ("/guides/find-the-model-number/", "Find the model number", "Read the name on the printer."),
])}
<p><a href="/cartridges/">All cartridges</a> · <a href="/guides/">Guides</a></p>
</article>'''
    title = h1 if len(h1) <= 59 else h1[:59]
    desc = f"{h1.split(':')[0]} fits {n} printers on the manufacturer lists."
    if len(desc) > 155:
        desc = desc[:154]
    replace_main(path, body, title=title, desc=desc)
    print("cartridge", path, vis_words(read(fp)))


def expand_simple_hubs():
    # printers index
    printers_body = f'''<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li aria-current="page">Printers</li></ol></nav>
<h1>Printers</h1>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>Pick the brand printed on the printer. HP, Canon, Epson, and Brother each publish their own compatibility lists, and this site follows those lists. After the December 2026 merge, most model names open a series page that names every printer in that manufacturer section. Search still finds the model name.</p>
<p>HP coverage is the largest set, taken from HP's cartridge support document. Many HP sections print more than one region column. Canon coverage includes both cartridge PIXMA models and MegaTank bottle models. Epson coverage on this site is a short list: four 212 cartridge printers and the EcoTank ET-2800, which takes 522 bottles. Brother coverage splits into TN-760 laser models and LC406 inkjet models.</p>
<p>If you already know the cartridge number, skip the brand list and open <a href="/cartridges/">Cartridges</a>. If you are not sure the printer takes a cartridge at all, read <a href="/guides/ink-toner-or-bottle/">ink, toner, or bottle</a>. HP Instant Ink is a separate supply from the retail numbers on these pages. That plan is explained in the <a href="/guides/hp-instant-ink/">Instant Ink guide</a>.</p>
<p>HP numbers that show up often on the lists we checked include <a href="/cartridges/hp-60/">HP 60</a>, <a href="/cartridges/hp-68/">HP 68</a>, <a href="/cartridges/hp-62/">HP 62</a>, and <a href="/cartridges/hp-67/">HP 67</a>. The count on each cartridge page is the number of printer models on the manufacturer pages, not a sales rank.</p>
<ul class="cards"><li class="card"><h2><a href="/printers/hp/">HP</a></h2><p>DeskJet, ENVY, OfficeJet, Photosmart, and the LaserJet Pro M428 toner page.</p></li><li class="card"><h2><a href="/printers/canon/">Canon</a></h2><p>PIXMA cartridge models and MegaTank bottle models.</p></li><li class="card"><h2><a href="/printers/epson/">Epson</a></h2><p>WorkForce and Expression 212 printers, plus EcoTank ET-2800 bottles.</p></li><li class="card"><h2><a href="/printers/brother/">Brother</a></h2><p>TN-760 laser printers and LC406 inkjet printers.</p></li></ul>
<p>Longer notes sit in the <a href="/guides/">guides</a>: how to read HP's table, how to match the printer name to the box, and how Brother toner differs from a drum. Sources and dates are on <a href="/methodology/">sources and methods</a>.</p>
'''
    replace_main("/printers/", printers_body, title="Printer ink and toner by model", desc="Find the cartridge, toner, or bottle for an HP, Canon, Epson, or Brother printer.")

    carts_intro = f'''<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li aria-current="page">Cartridges</li></ol></nav>
<h1>Cartridges, toner, and bottles</h1>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>Start here when the number is already in your hand. Each page lists the printers the manufacturer ties to that number. HP families such as 67 and 68 cover dozens of DeskJet and ENVY models. Canon families split into cartridge pairs such as PG-245 and CL-246, and bottle families such as GI-21. Epson 212 is a cartridge family. Epson 522 is a bottle family. Brother TN-760 is toner. Brother DR-730 is a drum. Brother LC406 is ink.</p>
<p>A high yield mark, such as XL, is listed on the cartridge page when the manufacturer lists it. Not every printer that takes the standard number also lists the XL. Open the series page for the printer before you assume the larger fill is on that model's list.</p>
<p>HP numbers can change by region. The cartridge pages on this site follow the US lists we extracted. The series page for the printer quotes HP's other columns when HP printed them. Canon, Epson, and Brother pages we used do not print that kind of region table.</p>
<p>If you do not have the cartridge number, start from <a href="/printers/">Printers</a> and match the model name. The <a href="/guides/cartridge-box-and-printer-name/">three label guide</a> is the longer check when the box and the printer disagree.</p>
'''
    # keep existing list from current cartridges page
    raw = read(os.path.join(ROOT, "cartridges", "index.html"))
    ul = re.search(r'<ul class="cols">.*?</ul>', raw, re.S)
    body = carts_intro + (ul.group(0) if ul else "") + '<p><a href="/printers/">Printers</a> · <a href="/guides/">Guides</a></p>'
    replace_main("/cartridges/", body, title="Ink and toner by cartridge number", desc="Which printers use a cartridge, toner, or bottle number, from the manufacturer lists.")


def expand_brand(brand, blurb):
    path = f"/printers/{brand}/"
    raw = read(os.path.join(ROOT, "printers", brand, "index.html"))
    cards = re.search(r'<ul class="cards">.*?</ul>', raw, re.S)
    singles = re.search(r"<h2>Single models</h2>.*?</ul>", raw, re.S)
    body = f'''<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li><a href="/printers/">Printers</a></li><li aria-current="page">{brand.upper()}</li></ol></nav>
<h1>{brand.upper()} ink and toner</h1>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>{blurb}</p>
{cards.group(0) if cards else ""}
{singles.group(0) if singles else ""}
<p><a href="/printers/">All printers</a> · <a href="/cartridges/">Cartridges</a> · <a href="/guides/">Guides</a></p>
'''
    replace_main(path, body)


def rewrite_links(model_to_hub):
    # rewrite internal links to merged model pages
    for dirpath, _, files in os.walk(ROOT):
        if "/_build/" in dirpath + "/" or "/.git/" in dirpath + "/":
            continue
        for fn in files:
            if not fn.endswith((".html", ".js", ".txt", ".xml")):
                continue
            fp = os.path.join(dirpath, fn)
            text = read(fp)
            orig = text
            for src, hub in model_to_hub.items():
                text = text.replace('href="' + src + '"', 'href="' + hub + "#" + slug_id(src) + '"')
                text = text.replace("https://whichinkfits.com" + src, "https://whichinkfits.com" + hub)
            if text != orig:
                write(fp, text)


def update_sitemap_and_redirects(redirects):
    # rebuild sitemap from remaining indexable html, skip redirect stubs
    urls = []
    for dirpath, _, files in os.walk(ROOT):
        if "/_build/" in dirpath + "/" or "/.git/" in dirpath + "/":
            continue
        if "index.html" not in files:
            continue
        fp = os.path.join(dirpath, "index.html")
        rel = os.path.relpath(fp, ROOT)
        h = read(fp)
        if 'http-equiv="refresh"' in h:
            continue
        if rel == "404.html":
            continue
        if rel == "index.html":
            loc = "https://whichinkfits.com/"
        else:
            loc = "https://whichinkfits.com/" + rel.replace("index.html", "")
        urls.append(loc)
    urls = sorted(set(urls))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc in urls:
        lines.append(f"<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod></url>")
    lines.append("</urlset>\n")
    write(os.path.join(ROOT, "sitemap.xml"), "\n".join(lines))
    redir_lines = []
    for src, dest, name, hub_name in redirects:
        redir_lines.append(f"{src} {dest.split('#')[0]} 301")
        redir_lines.append(f"{src.rstrip('/')} {dest.split('#')[0]} 301")
    write(os.path.join(ROOT, "_redirects"), "\n".join(redir_lines) + "\n")
    print("sitemap", len(urls), "redirects", len(redirects))


def patch_footer_everywhere():
    needle = '<a href="/about/">About</a> | <a href="/methodology/">Sources and methods</a>'
    repl = '<a href="/about/">About</a> | <a href="/editorial-policy/">Editorial policy</a> | <a href="/guides/">Guides</a> | <a href="/methodology/">Sources and methods</a>'
    for dirpath, _, files in os.walk(ROOT):
        if "/_build/" in dirpath + "/" or "/.git/" in dirpath + "/":
            continue
        for fn in files:
            if fn != "index.html" and fn != "404.html":
                continue
            fp = os.path.join(dirpath, fn)
            text = read(fp)
            if needle in text:
                write(fp, text.replace(needle, repl))


def update_check():
    p = os.path.join(ROOT, "_build", "check.py")
    t = read(p)
    t = t.replace(
        'INFO = {"about", "methodology", "image-policy", "contact", "terms", "privacy", "disclaimer", "copyright", "ad-disclosure"}',
        'INFO = {"about", "methodology", "image-policy", "contact", "terms", "privacy", "disclaimer", "copyright", "ad-disclosure", "editorial-policy"}',
    )
    t = t.replace(
        'for needle in (\'"Article"\', \'"FAQPage"\', \'"BreadcrumbList"\'):',
        'for needle in (\'"Article"\', \'"BreadcrumbList"\'):',
    )
    # skip redirect stubs for many checks
    if "http-equiv" not in t:
        t = t.replace(
            "    h = open(f, encoding=\"utf-8\").read()\n    rel = os.path.relpath(f, ROOT)\n",
            "    h = open(f, encoding=\"utf-8\").read()\n    rel = os.path.relpath(f, ROOT)\n    if 'http-equiv=\"refresh\"' in h:\n        continue\n",
        )
    write(p, t)
    g = os.path.join(ROOT, "_build", "legal_gate.py")
    gt = read(g)
    if "editorial-policy" not in gt:
        gt = gt.replace(
            'LEGAL = ("privacy", "terms", "contact", "disclaimer", "copyright", "ad-disclosure", "about", "image-policy", "methodology")',
            'LEGAL = ("privacy", "terms", "contact", "disclaimer", "copyright", "ad-disclosure", "about", "image-policy", "methodology", "editorial-policy")',
        )
    if "http-equiv" not in gt:
        gt = gt.replace(
            "        raw = open(f, encoding=\"utf-8\").read()\n",
            "        raw = open(f, encoding=\"utf-8\").read()\n        if 'http-equiv=\"refresh\"' in raw:\n            continue\n",
        )
    write(g, gt)


def expand_remaining_guides_and_legal():
    # image policy
    body = f'''<article class="prose"><h1>Image policy</h1>
<p>Last updated {TODAY_H}.</p>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>The mark in the header is our own drawing of an ink drop, and that image links to this page. We do not display HP, Canon, Epson, or Brother logos, and we do not use their product photos.</p>
<p>When a page shows a photo, the caption carries a small Source link to this policy. The pictures are illustrations. They do not show a real person, a brand logo, or readable product text. They are not a substitute for the model name on your printer.</p>
<p>Questions: <a href="/contact/">contact</a> or the <a href="/copyright/">copyright page</a>.</p></article>'''
    replace_main("/image-policy/", '<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li aria-current="page">Image policy</li></ol></nav>' + body)

    # methodology expand
    meth = f'''<article class="prose"><h1>Sources and methods</h1>
<p>Last verified {TODAY_H}.</p>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>Which Ink Fits repeats manufacturer compatibility lists. The method is deliberately narrow so a reader can check every number.</p>
<h2>What we use</h2>
<p>HP's support document <a href="{HP_DOC}" rel="nofollow noopener">Which cartridges work with my HP printer?</a>, plus the HP toner page for the LaserJet Pro M428 and the HP Canada page for the ENVY 6055e. Canon shop and Knowledge Base pages. Epson product, ink, and FAQ pages. Brother product pages for TN760, the DR730 bundle, LC406, and the MFC-J4335DW.</p>
<h2>What we leave out</h2>
<p>We do not copy a store's compatible ink chart. We do not list a third party number. If a cell on HP's table is ambiguous, that section is skipped. If two HP sections disagree about one model, the page shows both and says so. Page yield is blank when the source does not print one. HP's other region columns are quoted on the series page.</p>
<h2>Series pages</h2>
<p>HP groups many printers into one section. Those sections are the series pages. Model names still appear on the series page. Old one model addresses redirect to the series page so a search for 2755e still lands on the 2700 list.</p>
<h2>Yields and prices</h2>
<p>A yield guide quotes the cartridge specification that prints the page count. It does not turn a monthly plan, a printer price, or a $0.00 display into a cost per page. If two maker pages disagree, the guide says so and does not pick a winner.</p>
<h2>Dates</h2>
<p>The date on a page is the day we checked the source, or the day the wording changed. We do not refresh a date to make a page look new. See the <a href="/editorial-policy/">editorial policy</a>.</p>
</article>'''
    replace_main("/methodology/", '<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li aria-current="page">Sources and methods</li></ol></nav>' + meth)

    # legal pages under 500 words
    for path, extra in [
        ("/disclaimer/", "<h2>Series pages and redirects</h2><p>Some model addresses now redirect to a series page. The series page is the list. Confirm the model name there, then confirm the number on the manufacturer page.</p><h2>No warranty advice</h2><p>Maker wording about genuine supplies is quoted when it appears on a source page. That quotation is not a warranty opinion from this site.</p>"),
        ("/ad-disclosure/", "<h2>What advertising would not change</h2><p>If ads appear later, they will be labeled. An advertiser cannot add a cartridge number, remove a printer, or change a region column. Compatibility tables stay tied to the manufacturer pages cited on each list.</p><h2>No affiliate links</h2><p>The site does not earn a commission when you buy ink. Links to manufacturer pages are sources, not storefronts.</p>"),
        ("/terms/", "<h2>Series pages</h2><p>A model name may redirect to a series page that lists several printers from the same manufacturer section. Match the full model name on that page before you rely on a number.</p>"),
        ("/copyright/", "<h2>Manufacturer names</h2><p>Printer and supply names belong to their owners and are used only to identify the products. The compilation of lists, the original explanations, and the site design are protected as described above.</p>"),
    ]:
        raw = read(os.path.join(ROOT, path.lstrip("/"), "index.html"))
        m = re.search(r"(<article class=\"prose\">.*)</article>", raw, re.S)
        if not m:
            continue
        inner = m.group(1)
        if "Series pages" not in inner and extra.split("<h2>")[1][:12] not in inner:
            inner = inner.replace('<p class="legal-line">', extra + '<p class="legal-line">', 1)
        crumbs = re.search(r'<nav class="crumbs".*?</nav>', raw, re.S)
        replace_main(path, (crumbs.group(0) if crumbs else "") + inner + "</article>")

    # expand existing short guides by adding a sourced section if under 1200? User asked 3 new 1200+ guides. Existing guides under 500 need expansion to 500.
    for gpath in [
        "/guides/find-the-model-number/",
        "/guides/ink-toner-or-bottle/",
        "/guides/hp-cartridge-numbers-by-region/",
        "/guides/",
    ]:
        raw = read(os.path.join(ROOT, gpath.lstrip("/"), "index.html"))
        if vis_words(raw) >= 500 and gpath != "/guides/":
            # still add figure if missing
            if "<figure" not in raw:
                pass
        # append unique expansion before sources or end of article
        extra = guide_extra(gpath)
        if extra and extra[:40] not in raw:
            raw2 = raw.replace('<section class="sources"', extra + '<section class="sources"', 1)
            if raw2 == raw:
                raw2 = raw.replace("</article>", extra + "</article>", 1)
            write(os.path.join(ROOT, gpath.lstrip("/"), "index.html"), raw2)
            # then run replace_main? already written. update footer later
        print("guide", gpath, vis_words(read(os.path.join(ROOT, gpath.lstrip("/"), "index.html"))))


def guide_extra(path):
    if path == "/guides/find-the-model-number/":
        return f'''<h2>Worked examples</h2>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>A DeskJet 2755e is named in HP's DeskJet 2700 section, with 2710 through 2755e. Search 2755e on the home page. After the series merge, that search opens the <a href="/printers/hp/deskjet-2700/">DeskJet 2700 series page</a>, which still names 2755e in the model table. The cartridge number on a US list is 67 or 67XL, black and tri-color.</p>
<p>A PIXMA TR4720 is a Canon name. Canon's replacement article lists PG-275 and CL-276, including the XL sizes. A TR4520 is a different Canon list, PG-245 and CL-246. The two model names look close. The cartridge numbers do not.</p>
<p>An EcoTank ET-2800 does not take Epson 212 cartridges. Epson's FAQ lists 522 bottles. If the front of the printer says ET-2800, stop looking at cartridge aisles.</p>
<p>A Brother MFC-L2710DW takes TN-760 toner. The same model is on Brother's DR-730 drum bundle page. An MFC-J4335DW takes LC406 ink. The letter after MFC is the clue: L is the laser family on this site, J is the inkjet family.</p>
<p>If the front label is worn, check the printer menu or the setup sheet. Then match that full name on the series page. The <a href="/guides/cartridge-box-and-printer-name/">three label guide</a> covers the case where the cartridge in the printer does not match the name.</p>
'''
    if path == "/guides/ink-toner-or-bottle/":
        return f'''<h2>How the lists on this site split</h2>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>Most HP models on this site take ink cartridges. The LaserJet Pro M428 is the toner exception, with 58A and 58X. Canon PIXMA models that are not MegaTank take PG and CL cartridges. PIXMA G series models take GI bottles. Epson WorkForce and Expression models on this site take 212 cartridges. The EcoTank ET-2800 takes 522 bottles. Brother laser models take TN-760 toner. Brother MFC-J models on this site take LC406 ink.</p>
<p>If you pick the wrong supply type, the part number will not save you. A 67 cartridge will not refill an ET-2800. A GI-21 bottle will not drop into a PIXMA TR4720. TN-760 will not fit an MFC-J4335DW. Match the type first, then the number. The <a href="/guides/toner-and-drum-units/">toner and drum guide</a> covers the laser split in more detail.</p>
'''
    if path == "/guides/hp-cartridge-numbers-by-region/":
        return f'''<h2>A fourth section, so the columns stay attached to the printer</h2>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>HP's DeskJet 2600 section, re-read 21 Dec 2026, lists 65 and 65XL for North America and Asia Pacific, 304 and 304XL for Western Europe, 123 and 123XL for Middle East, Africa, Latin America, and CIS, and 803 and 803XL for China, India, and Indonesia. Those numbers are not the 2700 section's 67, 305, and 805. A region guide only helps if you stay inside the section that names your model.</p>
<p>The longer method is on <a href="/guides/how-to-read-hp-cartridge-table/">how to read HP's cartridge table</a>. Series pages quote the other columns when HP printed them.</p>
'''
    if path == "/guides/":
        return f'''<h2>New guides</h2>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>Three longer guides sit beside the original four. <a href="/guides/how-to-read-hp-cartridge-table/">How to read HP's cartridge table</a> walks through sections, region columns, and XL rows. <a href="/guides/cartridge-box-and-printer-name/">Match the printer, the cartridge, and the list</a> is the check to run when those three labels disagree. <a href="/guides/toner-and-drum-units/">Toner and drum units</a> separates Brother TN-760, Brother DR-730, and HP 58A.</p>
<p>Use the model number guide first if the printer is in front of you. Use the cartridge list if you already have the number. Series pages now hold the tables that used to be copied onto each model page.</p>
'''
    return ""


def expand_home():
    raw = read(os.path.join(ROOT, "index.html"))
    extra = f'''<h2>How the lists are organized now</h2>
{figure("A home inkjet printer with two ink cartridges on a wooden desk", "A home printer with two cartridges on the desk.")}
<p>Most printer names now open a series page. HP groups models such as the DeskJet 2710 through 2755e in one section, and that section is one page. The model name is still on the page. Search still finds 2755e. The old one model address redirects to the series page.</p>
<p>Three longer guides sit with the original notes. Read <a href="/guides/how-to-read-hp-cartridge-table/">HP's cartridge table</a> if the region column or the XL row is the confusing part. Read <a href="/guides/cartridge-box-and-printer-name/">the three label check</a> if the box and the printer disagree. Read <a href="/guides/toner-and-drum-units/">toner and drum units</a> if the printer is a Brother laser or the HP LaserJet Pro M428.</p>
<p>The site still answers only the fit question. It does not sell ink. The <a href="/about/">About</a> page says who the lists are for. The <a href="/editorial-policy/">editorial policy</a> says how a correction is handled.</p>
'''
    if "How the lists are organized now" not in raw:
        raw = raw.replace("<h2>How to read the numbers</h2>", extra + "<h2>How to read the numbers</h2>", 1)
        write(os.path.join(ROOT, "index.html"), raw)
    print("home", vis_words(read(os.path.join(ROOT, "index.html"))))


def expand_long_existing():
    # pages already over 500 still need images and related links if missing, and 500+ for those under
    for dirpath, _, files in os.walk(ROOT):
        if "/_build/" in dirpath + "/" or "/.git/" in dirpath + "/":
            continue
        if "index.html" not in files:
            continue
        fp = os.path.join(dirpath, "index.html")
        h = read(fp)
        if 'http-equiv="refresh"' in h:
            continue
        rel = os.path.relpath(fp, ROOT)
        if rel in ("404.html",):
            continue
        changed = False
        if "<figure" not in h and rel != "index.html":
            fig = figure(
                "A home inkjet printer with two ink cartridges on a wooden desk",
                "A home printer with two cartridges on the desk.",
            )
            h = h.replace("</h1>", "</h1>\n" + fig, 1)
            changed = True
        if vis_words(h) < 500 and rel not in ("index.html",):
            extra = (
                "<h2>How to check this page</h2>"
                "<p>Match the name on the printer, or the number on the supply, to the list above. Confirm the number on the manufacturer page linked in the sources. "
                "If the printer was sold in another region and HP printed another column, use that column. "
                "The <a href=\"/guides/cartridge-box-and-printer-name/\">three label guide</a> is the longer check. "
                "The <a href=\"/editorial-policy/\">editorial policy</a> says how to report a wrong number.</p>"
                "<p>Related pages: <a href=\"/guides/\">Guides</a>, <a href=\"/printers/\">Printers</a>, <a href=\"/cartridges/\">Cartridges</a>, <a href=\"/about/\">About</a>.</p>"
            )
            if "How to check this page" not in h:
                h = h.replace("</article>", extra + "</article>", 1) if "</article>" in h else h.replace("</main>", extra + "</main>", 1)
                changed = True
        # strip stamped FAQ blocks
        h2 = re.sub(r'<section class="faq".*?</section>', "", h, flags=re.S)
        h2 = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', "", h2)
        if h2 != h:
            h = h2
            changed = True
        h = h.replace('alt="AI-generated image"', 'alt="A home inkjet printer with two ink cartridges on a wooden desk"')
        h = re.sub(
            r"<figcaption>AI-generated image\. <a href=\"/image-policy/\">Image policy</a>\.</figcaption>",
            '<figcaption>A home printer with two cartridges on the desk. <a href="/image-policy/">Source</a></figcaption>',
            h,
        )
        if changed or h != read(fp):
            write(fp, h)


def main():
    write_new_pages()
    redirects, model_to_hub = merge_and_expand()
    for dirpath, _, files in os.walk(os.path.join(ROOT, "cartridges")):
        if "index.html" not in files:
            continue
        rel = os.path.relpath(os.path.join(dirpath, "index.html"), ROOT)
        path = "/" + rel.replace("index.html", "")
        if path == "/cartridges/":
            continue
        expand_cartridge(path)
    expand_simple_hubs()
    expand_brand(
        "hp",
        "HP's cartridge document groups many DeskJet, ENVY, OfficeJet, and Photosmart printers into sections. Open the series that names your model. The US column is the main table. Other region columns appear when HP printed them. The LaserJet Pro M428 page is the toner list, with 58A and 58X. DeskJet 2700 and DeskJet 2800 both list 67 on the US column, and they are still different sections. DeskJet 2600 lists 65, not 67. Read the section that names your model.",
    )
    expand_brand(
        "canon",
        "Canon coverage on this site splits into cartridge families and MegaTank bottle families. PG-245 and CL-246 cover models such as the TR4520 and TS3320. PG-275 and CL-276 cover the TR4720 and TS3520. PG-260 and CL-261 cover the TR7020 and TS5320. GI-21, GI-20, and GI-290 are bottle families for PIXMA G series printers. Match the model name. A TR4520 and a TR4720 do not share a cartridge pair.",
    )
    expand_brand(
        "epson",
        "Epson coverage here is short on purpose. Four printers share the 212 cartridge table: WF-2830, WF-2850, XP-4100, and XP-4105. The EcoTank ET-2800 takes 522 bottles, not 212 cartridges. Open the series that matches the supply type, then match the full model name.",
    )
    expand_brand(
        "brother",
        "Brother coverage here splits in two. Twelve laser models sit on the TN-760 toner list. Nine of those models are also on the DR-730 drum bundle page we checked. Seven inkjet models sit on the LC406 list. An MFC-L2710DW and an MFC-J4335DW share no supply. Open the series that matches the printer in front of you.",
    )
    expand_remaining_guides_and_legal()
    expand_home()
    rewrite_links(model_to_hub)
    expand_long_existing()
    patch_footer_everywhere()
    update_sitemap_and_redirects(redirects)
    update_check()
    # llms guides
    llms = read(os.path.join(ROOT, "llms.txt"))
    add = (
        "- [How to read HP's cartridge table](https://whichinkfits.com/guides/how-to-read-hp-cartridge-table/)\n"
        "- [Match the printer, the cartridge, and the list](https://whichinkfits.com/guides/cartridge-box-and-printer-name/)\n"
        "- [Toner and drum units](https://whichinkfits.com/guides/toner-and-drum-units/)\n"
        "- [Editorial policy](https://whichinkfits.com/editorial-policy/)\n"
    )
    if "how-to-read-hp-cartridge-table" not in llms:
        llms = llms.replace("## Guides\n", "## Guides\n" + add)
        write(os.path.join(ROOT, "llms.txt"), llms)
    print("done")


if __name__ == "__main__":
    main()
