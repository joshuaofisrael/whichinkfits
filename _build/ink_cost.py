"""Ink cost calculator data and page body.

Yields here are only figures this site already quotes from manufacturer pages.
A family with no published page yield stays in the picker and cannot be costed.
This module does not invent a yield or a shelf price.
"""
import html
import json
import os
import re

E = html.escape
CHECKED = "2026-12-23"
CHECKED_H = "23 Dec 2026"

# Published yields already on this site. Page counts are the numbers used in
# the arithmetic. Wording stays close to the source line.
YIELDS = {
    "hp-67": {
        "kind": "cartridge",
        "color_model": "tri",
        "method": "HP approximate average, ISO/IEC 24711 or HP testing, continuous printing. Test printer: ENVY 6000 series.",
        "checked": "21 Nov 2026",
        "note": "The HP 67 compatibility table does not print a yield. These counts are from HP cartridge specifications already quoted on the DeskJet 2700 hub and the XL guide.",
        "sizes": {
            "standard": {
                "label": "HP 67 standard",
                "black": {"sku": "67 Black", "pages": 120, "as_printed": "about 120 pages"},
                "color": {"sku": "67 Tri-color", "pages": 100, "as_printed": "about 100 pages"},
            },
            "xl": {
                "label": "HP 67XL",
                "black": {"sku": "67XL Black", "pages": 240, "as_printed": "about 240 pages"},
                "color": {"sku": "67XL Tri-color", "pages": 200, "as_printed": "about 200 pages"},
            },
        },
    },
    "epson-212": {
        "kind": "cartridge",
        "color_model": "cmy",
        "method": "ISO/IEC 24711 replacement yields, default mode, continuous printing.",
        "checked": "16 Nov 2026",
        "note": "Epson prints one color yield, not a separate count for cyan, magenta, and yellow. The cartridge table repeats that color figure on each color row.",
        "sizes": {
            "standard": {
                "label": "Epson 212 standard",
                "black": {"sku": "212 Black", "pages": 150, "as_printed": "150 ISO pages"},
                "cyan": {"sku": "212 Cyan", "pages": 130, "as_printed": "130 ISO pages"},
                "magenta": {"sku": "212 Magenta", "pages": 130, "as_printed": "130 ISO pages"},
                "yellow": {"sku": "212 Yellow", "pages": 130, "as_printed": "130 ISO pages"},
            },
            "xl": {
                "label": "Epson 212XL",
                "black": {"sku": "212XL Black", "pages": 500, "as_printed": "500 ISO pages"},
                "cyan": {"sku": "212XL Cyan", "pages": 350, "as_printed": "350 ISO pages"},
                "magenta": {"sku": "212XL Magenta", "pages": 350, "as_printed": "350 ISO pages"},
                "yellow": {"sku": "212XL Yellow", "pages": 350, "as_printed": "350 ISO pages"},
            },
        },
    },
    "brother-lc406": {
        "kind": "cartridge",
        "color_model": "cmy",
        "method": "Approximate yields calculated to ISO/IEC 24711.",
        "checked": "20 Nov 2026",
        "note": "Brother prints a yield for each color cartridge. The one-year in-box line is a different sum and is not used here.",
        "sizes": {
            "standard": {
                "label": "Brother LC406 standard",
                "black": {"sku": "LC406BK", "pages": 3000, "as_printed": "3,000 pages, approximate (ISO/IEC 24711)"},
                "cyan": {"sku": "LC406C", "pages": 1500, "as_printed": "1,500 pages, approximate (ISO/IEC 24711)"},
                "magenta": {"sku": "LC406M", "pages": 1500, "as_printed": "1,500 pages, approximate (ISO/IEC 24711)"},
                "yellow": {"sku": "LC406Y", "pages": 1500, "as_printed": "1,500 pages, approximate (ISO/IEC 24711)"},
            },
            "xl": {
                "label": "Brother LC406XL",
                "black": {"sku": "LC406XLBK", "pages": 6000, "as_printed": "6,000 pages, approximate (ISO/IEC 24711)"},
                "cyan": {"sku": "LC406XLC", "pages": 5000, "as_printed": "5,000 pages, approximate (ISO/IEC 24711)"},
                "magenta": {"sku": "LC406XLM", "pages": 5000, "as_printed": "5,000 pages, approximate (ISO/IEC 24711)"},
                "yellow": {"sku": "LC406XLY", "pages": 5000, "as_printed": "5,000 pages, approximate (ISO/IEC 24711)"},
            },
        },
    },
    "canon-pg-243-cl-244": {
        "kind": "cartridge",
        "color_model": "tri",
        "method": "Canon TS302a spec cell prints 100 pages. The cell does not say ISO. Canon's measurement page says the mixed-document method follows ISO/IEC 24711.",
        "checked": "21 Nov 2026",
        "note": "Canon does not print an XL of PG-243 or CL-244. PG-245 is a different number.",
        "sizes": {
            "standard": {
                "label": "Canon PG-243 / CL-244",
                "black": {"sku": "PG-243", "pages": 100, "as_printed": "100 pages (black), PIXMA TS302a spec"},
                "color": {"sku": "CL-244", "pages": 100, "as_printed": "100 pages (color), PIXMA TS302a spec"},
            },
        },
    },
    "canon-pg-245-cl-246": {
        "kind": "cartridge",
        "color_model": "tri",
        "method": "Canon TS302a spec row, already quoted on the PG-243 page. The PG-245 cartridge table itself still says the value pack did not print a yield.",
        "checked": "21 Nov 2026",
        "note": "Standard is 180 pages. XL is 300 pages. Those figures are from the same TS302a spec row as PG-243.",
        "sizes": {
            "standard": {
                "label": "Canon PG-245 / CL-246",
                "black": {"sku": "PG-245", "pages": 180, "as_printed": "180 pages"},
                "color": {"sku": "CL-246", "pages": 180, "as_printed": "180 pages"},
            },
            "xl": {
                "label": "Canon PG-245XL / CL-246XL",
                "black": {"sku": "PG-245XL", "pages": 300, "as_printed": "300 pages"},
                "color": {"sku": "CL-246XL", "pages": 300, "as_printed": "300 pages"},
            },
        },
    },
    "hp-932": {
        "kind": "cartridge",
        "color_model": "black",
        "method": "HP approximate average, ISO/IEC 24711 or HP testing, continuous printing. Test printer: Officejet 6700 Premium.",
        "checked": "20 Nov 2026",
        "note": "This site lists 932 Black only. 933 color has no published yield on the pages checked, so a color cost is not estimated here.",
        "sizes": {
            "standard": {
                "label": "HP 932 Black",
                "black": {"sku": "932 Black", "pages": 400, "as_printed": "~400 pages (ISO/IEC 24711, tested in Officejet 6700 Premium)"},
            },
        },
    },
    "brother-tn-760": {
        "kind": "toner",
        "color_model": "black",
        "method": "Brother approximate page yield in accordance with ISO/IEC 19752.",
        "checked": "16 Nov 2026",
        "note": "TN-760 is high yield black toner. There is no standard TN-760 size on the page we checked. Drum cost is left out.",
        "sizes": {
            "xl": {
                "label": "Brother TN-760 high yield",
                "black": {"sku": "TN-760", "pages": 3000, "as_printed": "About 3,000 pages"},
            },
        },
    },
    "hp-58a": {
        "kind": "toner",
        "color_model": "black",
        "method": "HP specification for the preinstalled 58A cartridge.",
        "checked": "16 Nov 2026",
        "note": "HP prints about 3,000 pages for the preinstalled 58A. The replacement table does not restate a page yield for 58X, so 58X cannot be costed here.",
        "sizes": {
            "standard": {
                "label": "HP 58A preinstalled",
                "black": {"sku": "58A", "pages": 3000, "as_printed": "About 3,000 pages for the preinstalled cartridge"},
            },
        },
    },
    "canon-gi-21": {
        "kind": "tank",
        "color_model": "tank",
        "method": "Canon G3270 shop page, full bottle set yield in default mode.",
        "checked": "16 Nov 2026",
        "note": "Canon prints up to 6,000 black and white pages and up to 7,700 color pages for the set, not for one bottle. Other GI-21 models on this site do not repeat that set yield. Epson 522 bottles have no page yield on the FAQ we checked.",
        "sizes": {
            "tank": {
                "label": "Canon GI-21 bottle set",
                "black": {"sku": "GI-21 Black", "pages": 6000, "as_printed": "up to 6,000 black and white pages"},
                "color_set": {"sku": "GI-21 Cyan, Magenta, Yellow", "pages": 7700, "as_printed": "up to 7,700 color pages"},
            },
        },
    },
}

KEY_FAMILIES = [
    "hp-67",
    "epson-212",
    "brother-lc406",
    "canon-pg-243-cl-244",
    "canon-pg-245-cl-246",
    "canon-gi-21",
    "epson-522",
    "hp-932",
    "brother-tn-760",
]


def _read(path):
    return open(path, encoding="utf-8").read()


def _strip_printer_name(h1):
    return re.sub(
        r" (?:ink bottles|ink|toner): which (?:cartridges|supplies) fit$",
        "",
        h1,
    )


def catalog_from_html(root):
    families = []
    cart_root = os.path.join(root, "cartridges")
    for slug in sorted(os.listdir(cart_root)):
        path = os.path.join(cart_root, slug, "index.html")
        if not os.path.isfile(path):
            continue
        raw = _read(path)
        h1 = re.search(r"<h1>(.*?)</h1>", raw)
        title = html.unescape(h1.group(1)).split(":")[0] if h1 else slug
        printers = []
        seen = set()
        for href in re.findall(r'href="(/printers/[^"]+/)"', raw):
            if href.count("/") >= 4 and href not in seen:
                seen.add(href)
                printers.append(href)
        families.append({
            "id": slug,
            "name": title,
            "url": "/cartridges/" + slug + "/",
            "printers": printers,
            "has_yield": slug in YIELDS,
        })
    printers = []
    for brand in ("hp", "canon", "epson", "brother"):
        bdir = os.path.join(root, "printers", brand)
        if not os.path.isdir(bdir):
            continue
        for slug in sorted(os.listdir(bdir)):
            path = os.path.join(bdir, slug, "index.html")
            if not os.path.isfile(path):
                continue
            raw = _read(path)
            if "Official numbers:" not in raw and "which supplies fit" not in raw:
                continue
            h1 = re.search(r"<h1>(.*?)</h1>", raw)
            name = _strip_printer_name(html.unescape(h1.group(1))) if h1 else slug
            carts = []
            seen = set()
            for href in re.findall(r'href="(/cartridges/[^"]+/)"', raw):
                fam = href.strip("/").split("/")[-1]
                if fam not in seen:
                    seen.add(fam)
                    carts.append(fam)
            printers.append({
                "id": brand + "/" + slug,
                "name": name,
                "url": "/printers/" + brand + "/" + slug + "/",
                "families": carts,
            })
    return {"families": families, "printers": printers, "yields": YIELDS}


def catalog_js(root):
    data = catalog_from_html(root)
    return "window.INK_COST=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"


def faqs():
    return [
        (
            "Is HP 67XL worth it?",
            "Only if the price you pay for 67XL, divided by HP's approximate yield, is lower than the same division for standard 67. HP prints about 120 black pages for 67 and about 240 for 67XL, and about 100 color pages for 67 tri-color and about 200 for the XL. Enter the two prices. The calculator does not keep a shelf price.",
        ),
        (
            "How do I compare ink tank cost with cartridge cost?",
            "Pick a cartridge family on one side and a tank family on the other. Canon's G3270 shop page prints a GI-21 set yield of up to 6,000 black pages and up to 7,700 color pages. Epson's ET-2800 FAQ does not print a 522 page yield, so that bottle set cannot be costed here. Enter the bottle or cartridge prices you see today.",
        ),
        (
            "Why do I have to type the price?",
            "Cartridge prices go stale. Maker shop pages have shown a monthly plan line or a $0.00 display beside an MSRP label. Neither is the price of the cartridge in your hand. The yield stays. The price is yours.",
        ),
        (
            "Are these yields a promise of what my printer will do?",
            "No. The makers call the counts approximate. ISO tests use continuous printing on a stated page suite. A printer that sits unused can spend extra ink on cleaning. Color pages and photo pages use more ink than a plain text page.",
        ),
    ]


def body_html():
    faq = "".join(
        "<details><summary>" + E(q) + "</summary><p>" + E(a) + "</p></details>" for q, a in faqs()
    )
    return f'''<article class="prose wide"><h1>Ink cost per page from the yield the maker prints</h1>
<p class="sub">By Which Ink Fits · Last verified {CHECKED_H}</p>
<div class="answer"><p>Pick a cartridge, toner, or bottle family from this site, or pick a printer and use the numbers that printer lists. Type the price you pay, how many pages you print in a month, and whether you want standard, XL, or a tank set. The result is an ISO-style cost per page, a yearly consumables cost, and how many months of that spend equal a printer price. Yields are approximate. This page does not store a shop price.</p></div>
<p>The published counts behind HP 67, Epson 212, Brother LC406, and Canon PG-243 are already on the <a href="/guides/xl-vs-standard-cartridges/">XL and standard yield guide</a>. This tool uses those counts, plus the other yields this site already quotes, and leaves a blank where the maker page did not print a number.</p>
<form class="cost-form" id="ink-cost" novalidate>
<fieldset>
<legend>What to cost</legend>
<p class="choice"><label><input type="radio" name="pick" value="family" checked> Cartridge, toner, or bottle family</label>
<label><input type="radio" name="pick" value="printer"> Printer model</label></p>
<p id="family-wrap"><label for="family">Family</label>
<select id="family" name="family"></select></p>
<p id="printer-wrap" hidden><label for="printer">Printer</label>
<select id="printer" name="printer"></select></p>
<p id="family-from-printer" class="note" hidden></p>
<p id="catalog-links" class="note"></p>
</fieldset>
<div class="cost-sides">
<fieldset id="side-a">
<legend>Setup A</legend>
<p><label for="a-size">Size</label> <select id="a-size" name="a-size"></select></p>
<div id="a-prices" class="price-grid"></div>
<p><label for="a-printer-price">Printer price, if you want a break-even (optional)</label>
<input id="a-printer-price" name="a-printer-price" type="number" min="0" step="0.01" inputmode="decimal" placeholder="Leave blank to skip"></p>
</fieldset>
<fieldset id="side-b">
<legend>Setup B, for a comparison</legend>
<p><label><input type="checkbox" id="compare" name="compare" checked> Compare a second setup</label></p>
<div id="b-fields">
<p class="choice"><label><input type="radio" name="b-pick" value="same" checked> Same family, other size</label>
<label><input type="radio" name="b-pick" value="other"> Another family or printer</label></p>
<p id="b-family-wrap" hidden><label for="b-family">Family for setup B</label>
<select id="b-family" name="b-family"></select></p>
<p><label for="b-size">Size</label> <select id="b-size" name="b-size"></select></p>
<div id="b-prices" class="price-grid"></div>
<p><label for="b-printer-price">Printer price for setup B (optional)</label>
<input id="b-printer-price" name="b-printer-price" type="number" min="0" step="0.01" inputmode="decimal" placeholder="Leave blank to skip"></p>
</div>
</fieldset>
</div>
<fieldset>
<legend>How much you print</legend>
<p><label for="ppm">Pages per month</label>
<input id="ppm" name="ppm" type="number" min="1" step="1" inputmode="numeric" value="100"></p>
<p><label for="color-share">Share of those pages that use color ink (%)</label>
<input id="color-share" name="color-share" type="number" min="0" max="100" step="1" inputmode="numeric" value="20"></p>
<p><label><input type="checkbox" id="black-on-color" checked> Count black ink on color pages when black is a separate supply</label></p>
</fieldset>
<p class="cost-actions"><button class="btn" type="submit">Estimate cost</button>
<button class="btn" type="button" id="share-link">Copy shareable link</button></p>
<p id="cost-status" class="note" role="status"></p>
</form>
<section id="cost-results" class="cost-results" hidden aria-live="polite"></section>
<h2>How the arithmetic works</h2>
<p>Mono cost per page is the black supply price divided by the black yield. Color cost per page is the color supply price divided by the color yield. Where cyan, magenta, and yellow are separate cartridges, the color figure adds those three cartridge costs. If the black box is ticked, a color page also carries the black cost per page. Yearly cost is that mix times pages per month times 12.</p>
<p>ISO/IEC 24711 is the inkjet method most of these footnotes name. Brother toner uses ISO/IEC 19752. Canon PG-243 is quoted as 100 pages from the TS302a cell, which does not itself say ISO. HP says the 67 average uses ISO/IEC 24711 or HP testing. Either way, the count is approximate.</p>
<p>Printer replacement break-even, when you enter a printer price, is that price divided by the monthly consumables cost. It answers how many months of ink or toner spend equal the printer, not whether a new printer is a good buy. If both setups have a printer price, the comparison also shows how many months of running-cost difference would recover a higher printer price.</p>
<h2>Families this tool can cost today</h2>
<p>HP 67 and 67XL. Epson 212 and 212XL. Brother LC406 and LC406XL. Canon PG-243 / CL-244, and PG-245 / CL-246 including XL. HP 932 black. Brother TN-760. HP 58A, using the preinstalled yield HP prints. Canon GI-21, using the G3270 set yield. Every other family in the catalog can still be selected. If this site has no published page yield for it, the tool says so and links the cartridge page.</p>
<p>Open the matching list: <a href="/cartridges/hp-67/">HP 67</a>, <a href="/cartridges/epson-212/">Epson 212</a>, <a href="/cartridges/brother-lc406/">Brother LC406</a>, <a href="/cartridges/canon-pg-243-cl-244/">Canon PG-243</a>, <a href="/cartridges/canon-gi-21/">Canon GI-21</a>, <a href="/printers/hp/deskjet-2755e/">HP DeskJet 2755e</a>, <a href="/printers/canon/pixma-g3270/">Canon PIXMA G3270</a>, <a href="/printers/epson/et-2800/">Epson EcoTank ET-2800</a>.</p>
<section class="faq" aria-labelledby="faq-h"><h2 id="faq-h">Frequently asked questions</h2>{faq}</section>
<section class="sources" aria-labelledby="src-h"><h2 id="src-h">Sources</h2><ul>
<li><a href="https://www.hp.com/us-en/shop/pdp/hp-67-black-original-ink-cartridge" rel="nofollow noopener" target="_blank">HP 67 Black Original Ink Cartridge, 3YM56AN</a></li>
<li><a href="https://www.hp.com/us-en/shop/pdp/hp-67xl-high-yield-black-original-ink-cartridge" rel="nofollow noopener" target="_blank">HP 67XL High Yield Black Original Ink Cartridge, 3YM57AN</a></li>
<li><a href="https://www.hp.com/us-en/shop/pdp/hp-67-tri-color-original-ink-cartridge" rel="nofollow noopener" target="_blank">HP 67 Tri-color Original Ink Cartridge, 3YM55AN</a></li>
<li><a href="https://www.hp.com/us-en/shop/pdp/hp-67xl-high-yield-tri-color-original-ink-cartridge" rel="nofollow noopener" target="_blank">HP 67XL High Yield Tri-color Original Ink Cartridge, 3YM58AN</a></li>
<li><a href="https://epson.com/For-Home/Printers/Inkjet/Expression-Home-XP-4105-Small-in-One-Printer/p/C11CG33202" rel="nofollow noopener" target="_blank">Epson Expression Home XP-4105</a></li>
<li><a href="https://www.brother-usa.com/p/inkjet-printers/MFCJ4335DW" rel="nofollow noopener" target="_blank">Brother MFC-J4335DW</a></li>
<li><a href="https://www.usa.canon.com/support/p/pixma-ts302a-wireless-inkjet-home-printer" rel="nofollow noopener" target="_blank">Canon Support for PIXMA TS302a</a></li>
<li><a href="https://www.usa.canon.com/printers/inkjet-page-yields/page-measure" rel="nofollow noopener" target="_blank">How Page Yields Are Measured, Canon U.S.A.</a></li>
<li><a href="https://www.hp.com/za-en/products/ink-toner/product-details/product-specifications/5094899" rel="nofollow noopener" target="_blank">HP 932 Black Original Ink Cartridge CN057AE</a></li>
<li><a href="https://www.brother-usa.com/p/ink-toner/TN760" rel="nofollow noopener" target="_blank">Brother TN760 high yield toner</a></li>
<li><a href="https://support.hp.com/us-en/product/product-specs/hp-laserjet-pro-mfp-m428-m429-f-series/model/2100584485" rel="nofollow noopener" target="_blank">HP LaserJet Pro MFP M428fdw specifications</a></li>
<li><a href="https://www.usa.canon.com/shop/p/pixma-g3270" rel="nofollow noopener" target="_blank">Canon MegaTank PIXMA G3270</a></li>
<li>Yields already quoted on this site, rechecked against those pages through 21 Nov 2026. Calculator page added {CHECKED_H}.</li>
</ul><p class="note">Which Ink Fits is independent and is not the manufacturer. Match the number on your printer and on the box, then confirm it on the source page.</p></section>
<p><a href="/">Home</a> · <a href="/cartridges/">Cartridges</a> · <a href="/guides/xl-vs-standard-cartridges/">XL and standard page yields</a> · <a href="/methodology/">Sources and methods</a></p>
</article>'''


def faq_ld():
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faqs()
        ],
    }
